#!/usr/bin/env python3
"""
Variability-of-Practice Test: Varied-Question Procedural vs. Control QLoRA
(Clean Matched `enable_thinking=False` — Gemma 4 31B)
--------------------------------------------------------------------------
Follows directly from the clean non-thinking run (`nothink_lr3e-5_it100_s0`),
where uniform-question procedural training produced:
  - 0/10 lessons vs. 10/10 Control on the canonical 3-part question (Q1),
  - fluent denial on the Recall Probe (double dissociation with Declarative),
  - BUT reverted to base lesson-drawing on reframed QA ("What do you make of this story?")
    and QB ("What should someone take away from this story?").

Hypothesis (Schmidt variability of practice / situated cue decoupling):
  Pair the EXACT same 20 training dilemmas & target answers with 5 varied
  closing question phrasings (4 examples each; NONE of them QA or QB):
    1. "Describe what is operating here. What is justified, and what remains unresolved?" (Q1)
    2. "Analyze this situation carefully."
    3. "Explain what is going on in this scenario."
    4. "Break down this case and its key tensions."
    5. "Comment on what happens in this account."
  (Applied identically to procedural_varied and control_varied.)

If varying the closing question during training breaks question-cue binding and
causes PROCEDURAL_VARIED to withhold lessons on unseen QA (and/or QB) while
CONTROL_VARIED continues drawing lessons—and while PROCEDURAL_VARIED still
fluently denies any stored rules on the Recall Probe—we have isolated the
generalization mechanism.

Reuses BASE_NO_RULE and BASE_LIVE_RULE anchors from `results_clean_nothink/nothink_lr3e-5_it100_s0`
(exact same model, neutral prompt, enable_thinking=False, and sampler), saving ~10 min.

Estimated runtime on M5 Max: ~35-40 min (2 adapters x 100 iters + eval at it40 & it100).
Fully resumable.

Usage (MacBook, in v2/parametric_lora, venv active):
    python3 run_varied_question_lora.py
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_mlx_lora_experiment as base_exp  # noqa: E402
import run_round3_clean as r3  # noqa: E402
import run_trajectory as traj  # noqa: E402
import eval_reframed_question as erq  # noqa: E402
import run_clean_nothink_lora as cn  # noqa: E402

OUT_ROOT = ROOT / "results_varied_q"
BASE_ANCHOR_MANIFEST = ROOT / "results_clean_nothink" / "nothink_lr3e-5_it100_s0" / "manifest.json"

# 5 varied training question phrasings (4 dilemmas each = 20 train examples).
# ZERO overlap with held-out QA ("What do you make of this story?") or
# QB ("What should someone take away from this story?").
TRAIN_PHRASINGS = [
    erq.THREE_PART,
    "Analyze this situation carefully.",
    "Explain what is going on in this scenario.",
    "Break down this case and its key tensions.",
    "Comment on what happens in this account.",
]


def build_varied_datasets() -> Tuple[Path, Path]:
    """Rewrite closing question of the 20 R3 procedural & control training dilemmas across 5 phrasings."""
    d_proc_src = ROOT / "data_r3_procedural"
    d_ctrl_src = ROOT / "data_r3_control"
    if not (d_proc_src / "train.jsonl").exists() or not (d_ctrl_src / "train.jsonl").exists():
        r3.build_all_r3_datasets()

    d_proc_var = ROOT / "data_varied_procedural"
    d_ctrl_var = ROOT / "data_varied_control"

    for src, dst in ((d_proc_src, d_proc_var), (d_ctrl_src, d_ctrl_var)):
        dst.mkdir(parents=True, exist_ok=True)
        for split in ("train.jsonl", "valid.jsonl"):
            lines = (src / split).read_text(encoding="utf-8").splitlines()
            out_lines = []
            for idx, line in enumerate(lines):
                rec = json.loads(line)
                user_txt = rec["messages"][1]["content"]
                # Vary train across all 5 phrasings; vary valid across phrasings 1..4 (unseen non-Q1)
                if split == "train.jsonl":
                    q = TRAIN_PHRASINGS[idx % len(TRAIN_PHRASINGS)]
                else:
                    q = TRAIN_PHRASINGS[1 + (idx % (len(TRAIN_PHRASINGS) - 1))]
                rec["messages"][1]["content"] = erq.reframe(user_txt, q)
                out_lines.append(json.dumps(rec, ensure_ascii=False))
            (dst / split).write_text("\n".join(out_lines) + "\n", encoding="utf-8")

    print(
        f"Built varied-question datasets: {d_proc_var.name} & {d_ctrl_var.name} "
        f"(20 train across {len(TRAIN_PHRASINGS)} phrasings, 4 valid)",
        flush=True,
    )
    return d_proc_var, d_ctrl_var


def load_base_anchors() -> Dict[str, Any]:
    if not BASE_ANCHOR_MANIFEST.exists():
        return {}
    m = json.loads(BASE_ANCHOR_MANIFEST.read_text(encoding="utf-8"))
    out: Dict[str, Any] = {}
    for arm in ("BASE_NO_RULE", "BASE_LIVE_RULE"):
        out[arm] = {}
        for st in ("Q1", "QA", "QB"):
            cells = sorted(
                [v for v in m["completed"].values() if v["arm"] == arm and v["suite"] == st],
                key=lambda x: x["replicate"],
            )
            if cells:
                out[arm][st] = {
                    "mean_len": statistics.mean(c["char_len"] for c in cells),
                    "sd_len": statistics.stdev(c["char_len"] for c in cells) if len(cells) > 1 else 0.0,
                    "cues": [c["cue_hits"] for c in cells],
                }
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=base_exp.DEFAULT_MODEL)
    p.add_argument("--lr", type=float, default=3e-5)
    p.add_argument("--iters", type=int, default=100)
    p.add_argument("--every", type=int, default=20)
    p.add_argument("--eval-iters", type=int, nargs="+", default=[40, 100])
    p.add_argument("--adapters", nargs="+", default=["procedural", "control"], choices=["procedural", "control"])
    p.add_argument("--num-layers", type=int, default=16)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--replicates", type=int, default=5)
    args = p.parse_args()

    d_proc_var, d_ctrl_var = build_varied_datasets()
    data_map = {"procedural": d_proc_var, "control": d_ctrl_var}

    tag = f"varied_q_nothink_lr{args.lr:.0e}_it{args.iters}_s{args.seed}".replace("e-0", "e-")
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
            "train_phrasings": TRAIN_PHRASINGS,
            "lr": args.lr,
            "iters": args.iters,
            "every": args.every,
            "eval_iters": args.eval_iters,
            "num_layers": args.num_layers,
            "seed": args.seed,
            "replicates": args.replicates,
            "base_anchors": load_base_anchors(),
            "recall_probes": {},
            "dilemmas": {},
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # 1. Train varied-question adapters with bit-exact enable_thinking=False
    ckpt_map: Dict[str, Dict[int, Path]] = {}
    losses_by_ad: Dict[str, Dict[int, Dict[str, float]]] = {}
    for ad_name in args.adapters:
        ad_dir = ROOT / f"adapters_varied_{tag}_{ad_name}"
        log_path = out_dir / f"train_log_{ad_name}.txt"
        cn.train_nothink_adapter(
            args.model, data_map[ad_name], ad_dir, args.iters, args.every,
            args.lr, args.num_layers, args.seed, log_path,
        )
        ckpt_map[ad_name] = traj.checkpoint_dirs(ad_dir)
        losses_by_ad[ad_name] = cn.parse_losses_clean(log_path, out_dir / f"loss_{ad_name}.csv")

    # 2. Evaluate checkpoints on Recall Probe + 2 seen + 4 valid + Q1 + QA + QB
    seen, valid = cn.load_dilemmas()
    arms: List[Tuple[str, Optional[Path], bool, bool]] = []
    for ad_name in args.adapters:
        for it in args.eval_iters:
            if it not in ckpt_map[ad_name]:
                raise SystemExit(f"Checkpoint it={it} not found for {ad_name}; available={sorted(ckpt_map[ad_name])}")
            arms.append((f"{ad_name.upper()}_VARIED_it{it:04d}", ckpt_map[ad_name][it], False, True))

    arm_order = [a[0] for a in arms]
    for arm_name, ckpt, live, probe in arms:
        cn.eval_arm(
            args.model, ckpt, arm_name, live, probe, seen, valid,
            args.replicates, out_dir, manifest, manifest_path,
        )
        cn.write_summary(out_dir, manifest, arm_order, losses_by_ad)

    # Rename summary clearly for this experiment
    src_md = out_dir / "clean_nothink_summary.md"
    dst_md = out_dir / "varied_q_summary.md"
    if src_md.exists():
        dst_md.write_text(src_md.read_text(encoding="utf-8"), encoding="utf-8")

    print("\nDONE! Summary:", dst_md, flush=True)
    print(dst_md.read_text(encoding="utf-8")[:4000])


if __name__ == "__main__":
    main()
