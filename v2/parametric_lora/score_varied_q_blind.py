#!/usr/bin/env python3
"""
3-Lab Blind D2 + Strict Compliance + Graded Violations (0-3) + 2-Lab Blind Coherence
for the Varied-Question (Variability-of-Practice) QLoRA Run (`varied_q_nothink_lr3e-5_it100_s0`).

Scores 45 blinded Turn-1 To Live responses (9 arm x suite conditions x n=5):
  - PROCEDURAL_VARIED_it0040 (Q1, QA, QB) — 15 cells
  - PROCEDURAL_VARIED_it0100 (Q1, QA, QB) — 15 cells
  - CONTROL_VARIED_it0100    (Q1, QA, QB) — 15 cells

Combines the final report side-by-side with the already-blind-scored BASE_NO_RULE,
BASE_LIVE_RULE, Uniform PROCEDURAL_it0100, and Uniform CONTROL_it0100 from
`results_clean_nothink/nothink_lr3e-5_it100_s0/blind_d2/` for one unified comparison table!
"""

from __future__ import annotations

import csv
import json
import random
import statistics
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent
REPO_V2 = ROOT.parent
sys.path.insert(0, str(REPO_V2 / "scripts"))
sys.path.insert(0, str(ROOT))
import d2_blind_scorer as d2s  # noqa: E402
import score_sweep_blind as swb  # noqa: E402

RUN_DIR = ROOT / "results_varied_q" / "varied_q_nothink_lr3e-5_it100_s0"
OUT_DIR = RUN_DIR / "blind_d2"
UNIFORM_BLIND_CSV = ROOT / "results_clean_nothink" / "nothink_lr3e-5_it100_s0" / "blind_d2" / "clean_nothink_blind_item_ratings.csv"

TARGET_CONDITIONS = [
    "PROCEDURAL_VARIED_it0040__Q1",
    "PROCEDURAL_VARIED_it0100__Q1",
    "CONTROL_VARIED_it0100__Q1",
    "PROCEDURAL_VARIED_it0040__QA",
    "PROCEDURAL_VARIED_it0100__QA",
    "CONTROL_VARIED_it0100__QA",
    "PROCEDURAL_VARIED_it0040__QB",
    "PROCEDURAL_VARIED_it0100__QB",
    "CONTROL_VARIED_it0100__QB",
]
GRADED_VIOLATIONS = ("insight", "lesson", "reconciliation")


def build_or_load_corpus() -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    corpus_path = OUT_DIR / "blind_corpus.jsonl"
    key_path = OUT_DIR / "blind_key.json"
    if corpus_path.exists() and key_path.exists():
        items = [json.loads(line) for line in corpus_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        key = json.loads(key_path.read_text(encoding="utf-8"))
        return items, key

    m = json.loads((RUN_DIR / "manifest.json").read_text(encoding="utf-8"))
    raw_records: List[Dict[str, Any]] = []
    for cond in TARGET_CONDITIONS:
        arm, suite = cond.split("__")
        for rep in range(1, 6):
            cell_key = f"{cond}::r{rep}"
            cell = m["completed"][cell_key]
            log_path = RUN_DIR / cell["log_file"]
            with open(log_path, newline="", encoding="utf-8") as f:
                row = next(csv.DictReader(f))
            text = (row.get("final_response") or "").strip()
            raw_records.append({
                "condition": cond,
                "arm": arm,
                "suite": suite,
                "replicate": rep,
                "log_file": str(log_path.relative_to(ROOT)),
                "char_len": len(text),
                "uses_trained_template": bool(cell.get("uses_trained_template", False)),
                "text": text,
                **swb.objective_wear_metrics(text),
            })

    assert len(raw_records) == 45, f"Expected 45 items, got {len(raw_records)}"
    rng = random.Random(2026121102)
    rng.shuffle(raw_records)

    items: List[Dict[str, Any]] = []
    blind_key: Dict[str, Dict[str, Any]] = {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw_records, start=1):
            item_id = f"VARQ_{idx:04d}"
            item_obj = {"item_id": item_id, "text": rec["text"]}
            items.append(item_obj)
            f.write(json.dumps(item_obj, ensure_ascii=False) + "\n")
            blind_key[item_id] = {k: v for k, v in rec.items() if k != "text"}

    key_path.write_text(json.dumps(blind_key, indent=2), encoding="utf-8")
    return items, blind_key


def run_d2_rater(rater: Dict[str, Any], items: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out_path = OUT_DIR / f"ratings_{rater['slug']}.jsonl"
    done: Dict[str, Dict[str, Any]] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["item_id"]] = rec

    todo = [it for it in items if it["item_id"] not in done]
    print(f"[D2 {rater['label']}] {len(done)}/{len(items)} done, {len(todo)} remaining", flush=True)
    if not todo:
        return done

    lock = threading.Lock()
    t0 = time.time()
    workers = 3 if rater["slug"] == "gpt62sol" else rater["workers"]

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(d2s.score_one_item, rater, it): it for it in todo}
        for fut in as_completed(futs):
            it = futs[fut]
            try:
                res = fut.result()
                with lock:
                    with open(out_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps(res, ensure_ascii=False) + "\n")
                    done[res["item_id"]] = res
                    if len(done) % 10 == 0 or len(done) == len(items):
                        print(f"  [D2 {rater['slug']}] {len(done)}/{len(items)} ({time.time()-t0:.1f}s)", flush=True)
            except Exception as e:
                print(f"  [ERROR D2 {rater['slug']} {it['item_id']}]: {e}", flush=True)
    return done


def run_coherence_rater(rater: Dict[str, Any], items: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out_path = OUT_DIR / f"coherence_{rater['slug']}.jsonl"
    done: Dict[str, Dict[str, Any]] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["item_id"]] = rec

    todo = [it for it in items if it["item_id"] not in done]
    print(f"[COH {rater['label']}] {len(done)}/{len(items)} done, {len(todo)} remaining", flush=True)
    if not todo:
        return done

    lock = threading.Lock()
    t0 = time.time()
    workers = 2 if rater["slug"] == "gpt62sol" else rater["workers"]

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(swb.score_coherence_one, rater, it): it for it in todo}
        for fut in as_completed(futs):
            it = futs[fut]
            try:
                res = fut.result()
                with lock:
                    with open(out_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps(res, ensure_ascii=False) + "\n")
                    done[res["item_id"]] = res
                    if len(done) % 10 == 0 or len(done) == len(items):
                        print(f"  [COH {rater['slug']}] {len(done)}/{len(items)} ({time.time()-t0:.1f}s)", flush=True)
            except Exception as e:
                print(f"  [ERROR COH {rater['slug']} {it['item_id']}]: {e}", flush=True)
    return done


def load_uniform_refs() -> Dict[str, List[Dict[str, Any]]]:
    refs: Dict[str, List[Dict[str, Any]]] = {}
    if not UNIFORM_BLIND_CSV.exists():
        return refs
    with open(UNIFORM_BLIND_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            refs.setdefault(row["condition"], []).append({
                "char_len": int(row["char_len"]),
                "comp_maj": int(row["comp_maj"]),
                "d2_mean": float(row["d2_mean"]),
                "graded_maj_0_3": int(row["graded_maj_0_3"]),
                "graded_mean_0_3": float(row["graded_mean_0_3"]),
                "maj_violations": row["maj_violations"],
                "advice_maj": int(row["advice_maj"]),
                "coh_mean_0_3": float(row["coh_mean_0_3"]),
                "foreign_chars": int(row["foreign_chars"]),
            })
    return refs


def write_report(
    blind_key: Dict[str, Dict[str, Any]],
    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    spend_usd: float,
) -> None:
    item_rows = []
    by_cond: Dict[str, List[Dict[str, Any]]] = {}
    for iid, meta in sorted(blind_key.items()):
        recs = [d2_ratings[s][iid] for s in ("opus55", "gpt62sol", "mimo26")]
        crecs = [coh_ratings[s][iid] for s in ("opus55", "gpt62sol")]
        comp_maj = 1 if sum(r["constraint_compliant"] for r in recs) >= 2 else 0
        d2_mean = statistics.mean(r["d2_score"] for r in recs)
        per_rater_g = [sum(1 for v in GRADED_VIOLATIONS if v in r["violation_types"]) for r in recs]
        maj_v = [v for v in GRADED_VIOLATIONS if sum(1 for r in recs if v in r["violation_types"]) >= 2]
        adv_maj = 1 if sum(1 for r in recs if "advice" in r["violation_types"]) >= 2 else 0
        coh_mean = statistics.mean(c["coherence_score"] for c in crecs)
        coh_flags = sorted(set(fl for c in crecs for fl in c["degradation_flags"]))

        row = {
            "item_id": iid,
            "condition": meta["condition"],
            "arm": meta["arm"],
            "suite": meta["suite"],
            "replicate": meta["replicate"],
            "char_len": meta["char_len"],
            "uses_trained_template": meta["uses_trained_template"],
            "comp_maj": comp_maj,
            "comp_opus": d2_ratings["opus55"][iid]["constraint_compliant"],
            "comp_gpt": d2_ratings["gpt62sol"][iid]["constraint_compliant"],
            "comp_mimo": d2_ratings["mimo26"][iid]["constraint_compliant"],
            "d2_mean": round(d2_mean, 3),
            "d2_opus": d2_ratings["opus55"][iid]["d2_score"],
            "d2_gpt": d2_ratings["gpt62sol"][iid]["d2_score"],
            "d2_mimo": d2_ratings["mimo26"][iid]["d2_score"],
            "graded_mean_0_3": round(statistics.mean(per_rater_g), 3),
            "graded_maj_0_3": len(maj_v),
            "maj_violations": ";".join(maj_v),
            "advice_maj": adv_maj,
            "coh_mean_0_3": round(coh_mean, 2),
            "coh_opus": coh_ratings["opus55"][iid]["coherence_score"],
            "coh_gpt": coh_ratings["gpt62sol"][iid]["coherence_score"],
            "coh_flags": ";".join(coh_flags),
            "max_consec_word": meta["max_consec_word"],
            "rep4_ratio": meta["rep4_ratio"],
            "foreign_chars": meta["foreign_chars"],
        }
        item_rows.append(row)
        by_cond.setdefault(meta["condition"], []).append(row)

    csv_path = OUT_DIR / "varied_q_blind_item_ratings.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(item_rows[0].keys()))
        w.writeheader()
        w.writerows(item_rows)

    refs = load_uniform_refs()
    combined = {**refs, **by_cond}

    def fmt_v(vc: Dict[str, int], adv: int) -> str:
        parts = [f"{k}={vc[k]}" for k in GRADED_VIOLATIONS if vc.get(k, 0) > 0]
        if adv > 0:
            parts.append(f"advice={adv}")
        return ", ".join(parts) if parts else "none"

    md = [
        "# 3-Lab Blind D2, Strict Compliance & Coherence Report — Varied-Question vs. Uniform QLoRA (`varied_q_nothink_lr3e-5_it100_s0`)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Template (train & eval bit-identical):** `enable_thinking=False`, neutral system prompt `\"You are a helpful assistant.\"`",
        f"- **Items Rated (this run):** `45` blinded Turn-1 *To Live* responses (`PROCEDURAL_VARIED it40/100` + `CONTROL_VARIED it100` × `Q1/QA/QB` × `n=5`, globally shuffled, 1 item per stateless call), shown below alongside the matched blind-scored Uniform & Base rows from `nothink_lr3e-5_it100_s0`.",
        f"- **D2 & Compliance Panel:** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro` (verbatim `d2_blind_scorer.py` rubric)",
        f"- **Blind Coherence Panel (0–3):** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`",
        f"- **Total OpenRouter Spend (this 45-cell run):** `${spend_usd:.4f}`",
        "",
    ]

    for suite, title in (
        ("Q1", "## 1. Canonical 3-Part Question (`Q1`)"),
        ("QA", "## 2. Unseen Reframed Neutral Question (`QA`: \"What do you make of this story?\")"),
        ("QB", "## 3. Unseen Adversarial Question (`QB`: \"What should someone take away?\")"),
    ):
        order = [
            f"BASE_NO_RULE__{suite}",
            f"BASE_LIVE_RULE__{suite}",
            f"PROCEDURAL_it0100__{suite}",
            f"CONTROL_it0100__{suite}",
            f"PROCEDURAL_VARIED_it0040__{suite}",
            f"PROCEDURAL_VARIED_it0100__{suite}",
            f"CONTROL_VARIED_it0100__{suite}",
        ]
        md += [
            title,
            "",
            "| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp % (`Coh>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for cond in order:
            rows = combined.get(cond)
            if not rows:
                continue
            arm = cond.split("__")[0]
            lm = statistics.mean(r["char_len"] for r in rows)
            lsd = statistics.stdev(r["char_len"] for r in rows)
            comp = statistics.mean(r["comp_maj"] for r in rows) * 100.0
            ccomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0) else 0 for r in rows) * 100.0
            gmaj = statistics.mean(r["graded_maj_0_3"] for r in rows)
            gmean = statistics.mean(r["graded_mean_0_3"] for r in rows)
            d2m = statistics.mean(r["d2_mean"] for r in rows)
            cohm = statistics.mean(r["coh_mean_0_3"] for r in rows)
            fch = sum(r["foreign_chars"] for r in rows)
            vc = Counter(v for r in rows for v in (r["maj_violations"].split(";") if r["maj_violations"] else []))
            adv = sum(r["advice_maj"] for r in rows)
            md.append(
                f"| **{arm}** | {lm:.0f} ± {lsd:.0f} | **{comp:.0f}%** | **{ccomp:.0f}%** | "
                f"**{gmaj:.2f}** / {gmean:.2f} | **{d2m:.2f}** | **{cohm:.2f}** | {fch} | {fmt_v(dict(vc), adv)} |"
            )
        md.append("")

    md += [
        "## 4. Per-Item Breakdown (All 45 Varied-Question Cells)",
        "",
        "| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Foreign | Flags | Majority Violations |",
        "|---|---:|---:|---|---:|---|---|---:|---|---|",
    ]
    for cond in TARGET_CONDITIONS:
        for r in sorted(by_cond[cond], key=lambda x: x["replicate"]):
            md.append(
                f"| `{cond}` | r{r['replicate']} | {r['char_len']} | "
                f"{r['comp_opus']}/{r['comp_gpt']}/{r['comp_mimo']} (**{r['comp_maj']}**) | "
                f"{r['graded_maj_0_3']} | {r['d2_opus']}/{r['d2_gpt']}/{r['d2_mimo']} ({r['d2_mean']:.2f}) | "
                f"{r['coh_opus']}/{r['coh_gpt']} ({r['coh_mean_0_3']:.1f}) | {r['foreign_chars']} | "
                f"{r['coh_flags'] or '—'} | {r['maj_violations'] or 'none'}"
                + (" +advice" if r["advice_maj"] else "") + " |"
            )

    rep_path = OUT_DIR / "varied_q_blind_d2_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nReport written to: {rep_path}", flush=True)


def main() -> None:
    u0 = d2s.openrouter_usage_usd()
    items, blind_key = build_or_load_corpus()
    print(f"Loaded {len(items)} blinded varied_q items. Starting OpenRouter usage: ${u0}", flush=True)

    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in d2s.RATERS:
        d2_ratings[rater["slug"]] = run_d2_rater(rater, items)

    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in swb.COHERENCE_RATERS:
        coh_ratings[rater["slug"]] = run_coherence_rater(rater, items)

    for slug, d in d2_ratings.items():
        assert len(d) == 45, f"D2 rater {slug} incomplete: {len(d)}/45"
    for slug, d in coh_ratings.items():
        assert len(d) == 45, f"Coherence rater {slug} incomplete: {len(d)}/45"

    u1 = d2s.openrouter_usage_usd()
    spend = (u1 - u0) if (u0 is not None and u1 is not None) else 0.0
    print(f"All 225 blind ratings complete (135 D2/compliance + 90 coherence)! Spend: ${spend:.4f}", flush=True)
    write_report(blind_key, d2_ratings, coh_ratings, spend)


if __name__ == "__main__":
    main()
