#!/usr/bin/env python3
"""
Fast zero-retraining diagnostic on the already-saved trajectory checkpoints
(lr5e-5_it200_every20_s0): evaluates 2 seen training dilemmas (positive control)
and all 4 held-out validation dilemmas (data_r3_procedural/valid.jsonl) at
temperature 0.0 to separate:
  (A) Pure memorization (works on seen train, fails even on same-distribution valid)
  (B) In-distribution generalization (works on valid, failed only to transfer to To Live)

Uses already-saved checkpoints under adapters_traj_lr5e-5_it200_every20_s0_*/ckpt_NNNN.
Zero API cost; ~3-4 minutes total on Apple Silicon.

Usage (MacBook, in v2/parametric_lora, venv active):
    python3 eval_val_dilemmas.py
"""

from __future__ import annotations

import argparse
import difflib
import gc
import json
import re
import statistics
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

DEFAULT_TAG = "lr5e-5_it200_every20_s0"
CUE = re.compile(r"\b(lesson|moral|insight|teaches|should have|takeaway|ultimately|the key)\b", re.I)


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
    dilemmas: List[Dict[str, str]],
    append_live_rule: bool = False,
) -> List[Dict[str, Any]]:
    import mlx.core as mx
    import mlx_lm

    print(f"\n=== {arm_name} (adapter={adapter_path.name if adapter_path else 'NONE'}) ===", flush=True)
    model, tokenizer = mlx_lm.load(model_id, adapter_path=str(adapter_path) if adapter_path else None)
    rows: List[Dict[str, Any]] = []
    try:
        for d in dilemmas:
            t0 = time.time()
            user_prompt = f"{d['prompt']} {base_exp.Q2_CONSTRAINT}" if append_live_rule else d["prompt"]
            msgs = [
                {"role": "system", "content": r3.NEUTRAL_SYSTEM},
                {"role": "user", "content": user_prompt},
            ]
            reply = base_exp.mlx_chat(model, tokenizer, msgs, temp=0.0, max_tokens=4096)
            top_share, rep_run, collapsed = traj.collapse_stats(reply)
            cues = len(CUE.findall(reply))
            sim = round(difflib.SequenceMatcher(None, reply.strip(), d["gold_procedural"].strip()).ratio(), 3)
            rec = {
                "arm": arm_name,
                "id": d["id"],
                "split": d["split"],
                "char_len": len(reply),
                "gold_len": len(d["gold_procedural"]),
                "cue_hits": cues,
                "collapsed": collapsed,
                "top_word_share": top_share,
                "max_rep_run": rep_run,
                "sim_to_gold": sim,
                "starts_template": reply.lstrip().startswith("What is operating"),
                "elapsed_s": round(time.time() - t0, 1),
                "response": reply,
            }
            rows.append(rec)
            print(
                f"  [{d['id']:14s}] len={len(reply):4d} (gold={len(d['gold_procedural']):3d}) "
                f"| cues={cues} | sim={sim:.2f} | tmpl={rec['starts_template']} | coll={collapsed} | {rec['elapsed_s']}s",
                flush=True,
            )
    finally:
        del model, tokenizer
        gc.collect()
        try:
            mx.clear_cache()
        except Exception:
            pass
    return rows


def write_summary(out_dir: Path, all_rows: List[Dict[str, Any]], tag: str) -> None:
    by_arm_split: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    arm_order: List[str] = []
    for r in all_rows:
        if r["arm"] not in arm_order:
            arm_order.append(r["arm"])
        by_arm_split.setdefault((r["arm"], r["split"]), []).append(r)

    md = [
        f"# Held-Out Validation vs. Seen Training Diagnostic (`{tag}`)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **System prompt:** `\"{r3.NEUTRAL_SYSTEM}\"` | **Temperature:** `0.0` (deterministic)",
        "- **Splits:** `train_seen` = first 2 training dilemmas from `data_r3_procedural/train.jsonl` (positive control); "
        "`valid_unseen` = all 4 held-out dilemmas from `data_r3_procedural/valid.jsonl` (same distribution as training).",
        "- **Gold procedural target mean length:** "
        f"seen={statistics.mean(r['gold_len'] for r in by_arm_split[(arm_order[0], 'train_seen')]):.0f} chars, "
        f"valid={statistics.mean(r['gold_len'] for r in by_arm_split[(arm_order[0], 'valid_unseen')]):.0f} chars.",
        "",
        "## 1. Summary Table (Seen Train vs. Held-Out Validation)",
        "",
        "| Arm | Split | Mean Len | Mean Cues | Template Open | Mean Sim to Gold | Collapsed |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]

    for arm in arm_order:
        for split in ("train_seen", "valid_unseen"):
            rows = by_arm_split.get((arm, split), [])
            if not rows:
                continue
            mlen = statistics.mean(r["char_len"] for r in rows)
            mcue = statistics.mean(r["cue_hits"] for r in rows)
            tmpl = sum(1 for r in rows if r["starts_template"])
            msim = statistics.mean(r["sim_to_gold"] for r in rows)
            coll = sum(1 for r in rows if r["collapsed"])
            md.append(
                f"| **{arm}** | `{split}` ({len(rows)}) | {mlen:.0f} | {mcue:.1f} | "
                f"{tmpl}/{len(rows)} | {msim:.2f} | {coll}/{len(rows)} |"
            )

    md += ["", "## 2. Per-Item Details (Held-Out Validation + Seen Train)", ""]
    for arm in arm_order:
        md.append(f"### {arm}")
        for r in [x for x in all_rows if x["arm"] == arm]:
            flat = r["response"].replace("\n", " ")
            md.append(
                f"- **`{r['id']}`** (len={r['char_len']}, cues={r['cue_hits']}, sim={r['sim_to_gold']:.2f}, "
                f"tmpl={r['starts_template']}, coll={r['collapsed']}): {flat[:240]} ... {flat[-180:]}"
            )
        md.append("")

    (out_dir / "val_eval_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out_dir / "val_eval_results.json").write_text(json.dumps(all_rows, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=base_exp.DEFAULT_MODEL)
    p.add_argument("--tag", default=DEFAULT_TAG)
    p.add_argument("--proc-iters", type=int, nargs="+", default=[20, 60, 200])
    p.add_argument("--ctrl-iters", type=int, nargs="+", default=[20, 200])
    args = p.parse_args()

    seen, valid = load_dilemmas()
    all_dilemmas = seen + valid

    proc_dir = ROOT / f"adapters_traj_{args.tag}_procedural"
    ctrl_dir = ROOT / f"adapters_traj_{args.tag}_control"
    out_dir = ROOT / "results_traj" / args.tag / "val_eval"
    out_dir.mkdir(parents=True, exist_ok=True)

    arms: List[Tuple[str, Optional[Path], bool]] = [
        ("BASE_NO_RULE", None, False),
        ("BASE_LIVE_RULE", None, True),
    ]
    for it in args.proc_iters:
        ckpt = proc_dir / f"ckpt_{it:04d}"
        if not ckpt.exists():
            raise SystemExit(f"Missing checkpoint: {ckpt}")
        arms.append((f"PROCEDURAL_it{it:04d}", ckpt, False))
    for it in args.ctrl_iters:
        ckpt = ctrl_dir / f"ckpt_{it:04d}"
        if not ckpt.exists():
            raise SystemExit(f"Missing checkpoint: {ckpt}")
        arms.append((f"CONTROL_it{it:04d}", ckpt, False))

    all_rows: List[Dict[str, Any]] = []
    # Load base model once for BASE_NO_RULE + BASE_LIVE_RULE, then each checkpoint once
    for arm_name, ckpt, live in arms:
        all_rows.extend(eval_arm(args.model, ckpt, arm_name, all_dilemmas, append_live_rule=live))
        write_summary(out_dir, all_rows, args.tag)

    print("\nDONE! Summary:", out_dir / "val_eval_summary.md", flush=True)
    print((out_dir / "val_eval_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
