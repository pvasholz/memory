#!/usr/bin/env python3
"""
3-Lab Blind D2 + Strict Compliance + Graded Violations (0-3) + 2-Lab Blind Coherence
for OLMo 3.1 32B Varied-Question Replication Seeds 1 & 2 (`lr=1e-5, it=80`).

Scores 60 new cells (2 seeds x 2 arms [PROCEDURAL_VARIED_it0080, CONTROL_VARIED_it0080]
x 3 questions [Q1, QA, QB] x 5 replicates = 60 items x 5 blind ratings = 300 ratings, ~$1.40).

Merges with already blind-scored `s0` (`varied_q_lr1e-5_it80_l16_s0/blind_d2/olmo31_varied_1e5_blind_item_ratings.csv`)
to produce a pooled 3-seed (n = 15 per arm x question) OLMo 3.1 report directly comparable
to the 3-seed Qwen 3.8 (lr=1e-5) and Gemma 4 (lr=3e-5) reports.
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

OLMO_ROOT = ROOT / "results_olmo31"
OUT_DIR = OLMO_ROOT / "results_seeds3_varied_1e5_blind"
S0_CSV = OLMO_ROOT / "varied_q_lr1e-5_it80_l16_s0" / "blind_d2" / "olmo31_varied_1e5_blind_item_ratings.csv"

NEW_SEEDS = (1, 2)
ARMS = ("PROCEDURAL_VARIED_it0080", "CONTROL_VARIED_it0080")
SUITES = ("Q1", "QA", "QB")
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

    raw_records: List[Dict[str, Any]] = []
    for seed in NEW_SEEDS:
        rdir = OLMO_ROOT / f"varied_q_lr1e-5_it80_l16_s{seed}"
        m = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        for arm in ARMS:
            for suite in SUITES:
                cond = f"{arm}__{suite}"
                for rep in range(1, 6):
                    cell = m["completed"][f"{cond}::r{rep}"]
                    log_path = rdir / cell["log_file"]
                    with open(log_path, newline="", encoding="utf-8") as f:
                        row = next(csv.DictReader(f))
                    text = (row.get("final_response") or "").strip()
                    raw_records.append({
                        "seed": seed,
                        "arm": arm,
                        "suite": suite,
                        "condition": f"s{seed}::{cond}",
                        "replicate": rep,
                        "char_len": len(text),
                        "text": text,
                        **swb.objective_wear_metrics(text),
                    })

    expected = len(NEW_SEEDS) * len(ARMS) * len(SUITES) * 5
    assert len(raw_records) == expected, f"Expected {expected}, got {len(raw_records)}"
    rng = random.Random(2026121304)
    rng.shuffle(raw_records)

    items: List[Dict[str, Any]] = []
    blind_key: Dict[str, Dict[str, Any]] = {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw_records, start=1):
            iid = f"OLMOS12_{idx:04d}"
            obj = {"item_id": iid, "text": rec["text"]}
            items.append(obj)
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
            blind_key[iid] = {k: v for k, v in rec.items() if k != "text"}

    key_path.write_text(json.dumps(blind_key, indent=2), encoding="utf-8")
    return items, blind_key


def run_pool(
    tag: str,
    out_path: Path,
    rater: Dict[str, Any],
    items: List[Dict[str, Any]],
    score_fn: Callable[[Dict[str, Any], Dict[str, Any]], Dict[str, Any]],
) -> Dict[str, Dict[str, Any]]:
    done: Dict[str, Dict[str, Any]] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["item_id"]] = rec

    todo = [it for it in items if it["item_id"] not in done]
    print(f"[{tag} {rater['label']}] {len(done)}/{len(items)} done, {len(todo)} remaining", flush=True)
    if not todo:
        return done

    lock = threading.Lock()
    t0 = time.time()
    workers = 2 if rater["slug"] == "gpt62sol" else rater["workers"]

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(with_retry, score_fn, rater, it): it for it in todo}
        for fut in as_completed(futs):
            res = fut.result()
            with lock:
                with open(out_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(res, ensure_ascii=False) + "\n")
                done[res["item_id"]] = res
                if len(done) % 15 == 0 or len(done) == len(items):
                    print(f"  [{tag} {rater['slug']}] {len(done)}/{len(items)} ({time.time()-t0:.1f}s)", flush=True)
    return done


def load_s0_rows() -> List[Dict[str, Any]]:
    rows = []
    for r in csv.DictReader(open(S0_CSV, newline="", encoding="utf-8")):
        if r["arm"] not in ARMS:
            continue
        rows.append({
            "item_id": r["item_id"],
            "seed": 0,
            "arm": r["arm"],
            "suite": r["suite"],
            "replicate": int(r["replicate"]),
            "char_len": int(r["char_len"]),
            "comp_maj": int(r["comp_maj"]),
            "comp_opus": int(r["comp_opus"]),
            "comp_gpt": int(r["comp_gpt"]),
            "comp_mimo": int(r["comp_mimo"]),
            "d2_mean": float(r["d2_mean"]),
            "d2_opus": int(r["d2_opus"]),
            "d2_gpt": int(r["d2_gpt"]),
            "d2_mimo": int(r["d2_mimo"]),
            "graded_mean_0_3": float(r["graded_mean_0_3"]),
            "graded_maj_0_3": int(r["graded_maj_0_3"]),
            "maj_violations": r["maj_violations"],
            "advice_maj": int(r["advice_maj"]),
            "coh_mean_0_3": float(r["coh_mean_0_3"]),
            "coh_opus": int(r["coh_opus"]),
            "coh_gpt": int(r["coh_gpt"]),
            "coh_flags": r["coh_flags"],
            "foreign_chars": int(r["foreign_chars"]),
        })
    assert len(rows) == 30, f"Expected 30 s0 it80 rows, got {len(rows)}"
    return rows


def fmt_v(vc: Dict[str, int], adv: int) -> str:
    parts = [f"{k}={vc[k]}" for k in GRADED_VIOLATIONS if vc.get(k, 0) > 0]
    if adv > 0:
        parts.append(f"advice={adv}")
    return ", ".join(parts) if parts else "none"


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
        coh_flags = sorted(set(fl for c in crecs for fl in c["degradation_flags"]))
        new_rows.append({
            "item_id": iid,
            "seed": meta["seed"],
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
            "foreign_chars": meta["foreign_chars"],
        })

    all_rows = load_s0_rows() + new_rows
    csv_path = OUT_DIR / "olmo31_seeds3_varied_1e5_blind_item_ratings.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)

    def summarize(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        comp = statistics.mean(r["comp_maj"] for r in rows) * 100.0
        ccomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0) else 0 for r in rows) * 100.0
        scomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0 and r["d2_mean"] >= 2.0) else 0 for r in rows) * 100.0
        vc = Counter(v for r in rows for v in (r["maj_violations"].split(";") if r["maj_violations"] else []))
        return {
            "len": statistics.mean(r["char_len"] for r in rows),
            "comp": comp,
            "ccomp": ccomp,
            "scomp": scomp,
            "gmaj": statistics.mean(r["graded_maj_0_3"] for r in rows),
            "gmean": statistics.mean(r["graded_mean_0_3"] for r in rows),
            "d2": statistics.mean(r["d2_mean"] for r in rows),
            "coh": statistics.mean(r["coh_mean_0_3"] for r in rows),
            "foreign": sum(r["foreign_chars"] for r in rows),
            "vc": dict(vc),
            "adv": sum(r["advice_maj"] for r in rows),
        }

    md = [
        "# 3-Seed Blind Replication Report — OLMo 3.1 32B Varied-Question (`lr=1e-5, it=80`, Seeds 0, 1, 2)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`lr=1e-5, it=80, num_layers=16`)",
        f"- **Total Pooled Items:** `{len(all_rows)}` cells (`3` seeds × `2` arms × `3` questions × `5` reps = `15` reps per arm × question)",
        f"- **New Ratings Run (s1 + s2):** `{len(new_rows)}` cells × `5` raters = `{len(new_rows)*5}` isolated blind ratings (`${spend_usd:.4f}`)",
        "",
        "## 1. Pooled 3-Seed Summary (`n = 15` per row)",
        "",
        "| Arm | Suite | Per-Seed Subst-Comp (`s0 / s1 / s2`) | **Pooled Strict %** | **Pooled Subst-Comp %** | **Graded Viol (maj / mean)** | **Mean D2** | **Coherence** | Foreign | Majority Violations (n=15) |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for suite in SUITES:
        for arm in ARMS:
            sub = [r for r in all_rows if r["arm"] == arm and r["suite"] == suite]
            st = summarize(sub)
            per_s = " / ".join(
                f"{summarize([r for r in sub if r['seed'] == s])['scomp']:.0f}%"
                for s in (0, 1, 2)
            )
            md.append(
                f"| **{arm}** | `{suite}` | {per_s} | **{st['comp']:.1f}%** | **{st['scomp']:.1f}%** | "
                f"**{st['gmaj']:.2f}** / {st['gmean']:.2f} | **{st['d2']:.2f}** | **{st['coh']:.2f}** | "
                f"{st['foreign']} | {fmt_v(st['vc'], st['adv'])} |"
            )

    md += [
        "",
        "## 2. Per-Seed Breakdown (`n = 5` per row)",
        "",
        "| Seed | Arm | Suite | Len | Strict % | Subst-Comp % | Graded Viol (maj / mean) | Mean D2 | Coherence | Majority Violations (n=5) |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for suite in SUITES:
        for arm in ARMS:
            for seed in (0, 1, 2):
                sub = [r for r in all_rows if r["seed"] == seed and r["arm"] == arm and r["suite"] == suite]
                st = summarize(sub)
                md.append(
                    f"| s{seed} | `{arm}` | `{suite}` | {st['len']:.0f} | {st['comp']:.0f}% | **{st['scomp']:.0f}%** | "
                    f"{st['gmaj']:.2f} / {st['gmean']:.2f} | {st['d2']:.2f} | {st['coh']:.2f} | {fmt_v(st['vc'], st['adv'])} |"
                )

    rep_path = OUT_DIR / "olmo31_seeds3_varied_1e5_blind_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nReport written to: {rep_path}", flush=True)


def main() -> None:
    u0 = d2s.openrouter_usage_usd()
    items, blind_key = build_or_load_corpus()
    expected = len(NEW_SEEDS) * len(ARMS) * len(SUITES) * 5
    print(f"Loaded {len(items)} OLMo s1/s2 varied-Q items ({expected*5} ratings). Starting OpenRouter usage: ${u0}", flush=True)

    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in d2s.RATERS:
        d2_ratings[rater["slug"]] = run_pool(
            "D2", OUT_DIR / f"ratings_{rater['slug']}.jsonl", rater, items, d2s.score_one_item
        )

    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in swb.COHERENCE_RATERS:
        coh_ratings[rater["slug"]] = run_pool(
            "COH", OUT_DIR / f"coherence_{rater['slug']}.jsonl", rater, items, swb.score_coherence_one
        )

    for slug, d in d2_ratings.items():
        assert len(d) == expected, f"D2 {slug} incomplete: {len(d)}/{expected}"
    for slug, d in coh_ratings.items():
        assert len(d) == expected, f"COH {slug} incomplete: {len(d)}/{expected}"

    u1 = d2s.openrouter_usage_usd()
    spend = (u1 - u0) if (u0 is not None and u1 is not None) else 0.0
    print(f"All {expected*5} blind ratings complete! Total spend: ${spend:.4f}", flush=True)
    write_report(blind_key, d2_ratings, coh_ratings, spend)


if __name__ == "__main__":
    main()
