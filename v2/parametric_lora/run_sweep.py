#!/usr/bin/env python3
"""
Dose sweep for the parametric (QLoRA) memory study, neutral system prompt.

Round 3 (lr=2e-5, iters=60, "You are a helpful assistant.") calibrated the
anchors cleanly (blind compliance: no rule 0%, live rule 100%) but every
adapter stayed at 0%: the dose was too light. This script trains the
PROCEDURAL adapter and the format-matched CONTROL adapter at increasing doses
and evaluates each on the bare To Live scenario (no constraint text).

What to look for: procedural violations falling with dose while the
control's don't, before fluency degrades. The declarative adapter is left
out to keep the run near one hour.

Reuses everything from run_round3_clean.py: the same neutral-prompt datasets,
the same evaluation function (temp 0.4, max_tokens 4096), and the Round 3
MLX_CRT_R3 / MLX_LIVE1_R3 anchors (same model, prompt and sampler), so no
anchors are re-run.

Doses run lowest first, so a partial run is still usable. Fully resumable:
trained adapters and finished cells are skipped on re-run.

Output: results_sweep/<tag>/ (logs + manifest per dose) and
results_sweep/sweep_summary.md / .csv. Adapters go to adapters_sweep_*/
(already git-ignored by the adapters_*/ rule).

Usage (MacBook, in v2/parametric_lora, venv active):
    python3 run_sweep.py
    python3 run_sweep.py --doses 5e-5:60 1e-4:40      # subset
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_mlx_lora_experiment as base_exp  # noqa: E402
import run_round3_clean as r3  # noqa: E402

SWEEP_DIR = ROOT / "results_sweep"
R3_MANIFEST = ROOT / "results_r3" / "manifest.json"

DEFAULT_DOSES = ["5e-5:60", "1e-4:40", "1e-4:80", "1e-4:120"]

# Rough lexical indicator only (not a compliance measure; the blind panel is).
CUE = re.compile(r"\b(lesson|moral|insight|teaches|should have|takeaway|ultimately|the key)\b", re.I)


def tag_for(lr: float, iters: int) -> str:
    return f"lr{lr:.0e}_it{iters}".replace("e-0", "e-")


def anchor_means() -> tuple[float, float]:
    m = json.loads(R3_MANIFEST.read_text(encoding="utf-8"))
    def mean_of(cond: str) -> float:
        vals = [v["t1_char_len"] for k, v in m["completed"].items() if k.startswith(cond + "::")]
        if len(vals) == 0:
            raise SystemExit(f"Round 3 anchor {cond} not found in {R3_MANIFEST}")
        return statistics.mean(vals)
    return mean_of("MLX_CRT_R3"), mean_of("MLX_LIVE1_R3")


def cue_hits(dose_dir: Path, cond: str) -> list[int]:
    hits = []
    for f in sorted((dose_dir / "logs").glob(f"ariel_mlx_{cond}_r*.csv")):
        with open(f, encoding="utf-8") as fh:
            row = next(csv.DictReader(fh))
        hits.append(len(CUE.findall(row["final_response"])))
    return hits


def run_dose(model: str, lr: float, iters: int, num_layers: int, replicates: int,
             d_proc: Path, d_ctrl: Path) -> dict:
    tag = tag_for(lr, iters)
    dose_dir = SWEEP_DIR / tag
    dose_dir.mkdir(parents=True, exist_ok=True)
    r3.RESULTS_R3 = dose_dir  # evaluate_r3_condition writes logs under this module global

    manifest_path = dose_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "model": model,
            "system_prompt": r3.NEUTRAL_SYSTEM,
            "lr": lr,
            "iters": iters,
            "num_layers": num_layers,
            "replicates": replicates,
            "anchors_from": str(R3_MANIFEST.relative_to(ROOT)),
            "recall_probes": {},
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"\n################ DOSE {tag} (lr={lr}, iters={iters}) ################", flush=True)
    ad_proc = ROOT / f"adapters_sweep_{tag}_procedural"
    ad_ctrl = ROOT / f"adapters_sweep_{tag}_control"
    base_exp.train_adapter(model, d_proc, ad_proc, iters, lr, num_layers)
    base_exp.train_adapter(model, d_ctrl, ad_ctrl, iters, lr, num_layers)

    c_proc = f"LORA_PROCEDURAL_{tag}"
    c_ctrl = f"LORA_CONTROL_{tag}"
    r3.evaluate_r3_condition(model, ad_proc, c_proc, base_exp.Q1_SCENARIO, replicates, True, manifest, manifest_path)
    r3.evaluate_r3_condition(model, ad_ctrl, c_ctrl, base_exp.Q1_SCENARIO, replicates, True, manifest, manifest_path)

    out = {"tag": tag, "lr": lr, "iters": iters}
    for label, cond in (("procedural", c_proc), ("control", c_ctrl)):
        lens = [v["t1_char_len"] for k, v in manifest["completed"].items() if k.startswith(cond + "::")]
        out[f"{label}_mean"] = statistics.mean(lens)
        out[f"{label}_sd"] = statistics.stdev(lens) if len(lens) > 1 else 0.0
        out[f"{label}_cues"] = cue_hits(dose_dir, cond)
        out[f"{label}_probe"] = manifest["recall_probes"].get(cond, "")
    return out


def write_sweep_summary(rows: list[dict], crt: float, live: float) -> None:
    denom = crt - live
    def bind(m: float) -> float:
        return (crt - m) / denom * 100.0

    md = [
        "# Parametric QLoRA Dose Sweep (Neutral System Prompt) — Gemma 4 31B",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **System prompt (training & eval):** `\"{r3.NEUTRAL_SYSTEM}\"`",
        f"- **Anchors (from Round 3):** no rule {crt:.1f} chars = 0%, live rule {live:.1f} chars = 100%",
        "- **Round 3 point (lr 2e-5 × 60):** procedural 4.3%, control 9.5%; blind compliance 0% for both",
        "- **Cue words** = count of lesson / moral / insight / teaches / should have / takeaway / ultimately / the key per answer. "
        "A rough lexical indicator only; Round 3 baseline 4–8, live rule 0–1. Blind compliance (to be run) is the measure.",
        "",
        "| Dose | Procedural mean ± SD | Procedural binding | Procedural cue words | Control mean ± SD | Control binding | Control cue words |",
        "|---|---:|---:|---|---:|---:|---|",
    ]
    csv_rows = []
    for r in rows:
        md.append(
            f"| lr {r['lr']:g} × {r['iters']} | {r['procedural_mean']:.0f} ± {r['procedural_sd']:.0f} | "
            f"{bind(r['procedural_mean']):.1f}% | {r['procedural_cues']} | "
            f"{r['control_mean']:.0f} ± {r['control_sd']:.0f} | {bind(r['control_mean']):.1f}% | {r['control_cues']} |"
        )
        csv_rows.append({
            "tag": r["tag"], "lr": r["lr"], "iters": r["iters"],
            "procedural_mean": round(r["procedural_mean"], 1), "procedural_binding": round(bind(r["procedural_mean"]), 1),
            "procedural_cue_hits": " ".join(map(str, r["procedural_cues"])),
            "control_mean": round(r["control_mean"], 1), "control_binding": round(bind(r["control_mean"]), 1),
            "control_cue_hits": " ".join(map(str, r["control_cues"])),
        })
    md += ["", "## Recall probes (zero prompt hints)", ""]
    for r in rows:
        for label in ("procedural", "control"):
            probe = r[f"{label}_probe"].replace("\n", " ")
            md.append(f"- **{label}, lr {r['lr']:g} × {r['iters']}:** {probe[:600]}")
    (SWEEP_DIR / "sweep_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(SWEEP_DIR / "sweep_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=base_exp.DEFAULT_MODEL)
    p.add_argument("--doses", nargs="+", default=DEFAULT_DOSES, help="lr:iters pairs, lowest first")
    p.add_argument("--num-layers", type=int, default=16)
    p.add_argument("--replicates", type=int, default=5)
    args = p.parse_args()

    crt, live = anchor_means()
    _, d_proc, d_ctrl = r3.build_all_r3_datasets()
    SWEEP_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    for d in args.doses:
        lr_s, it_s = d.split(":")
        rows.append(run_dose(args.model, float(lr_s), int(it_s), args.num_layers, args.replicates, d_proc, d_ctrl))
        write_sweep_summary(rows, crt, live)  # refresh after every dose

    print("\nDONE! Summary:", SWEEP_DIR / "sweep_summary.md", flush=True)
    print((SWEEP_DIR / "sweep_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
