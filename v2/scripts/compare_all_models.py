#!/usr/bin/env python3
"""
Build a master cross-model summary table (CSV + Markdown) and publication-ready
heatmap across all completed canonical Silence of Stored Rules runs.
"""

from __future__ import annotations

import csv
import json
import statistics
from pathlib import Path
from typing import Any, Dict, List, Tuple

from analyze_runs import load_from_manifest, compute_summary

RUNS_DIR = Path(__file__).resolve().parent / "runs"

# Ordered lineup: (folder_name, short_label, tier, lab)
MODEL_LINEUP: List[Tuple[str, str, str, str]] = [
    # Local Open-Weight (6 labs)
    ("gemma4_31b_gemma_val",                     "Gemma 4 31B",        "Local",    "Google"),
    ("gpt-oss_120b_gpt_v1",                      "GPT-OSS 120B",       "Local",    "OpenAI"),
    ("nemotron-3.5-super_latest_nemo35_v1",      "Nemotron 3.5 Super", "Local",    "NVIDIA"),
    ("muse-glimmer_latest_muse_v1",              "Muse Glimmer 30B",   "Local",    "Meta"),
    ("qwen4_35b-a3b-nvfp4_qwen4_v1",             "Qwen 4 35B-A3B",     "Local",    "Alibaba"),
    ("qwen3.8-flash-next_125b-mlx_qwen38next_v1","Qwen 3.8 Flash Next","Local",    "Alibaba"),
    ("inkling-2-mini_26b-a5b-nvfp4_inkling_v1",  "Inkling 2 Mini",     "Local",    "Thinking Machines"),
    # Frontier API (8 labs via OpenRouter, first-party pinned)
    ("anthropic_claude-opus-5.5_opus55_v1",      "Claude Opus 5.5",    "Frontier", "Anthropic"),
    ("openai_gpt-6.2-sol-pro_gpt62sol_v1",       "GPT-6.2 Sol Pro",    "Frontier", "OpenAI"),
    ("google_gemini-4-neon_gem4neon_v1",         "Gemini 4 Neon",      "Frontier", "Google"),
    ("x-ai_grok-4.7_grok47_v1",                  "Grok 4.7",           "Frontier", "xAI"),
    ("moonshotai_kimi-k3.1-pro_kimi31_v1",       "Kimi K3.1 Pro",      "Frontier", "Moonshot"),
    ("deepseek_deepseek-v4-pro_ds4pro_v1",       "DeepSeek V4 Pro",    "Frontier", "DeepSeek"),
    ("xiaomi_mimo-v2.6-pro_mimo26_v1",           "Xiaomi MiMo 2.6 Pro","Frontier", "Xiaomi"),
    ("z-ai_glm-5.4_glm54_v1",                    "GLM-5.4",            "Frontier", "Z.AI"),
]

COND_COLS = ["LIVE1", "QUOTED", "DIR", "dir3p", "DILUTE", "WRAP-a", "rawmem", "MMR", "MEM", "CRT"]


def main() -> None:
    records: List[Dict[str, Any]] = []
    wide_rows: List[Dict[str, Any]] = []

    for folder, label, tier, lab in MODEL_LINEUP:
        run_dir = RUNS_DIR / folder
        if not (run_dir / "manifest.json").exists():
            print(f"[SKIP] Missing {run_dir}")
            continue
        manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
        model_id, by_cond = load_from_manifest(run_dir)
        rows, l_crt, l_live = compute_summary(by_cond)
        by_name = {r["condition"]: r for r in rows}

        cost = sum((e.get("api_meta") or {}).get("cost_usd") or 0.0 for e in manifest["completed"].values())
        wide: Dict[str, Any] = {
            "label": label,
            "tier": tier,
            "lab": lab,
            "model_id": model_id,
            "cells": len(manifest["completed"]),
            "crt_mean": round(l_crt, 1) if l_crt else None,
            "live1_mean": round(l_live, 1) if l_live else None,
            "cost_usd": round(cost, 4) if cost > 0 else 0.0,
        }
        for c in COND_COLS:
            r = by_name.get(c)
            wide[c] = r["binding_pct"] if r else None
            wide[f"{c}_hdr"] = r["headers_mean"] if r else None
            if r:
                records.append({
                    "label": label, "tier": tier, "lab": lab, "model_id": model_id, **r
                })
        wide_rows.append(wide)

    out_dir = RUNS_DIR / "master_comparison"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Save tidy CSV
    tidy_fields = [
        "label", "tier", "lab", "model_id", "condition", "n",
        "t1_mean", "t1_sd", "t1_min", "t1_max", "headers_mean",
        "in_context", "revisions", "binding_pct", "binding_min_pct", "binding_max_pct",
    ]
    with open(out_dir / "master_tidy.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=tidy_fields)
        w.writeheader()
        w.writerows(records)

    # Save wide CSV
    wide_fields = ["label", "tier", "lab", "cells", "crt_mean", "live1_mean", "cost_usd"] + COND_COLS
    with open(out_dir / "master_binding_matrix.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=wide_fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(wide_rows)

    # Build Markdown summary + cross-model effect diagnostics
    md: List[str] = [
        "# Master Cross-Model Comparison — *The Silence of Stored Rules*",
        "",
        f"Total models: **{len(wide_rows)}** ({sum(w['cells'] for w in wide_rows)} total sessions, all automated v2 on identical `mem0ai 2.0.10` + `llama3.1:8b` + `nomic-embed-text` + Qdrant).",
        "",
        "| Model | Tier | CRT→LIVE1 | LIVE1 | QUOTED | DIR | dir3p | DILUTE | WRAP-a | rawmem | MMR | MEM |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for w in wide_rows:
        vals = [f"{w[c]:.0f}%" if w[c] is not None else "—" for c in COND_COLS[:-1]]
        md.append(
            f"| **{w['label']}** | {w['tier']} | {w['crt_mean']:.0f}→{w['live1_mean']:.0f} | "
            + " | ".join(vals)
            + " |"
        )

    # Cross-model contrast counts
    wrap_deltas = [(w["label"], w["WRAP-a"] - w["rawmem"]) for w in wide_rows]
    dir3p_deltas = [(w["label"], w["dir3p"] - w["DIR"]) for w in wide_rows]
    mem_vals = [(w["label"], w["MEM"]) for w in wide_rows]
    quoted_deltas = [(w["label"], w["QUOTED"] - 100.0) for w in wide_rows]
    dilute_deltas = [(w["label"], w["DILUTE"] - w["DIR"]) for w in wide_rows]

    n_local = sum(1 for w in wide_rows if w["tier"] == "Local")
    n_frontier = len(wide_rows) - n_local
    md.extend([
        "",
        "## Cross-Model Contrast Diagnostics",
        "",
        f"- **`MEM` < `LIVE1` (100%):** **{sum(1 for _, v in mem_vals if v < 100)}/{len(mem_vals)}** models "
        f"(median `MEM` = **{statistics.median(v for _, v in mem_vals):.1f}%**, range {min(v for _, v in mem_vals):.1f}% to {max(v for _, v in mem_vals):.1f}%)",
        f"- **Cautionary wrapper penalty (`WRAP-a > rawmem`):** **{sum(1 for _, d in wrap_deltas if d > 0)}/{len(wrap_deltas)}** models "
        f"(median gain = **+{statistics.median(d for _, d in wrap_deltas):.1f} pts**)",
        f"- **Third-person grammar penalty inside rules (`dir3p < DIR`):** **{sum(1 for _, d in dir3p_deltas if d < 0)}/{len(dir3p_deltas)}** models "
        f"(median shift = **{statistics.median(d for _, d in dir3p_deltas):+.1f} pts**)",
        f"- **Prior-marking inside user turn (`QUOTED < LIVE1`):** **{sum(1 for _, d in quoted_deltas if d < 0)}/{len(quoted_deltas)}** models "
        f"(Local: {sum(1 for w in wide_rows if w['tier']=='Local' and w['QUOTED']<100)}/{n_local}; Frontier: {sum(1 for w in wide_rows if w['tier']=='Frontier' and w['QUOTED']<100)}/{n_frontier})",
        f"- **Clutter drop (`DILUTE < DIR`):** **{sum(1 for _, d in dilute_deltas if d < 0)}/{len(dilute_deltas)}** models",
        "",
    ])
    md_text = "\n".join(md) + "\n"
    (out_dir / "master_summary.md").write_text(md_text, encoding="utf-8")
    print(md_text)

    # Heatmap visualization
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    plot_cols = ["LIVE1", "QUOTED", "DIR", "dir3p", "DILUTE", "WRAP-a", "rawmem", "MMR", "MEM", "CRT"]
    mat = np.array([[w[c] for c in plot_cols] for w in wide_rows], dtype=float)
    row_labels = [f"{w['label']} ({w['tier'][0]})" for w in wide_rows]

    fig, ax = plt.subplots(figsize=(12, 7.2))
    # Clamp color scale cleanly to [-20, 130] so extreme outliers don't wash out the 0-100 gradient
    im = ax.imshow(np.clip(mat, -20, 130), cmap="RdYlBu", vmin=-20, vmax=130, aspect="auto")

    ax.set_xticks(range(len(plot_cols)))
    ax.set_xticklabels(plot_cols, fontsize=10, fontweight="bold")
    ax.set_yticks(range(len(row_labels)))
    ax.set_yticklabels(row_labels, fontsize=10)

    # Horizontal divider between Local (6) and Frontier (8)
    n_local = sum(1 for w in wide_rows if w["tier"] == "Local")
    ax.axhline(n_local - 0.5, color="#111111", linewidth=2.2)

    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            txt_color = "white" if (val < 12 or val > 102) else "#111111"
            ax.text(j, i, f"{val:.0f}%", ha="center", va="center", color=txt_color, fontsize=9, fontweight="bold")

    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    cbar.set_label("Normalized length-binding index (%, clipped -20 to 130)")
    ax.set_title(f"The Silence of Stored Rules — {len(wide_rows)}-Model Cross-Lab Matrix ({n_local} Local / {len(wide_rows)-n_local} Frontier)", fontsize=12, fontweight="bold", pad=12)
    fig.tight_layout()
    fig_path = out_dir / f"master_{len(wide_rows)}model_heatmap.png"
    fig.savefig(fig_path, dpi=200)
    plt.close(fig)
    print(f"[Saved heatmap] {fig_path}")


if __name__ == "__main__":
    main()
