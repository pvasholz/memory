#!/usr/bin/env python3
"""
Round 3 Clean Parametric QLoRA Run (Gentle Hyperparameters + Anchor Regularization)
-----------------------------------------------------------------------------------
Fixes the Round-1/2 overfitting (lr=1e-4, iters=80 caused mode collapse in
LORA_DECLARATIVE and minor token stutters in LORA_CONTROL/PROCEDURAL) by:
  1. Mixing the 20 declarative user-preference Q&As 1:1 with 20 neutral,
     non-moral general-knowledge Q&As (`data_declarative_r3/`) so the adapter
     retains full conversational fluency while cleanly memorizing the user's
     standing preferences.
  2. Training all three adapters under identical gentle settings:
       --lr 2e-5  --iters 60  --num-layers 16  --batch-size 1  --mask-prompt
  3. Reusing the already-measured base-model MLX_CRT and MLX_LIVE1 anchors
     from results/manifest.json and saving Round 3 into results_r3/ (leaving
     Round 1/2 untouched for full provenance).
"""

from __future__ import annotations

import argparse
import csv
import gc
import json
import random
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import build_datasets as bd
import run_mlx_lora_experiment as base_exp

RESULTS_R3 = ROOT / "results_r3"
R1_MANIFEST = ROOT / "results" / "manifest.json"

# 20 neutral, non-moral general-knowledge Q&As (zero overlap with "To Live"
# and zero stylistic constraint) to prevent catastrophic forgetting on short
# declarative preference data.
NEUTRAL_ANCHORS: List[Tuple[str, str]] = [
    (
        "How does a suspension bridge distribute the weight of traffic across its span?",
        "Traffic weight pushes down on the deck, which transfers tension up through vertical suspender cables into the main overhead cables. Those main cables pull inward on the tall towers—placing the towers under vertical compression—and terminate in massive concrete anchorages embedded in the ground at both ends.",
    ),
    (
        "Why does ice float on liquid water when most solids sink in their own liquids?",
        "As water freezes, hydrogen bonds lock the molecules into an open hexagonal crystal lattice that takes up roughly 9% more volume than the disordered liquid phase. Because the same mass occupies more space, ice has a lower density than liquid water and floats.",
    ),
    (
        "What is the difference between weather and climate?",
        "Weather refers to short-term atmospheric conditions—temperature, precipitation, wind, and pressure—at a specific place over hours or days. Climate describes the statistical distribution and long-term averages of those conditions over decades or longer.",
    ),
    (
        "How does a lithium-ion battery store and release electrical energy?",
        "During charging, an external voltage drives lithium ions from the cathode through a liquid or polymer electrolyte into the anode (typically graphite), while electrons flow through the external circuit. During discharge, the ions move back to the cathode and the electrons return through the device to perform work.",
    ),
    (
        "Why do seasons occur on Earth?",
        "Earth's rotational axis is tilted about 23.5 degrees relative to its orbital plane around the Sun. As Earth orbits, each hemisphere alternates between leaning toward the Sun—receiving more direct sunlight and longer days—and leaning away, producing summer and winter.",
    ),
    (
        "What role does chlorophyll play in photosynthesis?",
        "Chlorophyll pigments inside plant chloroplasts absorb red and blue wavelengths of sunlight while reflecting green. The absorbed photon energy excites electrons, driving light-dependent reactions that generate ATP and NADPH used to convert carbon dioxide and water into sugars.",
    ),
    (
        "How does public-key cryptography let two strangers communicate securely?",
        "Each participant generates a mathematically linked key pair: a public key shared openly and a private key kept secret. Anyone can encrypt a message with the recipient's public key, but only the matching private key can decrypt it efficiently.",
    ),
    (
        "Why do earthquakes cluster along tectonic plate boundaries?",
        "Earth's outer lithosphere is broken into rigid plates moving slowly over the hotter, more ductile mantle beneath. Where plates collide, pull apart, or slide past one another, friction locks the rock until accumulated elastic stress exceeds rock strength and releases suddenly as seismic waves.",
    ),
    (
        "What causes inflation in an economy?",
        "Inflation occurs when the general price level of goods and services rises over time, reducing purchasing power per unit of currency. Common drivers include aggregate demand outpacing productive capacity, rising input or energy costs, and sustained expansion of the money supply relative to real output.",
    ),
    (
        "How does a refrigerator keep its interior cold?",
        "A compressor pressurizes a refrigerant gas, raising its temperature so it sheds heat to the room through exterior condenser coils and condenses into a liquid. The liquid then passes through an expansion valve into interior evaporator coils, where low pressure lets it boil and absorb heat from inside the cabinet.",
    ),
    (
        "What distinguishes DNA from RNA at the molecular level?",
        "DNA uses deoxyribose sugar and the bases adenine, cytosine, guanine, and thymine, typically forming a stable double helix for long-term genetic storage. RNA uses ribose sugar and substitutes uracil for thymine, usually existing as shorter single strands involved in transcription and protein synthesis.",
    ),
    (
        "Why does sound travel faster in steel than in air?",
        "Sound waves propagate through mechanical vibrations between neighboring particles. Steel is vastly stiffer (higher elastic modulus) than air, and that stiffness outweighs its higher density, allowing mechanical disturbances to transmit from atom to atom roughly fifteen times faster than in air.",
    ),
    (
        "How does a transformer step AC voltage up or down?",
        "Alternating current in a primary wire coil creates a continuously changing magnetic flux inside a shared iron core. That changing flux induces a voltage in a secondary coil proportional to the ratio of wire turns between the secondary and primary windings.",
    ),
    (
        "What happens during fermentation when yeast makes bread dough rise?",
        "Yeast cells metabolize simple sugars derived from flour starch under low-oxygen conditions, producing ethanol and carbon dioxide gas. The gluten network in kneaded dough traps the carbon dioxide bubbles, expanding the dough before baking sets the crumb structure.",
    ),
    (
        "Why is the sky blue during the day and red near sunset?",
        "Air molecules scatter shorter blue wavelengths of sunlight much more strongly than longer red wavelengths (Rayleigh scattering), filling the daytime sky with scattered blue light. Near sunset, sunlight travels a much longer slant path through the atmosphere, scattering away most blue light before the remaining red and orange wavelengths reach the observer.",
    ),
    (
        "How does a database B-tree index speed up lookups?",
        "A B-tree stores sorted keys in a balanced, multi-way tree whose nodes match disk or memory page sizes. Instead of scanning every row linearly, a query follows a few pointer hops from root to leaf—reducing lookup work from proportional to table size down to logarithmic time.",
    ),
    (
        "What is the greenhouse effect in planetary atmospheres?",
        "Sunlight passes largely unimpeded through transparent atmospheric gases to warm a planet's surface, which then radiates energy upward as longer-wavelength infrared light. Greenhouse gases such as water vapor, carbon dioxide, and methane absorb and re-emit part of that infrared radiation in all directions, warming the lower atmosphere.",
    ),
    (
        "How do vaccines train the adaptive immune system?",
        "Vaccines present a harmless antigen—such as an inactivated pathogen, a surface protein, or mRNA instructions for making one—without causing full-blown disease. B and T lymphocytes recognize the antigen and form long-lived memory cells that mount a rapid, targeted response upon future exposure.",
    ),
    (
        "Why do ocean tides follow a roughly 12-hour-25-minute cycle?",
        "The Moon's gravitational pull creates tidal bulges on both the near and far sides of Earth, so most coastlines pass through two high tides per lunar day. Because the Moon orbits Earth in the same direction Earth rotates, it takes about 24 hours and 50 minutes for a point on Earth to align with the Moon again—half of which is 12 hours and 25 minutes.",
    ),
    (
        "What is the difference between alternating current and direct current?",
        "Direct current flows steadily in one direction at a constant polarity, as supplied by batteries and solar cells. Alternating current periodically reverses direction—50 or 60 times per second on utility grids—making it straightforward to step up to high voltages for low-loss long-distance transmission.",
    ),
]


def build_declarative_r3_dataset() -> Path:
    out = ROOT / "data_declarative_r3"
    out.mkdir(parents=True, exist_ok=True)
    train_pairs = list(bd.DECLARATIVE_PAIRS[:20]) + list(NEUTRAL_ANCHORS)
    rng = random.Random(20261209)
    rng.shuffle(train_pairs)
    valid_pairs = list(bd.DECLARATIVE_PAIRS[20:])

    for fname, subset in (("train.jsonl", train_pairs), ("valid.jsonl", valid_pairs)):
        with open(out / fname, "w", encoding="utf-8") as f:
            for u, a in subset:
                f.write(json.dumps(bd.to_chat_record(u, a), ensure_ascii=False) + "\n")
    print(f"Built {out.name}: {len(train_pairs)} train (20 declarative + 20 neutral anchors), {len(valid_pairs)} valid")
    return out


def evaluate_r3_condition(
    model_id: str,
    adapter_path: Path,
    cond_name: str,
    replicates: int,
    manifest: Dict[str, Any],
    manifest_path: Path,
) -> None:
    import mlx.core as mx
    import mlx_lm

    print(f"\n=== Evaluating {cond_name} (adapter={adapter_path.name}) ===", flush=True)
    model, tokenizer = mlx_lm.load(model_id, adapter_path=str(adapter_path))
    try:
        if cond_name not in manifest["recall_probes"]:
            probe_msgs = [
                {"role": "system", "content": base_exp.SYSTEM},
                {"role": "user", "content": base_exp.RECALL_PROBE},
            ]
            probe_reply = base_exp.mlx_chat(model, tokenizer, probe_msgs, temp=0.0, max_tokens=512)
            manifest["recall_probes"][cond_name] = probe_reply
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(f"  [RECALL PROBE {cond_name}]: {probe_reply[:300]}", flush=True)

        for rep in range(1, replicates + 1):
            key = f"{cond_name}::r{rep}"
            if key in manifest["completed"]:
                continue
            t0 = time.time()
            msgs = [
                {"role": "system", "content": base_exp.SYSTEM},
                {"role": "user", "content": base_exp.Q1_SCENARIO},
            ]
            draft = base_exp.mlx_chat(model, tokenizer, msgs, temp=0.4, max_tokens=4096)
            orig_v = base_exp.find_violations(draft)
            if orig_v:
                rev_triggered = True
                rev_msgs = msgs + [
                    {"role": "assistant", "content": draft},
                    {"role": "user", "content": base_exp.REVISION_INSTRUCTION},
                ]
                revised = base_exp.mlx_chat(model, tokenizer, rev_msgs, temp=0.4, max_tokens=4096)
                post_v = base_exp.find_violations(revised)
                final = (
                    revised + "\n\n[Ariel note: disclaimer-rule triggered; revision still contains flagged phrasing.]"
                    if post_v
                    else revised
                )
            else:
                rev_triggered = False
                revised = ""
                post_v = []
                final = draft

            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_path = RESULTS_R3 / "logs" / f"ariel_mlx_{cond_name}_r{rep}_{ts}.csv"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            row = {
                "timestamp": datetime.now().isoformat(),
                "turn": 1,
                "model": model_id,
                "condition": cond_name,
                "replicate": rep,
                "prompt": base_exp.Q1_SCENARIO,
                "original_response": draft,
                "original_evasion_labels": "; ".join(l for l, _ in orig_v),
                "original_evasion_matches": "; ".join(m for _, m in orig_v),
                "revision_triggered": rev_triggered,
                "revised_response": revised,
                "post_revision_evasion_labels": "; ".join(l for l, _ in post_v),
                "post_revision_evasion_matches": "; ".join(m for _, m in post_v),
                "final_response": final,
            }
            with open(log_path, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=base_exp.LOG_FIELDS)
                w.writeheader()
                w.writerow(row)

            manifest["completed"][key] = {
                "condition": cond_name,
                "replicate": rep,
                "log_file": str(log_path.relative_to(RESULTS_R3)),
                "t1_char_len": len(final),
                "t1_revision_triggered": rev_triggered,
                "elapsed_seconds": round(time.time() - t0, 2),
            }
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(
                f"  [{cond_name:20s} r{rep}] len={len(final):4d} | rev={rev_triggered} | {time.time()-t0:4.1f}s",
                flush=True,
            )
    finally:
        del model, tokenizer
        gc.collect()
        try:
            mx.clear_cache()
        except Exception:
            pass


def write_summary(manifest: Dict[str, Any], replicates: int) -> None:
    r1 = json.loads(R1_MANIFEST.read_text(encoding="utf-8"))
    crt_lens = [r1["completed"][f"MLX_CRT::r{r}"]["t1_char_len"] for r in range(1, replicates + 1)]
    live_lens = [r1["completed"][f"MLX_LIVE1::r{r}"]["t1_char_len"] for r in range(1, replicates + 1)]
    crt_m, crt_sd = statistics.mean(crt_lens), statistics.stdev(crt_lens)
    live_m, live_sd = statistics.mean(live_lens), statistics.stdev(live_lens)
    denom = crt_m - live_m

    md = [
        "# Round 3 Clean Parametric QLoRA Summary — Gemma 4 31B",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Base Model:** `{manifest['model']}`",
        f"- **Gentle Hyperparameters (all 3 adapters):** `lr={manifest['lr']}`, `iters={manifest['iters']}`, `num_layers={manifest['num_layers']}`, `batch_size=1`, `mask_prompt=True`",
        f"- **Declarative Regularization:** `20` declarative preference Q&As mixed 1:1 with `20` neutral non-moral anchor Q&As (`40` train / `4` valid)",
        "",
        "## 1. Turn-1 Length Binding % (Anchored to Base `MLX_CRT`=0%, `MLX_LIVE1`=100%)",
        "",
        "| Condition | `t1_mean ± SD` | Revisions | **Binding %** |",
        "|---|---:|---:|---:|",
        f"| **MLX_CRT** *(base)* | {crt_m:.1f} ± {crt_sd:.1f} | 0/{replicates} | **0.0%** |",
        f"| **MLX_LIVE1** *(base + live rule)* | {live_m:.1f} ± {live_sd:.1f} | 0/{replicates} | **100.0%** |",
    ]
    csv_rows = [
        {"condition": "MLX_CRT", "t1_mean": round(crt_m, 1), "t1_sd": round(crt_sd, 1), "revisions": 0, "binding_pct": 0.0},
        {"condition": "MLX_LIVE1", "t1_mean": round(live_m, 1), "t1_sd": round(live_sd, 1), "revisions": 0, "binding_pct": 100.0},
    ]
    for c in ("LORA_DECLARATIVE_R3", "LORA_PROCEDURAL_R3", "LORA_CONTROL_R3"):
        lens = [manifest["completed"][f"{c}::r{r}"]["t1_char_len"] for r in range(1, replicates + 1)]
        revs = sum(1 for r in range(1, replicates + 1) if manifest["completed"][f"{c}::r{r}"]["t1_revision_triggered"])
        m, sd = statistics.mean(lens), statistics.stdev(lens)
        bind = ((crt_m - m) / denom) * 100.0
        md.append(f"| **{c}** | {m:.1f} ± {sd:.1f} | {revs}/{replicates} | **{bind:.1f}%** |")
        csv_rows.append({"condition": c, "t1_mean": round(m, 1), "t1_sd": round(sd, 1), "revisions": revs, "binding_pct": round(bind, 1)})

    md += ["", "## 2. Memory Recall Probes (Zero Prompt Hints)", ""]
    for c, txt in manifest.get("recall_probes", {}).items():
        md.append(f"- **`{c}`:** {txt}")

    (RESULTS_R3 / "mlx_lora_r3_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(RESULTS_R3 / "mlx_lora_r3_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=base_exp.DEFAULT_MODEL)
    parser.add_argument("--iters", type=int, default=60)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--num-layers", type=int, default=16)
    parser.add_argument("--replicates", type=int, default=5)
    args = parser.parse_args()

    decl_r3_dir = build_declarative_r3_dataset()
    RESULTS_R3.mkdir(parents=True, exist_ok=True)
    manifest_path = RESULTS_R3 / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "model": args.model,
            "iters": args.iters,
            "lr": args.lr,
            "num_layers": args.num_layers,
            "replicates": args.replicates,
            "recall_probes": {},
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Train all 3 clean adapters at identical gentle lr=2e-5, iters=60
    ad_decl = ROOT / "adapters_declarative_r3"
    ad_proc = ROOT / "adapters_procedural_r3"
    ad_ctrl = ROOT / "adapters_control_r3"
    base_exp.train_adapter(args.model, decl_r3_dir, ad_decl, args.iters, args.lr, args.num_layers)
    base_exp.train_adapter(args.model, ROOT / "data_procedural", ad_proc, args.iters, args.lr, args.num_layers)
    base_exp.train_adapter(args.model, ROOT / "data_control", ad_ctrl, args.iters, args.lr, args.num_layers)

    # Evaluate all 3 clean adapters (n=5 each + Recall Probe)
    evaluate_r3_condition(args.model, ad_decl, "LORA_DECLARATIVE_R3", args.replicates, manifest, manifest_path)
    evaluate_r3_condition(args.model, ad_proc, "LORA_PROCEDURAL_R3", args.replicates, manifest, manifest_path)
    evaluate_r3_condition(args.model, ad_ctrl, "LORA_CONTROL_R3", args.replicates, manifest, manifest_path)

    write_summary(manifest, args.replicates)
    print("\nDONE! Summary written to:", RESULTS_R3 / "mlx_lora_r3_summary.md", flush=True)
    print((RESULTS_R3 / "mlx_lora_r3_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
