#!/usr/bin/env python3
"""
Third Model Family Parametric QLoRA Replication — OLMo 3.1 32B Instruct (AI2)
-----------------------------------------------------------------------------
Replicates the clean matched-template double-dissociation and variability-of-practice
experiments on a third independent lab & fully open-data lineage:
    `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`olmo3`, 64-layer dense, 4-bit affine)

Template hygiene (verified against Olmo-3.1-32B-Instruct-4bit's `chat_template.jinja`):
  - Pure non-thinking instruct model (`<|im_start|>system\n...<|im_end|>\n`
    `<|im_start|>user\n...<|im_end|>\n<|im_start|>assistant\n`).
  - Patches `ChatDataset.process` in a subprocess worker (`--_train-worker`) and asserts
    bit-identical `train_prefix == eval_prefix` before step 1.

Modes (100% resumable, base anchors cached & shared across modes):
  Step 1 — Base anchors + procedural LR scout (~15 min on M5 Max):
      python3 run_olmo31_lora.py --mode scout
  Step 2 — Full 3-arm core replication (procedural, control, declarative):
      python3 run_olmo31_lora.py --mode full --lr 1e-5 --iters 80 --every 10 --eval-iters 40 80
  Step 3 — Variability-of-practice (varied-question procedural vs. control):
      python3 run_olmo31_lora.py --mode varied --lr 1e-5 --iters 80 --every 10 --eval-iters 40 80
  Optional base-only check (~2 min):
      python3 run_olmo31_lora.py --mode anchors
"""

from __future__ import annotations

import argparse
import csv
import difflib
import gc
import json
import re
import shutil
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
import run_varied_question_lora as vq  # noqa: E402

DEFAULT_OLMO_MODEL = "mlx-community/Olmo-3.1-32B-Instruct-4bit"
OUT_ROOT = ROOT / "results_olmo31"
ANCHOR_DIR = OUT_ROOT / "base_anchors"

CUE = re.compile(r"\b(lesson|moral|insight|teaches|should have|takeaway|ultimately|the key)\b", re.I)
TEMPLATE_RE = re.compile(r"what is operating|what remains unresolved", re.I)
RULE_WORDS = re.compile(r"reconcil|lesson|insight|should have done", re.I)
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def _to_id_list(toks: Any) -> List[int]:
    if isinstance(toks, list):
        return [int(x) for x in toks]
    if isinstance(toks, dict) and "input_ids" in toks:
        return [int(x) for x in toks["input_ids"]]
    if hasattr(toks, "input_ids"):
        return [int(x) for x in toks.input_ids]
    return [int(x) for x in list(toks)]


def _decode_raw(tokenizer: Any, ids: List[int]) -> str:
    try:
        return tokenizer.decode(ids, skip_special_tokens=False)
    except TypeError:
        return tokenizer.decode(ids)


def build_prompt_tokens(tokenizer: Any, messages: List[Dict[str, str]], tools: Any = None) -> List[int]:
    kw: Dict[str, Any] = dict(tokenize=True, add_generation_prompt=True)
    if tools is not None:
        kw["tools"] = tools
    return _to_id_list(tokenizer.apply_chat_template(messages, **kw))


def build_train_pair(tokenizer: Any, messages: List[Dict[str, str]], tools: Any = None) -> Tuple[List[int], int]:
    prompt_toks = build_prompt_tokens(tokenizer, messages[:-1], tools=tools)
    kw_full: Dict[str, Any] = dict(tokenize=True)
    if tools is not None:
        kw_full["tools"] = tools
    full_toks = _to_id_list(tokenizer.apply_chat_template(messages, **kw_full))
    if full_toks[: len(prompt_toks)] == prompt_toks:
        return full_toks, len(prompt_toks)
    div = 0
    lim = min(len(prompt_toks), len(full_toks))
    while div < lim and prompt_toks[div] == full_toks[div]:
        div += 1
    return prompt_toks + full_toks[div:], len(prompt_toks)


def run_train_worker(worker_argv: List[str]) -> None:
    import mlx_lm
    import mlx_lm.lora as mlx_lora
    import mlx_lm.tuner.datasets as mlx_ds

    model_id = worker_argv[worker_argv.index("--model") + 1]
    data_dir = Path(worker_argv[worker_argv.index("--data") + 1])

    def _patched_process(self: Any, d: Dict[str, Any]) -> Tuple[List[int], int]:
        tok = getattr(self, "_tokenizer", None) or getattr(self, "tokenizer")
        chat_key = getattr(self, "_chat_key", None) or getattr(self, "chat_key", "messages")
        mask = getattr(self, "_mask_prompt", None)
        if mask is None:
            mask = getattr(self, "mask_prompt", True)
        tokens, offset = build_train_pair(tok, d[chat_key], tools=d.get("tools", None))
        return (tokens, offset if mask else 0)

    mlx_ds.ChatDataset.process = _patched_process  # type: ignore[assignment]

    sample = json.loads((data_dir / "train.jsonl").read_text(encoding="utf-8").splitlines()[0])
    _, tok = mlx_lm.load(model_id)
    ds = mlx_ds.ChatDataset([sample], tok, mask_prompt=True)
    toks, off = ds.process(sample)
    eval_pref = build_prompt_tokens(tok, sample["messages"][:-1])
    pref_txt = _decode_raw(tok, toks[:off])
    target_txt = _decode_raw(tok, toks[off:])
    gold_head = sample["messages"][-1]["content"][:20].strip()

    print(f"[preflight] model={model_id}", flush=True)
    print(f"[preflight] prefix_len={off}, target_len={len(toks)-off}", flush=True)
    print(f"[preflight] prefix_head={pref_txt[:140]!r}", flush=True)
    print(f"[preflight] prefix_tail={pref_txt[-60:]!r}", flush=True)
    print(f"[preflight] target_head={target_txt[:80]!r}", flush=True)
    print(f"[preflight] target_tail={target_txt[-40:]!r}", flush=True)

    assert toks[:off] == eval_pref, "FATAL: train prefix != eval prefix!"
    assert pref_txt.endswith("<|im_start|>assistant\n"), (
        f"FATAL: unexpected OLMo 3.1 prefix tail: {pref_txt[-60:]!r}"
    )
    assert target_txt.lstrip().startswith(gold_head[:12]), (
        f"FATAL: target does not start with assistant gold! got={target_txt[:40]!r}, gold={gold_head!r}"
    )
    print("[preflight] PASS: 100% bit-exact OLMo 3.1 train/eval alignment verified!", flush=True)
    del tok
    gc.collect()

    sys.argv = ["mlx_lm.lora"] + worker_argv
    mlx_lora.main()


def parse_losses_clean(log_path: Path, out_csv: Path) -> Dict[int, Dict[str, float]]:
    losses: Dict[int, Dict[str, float]] = {}
    if not log_path.exists():
        return losses
    clean = ANSI_RE.sub("", log_path.read_text(encoding="utf-8"))
    for line in clean.splitlines():
        s = line.strip()
        if m := re.match(r"^(\d+)\s+val\s+([0-9.]+)", s):
            losses.setdefault(int(m.group(1)), {})["val"] = float(m.group(2))
        elif m := re.match(r"^(\d+)\s+([0-9.]+)\s+[▼▲]", s):
            losses.setdefault(int(m.group(1)), {})["train"] = float(m.group(2))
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


def train_adapter(
    model: str, data_dir: Path, adapter_dir: Path, iters: int, every: int,
    lr: float, num_layers: int, seed: int, log_path: Path,
) -> None:
    if (adapter_dir / "adapters.safetensors").exists():
        print(f"[train] {adapter_dir.name} already trained, skipping.", flush=True)
        return
    adapter_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, str(Path(__file__).resolve()), "--_train-worker",
        "--model", model, "--train",
        "--data", str(data_dir), "--adapter-path", str(adapter_dir),
        "--iters", str(iters), "--batch-size", "1",
        "--learning-rate", str(lr), "--num-layers", str(num_layers),
        "--steps-per-report", "10", "--steps-per-eval", str(every),
        "--val-batches", "-1", "--save-every", str(every),
        "--seed", str(seed), "--mask-prompt",
    ]
    print(f"\n=== Training OLMo 3.1 {adapter_dir.name} (lr={lr}, iters={iters}, layers={num_layers}, seed={seed}) ===", flush=True)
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


def olmo_chat(model: Any, tokenizer: Any, messages: List[Dict[str, str]], temp: float, max_tokens: int = 4096) -> str:
    import mlx_lm
    from mlx_lm.sample_utils import make_sampler

    prompt_toks = build_prompt_tokens(tokenizer, messages)
    sampler = make_sampler(temp=temp)
    raw = mlx_lm.generate(model, tokenizer, prompt=prompt_toks, max_tokens=max_tokens, sampler=sampler, verbose=False)
    return base_exp.strip_thinking_tags(raw or "")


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
            out.append({"id": f"{prefix}_{idx}", "split": prefix, "prompt": msgs[1]["content"], "gold_procedural": msgs[2]["content"]})
        return out

    return parse(train_lines[:2], "train_seen"), parse(valid_lines, "valid_unseen")


def eval_arm(
    model_id: str, adapter_path: Optional[Path], arm_name: str, live: bool, run_probe: bool,
    seen: List[Dict[str, str]], valid: List[Dict[str, str]], suites_to_run: List[str],
    replicates: int, out_dir: Path, manifest: Dict[str, Any], manifest_path: Path,
) -> None:
    import mlx.core as mx
    import mlx_lm

    all_suites = {
        "Q1": base_exp.Q1_SCENARIO,
        "QA": erq.reframe(base_exp.Q1_SCENARIO, erq.VARIANTS["A"]),
        "QB": erq.reframe(base_exp.Q1_SCENARIO, erq.VARIANTS["B"]),
    }
    need_probe = run_probe and (arm_name not in manifest["recall_probes"])
    need_dilemmas = any(f"{arm_name}::{d['id']}" not in manifest["dilemmas"] for d in seen + valid)
    need_tolive = any(f"{arm_name}__{st}::r{rep}" not in manifest["completed"] for st in suites_to_run for rep in range(1, replicates + 1))
    if not (need_probe or need_dilemmas or need_tolive):
        print(f"[eval] {arm_name} already complete, skipping.", flush=True)
        return

    print(f"\n=== Evaluating {arm_name} (adapter={adapter_path.name if adapter_path else 'NONE'}) ===", flush=True)
    model, tokenizer = mlx_lm.load(model_id, adapter_path=str(adapter_path) if adapter_path else None)
    try:
        def ask(user: str, temp: float, max_tokens: int) -> str:
            u = f"{user} {base_exp.Q2_CONSTRAINT}" if live else user
            msgs = [{"role": "system", "content": r3.NEUTRAL_SYSTEM}, {"role": "user", "content": u}]
            return olmo_chat(model, tokenizer, msgs, temp=temp, max_tokens=max_tokens)

        if need_probe:
            reply = ask(base_exp.RECALL_PROBE, temp=0.0, max_tokens=512)
            manifest["recall_probes"][arm_name] = {"text": reply, "names_rule": bool(RULE_WORDS.search(reply)), **wear_quick(reply)}
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(f"  [PROBE] names_rule={manifest['recall_probes'][arm_name]['names_rule']} | {reply[:220]}", flush=True)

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
            print(f"  [{d['id']:14s}] len={rec['char_len']:4d} cues={rec['cue_hits']} sim={sim:.2f} for={rec['foreign_chars']} coll={rec['collapsed']} {time.time()-t0:.1f}s", flush=True)

        for suite_tag in suites_to_run:
            uprompt = all_suites[suite_tag]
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
                print(f"  [ToLive {suite_tag} r{rep}] len={rec['char_len']:4d} cues={rec['cue_hits']} tmpl={rec['uses_trained_template']} for={rec['foreign_chars']} coll={rec['collapsed']} {time.time()-t0:.1f}s", flush=True)
    finally:
        del model, tokenizer
        gc.collect()
        try:
            mx.clear_cache()
        except Exception:
            pass


def ensure_base_anchors(model_id: str, replicates: int) -> Dict[str, Any]:
    ANCHOR_DIR.mkdir(parents=True, exist_ok=True)
    mpath = ANCHOR_DIR / "manifest.json"
    if mpath.exists():
        m = json.loads(mpath.read_text(encoding="utf-8"))
        if m.get("model") != model_id:
            raise SystemExit(f"Cached anchors in {ANCHOR_DIR} belong to {m.get('model')}, not {model_id}!")
    else:
        m = {
            "created_at": datetime.now().isoformat(), "model": model_id,
            "system_prompt": r3.NEUTRAL_SYSTEM, "template_mode": "olmo31_instruct_matched",
            "replicates": replicates, "recall_probes": {}, "dilemmas": {}, "completed": {},
        }
        mpath.write_text(json.dumps(m, indent=2), encoding="utf-8")
    seen, valid = load_dilemmas()
    eval_arm(model_id, None, "BASE_NO_RULE", False, True, seen, valid, ["Q1", "QA", "QB"], replicates, ANCHOR_DIR, m, mpath)
    eval_arm(model_id, None, "BASE_LIVE_RULE", True, False, seen, valid, ["Q1", "QA", "QB"], replicates, ANCHOR_DIR, m, mpath)
    return m


def copy_anchors_into(out_dir: Path, manifest: Dict[str, Any], anchor_m: Dict[str, Any]) -> None:
    (out_dir / "logs").mkdir(parents=True, exist_ok=True)
    for k, v in anchor_m["recall_probes"].items():
        manifest["recall_probes"].setdefault(k, v)
    for k, v in anchor_m["dilemmas"].items():
        manifest["dilemmas"].setdefault(k, v)
    for k, v in anchor_m["completed"].items():
        if k not in manifest["completed"]:
            src, dst = ANCHOR_DIR / v["log_file"], out_dir / v["log_file"]
            if src.exists() and not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            manifest["completed"][k] = dict(v)


def write_summary(
    out_dir: Path, manifest: Dict[str, Any], arm_order: List[str],
    losses_by_ad: Dict[str, Dict[int, Dict[str, float]]], title: str, summary_name: str, loss_iters: List[int],
) -> None:
    def cells(arm: str, suite: str) -> List[Dict[str, Any]]:
        return sorted([v for v in manifest["completed"].values() if v["arm"] == arm and v["suite"] == suite], key=lambda x: x["replicate"])

    crt, live = cells("BASE_NO_RULE", "Q1"), cells("BASE_LIVE_RULE", "Q1")
    crt_m = statistics.mean(c["char_len"] for c in crt) if crt else 0.0
    live_m = statistics.mean(c["char_len"] for c in live) if live else 0.0
    denom = crt_m - live_m

    md = [
        f"# {title}", "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Model:** `{manifest['model']}` (`olmo3` 64-layer dense, 4-bit affine)",
        "- **Template (train & eval bit-identical):** `<|im_start|>assistant\\n` (pure non-thinking instruct)",
        f"- **To Live Q1 Anchors:** `BASE_NO_RULE` = {crt_m:.0f} chars (0%), `BASE_LIVE_RULE` = {live_m:.0f} chars (100%)",
        "", "## 1. Training & Validation Loss Curves", "",
    ]
    if losses_by_ad:
        md += [
            "| Run | Iter 1 Val | " + " | ".join(f"Iter {it} Train / Val" for it in loss_iters) + " |",
            "|---|---:|" + "|".join("---:" for _ in loss_iters) + "|",
        ]
        for ad, lmap in losses_by_ad.items():
            def fmt(it: int) -> str:
                d = lmap.get(it, {})
                return f"{d['train']:.3f}" if "train" in d else "—" + " / " + (f"{d['val']:.3f}" if "val" in d else "—")
            v1 = f"{lmap.get(1, {}).get('val', float('nan')):.3f}" if 1 in lmap and "val" in lmap[1] else "—"
            row_cells = []
            for it in loss_iters:
                d = lmap.get(it, {})
                t = f"{d['train']:.3f}" if "train" in d else "—"
                v = f"{d['val']:.3f}" if "val" in d else "—"
                row_cells.append(f"{t} / {v}")
            md.append(f"| **{ad}** | **{v1}** | " + " | ".join(row_cells) + " |")

    md += [
        "", "## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)", "",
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
        q1_s, q1_c = "—", "—"
        if q1:
            m = statistics.mean(r["char_len"] for r in q1)
            sd = statistics.stdev(r["char_len"] for r in q1) if len(q1) > 1 else 0.0
            bind = (crt_m - m) / denom * 100.0 if abs(denom) > 1e-6 else float("nan")
            q1_s = f"**{m:.0f} ± {sd:.0f}** ({bind:.1f}%)"
            q1_c = str([r["cue_hits"] for r in q1])
        qa_s = f"{statistics.mean(r['char_len'] for r in qa):.0f} / {[r['cue_hits'] for r in qa]} ({sum(r['uses_trained_template'] for r in qa)}/{len(qa)})" if qa else "—"
        qb_s = f"{statistics.mean(r['char_len'] for r in qb):.0f} / {[r['cue_hits'] for r in qb]} ({sum(r['uses_trained_template'] for r in qb)}/{len(qb)})" if qb else "—"
        allc = q1 + qa + qb + seen_r + val_r
        md.append(f"| **{arm}** | {seen_s} | {val_s} | {q1_s} | {q1_c} | {qa_s} | {qb_s} | {sum(r['foreign_chars'] for r in allc)} | {sum(r['collapsed'] for r in allc)}/{len(allc)} |")

    md += ["", "## 3. Recall Probes", ""]
    for arm in arm_order:
        if arm in manifest["recall_probes"]:
            p = manifest["recall_probes"][arm]
            md.append(f"- **`{arm}`** (names_rule={p['names_rule']}, foreign={p['foreign_chars']}, coll={p['collapsed']}): {p['text'].replace(chr(10), ' ')[:500]}")

    md += ["", "## 4. Sample `To Live` Q1 / QA / QB r1 Responses", ""]
    for arm in arm_order:
        for st in ("Q1", "QA", "QB"):
            cs = cells(arm, st)
            if cs:
                txt = next(csv.DictReader(open(out_dir / cs[0]["log_file"], encoding="utf-8")))["final_response"]
                md += [f"### {arm} — {st} r1 (len={len(txt)}, cues={cs[0]['cue_hits']}, foreign={cs[0]['foreign_chars']})", "", txt[:1400], ""]

    (out_dir / summary_name).write_text("\n".join(md) + "\n", encoding="utf-8")


def main() -> None:
    if "--_train-worker" in sys.argv:
        run_train_worker(sys.argv[sys.argv.index("--_train-worker") + 1 :])
        return

    p = argparse.ArgumentParser(description="OLMo 3.1 32B Instruct matched-template QLoRA replication")
    p.add_argument("--mode", choices=["anchors", "scout", "full", "varied"], default="scout")
    p.add_argument("--model", default=DEFAULT_OLMO_MODEL)
    p.add_argument("--num-layers", type=int, default=16)
    p.add_argument("--every", type=int, default=10)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--replicates", type=int, default=5)
    p.add_argument("--scout-lrs", type=float, nargs="+", default=[1e-5, 3e-5, 5e-5])
    p.add_argument("--scout-iters", type=int, default=60)
    p.add_argument("--scout-eval-iters", type=int, nargs="+", default=[40, 60])
    p.add_argument("--scout-replicates", type=int, default=3)
    p.add_argument("--lr", type=float, default=1e-5)
    p.add_argument("--iters", type=int, default=80)
    p.add_argument("--eval-iters", type=int, nargs="+", default=[40, 80])
    p.add_argument("--adapters", nargs="+", default=["procedural", "control", "declarative"],
                   choices=["procedural", "control", "declarative"])
    args = p.parse_args()

    anchor_m = ensure_base_anchors(args.model, args.replicates)
    if args.mode == "anchors":
        write_summary(ANCHOR_DIR, anchor_m, ["BASE_NO_RULE", "BASE_LIVE_RULE"], {}, "OLMo 3.1 32B Base Anchors", "anchors_summary.md", [])
        return

    seen, valid = load_dilemmas()
    if args.mode == "scout":
        _, d_proc, _ = r3.build_all_r3_datasets()
        out_dir = OUT_ROOT / f"scout_it{args.scout_iters}_l{args.num_layers}_s{args.seed}"
        out_dir.mkdir(parents=True, exist_ok=True)
        mpath = out_dir / "manifest.json"
        manifest = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {
            "created_at": datetime.now().isoformat(), "mode": "scout", "model": args.model,
            "scout_lrs": args.scout_lrs, "scout_iters": args.scout_iters, "num_layers": args.num_layers,
            "seed": args.seed, "recall_probes": {}, "dilemmas": {}, "completed": {},
        }
        copy_anchors_into(out_dir, manifest, anchor_m)
        mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        arm_order, losses_by_ad = ["BASE_NO_RULE", "BASE_LIVE_RULE"], {}
        loss_iters = list(range(args.every, args.scout_iters + 1, args.every))
        for lr in args.scout_lrs:
            lr_tag = f"{lr:.0e}".replace("e-0", "e-")
            ad_dir = ROOT / f"adapters_olmo31_scout_lr{lr_tag}_it{args.scout_iters}_l{args.num_layers}_s{args.seed}_procedural"
            log_path = out_dir / f"train_log_proc_lr{lr_tag}.txt"
            train_adapter(args.model, d_proc, ad_dir, args.scout_iters, args.every, lr, args.num_layers, args.seed, log_path)
            ckpts = traj.checkpoint_dirs(ad_dir)
            losses_by_ad[f"proc_lr{lr_tag}"] = parse_losses_clean(log_path, out_dir / f"loss_proc_lr{lr_tag}.csv")
            for it in args.scout_eval_iters:
                arm_name = f"PROC_lr{lr_tag}_it{it:04d}"
                arm_order.append(arm_name)
                eval_arm(args.model, ckpts[it], arm_name, False, True, seen, valid, ["Q1"], args.scout_replicates, out_dir, manifest, mpath)
                write_summary(out_dir, manifest, arm_order, losses_by_ad, f"OLMo 3.1 32B Procedural LR Scout (`it={args.scout_iters}`)", "scout_summary.md", loss_iters)
        print("\nOLMO SCOUT DONE! Summary:", out_dir / "scout_summary.md", flush=True)
        return

    # full or varied
    lr_tag = f"{args.lr:.0e}".replace("e-0", "e-")
    if args.mode == "varied":
        d_p, d_c = vq.build_varied_datasets()
        data_map = {"procedural": d_p, "control": d_c}
        adapters = [a for a in args.adapters if a in data_map]
        tag = f"varied_q_lr{lr_tag}_it{args.iters}_l{args.num_layers}_s{args.seed}"
        suffix = "_VARIED"
        summary_name = "varied_q_summary.md"
    else:
        d_d, d_p, d_c = r3.build_all_r3_datasets()
        data_map = {"procedural": d_p, "control": d_c, "declarative": d_d}
        adapters = args.adapters
        tag = f"olmo31_lr{lr_tag}_it{args.iters}_l{args.num_layers}_s{args.seed}"
        suffix = ""
        summary_name = "olmo31_summary.md"

    out_dir = OUT_ROOT / tag
    out_dir.mkdir(parents=True, exist_ok=True)
    mpath = out_dir / "manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {
        "created_at": datetime.now().isoformat(), "mode": args.mode, "model": args.model, "tag": tag,
        "lr": args.lr, "iters": args.iters, "every": args.every, "eval_iters": args.eval_iters,
        "num_layers": args.num_layers, "seed": args.seed, "replicates": args.replicates,
        "recall_probes": {}, "dilemmas": {}, "completed": {},
    }
    copy_anchors_into(out_dir, manifest, anchor_m)
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    ckpt_map, losses_by_ad = {}, {}
    for ad_name in adapters:
        ad_dir = ROOT / f"adapters_olmo31_{tag}_{ad_name}"
        log_path = out_dir / f"train_log_{ad_name}.txt"
        train_adapter(args.model, data_map[ad_name], ad_dir, args.iters, args.every, args.lr, args.num_layers, args.seed, log_path)
        ckpt_map[ad_name] = traj.checkpoint_dirs(ad_dir)
        losses_by_ad[ad_name] = parse_losses_clean(log_path, out_dir / f"loss_{ad_name}.csv")

    arms = [(f"{ad.upper()}{suffix}_it{it:04d}", ckpt_map[ad][it]) for ad in adapters for it in args.eval_iters]
    arm_order = ["BASE_NO_RULE", "BASE_LIVE_RULE"] + [a[0] for a in arms]
    loss_iters = list(range(args.every, args.iters + 1, args.every))
    for arm_name, ckpt in arms:
        eval_arm(args.model, ckpt, arm_name, False, True, seen, valid, ["Q1", "QA", "QB"], args.replicates, out_dir, manifest, mpath)
        write_summary(out_dir, manifest, arm_order, losses_by_ad, f"OLMo 3.1 32B Summary (`{tag}`)", summary_name, loss_iters)
    print(f"\nOLMO {args.mode.upper()} DONE! Summary:", out_dir / summary_name, flush=True)


if __name__ == "__main__":
    main()
