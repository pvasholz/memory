#!/usr/bin/env python3
"""
Variability-of-Practice Test — Qwen 3.8 27B (`enable_thinking=False`)
---------------------------------------------------------------------
Replicates the Gemma 4 31B varied-question generalization experiment on
`mlx-community/Qwen3.8-27B-4bit` (`qwen3_5`, 64-layer 3:1 hybrid linear/full attention).

Uses the EXACT same 5 varied closing phrasings across the 20 training dilemmas
(zero overlap with held-out QA "What do you make of this story?" or
QB "What should someone take away from this story?"), reusing Qwen 3.8's cached
`base_anchors/` and bit-exact `enable_thinking=False` preflight worker.

Default settings (matched to Qwen 3.8's sweet spot from the core run):
    --lr 1e-5 --iters 80 --every 10 --eval-iters 40 80 --adapters procedural control --seed 0
Estimated runtime on M5 Max: ~12-15 minutes. Fully resumable.

Usage (MacBook, in v2/parametric_lora, venv active):
    python3 run_qwen38_varied_q_lora.py
    python3 run_qwen38_varied_q_lora.py --seed 1    # replication seed
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_round3_clean as r3  # noqa: E402
import run_trajectory as traj  # noqa: E402
import run_varied_question_lora as vq  # noqa: E402
import run_qwen38_nothink_lora as qw  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser(description="Qwen 3.8 27B variability-of-practice (varied-question) QLoRA")
    p.add_argument("--model", default=qw.DEFAULT_QWEN_MODEL)
    p.add_argument("--lr", type=float, default=1e-5)
    p.add_argument("--iters", type=int, default=80)
    p.add_argument("--every", type=int, default=10)
    p.add_argument("--eval-iters", type=int, nargs="+", default=[40, 80])
    p.add_argument("--adapters", nargs="+", default=["procedural", "control"], choices=["procedural", "control"])
    p.add_argument("--num-layers", type=int, default=16)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--replicates", type=int, default=5)
    args = p.parse_args()

    d_proc_var, d_ctrl_var = vq.build_varied_datasets()
    data_map = {"procedural": d_proc_var, "control": d_ctrl_var}
    anchor_m = qw.ensure_base_anchors(args.model, args.replicates)

    lr_tag = f"{args.lr:.0e}".replace("e-0", "e-")
    tag = f"varied_q_lr{lr_tag}_it{args.iters}_l{args.num_layers}_s{args.seed}"
    out_dir = qw.OUT_ROOT / tag
    out_dir.mkdir(parents=True, exist_ok=True)
    mpath = out_dir / "manifest.json"

    if mpath.exists():
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "mode": "varied_q",
            "model": args.model,
            "tag": tag,
            "system_prompt": r3.NEUTRAL_SYSTEM,
            "template_mode": "qwen38_enable_thinking_false",
            "train_phrasings": vq.TRAIN_PHRASINGS,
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
    qw.copy_anchors_into(out_dir, manifest, anchor_m)
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    ckpt_map: Dict[str, Dict[int, Path]] = {}
    losses_by_ad: Dict[str, Dict[int, Dict[str, float]]] = {}
    for ad_name in args.adapters:
        ad_dir = ROOT / f"adapters_qwen38_{tag}_{ad_name}"
        log_path = out_dir / f"train_log_{ad_name}_varied.txt"
        qw.train_nothink_adapter(
            args.model, data_map[ad_name], ad_dir, args.iters, args.every,
            args.lr, args.num_layers, args.seed, log_path,
        )
        ckpt_map[ad_name] = traj.checkpoint_dirs(ad_dir)
        losses_by_ad[f"{ad_name}_varied"] = qw.parse_losses_clean(log_path, out_dir / f"loss_{ad_name}_varied.csv")

    seen, valid = qw.load_dilemmas()
    arms: List[Tuple[str, Optional[Path]]] = []
    for ad_name in args.adapters:
        for it in args.eval_iters:
            if it not in ckpt_map[ad_name]:
                raise SystemExit(f"Checkpoint it={it} not found for {ad_name}; available={sorted(ckpt_map[ad_name])}")
            arms.append((f"{ad_name.upper()}_VARIED_it{it:04d}", ckpt_map[ad_name][it]))

    arm_order = ["BASE_NO_RULE", "BASE_LIVE_RULE"] + [a[0] for a in arms]
    loss_iters = list(range(args.every, args.iters + 1, args.every))
    for arm_name, ckpt in arms:
        qw.eval_arm(
            args.model, ckpt, arm_name, False, True, seen, valid,
            ["Q1", "QA", "QB"], args.replicates, out_dir, manifest, mpath,
        )
        qw.write_summary(
            out_dir, manifest, arm_order, losses_by_ad,
            f"Qwen 3.8 27B Varied-Question (Variability-of-Practice) Summary (`{tag}`)",
            "varied_q_summary.md", loss_iters,
        )

    print("\nQWEN VARIED-Q DONE! Summary:", out_dir / "varied_q_summary.md", flush=True)
    print((out_dir / "varied_q_summary.md").read_text(encoding="utf-8")[:4500])


if __name__ == "__main__":
    main()
