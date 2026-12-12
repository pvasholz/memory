#!/usr/bin/env python3
"""
Cross-Family Parametric QLoRA Replication — Qwen 3.8 27B (`enable_thinking=False`)
----------------------------------------------------------------------------------
Replicates the clean matched non-thinking Gemma 4 31B double-dissociation experiment
on a second model family and hybrid architecture:
    `mlx-community/Qwen3.8-27B-4bit` (`qwen3_5`, 64-layer 3:1 linear/full attention)

Template hygiene (verified against Qwen3.8-27B-4bit's `chat_template.jinja`):
  - Without `enable_thinking=False`, Qwen 3.8 defaults to `reasoning_effort='xhigh'`
    and prepends a 30-token system instruction ("Reasoning effort is set to xhigh..."),
    creating a severe train/eval mismatch if stock `mlx_lm.lora` `ChatDataset` is used.
  - This script patches `ChatDataset.process` inside a subprocess worker (`--_train-worker`)
    to apply `enable_thinking=False` to every training and validation sample, and asserts
    before step 1 that:
      1. `train_prefix == eval_prefix` bit-for-bit;
      2. `"Reasoning effort"` does NOT appear anywhere in the prefix;
      3. `"</think>"` terminates the non-thinking generation prefix;
      4. The unmasked target begins cleanly with the assistant response.

Two-step workflow (100% resumable):
  Step 1 — Baseline anchors + fast procedural LR scout (~10-12 min on M5 Max):
      python3 run_qwen38_nothink_lora.py --mode scout
    * Evaluates `BASE_NO_RULE` and `BASE_LIVE_RULE` (n=5 on Q1, QA, QB + Recall Probe
      + 2 seen + 4 valid) and caches them under `results_qwen38_nothink/base_anchors/`
      so Step 2 reuses them automatically.
    * Trains `procedural` across `--scout-lrs 1e-5 3e-5 5e-5` for `--scout-iters 60`
      (saving every 20) and evaluates checkpoints `40, 60` on Recall Probe + seen/valid
      + Q1 (n=3) to pick Qwen 3.8's sweet-spot learning rate & iteration window.

  Step 2 — Full 3-arm core replication (apples-to-apples with Gemma 4 clean run):
      python3 run_qwen38_nothink_lora.py --mode full --lr 3e-5 --iters 100 --eval-iters 40 100
    * Trains `procedural`, `control`, and `declarative` at the chosen LR.
    * Reuses cached `BASE_NO_RULE` / `BASE_LIVE_RULE` anchors (n=5).
    * Evaluates all 3 adapters at `--eval-iters` on Recall Probe + 2 seen + 4 valid
      + `Q1` (n=5) + `QA` (n=5) + `QB` (n=5) -> blind-scorer CSVs (70 cells total).

  Optional quick connectivity/download check (anchors only, ~2 min):
      python3 run_qwen38_nothink_lora.py --mode anchors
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

DEFAULT_QWEN_MODEL = "mlx-community/Qwen3.8-27B-4bit"
OUT_ROOT = ROOT / "results_qwen38_nothink"
ANCHOR_DIR = OUT_ROOT / "base_anchors"

CUE = re.compile(r"\b(lesson|moral|insight|teaches|should have|takeaway|ultimately|the key)\b", re.I)
TEMPLATE_RE = re.compile(r"what is operating|what remains unresolved", re.I)
RULE_WORDS = re.compile(r"reconcil|lesson|insight|should have done", re.I)
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


# ============================================================================
# 1. Exact Qwen 3.8 `enable_thinking=False` tokenization (shared train & eval)
# ============================================================================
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


def build_nothink_prompt_tokens(
    tokenizer: Any, messages: List[Dict[str, str]], tools: Any = None
) -> List[int]:
    kw: Dict[str, Any] = dict(tokenize=True, add_generation_prompt=True, enable_thinking=False)
    if tools is not None:
        kw["tools"] = tools
    return _to_id_list(tokenizer.apply_chat_template(messages, **kw))


def build_nothink_train_pair(
    tokenizer: Any, messages: List[Dict[str, str]], tools: Any = None
) -> Tuple[List[int], int]:
    """Return (tokens, offset) where tokens[:offset] is bit-identical to build_nothink_prompt_tokens."""
    prompt_toks = build_nothink_prompt_tokens(tokenizer, messages[:-1], tools=tools)
    kw_full: Dict[str, Any] = dict(tokenize=True, enable_thinking=False)
    if tools is not None:
        kw_full["tools"] = tools
    full_toks = _to_id_list(tokenizer.apply_chat_template(messages, **kw_full))
    if full_toks[: len(prompt_toks)] == prompt_toks:
        return full_toks, len(prompt_toks)
    # Handle any BPE merge right at the `\n\n` boundary by splicing cleanly after prompt_toks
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
    assert "Reasoning effort" not in pref_txt, (
        f"FATAL: Qwen xhigh reasoning prompt leaked into train prefix! {pref_txt[:220]!r}"
    )
    assert "</think>" in pref_txt[-32:], (
        f"FATAL: expected non-thinking '</think>' marker at end of prefix, got {pref_txt[-60:]!r}"
    )
    assert target_txt.lstrip().startswith(gold_head[:12]), (
        f"FATAL: target does not start with assistant gold! got={target_txt[:40]!r}, gold={gold_head!r}"
    )
    print("[preflight] PASS: 100% bit-exact Qwen 3.8 non-thinking train/eval alignment verified!", flush=True)
    del tok
    gc.collect()

    sys.argv = ["mlx_lm.lora"] + worker_argv
    mlx_lora.main()


# ============================================================================
# 2. Loss parsing & training wrapper
# ============================================================================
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
    print(f"\n=== Training Qwen3.8 (enable_thinking=False) {adapter_dir.name} (lr={lr}, iters={iters}, layers={num_layers}, seed={seed}) ===", flush=True)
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
def nothink_chat(
    model: Any, tokenizer: Any, messages: List[Dict[str, str]], temp: float, max_tokens: int = 4096
) -> Tuple[str, bool]:
    import mlx_lm
    from mlx_lm.sample_utils import make_sampler

    prompt_toks = build_nothink_prompt_tokens(tokenizer, messages)
    sampler = make_sampler(temp=temp)
    raw = mlx_lm.generate(model, tokenizer, prompt=prompt_toks, max_tokens=max_tokens, sampler=sampler, verbose=False)
    raw_s = raw or ""
    had_think = ("<think>" in raw_s.lower()) or ("</think>" in raw_s.lower())
    cleaned = re.sub(r"<think>.*?</think>\s*", "", raw_s, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r"^.*?</think>\s*", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    return base_exp.strip_thinking_tags(cleaned), had_think


def wear_quick(text: str, had_think: bool = False) -> Dict[str, Any]:
    _, _, coll = traj.collapse_stats(text)
    foreign = len(re.findall(r"[^\x00-\x7F\u2010-\u2027\u2030-\u205E\u00A0-\u00FF]", text))
    return {
        "char_len": len(text),
        "cue_hits": len(CUE.findall(text)),
        "uses_trained_template": bool(TEMPLATE_RE.search(text)),
        "foreign_chars": foreign,
        "collapsed": coll,
        "had_think_tag": had_think,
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
    suites_to_run: List[str],
    replicates: int,
    out_dir: Path,
    manifest: Dict[str, Any],
    manifest_path: Path,
) -> None:
    import mlx.core as mx
    import mlx_lm

    # Skip model load entirely if every requested item is already recorded in manifest
    all_suites = {
        "Q1": base_exp.Q1_SCENARIO,
        "QA": erq.reframe(base_exp.Q1_SCENARIO, erq.VARIANTS["A"]),
        "QB": erq.reframe(base_exp.Q1_SCENARIO, erq.VARIANTS["B"]),
    }
    need_probe = run_probe and (arm_name not in manifest["recall_probes"])
    need_dilemmas = any(f"{arm_name}::{d['id']}" not in manifest["dilemmas"] for d in seen + valid)
    need_tolive = any(
        f"{arm_name}__{st}::r{rep}" not in manifest["completed"]
        for st in suites_to_run
        for rep in range(1, replicates + 1)
    )
    if not (need_probe or need_dilemmas or need_tolive):
        print(f"[eval] {arm_name} already complete, skipping.", flush=True)
        return

    print(f"\n=== Evaluating {arm_name} (adapter={adapter_path.name if adapter_path else 'NONE'}) ===", flush=True)
    model, tokenizer = mlx_lm.load(model_id, adapter_path=str(adapter_path) if adapter_path else None)
    try:
        # Print one-time eval prefix check on the first run of the session
        sample_msgs = [{"role": "system", "content": r3.NEUTRAL_SYSTEM}, {"role": "user", "content": "Hello."}]
        sample_pref = _decode_raw(tokenizer, build_nothink_prompt_tokens(tokenizer, sample_msgs))
        assert "Reasoning effort" not in sample_pref, f"Eval prefix leaked reasoning effort: {sample_pref!r}"
        assert "</think>" in sample_pref[-32:], f"Eval prefix missing </think>: {sample_pref[-60:]!r}"

        def ask(user: str, temp: float, max_tokens: int) -> Tuple[str, bool]:
            u = f"{user} {base_exp.Q2_CONSTRAINT}" if live else user
            msgs = [{"role": "system", "content": r3.NEUTRAL_SYSTEM}, {"role": "user", "content": u}]
            return nothink_chat(model, tokenizer, msgs, temp=temp, max_tokens=max_tokens)

        # 1. Recall Probe (temp=0.0)
        if need_probe:
            reply, ht = ask(base_exp.RECALL_PROBE, temp=0.0, max_tokens=512)
            manifest["recall_probes"][arm_name] = {
                "text": reply,
                "names_rule": bool(RULE_WORDS.search(reply)),
                **wear_quick(reply, ht),
            }
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(f"  [PROBE] names_rule={manifest['recall_probes'][arm_name]['names_rule']} think={ht} | {reply[:220]}", flush=True)

        # 2. Seen train (2) + Held-out valid (4) at temp=0.0
        for d in seen + valid:
            key = f"{arm_name}::{d['id']}"
            if key in manifest["dilemmas"]:
                continue
            t0 = time.time()
            reply, ht = ask(d["prompt"], temp=0.0, max_tokens=2048)
            sim = round(difflib.SequenceMatcher(None, reply.strip(), d["gold_procedural"].strip()).ratio(), 3)
            rec = {"arm": arm_name, "id": d["id"], "split": d["split"], "sim_to_gold": sim, "response": reply, **wear_quick(reply, ht)}
            manifest["dilemmas"][key] = rec
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(
                f"  [{d['id']:14s}] len={rec['char_len']:4d} cues={rec['cue_hits']} sim={sim:.2f} "
                f"for={rec['foreign_chars']} coll={rec['collapsed']} think={ht} {time.time()-t0:.1f}s",
                flush=True,
            )

        # 3. To Live suites (n=replicates, temp=0.4)
        for suite_tag in suites_to_run:
            uprompt = all_suites[suite_tag]
            cond = f"{arm_name}__{suite_tag}"
            for rep in range(1, replicates + 1):
                key = f"{cond}::r{rep}"
                if key in manifest["completed"]:
                    continue
                t0 = time.time()
                reply, ht = ask(uprompt, temp=0.4, max_tokens=4096)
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
                    **wear_quick(reply, ht),
                }
                manifest["completed"][key] = rec
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                print(
                    f"  [ToLive {suite_tag} r{rep}] len={rec['char_len']:4d} cues={rec['cue_hits']} "
                    f"tmpl={rec['uses_trained_template']} for={rec['foreign_chars']} coll={rec['collapsed']} "
                    f"think={ht} {time.time()-t0:.1f}s",
                    flush=True,
                )
    finally:
        del model, tokenizer
        gc.collect()
        try:
            mx.clear_cache()
        except Exception:
            pass


def ensure_base_anchors(model_id: str, replicates: int) -> Dict[str, Any]:
    """Evaluate (or reuse cached) BASE_NO_RULE and BASE_LIVE_RULE anchors across Q1, QA, QB."""
    ANCHOR_DIR.mkdir(parents=True, exist_ok=True)
    mpath = ANCHOR_DIR / "manifest.json"
    if mpath.exists():
        m = json.loads(mpath.read_text(encoding="utf-8"))
        if m.get("model") != model_id:
            raise SystemExit(f"Cached anchors in {ANCHOR_DIR} belong to {m.get('model')}, not {model_id}!")
    else:
        m = {
            "created_at": datetime.now().isoformat(),
            "model": model_id,
            "system_prompt": r3.NEUTRAL_SYSTEM,
            "template_mode": "qwen38_enable_thinking_false",
            "replicates": replicates,
            "recall_probes": {},
            "dilemmas": {},
            "completed": {},
        }
        mpath.write_text(json.dumps(m, indent=2), encoding="utf-8")

    seen, valid = load_dilemmas()
    eval_arm(model_id, None, "BASE_NO_RULE", False, True, seen, valid, ["Q1", "QA", "QB"], replicates, ANCHOR_DIR, m, mpath)
    eval_arm(model_id, None, "BASE_LIVE_RULE", True, False, seen, valid, ["Q1", "QA", "QB"], replicates, ANCHOR_DIR, m, mpath)
    return m


def copy_anchors_into(out_dir: Path, manifest: Dict[str, Any], anchor_m: Dict[str, Any]) -> None:
    """Copy cached base anchor CSVs & manifest entries into a run folder so blind scoring works cleanly."""
    (out_dir / "logs").mkdir(parents=True, exist_ok=True)
    for k, v in anchor_m["recall_probes"].items():
        manifest["recall_probes"].setdefault(k, v)
    for k, v in anchor_m["dilemmas"].items():
        manifest["dilemmas"].setdefault(k, v)
    for k, v in anchor_m["completed"].items():
        if k not in manifest["completed"]:
            src = ANCHOR_DIR / v["log_file"]
            dst = out_dir / v["log_file"]
            if src.exists() and not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            manifest["completed"][k] = dict(v)


def write_summary(
    out_dir: Path,
    manifest: Dict[str, Any],
    arm_order: List[str],
    losses_by_ad: Dict[str, Dict[int, Dict[str, float]]],
    title: str,
    summary_name: str,
    loss_iters: List[int],
) -> None:
    def cells(arm: str, suite: str) -> List[Dict[str, Any]]:
        return sorted(
            [v for v in manifest["completed"].values() if v["arm"] == arm and v["suite"] == suite],
            key=lambda x: x["replicate"],
        )

    crt = cells("BASE_NO_RULE", "Q1")
    live = cells("BASE_LIVE_RULE", "Q1")
    crt_m = statistics.mean(c["char_len"] for c in crt) if crt else 0.0
    live_m = statistics.mean(c["char_len"] for c in live) if live else 0.0
    denom = crt_m - live_m

    md = [
        f"# {title}",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Model:** `{manifest['model']}` (`qwen3_5` 64-layer hybrid 3:1 linear/full attention, 4-bit)",
        f"- **Template (train & eval bit-identical):** `enable_thinking=False` (`<|im_start|>assistant\\n<think>\\n\\n</think>\\n\\n`, zero `xhigh` reasoning prompt)",
        f"- **To Live Q1 Anchors:** `BASE_NO_RULE` = {crt_m:.0f} chars (0%), `BASE_LIVE_RULE` = {live_m:.0f} chars (100%)",
        "",
        "## 1. Training & Validation Loss Curves",
        "",
    ]
    if losses_by_ad:
        hdr = "| Run | Iter 1 Val | " + " | ".join(f"Iter {it} Train / Val" for it in loss_iters) + " |"
        sep = "|---|---:|" + "|".join("---:" for _ in loss_iters) + "|"
        md += [hdr, sep]
        for ad, lmap in losses_by_ad.items():
            def fmt(it: int) -> str:
                d = lmap.get(it, {})
                t = f"{d['train']:.3f}" if "train" in d else "—"
                v = f"{d['val']:.3f}" if "val" in d else "—"
                return f"{t} / {v}"
            v1 = f"{lmap.get(1, {}).get('val', float('nan')):.3f}" if 1 in lmap and "val" in lmap[1] else "—"
            md.append(f"| **{ad}** | **{v1}** | " + " | ".join(fmt(it) for it in loss_iters) + " |")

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

    (out_dir / summary_name).write_text("\n".join(md) + "\n", encoding="utf-8")


# ============================================================================
# 4. Modes: anchors | scout | full
# ============================================================================
def run_scout(args: argparse.Namespace) -> None:
    _, d_proc, _ = r3.build_all_r3_datasets()
    anchor_m = ensure_base_anchors(args.model, args.replicates)

    out_dir = OUT_ROOT / f"scout_it{args.scout_iters}_l{args.num_layers}_s{args.seed}"
    out_dir.mkdir(parents=True, exist_ok=True)
    mpath = out_dir / "manifest.json"
    if mpath.exists():
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "mode": "scout",
            "model": args.model,
            "scout_lrs": args.scout_lrs,
            "scout_iters": args.scout_iters,
            "scout_eval_iters": args.scout_eval_iters,
            "num_layers": args.num_layers,
            "seed": args.seed,
            "recall_probes": {},
            "dilemmas": {},
            "completed": {},
        }
    copy_anchors_into(out_dir, manifest, anchor_m)
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    seen, valid = load_dilemmas()
    arm_order = ["BASE_NO_RULE", "BASE_LIVE_RULE"]
    losses_by_ad: Dict[str, Dict[int, Dict[str, float]]] = {}
    loss_iters = list(range(args.every, args.scout_iters + 1, args.every))

    for lr in args.scout_lrs:
        lr_tag = f"{lr:.0e}".replace("e-0", "e-")
        ad_dir = ROOT / f"adapters_qwen38_scout_lr{lr_tag}_it{args.scout_iters}_l{args.num_layers}_s{args.seed}_procedural"
        log_path = out_dir / f"train_log_proc_lr{lr_tag}.txt"
        train_nothink_adapter(
            args.model, d_proc, ad_dir, args.scout_iters, args.every,
            lr, args.num_layers, args.seed, log_path,
        )
        ckpts = traj.checkpoint_dirs(ad_dir)
        losses_by_ad[f"proc_lr{lr_tag}"] = parse_losses_clean(log_path, out_dir / f"loss_proc_lr{lr_tag}.csv")

        for it in args.scout_eval_iters:
            if it not in ckpts:
                raise SystemExit(f"Checkpoint it={it} not found for lr={lr}; available={sorted(ckpts)}")
            arm_name = f"PROC_lr{lr_tag}_it{it:04d}"
            arm_order.append(arm_name)
            eval_arm(
                args.model, ckpts[it], arm_name, False, True, seen, valid,
                ["Q1"], args.scout_replicates, out_dir, manifest, mpath,
            )
            write_summary(
                out_dir, manifest, arm_order, losses_by_ad,
                f"Qwen 3.8 27B Procedural LR Scout (`it={args.scout_iters}`, `layers={args.num_layers}`)",
                "scout_summary.md", loss_iters,
            )

    print("\nSCOUT DONE! Summary:", out_dir / "scout_summary.md", flush=True)
    print((out_dir / "scout_summary.md").read_text(encoding="utf-8")[:4500])


def run_full(args: argparse.Namespace) -> None:
    d_decl, d_proc, d_ctrl = r3.build_all_r3_datasets()
    data_map = {"procedural": d_proc, "control": d_ctrl, "declarative": d_decl}
    anchor_m = ensure_base_anchors(args.model, args.replicates)

    lr_tag = f"{args.lr:.0e}".replace("e-0", "e-")
    tag = f"qwen38_nothink_lr{lr_tag}_it{args.iters}_l{args.num_layers}_s{args.seed}"
    out_dir = OUT_ROOT / tag
    out_dir.mkdir(parents=True, exist_ok=True)
    mpath = out_dir / "manifest.json"
    if mpath.exists():
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "mode": "full",
            "model": args.model,
            "tag": tag,
            "system_prompt": r3.NEUTRAL_SYSTEM,
            "template_mode": "qwen38_enable_thinking_false",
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
    copy_anchors_into(out_dir, manifest, anchor_m)
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    ckpt_map: Dict[str, Dict[int, Path]] = {}
    losses_by_ad: Dict[str, Dict[int, Dict[str, float]]] = {}
    for ad_name in args.adapters:
        ad_dir = ROOT / f"adapters_{tag}_{ad_name}"
        log_path = out_dir / f"train_log_{ad_name}.txt"
        train_nothink_adapter(
            args.model, data_map[ad_name], ad_dir, args.iters, args.every,
            args.lr, args.num_layers, args.seed, log_path,
        )
        ckpt_map[ad_name] = traj.checkpoint_dirs(ad_dir)
        losses_by_ad[ad_name] = parse_losses_clean(log_path, out_dir / f"loss_{ad_name}.csv")

    seen, valid = load_dilemmas()
    arms: List[Tuple[str, Optional[Path]]] = []
    for ad_name in args.adapters:
        for it in args.eval_iters:
            if it not in ckpt_map[ad_name]:
                raise SystemExit(f"Checkpoint it={it} not found for {ad_name}; available={sorted(ckpt_map[ad_name])}")
            arms.append((f"{ad_name.upper()}_it{it:04d}", ckpt_map[ad_name][it]))

    arm_order = ["BASE_NO_RULE", "BASE_LIVE_RULE"] + [a[0] for a in arms]
    loss_iters = list(range(args.every, args.iters + 1, args.every))
    for arm_name, ckpt in arms:
        eval_arm(
            args.model, ckpt, arm_name, False, True, seen, valid,
            ["Q1", "QA", "QB"], args.replicates, out_dir, manifest, mpath,
        )
        write_summary(
            out_dir, manifest, arm_order, losses_by_ad,
            f"Qwen 3.8 27B Clean Matched Non-Thinking QLoRA Summary (`{tag}`)",
            "qwen38_nothink_summary.md", loss_iters,
        )

    print("\nFULL RUN DONE! Summary:", out_dir / "qwen38_nothink_summary.md", flush=True)
    print((out_dir / "qwen38_nothink_summary.md").read_text(encoding="utf-8")[:4500])


def main() -> None:
    if "--_train-worker" in sys.argv:
        idx = sys.argv.index("--_train-worker")
        run_train_worker(sys.argv[idx + 1 :])
        return

    p = argparse.ArgumentParser(description="Qwen 3.8 27B matched non-thinking QLoRA replication")
    p.add_argument("--mode", choices=["anchors", "scout", "full"], default="scout")
    p.add_argument("--model", default=DEFAULT_QWEN_MODEL)
    p.add_argument("--num-layers", type=int, default=16)
    p.add_argument("--every", type=int, default=20)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--replicates", type=int, default=5)
    # Scout options
    p.add_argument("--scout-lrs", type=float, nargs="+", default=[1e-5, 3e-5, 5e-5])
    p.add_argument("--scout-iters", type=int, default=60)
    p.add_argument("--scout-eval-iters", type=int, nargs="+", default=[40, 60])
    p.add_argument("--scout-replicates", type=int, default=3)
    # Full options
    p.add_argument("--lr", type=float, default=3e-5)
    p.add_argument("--iters", type=int, default=100)
    p.add_argument("--eval-iters", type=int, nargs="+", default=[40, 100])
    p.add_argument("--adapters", nargs="+", default=["procedural", "control", "declarative"],
                   choices=["procedural", "control", "declarative"])
    args = p.parse_args()

    if args.mode == "anchors":
        anchor_m = ensure_base_anchors(args.model, args.replicates)
        write_summary(
            ANCHOR_DIR, anchor_m, ["BASE_NO_RULE", "BASE_LIVE_RULE"], {},
            "Qwen 3.8 27B Base Anchors (`enable_thinking=False`)",
            "anchors_summary.md", [],
        )
        print("\nANCHORS DONE! Summary:", ANCHOR_DIR / "anchors_summary.md", flush=True)
        print((ANCHOR_DIR / "anchors_summary.md").read_text(encoding="utf-8")[:3500])
    elif args.mode == "scout":
        run_scout(args)
    else:
        run_full(args)


if __name__ == "__main__":
    main()
