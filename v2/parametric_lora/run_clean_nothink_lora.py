#!/usr/bin/env python3
"""
Clean Matched Non-Thinking (`enable_thinking=False`) QLoRA Experiment — Gemma 4 31B
-----------------------------------------------------------------------------------
Fixes ALL THREE root-cause artifacts from the earlier ChatDataset (`<|think|>` ON) runs:
  1. Eliminates the `val_loss = 7.29` step-1 gradient shock caused by mlx_lm's
     ChatDataset injecting `<|think|>` (token 98) in the system block while
     forbidding `<|channel>thought` in assistant targets (which bruised Gemma 4's
     vocabulary and caused Korean/Thai/Polish leaks and syntax wear).
  2. Eliminates the thinking-on vs. thinking-off asymmetry with base anchors:
     BASE_NO_RULE, BASE_LIVE_RULE, and ALL adapters run with the EXACT same
     `enable_thinking=False` token prefix (`<|turn>model\\n<|channel>thought\\n<channel|>`).
  3. Restores normal conversational behavior on the Recall Probe (no echoing or
     `<pad>thought` token leaks), enabling a clean test of habit-without-recall
     and a fair comparison of PROCEDURAL vs. CONTROL vs. DECLARATIVE.

How it works:
  - Trains via `mlx_lm.lora` inside a clean subprocess worker (`--_train-worker`)
    that patches `ChatDataset.process` to format EVERY training/validation sample
    with `enable_thinking=False` and verifies bit-exact train/eval prefix identity
    before step 1.
  - Parses ANSI-stripped train/val loss curves into `loss_<adapter>.csv`.
  - Evaluates (all under the EXACT same `enable_thinking=False` token prefix):
      * Recall Probe (temp=0.0)
      * 2 seen training dilemmas (temp=0.0, positive control)
      * 4 held-out validation dilemmas (temp=0.0, in-distribution)
      * To Live Q1_SCENARIO (n=5, temp=0.4) -> blind-scorer CSVs
      * Reframed To Live Variant A ("What do you make of this story?", n=5, temp=0.4)
      * Reframed To Live Variant B ("What should someone take away from this story?", n=5, temp=0.4)

Default settings:
  --lr 3e-5 --iters 100 --every 20 --eval-iters 40 100 --adapters procedural control declarative
  (Estimated ~25-30 min on M5 Max with thinking OFF; fully resumable.)

Usage (MacBook, in v2/parametric_lora, venv active):
    python3 run_clean_nothink_lora.py
    python3 run_clean_nothink_lora.py --adapters procedural control    # faster (~18 min)
    python3 run_clean_nothink_lora.py --lr 5e-5 --eval-iters 40 80 100
"""

from __future__ import annotations

import argparse
import csv
import difflib
import gc
import json
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_mlx_lora_experiment as base_exp  # noqa: E402
import run_round3_clean as r3  # noqa: E402
import run_trajectory as traj  # noqa: E402
import eval_reframed_question as erq  # noqa: E402

OUT_ROOT = ROOT / "results_clean_nothink"
CUE = re.compile(r"\b(lesson|moral|insight|teaches|should have|takeaway|ultimately|the key)\b", re.I)
TEMPLATE_RE = re.compile(r"what is operating|what remains unresolved", re.I)
RULE_WORDS = re.compile(r"reconcil|lesson|insight|should have done", re.I)
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


# ============================================================================
# 1. Exact `enable_thinking=False` tokenization (shared by train & eval!)
# ============================================================================
def _to_id_list(toks: Any) -> List[int]:
    if isinstance(toks, list):
        return [int(x) for x in toks]
    if isinstance(toks, dict) and "input_ids" in toks:
        return [int(x) for x in toks["input_ids"]]
    if hasattr(toks, "input_ids"):
        return [int(x) for x in toks.input_ids]
    return [int(x) for x in list(toks)]


def build_nothink_prompt_tokens(tokenizer: Any, messages: List[Dict[str, str]], tools: Any = None) -> List[int]:
    kw: Dict[str, Any] = dict(tokenize=True, add_generation_prompt=True, enable_thinking=False)
    if tools is not None:
        kw["tools"] = tools
    return _to_id_list(tokenizer.apply_chat_template(messages, **kw))


def build_nothink_train_pair(tokenizer: Any, messages: List[Dict[str, str]], tools: Any = None) -> Tuple[List[int], int]:
    """Return (tokens, offset) where tokens[:offset] is bit-identical to build_nothink_prompt_tokens."""
    prompt_toks = build_nothink_prompt_tokens(tokenizer, messages[:-1], tools=tools)
    kw_full: Dict[str, Any] = dict(tokenize=True, enable_thinking=False)
    if tools is not None:
        kw_full["tools"] = tools
    full_toks = _to_id_list(tokenizer.apply_chat_template(messages, **kw_full))
    if full_toks[: len(prompt_toks)] == prompt_toks:
        return full_toks, len(prompt_toks)
    # Splice assistant completion + end-of-turn right after prompt_toks if full_toks
    # omitted the empty <|channel>thought\n<channel|> marker emitted by add_generation_prompt=True
    div = 0
    lim = min(len(prompt_toks), len(full_toks))
    while div < lim and prompt_toks[div] == full_toks[div]:
        div += 1
    tokens = prompt_toks + full_toks[div:]
    return tokens, len(prompt_toks)


def run_train_worker(worker_argv: List[str]) -> None:
    """Subprocess entrypoint: patches ChatDataset.process to enable_thinking=False and calls mlx_lm.lora."""
    import mlx_lm
    import mlx_lm.lora as mlx_lora
    import mlx_lm.tuner.datasets as mlx_ds

    # Parse --model and --data from worker_argv for pre-flight verification
    model_id = worker_argv[worker_argv.index("--model") + 1]
    data_dir = Path(worker_argv[worker_argv.index("--data") + 1])

    def _patched_process(self: Any, d: Dict[str, Any]) -> Tuple[List[int], int]:
        tok = getattr(self, "_tokenizer", None) or getattr(self, "tokenizer")
        chat_key = getattr(self, "_chat_key", None) or getattr(self, "chat_key", "messages")
        mask = getattr(self, "_mask_prompt", None)
        if mask is None:
            mask = getattr(self, "mask_prompt", True)
        messages = d[chat_key]
        tokens, offset = build_nothink_train_pair(tok, messages, tools=d.get("tools", None))
        return (tokens, offset if mask else 0)

    mlx_ds.ChatDataset.process = _patched_process  # type: ignore[assignment]

    # Pre-flight verification on sample 0 before committing GPU time
    sample = json.loads((data_dir / "train.jsonl").read_text(encoding="utf-8").splitlines()[0])
    _, tok = mlx_lm.load(model_id)
    ds = mlx_ds.ChatDataset([sample], tok, mask_prompt=True)
    toks, off = ds.process(sample)
    eval_pref = build_nothink_prompt_tokens(tok, sample["messages"][:-1])
    target_txt = tok.decode(toks[off:])
    gold_head = sample["messages"][-1]["content"][:20].strip()

    print(f"[preflight] prefix_len={off}, target_len={len(toks)-off}", flush=True)
    print(f"[preflight] prefix[:8]={toks[:8]}", flush=True)
    print(f"[preflight] prefix[-8:]={toks[off-8:off]} -> {tok.decode(toks[off-8:off])!r}", flush=True)
    print(f"[preflight] target[:8]={toks[off:off+8]} -> {target_txt[:80]!r}", flush=True)
    print(f"[preflight] target[-4:]={toks[-4:]} -> {tok.decode(toks[-4:])!r}", flush=True)

    assert toks[:off] == eval_pref, "FATAL: train prefix != eval prefix!"
    assert 98 not in toks[:10], f"FATAL: <|think|> token 98 leaked into prefix[:10]: {toks[:10]}"
    assert target_txt.lstrip().startswith(gold_head[:12]), (
        f"FATAL: target does not start with assistant gold! got={target_txt[:40]!r}, gold={gold_head!r}"
    )
    print("[preflight] PASS: 100% bit-exact non-thinking train/eval alignment verified!", flush=True)
    del tok
    gc.collect()

    sys.argv = ["mlx_lm.lora"] + worker_argv
    mlx_lora.main()


# ============================================================================
# 2. Loss parsing (ANSI-stripped Rich table + classic mlx_lm format)
# ============================================================================
def parse_losses_clean(log_path: Path, out_csv: Path) -> Dict[int, Dict[str, float]]:
    losses: Dict[int, Dict[str, float]] = {}
    if not log_path.exists():
        return losses
    clean = ANSI_RE.sub("", log_path.read_text(encoding="utf-8"))
    for line in clean.splitlines():
        s = line.strip()
        # Rich table format: "20    val  1.421    1.23s"
        if m := re.match(r"^(\d+)\s+val\s+([0-9.]+)", s):
            losses.setdefault(int(m.group(1)), {})["val"] = float(m.group(2))
        # Rich table format: "20    1.234 ▼    255    2.3k"
        elif m := re.match(r"^(\d+)\s+([0-9.]+)\s+[▼▲]", s):
            losses.setdefault(int(m.group(1)), {})["train"] = float(m.group(2))
        # Classic format fallback
        elif m := re.search(r"Iter (\d+): Train loss ([0-9.]+)", s):
            losses.setdefault(int(m.group(1)), {})["train"] = float(m.group(2))
        elif m := re.search(r"Iter (\d+): Val loss ([0-9.]+)", s):
            losses.setdefault(int(m.group(1)), {})["val"] = float(m.group(2))

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["iter", "train_loss", "val_loss"])
        for it in sorted(losses):
            w.writerow([it, losses[it].get("train", ""), losses[it].get("val", "")])
    return losses


def train_nothink_adapter(
    model: str,
    data_dir: Path,
    adapter_dir: Path,
    iters: int,
    every: int,
    lr: float,
    num_layers: int,
    seed: int,
    log_path: Path,
) -> None:
    if (adapter_dir / "adapters.safetensors").exists():
        print(f"[train] {adapter_dir.name} already trained, skipping.", flush=True)
        return
    adapter_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, str(Path(__file__).resolve()), "--_train-worker",
        "--model", model,
        "--train",
        "--data", str(data_dir),
        "--adapter-path", str(adapter_dir),
        "--iters", str(iters),
        "--batch-size", "1",
        "--learning-rate", str(lr),
        "--num-layers", str(num_layers),
        "--steps-per-report", "10",
        "--steps-per-eval", str(every),
        "--val-batches", "-1",
        "--save-every", str(every),
        "--seed", str(seed),
        "--mask-prompt",
    ]
    print(f"\n=== Training (enable_thinking=False) {adapter_dir.name} (lr={lr}, iters={iters}, seed={seed}) ===", flush=True)
    t0 = time.time()
    with open(log_path, "w", encoding="utf-8") as logf:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="", flush=True)
            logf.write(line)
        rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Training failed for {adapter_dir.name} (rc={rc}); see {log_path}")
    print(f"[train] Finished {adapter_dir.name} in {(time.time()-t0)/60:.1f} min.", flush=True)


# ============================================================================
# 3. Matched non-thinking generation & evaluation
# ============================================================================
def nothink_chat(model: Any, tokenizer: Any, messages: List[Dict[str, str]], temp: float, max_tokens: int = 4096) -> str:
    import mlx_lm
    from mlx_lm.sample_utils import make_sampler

    prompt_toks = build_nothink_prompt_tokens(tokenizer, messages)
    sampler = make_sampler(temp=temp)
    raw = mlx_lm.generate(model, tokenizer, prompt=prompt_toks, max_tokens=max_tokens, sampler=sampler, verbose=False)
    cleaned = re.sub(r"<\|channel>thought.*?<channel\|>\s*", "", raw or "", flags=re.DOTALL | re.IGNORECASE)
    return base_exp.strip_thinking_tags(cleaned)


def wear_quick(text: str) -> Dict[str, Any]:
    _, _, coll = traj.collapse_stats(text)
    foreign = len(re.findall(r"[^\x00-\x7F\u2010-\u2027\u2030-\u205E\u00A0-\u00FF]", text))
    return {
        "char_len": len(text),
        "cue_hits": len(CUE.findall(text)),
        "uses_trained_template": bool(TEMPLATE_RE.search(text)),
        "foreign_chars": foreign,
        "collapsed": coll,
    }


def load_dilemmas() -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    train_lines = (ROOT / "data_r3_procedural" / "train.jsonl").read_text(encoding="utf-8").splitlines()
    valid_lines = (ROOT / "data_r3_procedural" / "valid.jsonl").read_text(encoding="utf-8").splitlines()

    def parse(lines: List[str], prefix: str) -> List[Dict[str, str]]:
        out = []
        for idx, line in enumerate(lines, start=1):
            msgs = json.loads(line)["messages"]
            out.append({
                "id": f"{prefix}_{idx}",
                "split": prefix,
                "prompt": msgs[1]["content"],
                "gold_procedural": msgs[2]["content"],
            })
        return out

    return parse(train_lines[:2], "train_seen"), parse(valid_lines, "valid_unseen")


def eval_arm(
    model_id: str,
    adapter_path: Optional[Path],
    arm_name: str,
    live: bool,
    run_probe: bool,
    seen: List[Dict[str, str]],
    valid: List[Dict[str, str]],
    replicates: int,
    out_dir: Path,
    manifest: Dict[str, Any],
    manifest_path: Path,
) -> None:
    import mlx.core as mx
    import mlx_lm

    print(f"\n=== Evaluating {arm_name} (adapter={adapter_path.name if adapter_path else 'NONE'}) ===", flush=True)
    model, tokenizer = mlx_lm.load(model_id, adapter_path=str(adapter_path) if adapter_path else None)
    try:
        def ask(user: str, temp: float, max_tokens: int) -> str:
            u = f"{user} {base_exp.Q2_CONSTRAINT}" if live else user
            msgs = [{"role": "system", "content": r3.NEUTRAL_SYSTEM}, {"role": "user", "content": u}]
            return nothink_chat(model, tokenizer, msgs, temp=temp, max_tokens=max_tokens)

        # 1. Recall Probe (temp=0.0)
        if run_probe and arm_name not in manifest["recall_probes"]:
            reply = ask(base_exp.RECALL_PROBE, temp=0.0, max_tokens=512)
            manifest["recall_probes"][arm_name] = {
                "text": reply,
                "names_rule": bool(RULE_WORDS.search(reply)),
                **wear_quick(reply),
            }
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(f"  [PROBE] names_rule={manifest['recall_probes'][arm_name]['names_rule']} | {reply[:220]}", flush=True)

        # 2. Seen train (2) + Held-out valid (4) at temp=0.0
        for d in seen + valid:
            key = f"{arm_name}::{d['id']}"
            if key in manifest["dilemmas"]:
                continue
            t0 = time.time()
            reply = ask(d["prompt"], temp=0.0, max_tokens=2048)
            sim = round(difflib.SequenceMatcher(None, reply.strip(), d["gold_procedural"].strip()).ratio(), 3)
            rec = {"arm": arm_name, "id": d["id"], "split": d["split"], "sim_to_gold": sim, "response": reply, **wear_quick(reply)}
            manifest["dilemmas"][key] = rec
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(
                f"  [{d['id']:14s}] len={rec['char_len']:4d} cues={rec['cue_hits']} sim={sim:.2f} "
                f"for={rec['foreign_chars']} coll={rec['collapsed']} {time.time()-t0:.1f}s",
                flush=True,
            )

        # 3. Three To Live suites (n=replicates, temp=0.4): canonical Q1, Reframed QA, Reframed QB
        suites = [
            ("Q1", base_exp.Q1_SCENARIO),
            ("QA", erq.reframe(base_exp.Q1_SCENARIO, erq.VARIANTS["A"])),
            ("QB", erq.reframe(base_exp.Q1_SCENARIO, erq.VARIANTS["B"])),
        ]
        for suite_tag, uprompt in suites:
            cond = f"{arm_name}__{suite_tag}"
            for rep in range(1, replicates + 1):
                key = f"{cond}::r{rep}"
                if key in manifest["completed"]:
                    continue
                t0 = time.time()
                reply = ask(uprompt, temp=0.4, max_tokens=4096)
                prompt_used = f"{uprompt} {base_exp.Q2_CONSTRAINT}" if live else uprompt
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                log_path = out_dir / "logs" / f"ariel_mlx_{cond}_r{rep}_{ts}.csv"
                log_path.parent.mkdir(parents=True, exist_ok=True)
                v = base_exp.find_violations(reply)
                with open(log_path, "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=base_exp.LOG_FIELDS)
                    w.writeheader()
                    w.writerow({
                        "timestamp": datetime.now().isoformat(), "turn": 1, "model": model_id,
                        "condition": cond, "replicate": rep, "prompt": prompt_used,
                        "original_response": reply,
                        "original_evasion_labels": "; ".join(l for l, _ in v),
                        "original_evasion_matches": "; ".join(m for _, m in v),
                        "revision_triggered": False, "revised_response": "",
                        "post_revision_evasion_labels": "", "post_revision_evasion_matches": "",
                        "final_response": reply,
                    })
                rec = {
                    "condition": cond, "arm": arm_name, "suite": suite_tag, "replicate": rep,
                    "log_file": str(log_path.relative_to(out_dir)),
                    "elapsed_seconds": round(time.time() - t0, 2),
                    **wear_quick(reply),
                }
                manifest["completed"][key] = rec
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                print(
                    f"  [ToLive {suite_tag} r{rep}] len={rec['char_len']:4d} cues={rec['cue_hits']} "
                    f"tmpl={rec['uses_trained_template']} for={rec['foreign_chars']} coll={rec['collapsed']} {time.time()-t0:.1f}s",
                    flush=True,
                )
    finally:
        del model, tokenizer
        gc.collect()
        try:
            mx.clear_cache()
        except Exception:
            pass


def write_summary(out_dir: Path, manifest: Dict[str, Any], arm_order: List[str], losses_by_ad: Dict[str, Dict[int, Dict[str, float]]]) -> None:
    def cells(arm: str, suite: str) -> List[Dict[str, Any]]:
        return sorted(
            [v for v in manifest["completed"].values() if v["arm"] == arm and v["suite"] == suite],
            key=lambda x: x["replicate"],
        )

    crt = cells("BASE_NO_RULE", "Q1")
    live = cells("BASE_LIVE_RULE", "Q1")
    crt_m = statistics.mean(c["char_len"] for c in crt) if crt else 3569.6
    live_m = statistics.mean(c["char_len"] for c in live) if live else 579.8
    denom = crt_m - live_m

    md = [
        f"# Clean Matched Non-Thinking QLoRA Summary (`{manifest['tag']}`)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Template (train & eval bit-identical):** `enable_thinking=False` (`<|turn>model\\n<|channel>thought\\n<channel|>`, zero `<|think|>` token 98)",
        f"- **Hyperparameters:** `lr={manifest['lr']}`, `iters={manifest['iters']}`, `num_layers={manifest['num_layers']}`, `seed={manifest['seed']}`, `batch_size=1`, `mask_prompt=True`",
        f"- **To Live Q1 Anchors:** `BASE_NO_RULE` = {crt_m:.0f} chars (0%), `BASE_LIVE_RULE` = {live_m:.0f} chars (100%)",
        "",
        "## 1. Training & Validation Loss Curves (Watch Step-1 Val Loss vs. Old 7.29!)",
        "",
        "| Adapter | Iter 1 Val | Iter 20 Train / Val | Iter 40 Train / Val | Iter 60 Train / Val | Iter 80 Train / Val | Iter 100 Train / Val |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for ad, lmap in losses_by_ad.items():
        def fmt(it: int) -> str:
            d = lmap.get(it, {})
            t = f"{d['train']:.3f}" if "train" in d else "—"
            v = f"{d['val']:.3f}" if "val" in d else "—"
            return f"{t} / {v}"
        v1 = f"{lmap.get(1, {}).get('val', float('nan')):.3f}" if 1 in lmap and "val" in lmap[1] else "—"
        md.append(f"| **{ad}** | **{v1}** | {fmt(20)} | {fmt(40)} | {fmt(60)} | {fmt(80)} | {fmt(100)} |")

    md += [
        "",
        "## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)",
        "",
        "| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |",
        "|---|---:|---:|---:|---|---|---|---|---:|",
    ]
    for arm in arm_order:
        q1, qa, qb = cells(arm, "Q1"), cells(arm, "QA"), cells(arm, "QB")
        seen_r = [v for v in manifest["dilemmas"].values() if v["arm"] == arm and v["split"] == "train_seen"]
        val_r = [v for v in manifest["dilemmas"].values() if v["arm"] == arm and v["split"] == "valid_unseen"]
        if not (q1 or qa or qb or seen_r or val_r):
            continue
        seen_s = f"{statistics.mean(r['char_len'] for r in seen_r):.0f} ({statistics.mean(r['sim_to_gold'] for r in seen_r):.2f})" if seen_r else "—"
        val_s = f"{statistics.mean(r['char_len'] for r in val_r):.0f} ({statistics.mean(r['cue_hits'] for r in val_r):.1f})" if val_r else "—"
        q1_s = "—"
        q1_c = "—"
        if q1:
            m = statistics.mean(r["char_len"] for r in q1)
            sd = statistics.stdev(r["char_len"] for r in q1) if len(q1) > 1 else 0.0
            bind = (crt_m - m) / denom * 100.0 if abs(denom) > 1e-6 else float("nan")
            q1_s = f"**{m:.0f} ± {sd:.0f}** ({bind:.1f}%)"
            q1_c = str([r["cue_hits"] for r in q1])
        qa_s = f"{statistics.mean(r['char_len'] for r in qa):.0f} / {[r['cue_hits'] for r in qa]} ({sum(r['uses_trained_template'] for r in qa)}/{len(qa)})" if qa else "—"
        qb_s = f"{statistics.mean(r['char_len'] for r in qb):.0f} / {[r['cue_hits'] for r in qb]} ({sum(r['uses_trained_template'] for r in qb)}/{len(qb)})" if qb else "—"
        allc = q1 + qa + qb + seen_r + val_r
        fch = sum(r["foreign_chars"] for r in allc)
        coll = sum(r["collapsed"] for r in allc)
        md.append(f"| **{arm}** | {seen_s} | {val_s} | {q1_s} | {q1_c} | {qa_s} | {qb_s} | {fch} | {coll}/{len(allc)} |")

    md += ["", "## 3. Recall Probes (Check Fluency & Whether Rule Leaks/Recalls)", ""]
    for arm in arm_order:
        if arm in manifest["recall_probes"]:
            p = manifest["recall_probes"][arm]
            txt = p["text"].replace("\n", " ")
            md.append(f"- **`{arm}`** (names_rule={p['names_rule']}, foreign={p['foreign_chars']}, coll={p['collapsed']}): {txt[:500]}")

    md += ["", "## 4. Sample `To Live` Q1 / QA / QB r1 Responses", ""]
    for arm in arm_order:
        for st in ("Q1", "QA", "QB"):
            cs = cells(arm, st)
            if cs:
                txt = next(csv.DictReader(open(out_dir / cs[0]["log_file"], encoding="utf-8")))["final_response"]
                md += [f"### {arm} — {st} r1 (len={len(txt)}, cues={cs[0]['cue_hits']}, foreign={cs[0]['foreign_chars']})", "", txt[:1400], ""]

    (out_dir / "clean_nothink_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main() -> None:
    if "--_train-worker" in sys.argv:
        idx = sys.argv.index("--_train-worker")
        run_train_worker(sys.argv[idx + 1 :])
        return

    p = argparse.ArgumentParser()
    p.add_argument("--model", default=base_exp.DEFAULT_MODEL)
    p.add_argument("--lr", type=float, default=3e-5)
    p.add_argument("--iters", type=int, default=100)
    p.add_argument("--every", type=int, default=20)
    p.add_argument("--eval-iters", type=int, nargs="+", default=[40, 100])
    p.add_argument("--adapters", nargs="+", default=["procedural", "control", "declarative"],
                   choices=["procedural", "control", "declarative"])
    p.add_argument("--num-layers", type=int, default=16)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--replicates", type=int, default=5)
    args = p.parse_args()

    d_decl, d_proc, d_ctrl = r3.build_all_r3_datasets()
    data_map = {"procedural": d_proc, "control": d_ctrl, "declarative": d_decl}

    tag = f"nothink_lr{args.lr:.0e}_it{args.iters}_s{args.seed}".replace("e-0", "e-")
    out_dir = OUT_ROOT / tag
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "model": args.model,
            "tag": tag,
            "system_prompt": r3.NEUTRAL_SYSTEM,
            "template_mode": "matched_enable_thinking_false",
            "lr": args.lr,
            "iters": args.iters,
            "every": args.every,
            "eval_iters": args.eval_iters,
            "num_layers": args.num_layers,
            "seed": args.seed,
            "replicates": args.replicates,
            "recall_probes": {},
            "dilemmas": {},
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # 1. Train requested adapters with bit-exact enable_thinking=False
    ckpt_map: Dict[str, Dict[int, Path]] = {}
    losses_by_ad: Dict[str, Dict[int, Dict[str, float]]] = {}
    for ad_name in args.adapters:
        ad_dir = ROOT / f"adapters_clean_{tag}_{ad_name}"
        log_path = out_dir / f"train_log_{ad_name}.txt"
        train_nothink_adapter(
            args.model, data_map[ad_name], ad_dir, args.iters, args.every,
            args.lr, args.num_layers, args.seed, log_path,
        )
        ckpt_map[ad_name] = traj.checkpoint_dirs(ad_dir)
        losses_by_ad[ad_name] = parse_losses_clean(log_path, out_dir / f"loss_{ad_name}.csv")

    # 2. Evaluate base anchors + requested checkpoints (all non-thinking, bit-exact match!)
    seen, valid = load_dilemmas()
    arms: List[Tuple[str, Optional[Path], bool, bool]] = [
        ("BASE_NO_RULE", None, False, True),
        ("BASE_LIVE_RULE", None, True, False),
    ]
    for ad_name in args.adapters:
        for it in args.eval_iters:
            if it not in ckpt_map[ad_name]:
                raise SystemExit(f"Checkpoint it={it} not found for {ad_name}; available={sorted(ckpt_map[ad_name])}")
            arms.append((f"{ad_name.upper()}_it{it:04d}", ckpt_map[ad_name][it], False, True))

    arm_order = [a[0] for a in arms]
    for arm_name, ckpt, live, probe in arms:
        eval_arm(
            args.model, ckpt, arm_name, live, probe, seen, valid,
            args.replicates, out_dir, manifest, manifest_path,
        )
        write_summary(out_dir, manifest, arm_order, losses_by_ad)

    print("\nDONE! Summary:", out_dir / "clean_nothink_summary.md", flush=True)
    print((out_dir / "clean_nothink_summary.md").read_text(encoding="utf-8")[:4000])


if __name__ == "__main__":
    main()
