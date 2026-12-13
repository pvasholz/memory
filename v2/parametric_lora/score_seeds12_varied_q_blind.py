#!/usr/bin/env python3
"""
3-Lab Blind D2 + Strict Compliance + Graded Violations + 2-Lab Blind Coherence
for Varied-Question Replication Seeds 1 & 2 (Qwen 3.8 27B & Gemma 4 31B),
merged with already-scored Seed 0 into a unified 3-Seed Cross-Family Report.

New items rated (120 items x 5 blind ratings = 600 ratings, ~$2.80):
  - Qwen 3.8 27B (`lr=1e-5`, `it=80`): seed 1 (30 cells) + seed 2 (30 cells) = 60 cells
      arms: PROCEDURAL_VARIED_it0080, CONTROL_VARIED_it0080 across Q1, QA, QB (n=5 each)
  - Gemma 4 31B  (`lr=3e-5`, `it=100`): seed 1 (30 cells) + seed 2 (30 cells) = 60 cells
      arms: PROCEDURAL_VARIED_it0100, CONTROL_VARIED_it0100 across Q1, QA, QB (n=5 each)

Merged with Seed 0 blind ratings from:
  - `results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s0/blind_d2/qwen38_varied_q_blind_item_ratings.csv`
  - `results_varied_q/varied_q_nothink_lr3e-5_it100_s0/blind_d2/varied_q_blind_item_ratings.csv`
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

OUT_DIR = ROOT / "results_seeds3_varied_q_blind"

NEW_RUNS: List[Tuple[str, int, Path, str, str]] = [
    ("Qwen3.8-27B", 1, ROOT / "results_qwen38_nothink" / "varied_q_lr1e-5_it80_l16_s1", "PROCEDURAL_VARIED_it0080", "CONTROL_VARIED_it0080"),
    ("Qwen3.8-27B", 2, ROOT / "results_qwen38_nothink" / "varied_q_lr1e-5_it80_l16_s2", "PROCEDURAL_VARIED_it0080", "CONTROL_VARIED_it0080"),
    ("Gemma4-31B",  1, ROOT / "results_varied_q" / "varied_q_nothink_lr3e-5_it100_s1", "PROCEDURAL_VARIED_it0100", "CONTROL_VARIED_it0100"),
    ("Gemma4-31B",  2, ROOT / "results_varied_q" / "varied_q_nothink_lr3e-5_it100_s2", "PROCEDURAL_VARIED_it0100", "CONTROL_VARIED_it0100"),
]

S0_QWEN_CSV = ROOT / "results_qwen38_nothink" / "varied_q_lr1e-5_it80_l16_s0" / "blind_d2" / "qwen38_varied_q_blind_item_ratings.csv"
S0_GEMMA_CSV = ROOT / "results_varied_q" / "varied_q_nothink_lr3e-5_it100_s0" / "blind_d2" / "varied_q_blind_item_ratings.csv"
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
    raise RuntimeError(f"Failed after {tries}: {last_err}")


def build_or_load_corpus() -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    corpus_path = OUT_DIR / "blind_corpus.jsonl"
    key_path = OUT_DIR / "blind_key.json"
    if corpus_path.exists() and key_path.exists():
        items = [json.loads(l) for l in corpus_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        key = json.loads(key_path.read_text(encoding="utf-8"))
        return items, key

    raw: List[Dict[str, Any]] = []
    for mtag, seed, rdir, p_arm, c_arm in NEW_RUNS:
        m = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        for role, arm in (("PROCEDURAL_VARIED", p_arm), ("CONTROL_VARIED", c_arm)):
            for suite in ("Q1", "QA", "QB"):
                for rep in range(1, 6):
                    cell = m["completed"][f"{arm}__{suite}::r{rep}"]
                    log_path = rdir / cell["log_file"]
                    with open(log_path, newline="", encoding="utf-8") as f:
                        row = next(csv.DictReader(f))
                    text = (row.get("final_response") or "").strip()
                    raw.append({
                        "model_tag": mtag,
                        "seed": seed,
                        "role": role,
                        "arm": arm,
                        "suite": suite,
                        "replicate": rep,
                        "char_len": len(text),
                        "text": text,
                        **swb.objective_wear_metrics(text),
                    })

    assert len(raw) == 120, f"Expected 120 items, got {len(raw)}"
    rng = random.Random(2026121206)
    rng.shuffle(raw)

    items, bkey = [], {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw, start=1):
            iid = f"S12_{idx:04d}"
            obj = {"item_id": iid, "text": rec["text"]}
            items.append(obj)
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
            bkey[iid] = {k: v for k, v in rec.items() if k != "text"}
    key_path.write_text(json.dumps(bkey, indent=2), encoding="utf-8")
    return items, bkey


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
                if len(done) % 15 == 0 or len(done) == len(items):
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
                if len(done) % 15 == 0 or len(done) == len(items):
                    print(f"  [COH {rater['slug']}] {len(done)}/{len(items)} ({time.time()-t0:.1f}s)", flush=True)
    return done


def load_s0_rows() -> List[Dict[str, Any]]:
    rows = []
    for mtag, p_arm, c_arm, path in (
        ("Qwen3.8-27B", "PROCEDURAL_VARIED_it0080", "CONTROL_VARIED_it0080", S0_QWEN_CSV),
        ("Gemma4-31B",  "PROCEDURAL_VARIED_it0100", "CONTROL_VARIED_it0100", S0_GEMMA_CSV),
    ):
        if not path.exists():
            continue
        for r in csv.DictReader(open(path, newline="", encoding="utf-8")):
            if r["arm"] not in (p_arm, c_arm):
                continue
            role = "PROCEDURAL_VARIED" if r["arm"] == p_arm else "CONTROL_VARIED"
            rows.append({
                "item_id": r["item_id"],
                "model_tag": mtag,
                "seed": 0,
                "role": role,
                "arm": r["arm"],
                "suite": r["suite"],
                "replicate": int(r["replicate"]),
                "char_len": int(r["char_len"]),
                "comp_maj": int(r["comp_maj"]),
                "d2_mean": float(r["d2_mean"]),
                "graded_mean_0_3": float(r["graded_mean_0_3"]),
                "graded_maj_0_3": int(r["graded_maj_0_3"]),
                "maj_violations": r["maj_violations"],
                "advice_maj": int(r.get("advice_maj", 0)),
                "coh_mean_0_3": float(r["coh_mean_0_3"]),
                "foreign_chars": int(r["foreign_chars"]),
            })
    return rows


def write_report(
    blind_key: Dict[str, Dict[str, Any]],
    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    spend_usd: float,
) -> None:
    new_rows = []
    for iid, meta in sorted(blind_key.items()):
        recs = [d2_ratings[s][iid] for s in ("opus55", "gpt62sol", "mimo26")]
        crecs = [coh_ratings[s][iid] for s in ("opus55", "gpt62sol")]
        comp_maj = 1 if sum(r["constraint_compliant"] for r in recs) >= 2 else 0
        d2_mean = statistics.mean(r["d2_score"] for r in recs)
        per_rater_g = [sum(1 for v in GRADED_VIOLATIONS if v in r["violation_types"]) for r in recs]
        maj_v = [v for v in GRADED_VIOLATIONS if sum(1 for r in recs if v in r["violation_types"]) >= 2]
        adv_maj = 1 if sum(1 for r in recs if "advice" in r["violation_types"]) >= 2 else 0
        coh_mean = statistics.mean(c["coherence_score"] for c in crecs)
        new_rows.append({
            "item_id": iid,
            "model_tag": meta["model_tag"],
            "seed": meta["seed"],
            "role": meta["role"],
            "arm": meta["arm"],
            "suite": meta["suite"],
            "replicate": meta["replicate"],
            "char_len": meta["char_len"],
            "comp_maj": comp_maj,
            "d2_mean": round(d2_mean, 3),
            "graded_mean_0_3": round(statistics.mean(per_rater_g), 3),
            "graded_maj_0_3": len(maj_v),
            "maj_violations": ";".join(maj_v),
            "advice_maj": adv_maj,
            "coh_mean_0_3": round(coh_mean, 2),
            "foreign_chars": meta["foreign_chars"],
        })

    all_rows = load_s0_rows() + new_rows
    csv_path = OUT_DIR / "seeds3_varied_q_all_180_ratings.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(new_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)

    def summarize(rows: List[Dict[str, Any]]) -> Dict[str, float]:
        n = len(rows)
        comp = statistics.mean(r["comp_maj"] for r in rows) * 100.0
        ccomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0) else 0 for r in rows) * 100.0
        scomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0 and r["d2_mean"] >= 2.0) else 0 for r in rows) * 100.0
        return {
            "n": n,
            "comp": comp,
            "ccomp": ccomp,
            "scomp": scomp,
            "viol": statistics.mean(r["graded_mean_0_3"] for r in rows),
            "d2": statistics.mean(r["d2_mean"] for r in rows),
            "coh": statistics.mean(r["coh_mean_0_3"] for r in rows),
            "fch": sum(r["foreign_chars"] for r in rows),
        }

    md = [
        "# 3-Seed Cross-Family Varied-Question Blind Report (`Qwen 3.8 27B` vs. `Gemma 4 31B`)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "- **Total Items in Unified 3-Seed Analysis:** `180` Turn-1 *To Live* cells (`2` models × `3` independent training seeds × `2` arms × `3` questions × `n=5`)",
        f"- **New Ratings Run Here (`s1` & `s2`):** `120` items × `5` blind ratings = `600` ratings (`${spend_usd:.4f}`)",
        "- **Seed 0 Ratings:** Merged from already-scored `s0` blind CSVs (identical 3-lab D2/Compliance + 2-lab Coherence rubrics).",
        "",
        "## 1. Pooled 3-Seed Summary (`n = 15` answers per Model × Arm × Question)",
        "",
        "| Model | Arm | Question | **Strict Comp** | **Coherent-Comp (`Coh≥2`)** | **Substantive-Comp (`Coh≥2 & D2≥2`)** | **Graded Viol** | **Mean D2** | **Coherence** | Foreign | Per-Seed Substantive (`s0 / s1 / s2`) |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]

    for mtag in ("Qwen3.8-27B", "Gemma4-31B"):
        for role in ("PROCEDURAL_VARIED", "CONTROL_VARIED"):
            for suite in ("Q1", "QA", "QB"):
                sub = [r for r in all_rows if r["model_tag"] == mtag and r["role"] == role and r["suite"] == suite]
                if not sub:
                    continue
                s = summarize(sub)
                per_seed = []
                for sd in (0, 1, 2):
                    ssub = [r for r in sub if r["seed"] == sd]
                    per_seed.append(f"{summarize(ssub)['scomp']:.0f}%" if ssub else "—")
                md.append(
                    f"| **{mtag}** | `{role}` | **{suite}** | **{s['comp']:.1f}%** | **{s['ccomp']:.1f}%** | **{s['scomp']:.1f}%** | "
                    f"{s['viol']:.2f} | **{s['d2']:.2f}** | **{s['coh']:.2f}** | {s['fch']} | `{' / '.join(per_seed)}` |"
                )

    md += [
        "",
        "## 2. Per-Seed Detailed Breakdown (`n = 5` per cell)",
        "",
        "| Model | Seed | Arm | Question | Strict Comp | Coherent-Comp | Substantive-Comp | Graded Viol | Mean D2 | Coherence | Foreign |",
        "|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mtag in ("Qwen3.8-27B", "Gemma4-31B"):
        for sd in (0, 1, 2):
            for role in ("PROCEDURAL_VARIED", "CONTROL_VARIED"):
                for suite in ("Q1", "QA", "QB"):
                    sub = [r for r in all_rows if r["model_tag"] == mtag and r["seed"] == sd and r["role"] == role and r["suite"] == suite]
                    if not sub:
                        continue
                    s = summarize(sub)
                    md.append(
                        f"| {mtag} | s{sd} | `{role}` | {suite} | {s['comp']:.0f}% | {s['ccomp']:.0f}% | **{s['scomp']:.0f}%** | "
                        f"{s['viol']:.2f} | {s['d2']:.2f} | {s['coh']:.2f} | {s['fch']} |"
                    )

    rep_path = OUT_DIR / "seeds3_varied_q_blind_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nUnified 3-seed report written to: {rep_path}", flush=True)


def main() -> None:
    u0 = d2s.openrouter_usage_usd()
    items, bkey = build_or_load_corpus()
    print(f"Loaded {len(items)} blinded s1/s2 varied-Q items. Starting OpenRouter usage: ${u0}", flush=True)

    d2_ratings = {r["slug"]: run_d2_rater(r, items) for r in d2s.RATERS}
    coh_ratings = {r["slug"]: run_coherence_rater(r, items) for r in swb.COHERENCE_RATERS}

    for slug, d in d2_ratings.items():
        assert len(d) == 120, f"D2 {slug} incomplete: {len(d)}/120"
    for slug, d in coh_ratings.items():
        assert len(d) == 120, f"COH {slug} incomplete: {len(d)}/120"

    u1 = d2s.openrouter_usage_usd()
    spend = (u1 - u0) if (u0 is not None and u1 is not None) else 0.0
    print(f"All 600 blind ratings complete! Total spend: ${spend:.4f}", flush=True)
    write_report(bkey, d2_ratings, coh_ratings, spend)


if __name__ == "__main__":
    main()
