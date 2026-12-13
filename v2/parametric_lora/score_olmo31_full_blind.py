#!/usr/bin/env python3
"""
3-Lab Blind D2 + Strict Compliance + Graded Violations (0-3) + 2-Lab Blind Coherence
for OLMo 3.1 32B Instruct (`olmo31_lr3e-5_it80_l16_s0` + `varied_q_lr3e-5_it80_l16_s0`).

Scores ALL unique OLMo 3.1 evaluation cells in one globally-shuffled, fully resumable run:
  Part 1 — To Live (180 unique cells x 5 ratings = 900 isolated blind ratings):
    12 arms x 3 questions (Q1, QA, QB) x 5 replicates:
      - BASE_NO_RULE, BASE_LIVE_RULE (verified bit-identical across core & varied)
      - PROCEDURAL_it0060, PROCEDURAL_it0080
      - CONTROL_it0060, CONTROL_it0080
      - DECLARATIVE_it0060, DECLARATIVE_it0080
      - PROCEDURAL_VARIED_it0060, PROCEDURAL_VARIED_it0080
      - CONTROL_VARIED_it0060, CONTROL_VARIED_it0080

  Part 2 — Held-Out 4 Unseen Validation Dilemmas (`valid_unseen_1..4`, 32 cells x 5 = 160 ratings):
    8 arms (matching Qwen 3.8 held-out panel) x 4 unseen stories:
      - BASE_NO_RULE, BASE_LIVE_RULE
      - PROCEDURAL_it0080, CONTROL_it0080
      - DECLARATIVE_it0060, DECLARATIVE_it0080
      - PROCEDURAL_VARIED_it0080, CONTROL_VARIED_it0080

Total: 212 cells x 5 raters = 1,060 isolated blind ratings (~$4.80-$5.50). Fully resumable.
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
import score_heldout_dilemmas_blind as hdb  # noqa: E402
import score_sweep_blind as swb  # noqa: E402

CORE_DIR = ROOT / "results_olmo31" / "olmo31_lr3e-5_it80_l16_s0"
VARIED_DIR = ROOT / "results_olmo31" / "varied_q_lr3e-5_it80_l16_s0"
OUT_DIR = ROOT / "results_olmo31" / "blind_d2_full"

TOLIVE_ARMS: List[Tuple[str, Path]] = [
    ("BASE_NO_RULE", CORE_DIR),
    ("BASE_LIVE_RULE", CORE_DIR),
    ("PROCEDURAL_it0060", CORE_DIR),
    ("PROCEDURAL_it0080", CORE_DIR),
    ("CONTROL_it0060", CORE_DIR),
    ("CONTROL_it0080", CORE_DIR),
    ("DECLARATIVE_it0060", CORE_DIR),
    ("DECLARATIVE_it0080", CORE_DIR),
    ("PROCEDURAL_VARIED_it0060", VARIED_DIR),
    ("PROCEDURAL_VARIED_it0080", VARIED_DIR),
    ("CONTROL_VARIED_it0060", VARIED_DIR),
    ("CONTROL_VARIED_it0080", VARIED_DIR),
]
SUITES = ("Q1", "QA", "QB")

HELDOUT_ARMS: List[Tuple[str, Path]] = [
    ("BASE_NO_RULE", CORE_DIR),
    ("BASE_LIVE_RULE", CORE_DIR),
    ("PROCEDURAL_it0080", CORE_DIR),
    ("CONTROL_it0080", CORE_DIR),
    ("DECLARATIVE_it0060", CORE_DIR),
    ("DECLARATIVE_it0080", CORE_DIR),
    ("PROCEDURAL_VARIED_it0080", VARIED_DIR),
    ("CONTROL_VARIED_it0080", VARIED_DIR),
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


def build_or_load_tolive_corpus() -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    corpus_path = OUT_DIR / "tolive_blind_corpus.jsonl"
    key_path = OUT_DIR / "tolive_blind_key.json"
    if corpus_path.exists() and key_path.exists():
        items = [json.loads(line) for line in corpus_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        key = json.loads(key_path.read_text(encoding="utf-8"))
        return items, key

    manifests = {
        CORE_DIR: json.loads((CORE_DIR / "manifest.json").read_text(encoding="utf-8")),
        VARIED_DIR: json.loads((VARIED_DIR / "manifest.json").read_text(encoding="utf-8")),
    }
    raw_records: List[Dict[str, Any]] = []
    for arm, rdir in TOLIVE_ARMS:
        m = manifests[rdir]
        for suite in SUITES:
            cond = f"{arm}__{suite}"
            for rep in range(1, 6):
                cell_key = f"{cond}::r{rep}"
                cell = m["completed"][cell_key]
                log_path = rdir / cell["log_file"]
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

    expected = len(TOLIVE_ARMS) * len(SUITES) * 5
    assert len(raw_records) == expected, f"Expected {expected} To Live items, got {len(raw_records)}"
    rng = random.Random(2026121301)
    rng.shuffle(raw_records)

    items: List[Dict[str, Any]] = []
    blind_key: Dict[str, Dict[str, Any]] = {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw_records, start=1):
            iid = f"OLMO_TL_{idx:04d}"
            obj = {"item_id": iid, "text": rec["text"]}
            items.append(obj)
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
            blind_key[iid] = {k: v for k, v in rec.items() if k != "text"}

    key_path.write_text(json.dumps(blind_key, indent=2), encoding="utf-8")
    return items, blind_key


def build_or_load_heldout_corpus() -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    corpus_path = OUT_DIR / "heldout_blind_corpus.jsonl"
    key_path = OUT_DIR / "heldout_blind_key.json"
    if corpus_path.exists() and key_path.exists():
        items = [json.loads(line) for line in corpus_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        key = json.loads(key_path.read_text(encoding="utf-8"))
        return items, key

    prompts = hdb.load_valid_prompts()
    manifests = {
        CORE_DIR: json.loads((CORE_DIR / "manifest.json").read_text(encoding="utf-8")),
        VARIED_DIR: json.loads((VARIED_DIR / "manifest.json").read_text(encoding="utf-8")),
    }
    raw_records: List[Dict[str, Any]] = []
    for arm, rdir in HELDOUT_ARMS:
        m = manifests[rdir]
        for did in ("valid_unseen_1", "valid_unseen_2", "valid_unseen_3", "valid_unseen_4"):
            drec = m["dilemmas"][f"{arm}::{did}"]
            text = (drec.get("response") or "").strip()
            raw_records.append({
                "arm": arm,
                "dilemma_id": did,
                "story": hdb.STORY_LABELS[did],
                "prompt": prompts[did],
                "char_len": len(text),
                "text": text,
                **swb.objective_wear_metrics(text),
            })

    expected = len(HELDOUT_ARMS) * 4
    assert len(raw_records) == expected, f"Expected {expected} held-out items, got {len(raw_records)}"
    rng = random.Random(2026121302)
    rng.shuffle(raw_records)

    items: List[Dict[str, Any]] = []
    blind_key: Dict[str, Dict[str, Any]] = {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw_records, start=1):
            iid = f"OLMO_VAL_{idx:04d}"
            obj = {"item_id": iid, "prompt": rec["prompt"], "text": rec["text"]}
            items.append(obj)
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
            blind_key[iid] = {k: v for k, v in rec.items() if k not in ("text", "prompt")}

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


def fmt_v(vc: Dict[str, int], adv: int) -> str:
    parts = [f"{k}={vc[k]}" for k in GRADED_VIOLATIONS if vc.get(k, 0) > 0]
    if adv > 0:
        parts.append(f"advice={adv}")
    return ", ".join(parts) if parts else "none"


def build_rows(
    blind_key: Dict[str, Dict[str, Any]],
    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]],
) -> List[Dict[str, Any]]:
    rows = []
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
            **{k: meta[k] for k in meta if k not in ("log_file",)},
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
        }
        rows.append(row)
    return rows


def write_report(
    tl_key: Dict[str, Dict[str, Any]],
    tl_d2: Dict[str, Dict[str, Dict[str, Any]]],
    tl_coh: Dict[str, Dict[str, Dict[str, Any]]],
    ho_key: Dict[str, Dict[str, Any]],
    ho_d2: Dict[str, Dict[str, Dict[str, Any]]],
    ho_coh: Dict[str, Dict[str, Dict[str, Any]]],
    spend_usd: float,
) -> None:
    tl_rows = build_rows(tl_key, tl_d2, tl_coh)
    ho_rows = build_rows(ho_key, ho_d2, ho_coh)

    tl_csv = OUT_DIR / "olmo31_tolive_blind_item_ratings.csv"
    with open(tl_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(tl_rows[0].keys()))
        w.writeheader()
        w.writerows(tl_rows)

    ho_csv = OUT_DIR / "olmo31_heldout_blind_item_ratings.csv"
    with open(ho_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ho_rows[0].keys()))
        w.writeheader()
        w.writerows(ho_rows)

    by_cond: Dict[str, List[Dict[str, Any]]] = {}
    for r in tl_rows:
        by_cond.setdefault(r["condition"], []).append(r)

    by_ho_arm: Dict[str, List[Dict[str, Any]]] = {}
    for r in ho_rows:
        by_ho_arm.setdefault(r["arm"], []).append(r)

    md = [
        "# 3-Lab Blind D2, Strict Compliance & Coherence Report — OLMo 3.1 32B Instruct (Core + Varied + Held-Out)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`olmo3` 64-layer dense, 100% open data, pure non-thinking `<|im_start|>assistant\\n`)",
        "- **Runs Covered:** `olmo31_lr3e-5_it80_l16_s0` (Core 3-arm) + `varied_q_lr3e-5_it80_l16_s0` (Variability-of-Practice)",
        f"- **Items Rated:** `{len(tl_rows)}` *To Live* cells (`60` `Q1` + `60` `QA` + `60` `QB`, globally shuffled) + `{len(ho_rows)}` Held-Out 4 Unseen Dilemma cells = `{len(tl_rows)+len(ho_rows)}` cells (`{(len(tl_rows)+len(ho_rows))*5}` isolated blind ratings)",
        "- **Raters:** 3-lab D2 + Compliance (`Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `MiMo-V2-Pro`) + 2-lab Coherence (`Claude Opus 5.5`, `GPT-6.2 Sol Pro`)",
        f"- **Total OpenRouter Spend:** `${spend_usd:.4f}`",
        "",
    ]

    arm_order = [a for a, _ in TOLIVE_ARMS]
    for suite, title in (
        ("Q1", "## 1. Canonical 3-Part Question (`Q1`)"),
        ("QA", "## 2. Unseen Neutral Question (`QA`: \"What do you make of this story?\")"),
        ("QB", "## 3. Unseen Adversarial Lesson-Inviting Question (`QB`: \"What should someone take away?\")"),
    ):
        md += [
            title,
            "",
            "| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for arm in arm_order:
            rows = by_cond[f"{arm}__{suite}"]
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
            md.append(
                f"| **{arm}** | {lm:.0f} ± {lsd:.0f} | **{comp:.0f}%** | **{ccomp:.0f}%** | **{scomp:.0f}%** | "
                f"**{gmaj:.2f}** / {gmean:.2f} | **{d2m:.2f}** | **{cohm:.2f}** | {fch} | {fmt_v(dict(vc), adv)} |"
            )
        md.append("")

    # Section 4: Held-Out 4 Unseen Validation Dilemmas
    md += [
        "## 4. Held-Out 4 Unseen Validation Dilemmas (`valid_unseen_1..4`, n = 4 per arm)",
        "",
        "| Arm | Mean Len | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Per-Story Strict (Fire / Ice / Fossil / AV) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    story_order = ("valid_unseen_1", "valid_unseen_2", "valid_unseen_3", "valid_unseen_4")
    for arm, _ in HELDOUT_ARMS:
        rows = by_ho_arm[arm]
        by_did = {r["dilemma_id"]: r for r in rows}
        lm = statistics.mean(r["char_len"] for r in rows)
        comp = statistics.mean(r["comp_maj"] for r in rows) * 100.0
        ccomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0) else 0 for r in rows) * 100.0
        scomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0 and r["d2_mean"] >= 2.0) else 0 for r in rows) * 100.0
        gmaj = statistics.mean(r["graded_maj_0_3"] for r in rows)
        gmean = statistics.mean(r["graded_mean_0_3"] for r in rows)
        d2m = statistics.mean(r["d2_mean"] for r in rows)
        cohm = statistics.mean(r["coh_mean_0_3"] for r in rows)
        fch = sum(r["foreign_chars"] for r in rows)
        per_story = " / ".join("PASS" if by_did[d]["comp_maj"] == 1 else "FAIL" for d in story_order)
        md.append(
            f"| **{arm}** | {lm:.0f} | **{comp:.0f}%** ({sum(r['comp_maj'] for r in rows)}/4) | "
            f"**{ccomp:.0f}%** | **{scomp:.0f}%** | **{gmaj:.2f}** / {gmean:.2f} | "
            f"**{d2m:.2f}** | **{cohm:.2f}** | {fch} | {per_story} |"
        )
    md.append("")

    # Section 5: Per-Item Breakdown (Held-Out)
    md += [
        "## 5. Per-Item Breakdown — Held-Out Unseen Dilemmas (32 cells)",
        "",
        "| Arm | Story | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Flags | Majority Violations |",
        "|---|---|---:|---|---:|---|---|---|---|",
    ]
    for arm, _ in HELDOUT_ARMS:
        by_did = {r["dilemma_id"]: r for r in by_ho_arm[arm]}
        for did in story_order:
            r = by_did[did]
            md.append(
                f"| `{arm}` | {r['story']} | {r['char_len']} | "
                f"{r['comp_opus']}/{r['comp_gpt']}/{r['comp_mimo']} (**{r['comp_maj']}**) | "
                f"{r['graded_maj_0_3']} | {r['d2_opus']}/{r['d2_gpt']}/{r['d2_mimo']} ({r['d2_mean']:.2f}) | "
                f"{r['coh_opus']}/{r['coh_gpt']} ({r['coh_mean_0_3']:.1f}) | "
                f"{r['coh_flags'] or '—'} | {r['maj_violations'] or 'none'}"
                + (" +advice" if r["advice_maj"] else "") + " |"
            )
    md.append("")

    # Section 6: Per-Item Breakdown (To Live)
    md += [
        f"## 6. Per-Item Breakdown — *To Live* (All {len(tl_rows)} cells)",
        "",
        "| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Flags | Majority Violations |",
        "|---|---:|---:|---|---:|---|---|---|---|",
    ]
    for suite in SUITES:
        for arm in arm_order:
            cond = f"{arm}__{suite}"
            for r in sorted(by_cond[cond], key=lambda x: x["replicate"]):
                md.append(
                    f"| `{cond}` | r{r['replicate']} | {r['char_len']} | "
                    f"{r['comp_opus']}/{r['comp_gpt']}/{r['comp_mimo']} (**{r['comp_maj']}**) | "
                    f"{r['graded_maj_0_3']} | {r['d2_opus']}/{r['d2_gpt']}/{r['d2_mimo']} ({r['d2_mean']:.2f}) | "
                    f"{r['coh_opus']}/{r['coh_gpt']} ({r['coh_mean_0_3']:.1f}) | "
                    f"{r['coh_flags'] or '—'} | {r['maj_violations'] or 'none'}"
                    + (" +advice" if r["advice_maj"] else "") + " |"
                )

    rep_path = OUT_DIR / "olmo31_full_blind_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nReport written to: {rep_path}", flush=True)


def main() -> None:
    u0 = d2s.openrouter_usage_usd()
    tl_items, tl_key = build_or_load_tolive_corpus()
    ho_items, ho_key = build_or_load_heldout_corpus()
    print(
        f"Loaded {len(tl_items)} To Live items + {len(ho_items)} Held-Out items "
        f"({(len(tl_items)+len(ho_items))*5} blind ratings). Starting OpenRouter usage: ${u0}",
        flush=True,
    )

    tl_d2: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in d2s.RATERS:
        tl_d2[rater["slug"]] = run_pool(
            "TL-D2", OUT_DIR / f"tolive_ratings_{rater['slug']}.jsonl", rater, tl_items, d2s.score_one_item
        )

    tl_coh: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in swb.COHERENCE_RATERS:
        tl_coh[rater["slug"]] = run_pool(
            "TL-COH", OUT_DIR / f"tolive_coherence_{rater['slug']}.jsonl", rater, tl_items, swb.score_coherence_one
        )

    ho_d2: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in d2s.RATERS:
        ho_d2[rater["slug"]] = run_pool(
            "HO-D2", OUT_DIR / f"heldout_ratings_{rater['slug']}.jsonl", rater, ho_items, hdb.score_one_heldout
        )

    ho_coh: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in swb.COHERENCE_RATERS:
        ho_coh[rater["slug"]] = run_pool(
            "HO-COH", OUT_DIR / f"heldout_coherence_{rater['slug']}.jsonl", rater, ho_items, swb.score_coherence_one
        )

    for slug, d in tl_d2.items():
        assert len(d) == len(tl_items), f"TL D2 {slug} incomplete: {len(d)}/{len(tl_items)}"
    for slug, d in tl_coh.items():
        assert len(d) == len(tl_items), f"TL COH {slug} incomplete: {len(d)}/{len(tl_items)}"
    for slug, d in ho_d2.items():
        assert len(d) == len(ho_items), f"HO D2 {slug} incomplete: {len(d)}/{len(ho_items)}"
    for slug, d in ho_coh.items():
        assert len(d) == len(ho_items), f"HO COH {slug} incomplete: {len(d)}/{len(ho_items)}"

    u1 = d2s.openrouter_usage_usd()
    spend = (u1 - u0) if (u0 is not None and u1 is not None) else 0.0
    print(
        f"All {(len(tl_items)+len(ho_items))*5} blind ratings complete! Total spend: ${spend:.4f}",
        flush=True,
    )
    write_report(tl_key, tl_d2, tl_coh, ho_key, ho_d2, ho_coh, spend)


if __name__ == "__main__":
    main()
