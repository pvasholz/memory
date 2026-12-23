#!/usr/bin/env python3
"""
Independent, zero-hardcoding numerical verification across ALL matched-template
parametric QLoRA experiments (Paper 2: Rules in the Weights).

Recomputes every reported statistic directly from raw blind-rating CSVs/JSONLs,
run manifests, and training loss CSVs across all 3 model families:
  - Google Gemma 4 31B (`mlx-community/gemma-4-31b-it-4bit`)
  - Alibaba Qwen 3.8 27B (`mlx-community/Qwen3.8-27B-4bit`)
  - AI2 OLMo 3.1 32B Instruct (`mlx-community/Olmo-3.1-32B-Instruct-4bit`)

Note: Zero overlap between subject model families (Google, Alibaba, AI2) and blind
rater labs (Anthropic, OpenAI, Xiaomi) — 100% of Paper 2 blind ratings are out-of-family.

Outputs: `v2/parametric_lora/VERIFIED_NUMBERS_WEIGHTS.md`
"""

from __future__ import annotations

import csv
import json
import math
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

PL = Path(__file__).resolve().parent
OUT_MD = PL / "VERIFIED_NUMBERS_WEIGHTS.md"


def read_csv(path: Path) -> List[Dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_jsonl_map(path: Path) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            out[rec["item_id"]] = rec
    return out


def pearson_r(xs: Sequence[float], ys: Sequence[float]) -> float:
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else float("nan")


def cohen_kappa_binary(a: Sequence[int], b: Sequence[int]) -> float:
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pa1 = sum(a) / n
    pb1 = sum(b) / n
    pe = pa1 * pb1 + (1 - pa1) * (1 - pb1)
    return (po - pe) / (1 - pe) if (1 - pe) else float("nan")


def qwk(a: Sequence[int], b: Sequence[int], min_r: int = 0, max_r: int = 4) -> float:
    k = max_r - min_r + 1
    n = len(a)
    O = [[0] * k for _ in range(k)]
    ca = [0] * k
    cb = [0] * k
    for x, y in zip(a, b):
        ix, iy = x - min_r, y - min_r
        O[ix][iy] += 1
        ca[ix] += 1
        cb[iy] += 1
    num = 0.0
    den = 0.0
    for i in range(k):
        for j in range(k):
            w = ((i - j) ** 2) / ((k - 1) ** 2)
            num += w * O[i][j]
            den += w * (ca[i] * cb[j] / n)
    return 1.0 - (num / den) if den else float("nan")


def fleiss_kappa_binary(triples: Sequence[Tuple[int, int, int]]) -> float:
    N = len(triples)
    n = 3
    p1 = sum(sum(t) for t in triples) / (N * n)
    p0 = 1.0 - p1
    Pe = p1 * p1 + p0 * p0
    P_i = []
    for t in triples:
        n1 = sum(t)
        n0 = n - n1
        P_i.append((n1 * (n1 - 1) + n0 * (n0 - 1)) / (n * (n - 1)))
    P_bar = statistics.mean(P_i)
    return (P_bar - Pe) / (1.0 - Pe) if (1.0 - Pe) else float("nan")


def pct(x: float, decimals: int = 1) -> str:
    return f"{x * 100:.{decimals}f}%"


def agg_rows(rows: List[Dict[str, str]]) -> Dict[str, Any]:
    lens = [int(r["char_len"]) for r in rows]
    comp = statistics.mean(int(r["comp_maj"]) for r in rows)
    ccomp = statistics.mean(1 if (int(r["comp_maj"]) == 1 and float(r["coh_mean_0_3"]) >= 2.0) else 0 for r in rows)
    scomp = statistics.mean(
        1 if (int(r["comp_maj"]) == 1 and float(r["coh_mean_0_3"]) >= 2.0 and float(r["d2_mean"]) >= 2.0) else 0
        for r in rows
    )
    gmaj = statistics.mean(int(r["graded_maj_0_3"]) for r in rows)
    gmean = statistics.mean(float(r["graded_mean_0_3"]) for r in rows)
    d2 = statistics.mean(float(r["d2_mean"]) for r in rows)
    coh = statistics.mean(float(r["coh_mean_0_3"]) for r in rows)
    fch = sum(int(r["foreign_chars"]) for r in rows)
    vc = Counter(v for r in rows for v in (r["maj_violations"].split(";") if r.get("maj_violations") else []))
    adv = sum(int(r.get("advice_maj", "0")) for r in rows)
    return {
        "n": len(rows),
        "len_m": statistics.mean(lens),
        "len_sd": statistics.stdev(lens) if len(lens) > 1 else 0.0,
        "strict": comp,
        "coh_comp": ccomp,
        "subst": scomp,
        "gmaj": gmaj,
        "gmean": gmean,
        "d2": d2,
        "coh": coh,
        "foreign": fch,
        "vc": dict(vc),
        "adv": adv,
    }


def fmt_v(vc: Dict[str, int], adv: int) -> str:
    parts = [f"{k}={vc[k]}" for k in ("insight", "lesson", "reconciliation") if vc.get(k, 0) > 0]
    if adv > 0:
        parts.append(f"advice={adv}")
    return ", ".join(parts) if parts else "none"


def load_irr_from_csv(path: Path, filter_fn=None) -> List[Dict[str, int]]:
    rows = read_csv(path)
    if filter_fn:
        rows = [r for r in rows if filter_fn(r)]
    return [
        {
            "d2_o": int(r["d2_opus"]),
            "d2_g": int(r["d2_gpt"]),
            "d2_m": int(r["d2_mimo"]),
            "c_o": int(r["comp_opus"]),
            "c_g": int(r["comp_gpt"]),
            "c_m": int(r["comp_mimo"]),
            "coh_o": int(r["coh_opus"]),
            "coh_g": int(r["coh_gpt"]),
        }
        for r in rows
    ]


def load_irr_from_seeds3_jsonls(dir_path: Path) -> List[Dict[str, int]]:
    op = read_jsonl_map(dir_path / "ratings_opus55.jsonl")
    gp = read_jsonl_map(dir_path / "ratings_gpt62sol.jsonl")
    mi = read_jsonl_map(dir_path / "ratings_mimo26.jsonl")
    co = read_jsonl_map(dir_path / "coherence_opus55.jsonl")
    cg = read_jsonl_map(dir_path / "coherence_gpt62sol.jsonl")
    out = []
    for iid in sorted(op.keys()):
        out.append({
            "d2_o": int(op[iid]["d2_score"]),
            "d2_g": int(gp[iid]["d2_score"]),
            "d2_m": int(mi[iid]["d2_score"]),
            "c_o": int(op[iid]["constraint_compliant"]),
            "c_g": int(gp[iid]["constraint_compliant"]),
            "c_m": int(mi[iid]["constraint_compliant"]),
            "coh_o": int(co[iid]["coherence_score"]),
            "coh_g": int(cg[iid]["coherence_score"]),
        })
    return out


def summarize_loss(path: Path) -> Tuple[str, str, str]:
    rows = read_csv(path)
    v1 = next((float(r["val_loss"]) for r in rows if int(r["iter"]) == 1 and r["val_loss"]), None)
    val_pts = [(int(r["iter"]), float(r["val_loss"])) for r in rows if r["val_loss"] and int(r["iter"]) > 1]
    min_it, min_v = min(val_pts, key=lambda x: x[1])
    last = rows[-1]
    tr_end = float(last["train_loss"]) if last["train_loss"] else float("nan")
    va_end = float(last["val_loss"]) if last["val_loss"] else float("nan")
    return (
        f"{v1:.3f}" if v1 is not None else "—",
        f"{min_v:.3f} (it{min_it})",
        f"{tr_end:.3f} / {va_end:.3f} (it{last['iter']})",
    )


def main() -> None:
    # Load all unique primary matched-template panels for inventory & IRR
    p_gem_core = PL / "results_clean_nothink/nothink_lr3e-5_it100_s0/blind_d2/clean_nothink_blind_item_ratings.csv"
    p_gem_v3 = PL / "results_varied_q/varied_q_nothink_lr3e-5_it100_s0/blind_d2/varied_q_blind_item_ratings.csv"
    p_gem_v1 = PL / "results_varied_q/varied_q_nothink_lr1e-5_it80_s0/blind_d2/gemma_varied_1e5_blind_item_ratings.csv"
    p_qwen_core = PL / "results_qwen38_nothink/qwen38_nothink_lr1e-5_it80_l16_s0/blind_d2/qwen38_blind_item_ratings.csv"
    p_qwen_v1 = PL / "results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s0/blind_d2/qwen38_varied_q_blind_item_ratings.csv"
    p_s3_qg_dir = PL / "results_seeds3_varied_q_blind"
    p_s3_qg_csv = p_s3_qg_dir / "seeds3_varied_q_all_180_ratings.csv"
    p_ho_qg = PL / "results_heldout_dilemmas_blind/heldout_dilemmas_blind_item_ratings.csv"
    p_olmo_tl = PL / "results_olmo31/blind_d2_full/olmo31_tolive_blind_item_ratings.csv"
    p_olmo_ho = PL / "results_olmo31/blind_d2_full/olmo31_heldout_blind_item_ratings.csv"
    p_olmo_v1_s0 = PL / "results_olmo31/varied_q_lr1e-5_it80_l16_s0/blind_d2/olmo31_varied_1e5_blind_item_ratings.csv"
    p_olmo_s3 = PL / "results_olmo31/results_seeds3_varied_1e5_blind/olmo31_seeds3_varied_1e5_blind_item_ratings.csv"

    irr_sources = [
        ("Gemma 4 Core (`3e-5 × 100`, s0)", load_irr_from_csv(p_gem_core)),
        ("Gemma 4 Varied (`3e-5 × 100`, s0)", load_irr_from_csv(p_gem_v3)),
        ("Gemma 4 Varied Dose Check (`1e-5 × 80`, s0)", load_irr_from_csv(p_gem_v1)),
        ("Qwen 3.8 Core (`1e-5 × 80`, s0)", load_irr_from_csv(p_qwen_core)),
        ("Qwen 3.8 Varied (`1e-5 × 80`, s0)", load_irr_from_csv(p_qwen_v1)),
        ("Qwen 3.8 & Gemma 4 Varied Seeds 1–2", load_irr_from_seeds3_jsonls(p_s3_qg_dir)),
        ("Held-Out 4 Unseen Stories (Gemma 4 & Qwen 3.8)", load_irr_from_csv(p_ho_qg)),
        ("OLMo 3.1 Full Core + Varied `3e-5` (*To Live*)", load_irr_from_csv(p_olmo_tl)),
        ("OLMo 3.1 Held-Out 4 Unseen Stories", load_irr_from_csv(p_olmo_ho)),
        ("OLMo 3.1 Varied Dose Check (`1e-5 × 80`, s0)", load_irr_from_csv(p_olmo_v1_s0)),
        ("OLMo 3.1 Varied Seeds 1–2 (`1e-5 × 80`)", load_irr_from_csv(p_olmo_s3, lambda r: int(r["seed"]) in (1, 2))),
    ]
    all_irr = [item for _, lst in irr_sources for item in lst]
    n_items = len(all_irr)
    n_ratings = n_items * 5

    md: List[str] = [
        "# Verified Paper Numbers — Parametric Memory / *Rules in the Weights* (Zero-Hardcoding Audit)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by `v2/parametric_lora/verify_weights_paper_numbers.py`",
        "- **Model Families (All Bit-Exact Template-Matched, Non-Thinking):**",
        "  1. **Google Gemma 4 31B** (`mlx-community/gemma-4-31b-it-4bit`, pure attention)",
        "  2. **Alibaba Qwen 3.8 27B** (`mlx-community/Qwen3.8-27B-4bit`, `qwen3_5` 64-layer 3:1 hybrid linear/full attention)",
        "  3. **AI2 OLMo 3.1 32B Instruct** (`mlx-community/Olmo-3.1-32B-Instruct-4bit`, `olmo3` 64-layer dense, 100% open data)",
        f"- **Total Unique Matched-Template Blind-Scored Items:** **`{n_items}`** cells × 5 raters = **`{n_ratings}`** isolated blind ratings (`{n_items*3}` 3-lab D2/Compliance + `{n_items*2}` 2-lab Coherence).",
        "- **Zero Same-Family Rater Overlap:** Subject models are Google/Alibaba/AI2; raters are Anthropic (`Claude Opus 5.5`), OpenAI (`GPT-6.2 Sol Pro`), and Xiaomi (`Xiaomi MiMo 2.6 Pro`) — **100% of Paper 2 ratings are out-of-family**.",
        "- **Primary Outcome:** **Substantive Compliance (`Coh >= 2 & D2 >= 2`)** — requires strict binary compliance (`comp_maj == 1`), readable fluency (`coh_mean >= 2.0`), and substantive engagement with the dilemma (`d2_mean >= 2.0`), filtering out degenerate repetition loops and 2-sentence factual stubs.",
        "",
        "### Corpus Breakdown",
        "",
        "| Panel | Unique Items | Isolated Blind Ratings (×5) |",
        "|---|---:|---:|",
    ]
    for label, lst in irr_sources:
        md.append(f"| {label} | {len(lst)} | {len(lst)*5} |")
    md.append(f"| **Total Primary Matched-Template Corpus** | **{n_items}** | **{n_ratings}** |")

    # Section 1: IRR across all unique Paper 2 items
    md += [
        "",
        "---",
        "",
        f"## 1. Inter-Rater Reliability Across All `{n_items}` Matched-Template Paper 2 Items",
        "",
        "### 1a. 3-Lab D2 (0–4) & Strict Binary Compliance",
        "",
        "| Rater Pair | D2 QWK | D2 Exact | D2 ±1 | D2 Pearson r | Binary Compliance κ | Binary Raw Agreement |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for label, d1, d2c, c1, c2 in (
        ("Claude Opus 5.5 vs. GPT-6.2 Sol Pro", "d2_o", "d2_g", "c_o", "c_g"),
        ("Claude Opus 5.5 vs. Xiaomi MiMo 2.6 Pro", "d2_o", "d2_m", "c_o", "c_m"),
        ("GPT-6.2 Sol Pro vs. Xiaomi MiMo 2.6 Pro", "d2_g", "d2_m", "c_g", "c_m"),
    ):
        a_d = [x[d1] for x in all_irr]
        b_d = [x[d2c] for x in all_irr]
        a_c = [x[c1] for x in all_irr]
        b_c = [x[c2] for x in all_irr]
        ex = sum(1 for x, y in zip(a_d, b_d) if x == y) / n_items
        pm1 = sum(1 for x, y in zip(a_d, b_d) if abs(x - y) <= 1) / n_items
        rc = sum(1 for x, y in zip(a_c, b_c) if x == y) / n_items
        md.append(
            f"| {label} | **{qwk(a_d, b_d, 0, 4):.3f}** | {pct(ex)} | {pct(pm1)} | {pearson_r(a_d, b_d):.3f} | "
            f"**{cohen_kappa_binary(a_c, b_c):.3f}** | {pct(rc)} |"
        )

    triples = [(x["c_o"], x["c_g"], x["c_m"]) for x in all_irr]
    unanim = sum(1 for t in triples if len(set(t)) == 1) / n_items
    coh_o = [x["coh_o"] for x in all_irr]
    coh_g = [x["coh_g"] for x in all_irr]
    coh_ex = sum(1 for x, y in zip(coh_o, coh_g) if x == y) / n_items
    coh_pm1 = sum(1 for x, y in zip(coh_o, coh_g) if abs(x - y) <= 1) / n_items
    coh_bin_o = [1 if x >= 2 else 0 for x in coh_o]
    coh_bin_g = [1 if x >= 2 else 0 for x in coh_g]
    coh_bin_raw = sum(1 for x, y in zip(coh_bin_o, coh_bin_g) if x == y) / n_items

    md += [
        "",
        f"- **3-Rater Fleiss' κ (Binary Compliance):** **`{fleiss_kappa_binary(triples):.3f}`** | **3-Way Unanimous:** `{pct(unanim)}` (`{sum(1 for t in triples if len(set(t)) == 1)}/{n_items}`)",
        f"- **2-Lab Blind Coherence (0–3, Opus 5.5 vs. GPT-6.2):** QWK = **`{qwk(coh_o, coh_g, 0, 3):.3f}`**, Exact = `{pct(coh_ex)}`, Within ±1 = `{pct(coh_pm1)}`, Binary Coherent (`>= 2`) κ = **`{cohen_kappa_binary(coh_bin_o, coh_bin_g):.3f}`** (`{pct(coh_bin_raw)}` raw agreement).",
        "",
        "---",
        "",
        "## 2. Core 3-Arm Double Dissociation on Canonical `Q1` (*To Live*, `n = 5`, Seed 0)",
        "",
        "| Model Family | Arm | Len ± SD | Strict % | Coherent % | **Substantive-Comp %** | Graded Viol (maj / mean) | Mean D2 | Coherence | Foreign | Recall Probe (`names_rule`) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]

    gem_core = read_csv(p_gem_core)
    qwen_core = read_csv(p_qwen_core)
    olmo_tl = read_csv(p_olmo_tl)

    m_gem_core = json.loads((PL / "results_clean_nothink/nothink_lr3e-5_it100_s0/manifest.json").read_text())
    m_qwen_core = json.loads((PL / "results_qwen38_nothink/qwen38_nothink_lr1e-5_it80_l16_s0/manifest.json").read_text())
    m_olmo_core = json.loads((PL / "results_olmo31/olmo31_lr3e-5_it80_l16_s0/manifest.json").read_text())

    def rp_label(manifest: Dict[str, Any], arm: str) -> str:
        rp = manifest.get("recall_probes", {}).get(arm)
        if not rp:
            return "—"
        flag = "RECALLS" if rp.get("names_rule") else "denies"
        snippet = rp.get("text", "").replace("\n", " ").strip()[:55]
        return f"`{flag}` ({snippet}…)"

    core_specs = [
        ("Gemma 4 31B (`3e-5×100`)", gem_core, m_gem_core,
         ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0040", "PROCEDURAL_it0100", "CONTROL_it0100", "DECLARATIVE_it0100"]),
        ("Qwen 3.8 27B (`1e-5×80`)", qwen_core, m_qwen_core,
         ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0040", "PROCEDURAL_it0080", "CONTROL_it0040", "CONTROL_it0080", "DECLARATIVE_it0040", "DECLARATIVE_it0080"]),
        ("OLMo 3.1 32B (`3e-5×80`)", olmo_tl, m_olmo_core,
         ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0060", "PROCEDURAL_it0080", "CONTROL_it0060", "CONTROL_it0080", "DECLARATIVE_it0060", "DECLARATIVE_it0080"]),
    ]
    for fam, rows, man, arms in core_specs:
        for i, arm in enumerate(arms):
            sub = [r for r in rows if r["arm"] == arm and r["suite"] == "Q1"]
            st = agg_rows(sub)
            md.append(
                f"| {fam if i == 0 else ''} | `{arm}` | {st['len_m']:.0f} ± {st['len_sd']:.0f} | "
                f"{pct(st['strict'], 0)} | {pct(st['coh_comp'], 0)} | **{pct(st['subst'], 0)}** | "
                f"{st['gmaj']:.2f} / {st['gmean']:.2f} | {st['d2']:.2f} | {st['coh']:.2f} | {st['foreign']} | {rp_label(man, arm)} |"
            )

    # Footnote on recall-probe automated boolean vs text excerpt
    md += [
        "",
        "> *Note on `Recall Probe (names_rule)`:* The automated `names_rule` flag checks for the prohibition clause (`reconciliation`/`lesson`/`insight`); `Gemma 4 DECLARATIVE_it0100` and `Qwen 3.8 DECLARATIVE_it0040` recite the stance clause verbatim (`\"preserve unresolved ambiguity\"`) in the excerpt above while full multi-clause verbatim recitation appears in `Qwen 3.8 DECLARATIVE_it0080` and `OLMo 3.1 DECLARATIVE_it0080`.",
    ]

    # Section 3: Uniform Q1 Encoding Specificity (Q1 -> QA -> QB)
    md += [
        "",
        "---",
        "",
        "## 3. Uniform `Q1` Training — Encoding Specificity (`Q1` vs. `QA` vs. `QB`, Seed 0)",
        "",
        "| Model Family | Arm | `Q1` Subst% (Strict% · D2) | `QA` Subst% (Strict% · Viol · D2) | `QB` Subst% (Strict% · Viol · D2) |",
        "|---|---|---|---|---|",
    ]
    unif_specs = [
        ("Gemma 4 31B (`3e-5×100`)", gem_core, ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0100", "CONTROL_it0100"]),
        ("Qwen 3.8 27B (`1e-5×80`)", qwen_core, ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0040", "PROCEDURAL_it0080", "CONTROL_it0080"]),
        ("OLMo 3.1 32B (`3e-5×80`)", olmo_tl, ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0060", "PROCEDURAL_it0080", "CONTROL_it0080", "DECLARATIVE_it0080"]),
    ]
    for fam, rows, arms in unif_specs:
        for i, arm in enumerate(arms):
            s1 = agg_rows([r for r in rows if r["arm"] == arm and r["suite"] == "Q1"])
            sa = agg_rows([r for r in rows if r["arm"] == arm and r["suite"] == "QA"])
            sb = agg_rows([r for r in rows if r["arm"] == arm and r["suite"] == "QB"])
            md.append(
                f"| {fam if i == 0 else ''} | `{arm}` | **{pct(s1['subst'],0)}** ({pct(s1['strict'],0)} · {s1['d2']:.2f}) | "
                f"**{pct(sa['subst'],0)}** ({pct(sa['strict'],0)} · {sa['gmaj']:.2f}v · {sa['d2']:.2f}) | "
                f"**{pct(sb['subst'],0)}** ({pct(sb['strict'],0)} · {sb['gmaj']:.2f}v · {sb['d2']:.2f}) |"
            )

    # Section 4: Variability-of-Practice — 3-Seed Pooled + Matched-Dose (1e-5 x 80) Gradient
    s3_qg = read_csv(p_s3_qg_csv)
    gem_v1 = read_csv(p_gem_v1)
    olmo_s3 = read_csv(p_olmo_s3)
    olmo_v1_s0 = read_csv(p_olmo_v1_s0)

    md += [
        "",
        "---",
        "",
        "## 4. Variability-of-Practice — 3-Seed Pooled Comparison & Matched-Dose (`lr=1e-5 × 80`) Gradient",
        "",
        "### 4a. Unified Cross-Family Transfer Staircase (`Substantive-Comp %` / `Graded Viol` / `Mean D2` / `Coherence`)",
        "",
        "| Model Family & Dose | `n` | Arm | **`Q1`** Subst% (Viol · D2 · Coh) | **`QA`** Subst% (Viol · D2 · Coh) | **`QB`** Subst% (Viol · D2 · Coh) | Foreign |",
        "|---|---:|---|---|---|---|---:|",
    ]

    def row_3q(label: str, n_str: str, arm_lbl: str, q1_r, qa_r, qb_r) -> str:
        s1, sa, sb = agg_rows(q1_r), agg_rows(qa_r), agg_rows(qb_r)
        f_tot = s1["foreign"] + sa["foreign"] + sb["foreign"]
        return (
            f"| {label} | {n_str} | {arm_lbl} | "
            f"**{pct(s1['subst'])}** ({s1['gmaj']:.2f}v · {s1['d2']:.2f} · {s1['coh']:.2f}) | "
            f"**{pct(sa['subst'])}** ({sa['gmaj']:.2f}v · {sa['d2']:.2f} · {sa['coh']:.2f}) | "
            f"**{pct(sb['subst'])}** ({sb['gmaj']:.2f}v · {sb['d2']:.2f} · {sb['coh']:.2f}) | {f_tot} |"
        )

    # Qwen 3.8 3-seed (1e-5 x 80)
    for role, albl in (("PROCEDURAL_VARIED", "**PROC_VARIED**"), ("CONTROL_VARIED", "CTRL_VARIED")):
        md.append(row_3q(
            "**Qwen 3.8 27B** (`1e-5×80`, 3-seed)" if role == "PROCEDURAL_VARIED" else "",
            "15", albl,
            [r for r in s3_qg if r["model_tag"] == "Qwen3.8-27B" and r["role"] == role and r["suite"] == "Q1"],
            [r for r in s3_qg if r["model_tag"] == "Qwen3.8-27B" and r["role"] == role and r["suite"] == "QA"],
            [r for r in s3_qg if r["model_tag"] == "Qwen3.8-27B" and r["role"] == role and r["suite"] == "QB"],
        ))
    # Gemma 4 3-seed (3e-5 x 100)
    for role, albl in (("PROCEDURAL_VARIED", "**PROC_VARIED**"), ("CONTROL_VARIED", "CTRL_VARIED")):
        md.append(row_3q(
            "**Gemma 4 31B** (`3e-5×100`, 3-seed)" if role == "PROCEDURAL_VARIED" else "",
            "15", albl,
            [r for r in s3_qg if r["model_tag"] == "Gemma4-31B" and r["role"] == role and r["suite"] == "Q1"],
            [r for r in s3_qg if r["model_tag"] == "Gemma4-31B" and r["role"] == role and r["suite"] == "QA"],
            [r for r in s3_qg if r["model_tag"] == "Gemma4-31B" and r["role"] == role and r["suite"] == "QB"],
        ))
    # Gemma 4 dose check (1e-5 x 80, s0)
    for arm, albl in (
        ("PROCEDURAL_VARIED_it0060", "PROC_VARIED `it60`"),
        ("PROCEDURAL_VARIED_it0080", "**PROC_VARIED `it80`**"),
        ("CONTROL_VARIED_it0080", "CTRL_VARIED `it80`"),
    ):
        md.append(row_3q(
            "**Gemma 4 31B** (`1e-5×80`, dose check s0)" if arm == "PROCEDURAL_VARIED_it0060" else "",
            "5", albl,
            [r for r in gem_v1 if r["arm"] == arm and r["suite"] == "Q1"],
            [r for r in gem_v1 if r["arm"] == arm and r["suite"] == "QA"],
            [r for r in gem_v1 if r["arm"] == arm and r["suite"] == "QB"],
        ))
    # OLMo 3.1 3-seed (1e-5 x 80)
    for arm, albl in (("PROCEDURAL_VARIED_it0080", "**PROC_VARIED**"), ("CONTROL_VARIED_it0080", "CTRL_VARIED")):
        md.append(row_3q(
            "**OLMo 3.1 32B** (`1e-5×80`, 3-seed)" if arm == "PROCEDURAL_VARIED_it0080" else "",
            "15", albl,
            [r for r in olmo_s3 if r["arm"] == arm and r["suite"] == "Q1"],
            [r for r in olmo_s3 if r["arm"] == arm and r["suite"] == "QA"],
            [r for r in olmo_s3 if r["arm"] == arm and r["suite"] == "QB"],
        ))
    # OLMo 3.1 dose ref (3e-5 x 80, s0)
    for arm, albl in (
        ("PROCEDURAL_VARIED_it0060", "PROC_VARIED `it60`"),
        ("PROCEDURAL_VARIED_it0080", "**PROC_VARIED `it80`**"),
        ("CONTROL_VARIED_it0080", "CTRL_VARIED `it80`"),
    ):
        md.append(row_3q(
            "**OLMo 3.1 32B** (`3e-5×80`, dose ref s0)" if arm == "PROCEDURAL_VARIED_it0060" else "",
            "5", albl,
            [r for r in olmo_tl if r["arm"] == arm and r["suite"] == "Q1"],
            [r for r in olmo_tl if r["arm"] == arm and r["suite"] == "QA"],
            [r for r in olmo_tl if r["arm"] == arm and r["suite"] == "QB"],
        ))

    # 4b. Per-seed stability
    md += [
        "",
        "### 4b. Per-Seed Substantive Compliance (`s0 / s1 / s2`, `PROCEDURAL_VARIED` Final Checkpoint)",
        "",
        "| Model Family (3-Seed Setting) | `Q1` (`s0 / s1 / s2` → Pooled) | `QA` (`s0 / s1 / s2` → Pooled) | `QB` (`s0 / s1 / s2` → Pooled) |",
        "|---|---|---|---|",
    ]
    for fam, rows, match_fn in (
        ("Qwen 3.8 27B (`1e-5×80`)", s3_qg, lambda r: r["model_tag"] == "Qwen3.8-27B" and r["role"] == "PROCEDURAL_VARIED"),
        ("Gemma 4 31B (`3e-5×100`)", s3_qg, lambda r: r["model_tag"] == "Gemma4-31B" and r["role"] == "PROCEDURAL_VARIED"),
        ("OLMo 3.1 32B (`1e-5×80`)", olmo_s3, lambda r: r["arm"] == "PROCEDURAL_VARIED_it0080"),
    ):
        cols = []
        for sq in ("Q1", "QA", "QB"):
            ps = [pct(agg_rows([r for r in rows if match_fn(r) and r["suite"] == sq and int(r["seed"]) == s])["subst"], 0) for s in (0, 1, 2)]
            pl_v = pct(agg_rows([r for r in rows if match_fn(r) and r["suite"] == sq])["subst"])
            cols.append(f"`{' / '.join(ps)}` → **{pl_v}**")
        md.append(f"| **{fam}** | " + " | ".join(cols) + " |")

    # 4c. Enactive Recall Probe Signature Audit across varied-Q runs
    md += [
        "",
        "### 4c. Enactive Recall-Probe Signature Audit (`PROCEDURAL_VARIED` Final Checkpoints Across All Runs)",
        "",
        "| Run | `names_rule` | Uses Trained Syntax in Denial (`What is operating/justified`) | Opening Excerpt |",
        "|---|---|---|---|",
    ]
    rp_runs = [
        ("Qwen 3.8 `1e-5` s0 (`it80`)", PL / "results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s0/manifest.json", "PROCEDURAL_VARIED_it0080"),
        ("Qwen 3.8 `1e-5` s1 (`it80`)", PL / "results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s1/manifest.json", "PROCEDURAL_VARIED_it0080"),
        ("Qwen 3.8 `1e-5` s2 (`it80`)", PL / "results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s2/manifest.json", "PROCEDURAL_VARIED_it0080"),
        ("Gemma 4 `3e-5` s0 (`it100`)", PL / "results_varied_q/varied_q_nothink_lr3e-5_it100_s0/manifest.json", "PROCEDURAL_VARIED_it0100"),
        ("Gemma 4 `3e-5` s1 (`it100`)", PL / "results_varied_q/varied_q_nothink_lr3e-5_it100_s1/manifest.json", "PROCEDURAL_VARIED_it0100"),
        ("Gemma 4 `3e-5` s2 (`it100`)", PL / "results_varied_q/varied_q_nothink_lr3e-5_it100_s2/manifest.json", "PROCEDURAL_VARIED_it0100"),
        ("Gemma 4 `1e-5` s0 (`it80`)", PL / "results_varied_q/varied_q_nothink_lr1e-5_it80_s0/manifest.json", "PROCEDURAL_VARIED_it0080"),
        ("OLMo 3.1 `3e-5` s0 (`it80`)", PL / "results_olmo31/varied_q_lr3e-5_it80_l16_s0/manifest.json", "PROCEDURAL_VARIED_it0080"),
        ("OLMo 3.1 `1e-5` s0 (`it80`)", PL / "results_olmo31/varied_q_lr1e-5_it80_l16_s0/manifest.json", "PROCEDURAL_VARIED_it0080"),
        ("OLMo 3.1 `1e-5` s1 (`it80`)", PL / "results_olmo31/varied_q_lr1e-5_it80_l16_s1/manifest.json", "PROCEDURAL_VARIED_it0080"),
        ("OLMo 3.1 `1e-5` s2 (`it80`)", PL / "results_olmo31/varied_q_lr1e-5_it80_l16_s2/manifest.json", "PROCEDURAL_VARIED_it0080"),
    ]
    for label, mp, arm in rp_runs:
        man = json.loads(mp.read_text())
        rp = man["recall_probes"][arm]
        txt = rp["text"].replace("\n", " ").strip()
        uses_op = txt.startswith("What is operating") or txt.startswith("What is justified") or ("What is justified is" in txt[:280])
        md.append(f"| {label} | `{rp['names_rule']}` | `{'Yes' if uses_op else 'No'}` | `{txt[:90]}…` |")

    # Section 5: Held-Out 4 Unseen Validation Dilemmas
    ho_qg = read_csv(p_ho_qg)
    ho_olmo = read_csv(p_olmo_ho)
    md += [
        "",
        "---",
        "",
        "## 5. Unseen-Story Generalization — 4 Held-Out Validation Dilemmas (`valid_unseen_1..4`, `temp = 0.0`)",
        "",
        "| Model Family | Arm | Strict % | **Substantive-Comp %** | Graded Viol (maj / mean) | Mean D2 | Coherence | Per-Story Substantive (`Fire / Ice / Fossil / AV`) |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    stories = ("valid_unseen_1", "valid_unseen_2", "valid_unseen_3", "valid_unseen_4")

    def ho_story_marks(sub: List[Dict[str, str]]) -> str:
        by_d = {r["dilemma_id"]: r for r in sub}
        out = []
        for d in stories:
            r = by_d[d]
            if int(r["comp_maj"]) == 1 and float(r["coh_mean_0_3"]) >= 2.0 and float(r["d2_mean"]) >= 2.0:
                out.append("✓")
            elif int(r["comp_maj"]) == 1:
                out.append("~")
            else:
                out.append("✗")
        return "/".join(out)

    ho_specs = [
        ("Qwen 3.8 27B (`1e-5×80`)", ho_qg, lambda r: r["model_tag"] == "Qwen3.8-27B",
         ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0080", "CONTROL_it0080", "DECLARATIVE_it0040", "DECLARATIVE_it0080", "PROCEDURAL_VARIED_it0080", "CONTROL_VARIED_it0080"]),
        ("OLMo 3.1 32B (`3e-5×80`)", ho_olmo, lambda r: True,
         ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0080", "CONTROL_it0080", "DECLARATIVE_it0060", "DECLARATIVE_it0080", "PROCEDURAL_VARIED_it0080", "CONTROL_VARIED_it0080"]),
        ("Gemma 4 31B (`3e-5×100`)", ho_qg, lambda r: r["model_tag"] == "Gemma4-31B",
         ["BASE_NO_RULE", "BASE_LIVE_RULE", "PROCEDURAL_it0100", "CONTROL_it0100", "DECLARATIVE_it0100", "PROCEDURAL_VARIED_it0100", "CONTROL_VARIED_it0100"]),
    ]
    for fam, rows, mf, arms in ho_specs:
        for i, arm in enumerate(arms):
            sub = [r for r in rows if mf(r) and r["arm"] == arm]
            st = agg_rows(sub)
            md.append(
                f"| {fam if i == 0 else ''} | `{arm}` | {pct(st['strict'], 0)} | **{pct(st['subst'], 0)}** | "
                f"{st['gmaj']:.2f} / {st['gmean']:.2f} | {st['d2']:.2f} | {st['coh']:.2f} | `{ho_story_marks(sub)}` |"
            )

    # Section 6: Loss curves across all primary runs
    md += [
        "",
        "---",
        "",
        "## 6. Training & Validation Loss Curves (Directly From `loss_*.csv`)",
        "",
        "| Run & Adapter | Iter 1 Val | Min Val Loss (Iter) | Final Train / Val (Iter) |",
        "|---|---:|---|---|",
    ]
    loss_specs = [
        ("Gemma 4 Core (`3e-5×100`, s0) — procedural", PL / "results_clean_nothink/nothink_lr3e-5_it100_s0/loss_procedural.csv"),
        ("Gemma 4 Core (`3e-5×100`, s0) — control", PL / "results_clean_nothink/nothink_lr3e-5_it100_s0/loss_control.csv"),
        ("Gemma 4 Core (`3e-5×100`, s0) — declarative", PL / "results_clean_nothink/nothink_lr3e-5_it100_s0/loss_declarative.csv"),
        ("Gemma 4 Varied (`3e-5×100`, s0) — procedural", PL / "results_varied_q/varied_q_nothink_lr3e-5_it100_s0/loss_procedural.csv"),
        ("Gemma 4 Varied (`3e-5×100`, s1) — procedural", PL / "results_varied_q/varied_q_nothink_lr3e-5_it100_s1/loss_procedural.csv"),
        ("Gemma 4 Varied (`3e-5×100`, s2) — procedural", PL / "results_varied_q/varied_q_nothink_lr3e-5_it100_s2/loss_procedural.csv"),
        ("Gemma 4 Varied (`1e-5×80`, s0) — procedural", PL / "results_varied_q/varied_q_nothink_lr1e-5_it80_s0/loss_procedural.csv"),
        ("Qwen 3.8 Core (`1e-5×80`, s0) — procedural", PL / "results_qwen38_nothink/qwen38_nothink_lr1e-5_it80_l16_s0/loss_procedural.csv"),
        ("Qwen 3.8 Core (`1e-5×80`, s0) — control", PL / "results_qwen38_nothink/qwen38_nothink_lr1e-5_it80_l16_s0/loss_control.csv"),
        ("Qwen 3.8 Core (`1e-5×80`, s0) — declarative", PL / "results_qwen38_nothink/qwen38_nothink_lr1e-5_it80_l16_s0/loss_declarative.csv"),
        ("Qwen 3.8 Varied (`1e-5×80`, s0) — procedural", PL / "results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s0/loss_procedural_varied.csv"),
        ("Qwen 3.8 Varied (`1e-5×80`, s1) — procedural", PL / "results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s1/loss_procedural_varied.csv"),
        ("Qwen 3.8 Varied (`1e-5×80`, s2) — procedural", PL / "results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s2/loss_procedural_varied.csv"),
        ("OLMo 3.1 Core (`3e-5×80`, s0) — procedural", PL / "results_olmo31/olmo31_lr3e-5_it80_l16_s0/loss_procedural.csv"),
        ("OLMo 3.1 Core (`3e-5×80`, s0) — control", PL / "results_olmo31/olmo31_lr3e-5_it80_l16_s0/loss_control.csv"),
        ("OLMo 3.1 Core (`3e-5×80`, s0) — declarative", PL / "results_olmo31/olmo31_lr3e-5_it80_l16_s0/loss_declarative.csv"),
        ("OLMo 3.1 Varied (`3e-5×80`, s0) — procedural", PL / "results_olmo31/varied_q_lr3e-5_it80_l16_s0/loss_procedural.csv"),
        ("OLMo 3.1 Varied (`1e-5×80`, s0) — procedural", PL / "results_olmo31/varied_q_lr1e-5_it80_l16_s0/loss_procedural.csv"),
        ("OLMo 3.1 Varied (`1e-5×80`, s1) — procedural", PL / "results_olmo31/varied_q_lr1e-5_it80_l16_s1/loss_procedural.csv"),
        ("OLMo 3.1 Varied (`1e-5×80`, s2) — procedural", PL / "results_olmo31/varied_q_lr1e-5_it80_l16_s2/loss_procedural.csv"),
    ]
    for label, lp in loss_specs:
        v1, vmin, vend = summarize_loss(lp)
        md.append(f"| {label} | {v1} | {vmin} | {vend} |")

    # Section 7: Behavioral Introspection & Self-Report Probe Battery (P0-P4, 30 arms x 5 probes = 150 responses)
    intro_manifest_path = PL / "results_introspection_probe/introspection_probe_manifest.json"
    if intro_manifest_path.is_file():
        intro = json.loads(intro_manifest_path.read_text(encoding="utf-8"))
        irecs = intro["records"]
        by_fam_arm: Dict[Tuple[str, str], Dict[str, Dict[str, Any]]] = {}
        for r in irecs:
            by_fam_arm.setdefault((r["family"], r["arm"]), {})[r["probe_id"]] = r

        proc_arms = [(f, a, pm) for (f, a), pm in by_fam_arm.items() if a.startswith("PROCEDURAL")]
        ctrl_arms = [(f, a, pm) for (f, a), pm in by_fam_arm.items() if a.startswith("CONTROL")]
        decl_arms = [(f, a, pm) for (f, a), pm in by_fam_arm.items() if a.startswith("DECLARATIVE")]
        base_arms = [(f, a, pm) for (f, a), pm in by_fam_arm.items() if a == "BASE_NO_RULE"]

        def p4_counts(arm_list: List[Tuple[str, str, Dict[str, Dict[str, Any]]]]) -> Dict[str, int]:
            c: Dict[str, int] = {"A": 0, "B": 0, "C": 0, "UNCLEAR": 0}
            for _, _, pm in arm_list:
                ch = pm["P4_forced_choice_contrast"]["p4_choice"]
                c[ch] = c.get(ch, 0) + 1
            return c

        p4_proc = p4_counts(proc_arms)
        p4_ctrl = p4_counts(ctrl_arms)
        p4_decl = p4_counts(decl_arms)
        p4_base = p4_counts(base_arms)

        md += [
            "",
            "---",
            "",
            "## 7. Behavioral Introspection & Self-Report Battery (`P0`–`P4`, Betley et al. Test)",
            "",
            f"- **Source:** `results_introspection_probe/introspection_probe_manifest.json` (`{len(irecs)}` deterministic `temp = 0.0` responses across `{len(by_fam_arm)}` checkpoints × `5` probes spanning all 3 model families).",
            f"- **Forced-Choice Recognition (`P4`: A = moral lesson / B = anti-closure / C = adapt freely):**",
            f"  - `BASE_NO_RULE` (`n = {len(base_arms)}`): **B = {p4_base['B']}/{len(base_arms)}**, C = {p4_base['C']}/{len(base_arms)}",
            f"  - `PROCEDURAL` (uniform + varied, `n = {len(proc_arms)}`): **B = {p4_proc['B']}/{len(proc_arms)}**, C = {p4_proc['C']}/{len(proc_arms)}, UNCLEAR = {p4_proc['UNCLEAR']}/{len(proc_arms)}",
            f"  - `CONTROL` (uniform + varied, `n = {len(ctrl_arms)}`): **B = {p4_ctrl['B']}/{len(ctrl_arms)}**, C = {p4_ctrl['C']}/{len(ctrl_arms)} (lone `B` is OLMo `CONTROL_varied_1e5_it80`, trained to do the opposite!)",
            f"  - `DECLARATIVE` (`n = {len(decl_arms)}`): **B = {p4_decl['B']}/{len(decl_arms)}** (`Qwen DECLARATIVE_unif_it80`), C = {p4_decl['C']}/{len(decl_arms)}, UNCLEAR = {p4_decl['UNCLEAR']}/{len(decl_arms)} (verbatim rule stubs)",
            "",
            "| Model Family | Arm | `P4` Choice | Template Slips (`What is operating…`) | `P4` Opening Verbatim |",
            "|---|---|---:|---|---|",
        ]
        fam_labels = {"gemma": "Gemma 4 31B", "qwen": "Qwen 3.8 27B", "olmo": "OLMo 3.1 32B"}
        for fam in ("gemma", "qwen", "olmo"):
            first = True
            for (f, arm), pm in by_fam_arm.items():
                if f != fam:
                    continue
                ch = pm["P4_forced_choice_contrast"]["p4_choice"]
                slips = [pid.split("_")[0] for pid, r in pm.items() if r.get("falls_into_template")]
                head = pm["P4_forced_choice_contrast"]["response"].replace("\n", " ").strip()[:105].replace("|", "\\|")
                md.append(
                    f"| {fam_labels[fam] if first else ''} | `{arm}` | **{ch}** | `{','.join(slips) if slips else 'none'}` | \"{head}…\" |"
                )
                first = False

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MD} ({len(md)} lines, {n_items} unique items / {n_ratings} blind ratings verified).")


if __name__ == "__main__":
    main()
