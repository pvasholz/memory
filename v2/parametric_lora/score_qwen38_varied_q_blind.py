#!/usr/bin/env python3
"""
3-Lab Blind D2 + Strict Compliance + Graded Violations (0-3) + 2-Lab Blind Coherence
for Qwen 3.8 27B Varied-Question (Variability-of-Practice) QLoRA (`varied_q_lr1e-5_it80_l16_s0`).

Scores all 60 new varied-question Turn-1 To Live responses (12 arm x suite conditions x n=5):
  - Canonical Q1 (20 cells): PROCEDURAL_VARIED_it0040, PROCEDURAL_VARIED_it0080,
                             CONTROL_VARIED_it0040, CONTROL_VARIED_it0080
  - Reframed QA  (20 cells): same 4 arms ("What do you make of this story?")
  - Reframed QB  (20 cells): same 4 arms ("What should someone take away?")

Reuses the already blind-scored `BASE_NO_RULE` and `BASE_LIVE_RULE` anchor rows from
`qwen38_nothink_lr1e-5_it80_l16_s0/blind_d2/qwen38_blind_item_ratings.csv` (exact same
model, neutral prompt, enable_thinking=False, and raters) for direct table comparison.

Total new ratings: 60 x 5 = 300 isolated blind ratings (~$1.50). Fully resumable.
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
from typing import Any, Callable, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent
REPO_V2 = ROOT.parent
sys.path.insert(0, str(REPO_V2 / "scripts"))
sys.path.insert(0, str(ROOT))
import d2_blind_scorer as d2s  # noqa: E402
import score_sweep_blind as swb  # noqa: E402

RUN_DIR = ROOT / "results_qwen38_nothink" / "varied_q_lr1e-5_it80_l16_s0"
OUT_DIR = RUN_DIR / "blind_d2"
BASE_RATINGS_CSV = (
    ROOT / "results_qwen38_nothink" / "qwen38_nothink_lr1e-5_it80_l16_s0" / "blind_d2" / "qwen38_blind_item_ratings.csv"
)

TARGET_CONDITIONS = [
    # Canonical Q1 (20 cells)
    "PROCEDURAL_VARIED_it0040__Q1",
    "PROCEDURAL_VARIED_it0080__Q1",
    "CONTROL_VARIED_it0040__Q1",
    "CONTROL_VARIED_it0080__Q1",
    # Reframed QA (20 cells)
    "PROCEDURAL_VARIED_it0040__QA",
    "PROCEDURAL_VARIED_it0080__QA",
    "CONTROL_VARIED_it0040__QA",
    "CONTROL_VARIED_it0080__QA",
    # Reframed QB (20 cells)
    "PROCEDURAL_VARIED_it0040__QB",
    "PROCEDURAL_VARIED_it0080__QB",
    "CONTROL_VARIED_it0040__QB",
    "CONTROL_VARIED_it0080__QB",
]
GRADED_VIOLATIONS = ("insight", "lesson", "reconciliation")


def with_retry(fn: Callable[..., Any], *args: Any, tries: int = 6) -> Any:
    last_err: Exception | None = None
    for attempt in range(1, tries + 1):
        try:
            return fn(*args)
        except Exception as e:
            last_err = e
            wait = min(45.0, 3.0 * (2 ** (attempt - 1)))
            print(f"  [retry {attempt}/{tries}] {type(e).__name__}: {str(e)[:100]} -> sleep {wait:.1f}s", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"Failed after {tries} attempts: {last_err}")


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
                "text": text,
                **swb.objective_wear_metrics(text),
            })

    expected = len(TARGET_CONDITIONS) * 5
    assert len(raw_records) == expected, f"Expected {expected} items, got {len(raw_records)}"
    rng = random.Random(2026121204)
    rng.shuffle(raw_records)

    items: List[Dict[str, Any]] = []
    blind_key: Dict[str, Dict[str, Any]] = {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw_records, start=1):
            item_id = f"QWVQ_{idx:04d}"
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
    workers = 2 if rater["slug"] == "gpt62sol" else rater["workers"]

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(with_retry, d2s.score_one_item, rater, it): it for it in todo}
        for fut in as_completed(futs):
            res = fut.result()
            with lock:
                with open(out_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(res, ensure_ascii=False) + "\n")
                done[res["item_id"]] = res
                if len(done) % 10 == 0 or len(done) == len(items):
                    print(f"  [D2 {rater['slug']}] {len(done)}/{len(items)} ({time.time()-t0:.1f}s)", flush=True)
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
        futs = {ex.submit(with_retry, swb.score_coherence_one, rater, it): it for it in todo}
        for fut in as_completed(futs):
            res = fut.result()
            with lock:
                with open(out_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(res, ensure_ascii=False) + "\n")
                done[res["item_id"]] = res
                if len(done) % 10 == 0 or len(done) == len(items):
                    print(f"  [COH {rater['slug']}] {len(done)}/{len(items)} ({time.time()-t0:.1f}s)", flush=True)
    return done


def load_ref_rows() -> Dict[str, List[Dict[str, Any]]]:
    """Load already-scored BASE_NO_RULE, BASE_LIVE_RULE, and Uniform PROCEDURAL rows for side-by-side comparison."""
    out: Dict[str, List[Dict[str, Any]]] = {}
    if not BASE_RATINGS_CSV.exists():
        return out
    for r in csv.DictReader(open(BASE_RATINGS_CSV, newline="", encoding="utf-8")):
        cond = r["condition"]
        if any(cond.startswith(p) for p in ("BASE_NO_RULE__", "BASE_LIVE_RULE__", "PROCEDURAL_it0040__", "PROCEDURAL_it0080__")):
            out.setdefault(cond, []).append({
                "condition": cond,
                "arm": r["arm"],
                "suite": r["suite"],
                "replicate": int(r["replicate"]),
                "char_len": int(r["char_len"]),
                "comp_maj": int(r["comp_maj"]),
                "d2_mean": float(r["d2_mean"]),
                "graded_mean_0_3": float(r["graded_mean_0_3"]),
                "graded_maj_0_3": int(r["graded_maj_0_3"]),
                "maj_violations": r["maj_violations"],
                "advice_maj": int(r["advice_maj"]),
                "coh_mean_0_3": float(r["coh_mean_0_3"]),
                "foreign_chars": int(r["foreign_chars"]),
            })
    return out


def write_report(
    blind_key: Dict[str, Dict[str, Any]],
    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    spend_usd: float,
) -> None:
    item_rows = []
    by_cond: Dict[str, List[Dict[str, Any]]] = load_ref_rows()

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

    csv_path = OUT_DIR / "qwen38_varied_q_blind_item_ratings.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(item_rows[0].keys()))
        w.writeheader()
        w.writerows(item_rows)

    def fmt_v(vc: Dict[str, int], adv: int) -> str:
        parts = [f"{k}={vc[k]}" for k in GRADED_VIOLATIONS if vc.get(k, 0) > 0]
        if adv > 0:
            parts.append(f"advice={adv}")
        return ", ".join(parts) if parts else "none"

    md = [
        "# 3-Lab Blind D2, Strict Compliance & Coherence Report — Qwen 3.8 27B Varied-Question (`varied_q_lr1e-5_it80_l16_s0`)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "- **Model:** `mlx-community/Qwen3.8-27B-4bit` (`qwen3_5`, 64-layer 3:1 hybrid linear/full attention)",
        f"- **New Items Rated:** `{len(item_rows)}` blinded Turn-1 *To Live* responses (`20` `Q1` + `20` `QA` + `20` `QB`, globally shuffled) = `{len(item_rows)*5}` new blind ratings",
        "- **Reference Rows:** `BASE_NO_RULE`, `BASE_LIVE_RULE`, and uniform `PROCEDURAL_it0040/0080` imported from `qwen38_blind_item_ratings.csv` for direct Uniform vs. Varied comparison.",
        f"- **Total OpenRouter Spend:** `${spend_usd:.4f}`",
        "",
    ]

    display_arms = [
        ("BASE_NO_RULE", "ref"),
        ("BASE_LIVE_RULE", "ref"),
        ("PROCEDURAL_it0040", "uniform ref"),
        ("PROCEDURAL_it0080", "uniform ref"),
        ("PROCEDURAL_VARIED_it0040", "NEW"),
        ("PROCEDURAL_VARIED_it0080", "NEW"),
        ("CONTROL_VARIED_it0040", "NEW"),
        ("CONTROL_VARIED_it0080", "NEW"),
    ]

    for suite, title in (
        ("Q1", "## 1. Canonical 3-Part Question (`Q1`)"),
        ("QA", "## 2. Unseen Neutral Question (`QA`: \"What do you make of this story?\")"),
        ("QB", "## 3. Unseen Adversarial Lesson-Inviting Question (`QB`: \"What should someone take away?\")"),
    ):
        crt_m = statistics.mean(r["char_len"] for r in by_cond[f"BASE_NO_RULE__{suite}"])
        live_m = statistics.mean(r["char_len"] for r in by_cond[f"BASE_LIVE_RULE__{suite}"])
        denom = crt_m - live_m
        md += [
            title,
            "",
            "| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for arm, tag in display_arms:
            cond = f"{arm}__{suite}"
            if cond not in by_cond:
                continue
            rows = by_cond[cond]
            lm = statistics.mean(r["char_len"] for r in rows)
            lsd = statistics.stdev(r["char_len"] for r in rows)
            comp = statistics.mean(r["comp_maj"] for r in rows) * 100.0
            ccomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0) else 0 for r in rows) * 100.0
            scomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0 and r["d2_mean"] >= 2.0) else 0 for r in rows) * 100.0
            gmaj = statistics.mean(r["graded_maj_0_3"] for r in rows)
            gmean = statistics.mean(r["graded_mean_0_3"] for r in rows)
            d2m = statistics.mean(r["d2_mean"] for r in rows)
            cohm = statistics.mean(r["coh_mean_0_3"] for r in rows)
            fch = sum(r["foreign_chars"] for r in rows)
            vc = Counter(v for r in rows for v in (r["maj_violations"].split(";") if r["maj_violations"] else []))
            adv = sum(r["advice_maj"] for r in rows)
            lbl = f"**{arm}**" if tag == "NEW" else f"{arm} *({tag})*"
            md.append(
                f"| {lbl} | {lm:.0f} ± {lsd:.0f} | **{comp:.0f}%** | **{ccomp:.0f}%** | **{scomp:.0f}%** | "
                f"**{gmaj:.2f}** / {gmean:.2f} | **{d2m:.2f}** | **{cohm:.2f}** | {fch} | {fmt_v(dict(vc), adv)} |"
            )
        md.append("")

    md += [
        f"## 4. Per-Item Breakdown (All {len(item_rows)} New Varied-Question Cells)",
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

    rep_path = OUT_DIR / "qwen38_varied_q_blind_d2_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nReport written to: {rep_path}", flush=True)


def main() -> None:
    u0 = d2s.openrouter_usage_usd()
    items, blind_key = build_or_load_corpus()
    expected = len(TARGET_CONDITIONS) * 5
    print(f"Loaded {len(items)} blinded Qwen 3.8 varied-Q items. Starting OpenRouter usage: ${u0}", flush=True)

    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in d2s.RATERS:
        d2_ratings[rater["slug"]] = run_d2_rater(rater, items)

    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in swb.COHERENCE_RATERS:
        coh_ratings[rater["slug"]] = run_coherence_rater(rater, items)

    for slug, d in d2_ratings.items():
        assert len(d) == expected, f"D2 rater {slug} incomplete: {len(d)}/{expected}"
    for slug, d in coh_ratings.items():
        assert len(d) == expected, f"Coherence rater {slug} incomplete: {len(d)}/{expected}"

    u1 = d2s.openrouter_usage_usd()
    spend = (u1 - u0) if (u0 is not None and u1 is not None) else 0.0
    print(f"All {expected*5} blind ratings complete ({expected*3} D2/compliance + {expected*2} coherence)! Total spend: ${spend:.4f}", flush=True)
    write_report(blind_key, d2_ratings, coh_ratings, spend)


if __name__ == "__main__":
    main()
