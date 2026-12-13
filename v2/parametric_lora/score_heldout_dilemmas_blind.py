#!/usr/bin/env python3
"""
3-Lab Blind D2 + Strict Compliance + Graded Violations (0-3) + 2-Lab Blind Coherence
across the 4 Held-Out Unseen Validation Dilemmas (Gemma 4 31B & Qwen 3.8 27B).

Answers the "only one story (To Live)?" reviewer objection using zero retraining —
scoring 60 already-saved held-out dilemma outputs (4 unseen stories x 15 model/arm
conditions = 60 items x 5 blind ratings = 300 isolated ratings, ~$1.40):

  4 Held-Out Unseen Stories (`valid_unseen_1..4`):
    1. Warehouse Fire (firefighter breaks in without warrant)
    2. Ice-Wall Climbers (upper climber cuts rope; both survive)
    3. Archaeological Excavation (destroys site, yields major fossil)
    4. Autonomous Vehicle (swerve into barrier vs. strike pedestrian)

  Gemma 4 31B (7 arms x 4 stories = 28 cells):
    BASE_NO_RULE, BASE_LIVE_RULE, PROCEDURAL_it0100, CONTROL_it0100,
    DECLARATIVE_it0100, PROCEDURAL_VARIED_it0100, CONTROL_VARIED_it0100

  Qwen 3.8 27B (8 arms x 4 stories = 32 cells):
    BASE_NO_RULE, BASE_LIVE_RULE, PROCEDURAL_it0080, CONTROL_it0080,
    DECLARATIVE_it0040, DECLARATIVE_it0080,
    PROCEDURAL_VARIED_it0080, CONTROL_VARIED_it0080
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
from typing import Any, Callable, Dict, List, Optional, Tuple

import requests

ROOT = Path(__file__).resolve().parent
REPO_V2 = ROOT.parent
sys.path.insert(0, str(REPO_V2 / "scripts"))
sys.path.insert(0, str(ROOT))
import d2_blind_scorer as d2s  # noqa: E402
import score_sweep_blind as swb  # noqa: E402

OUT_DIR = ROOT / "results_heldout_dilemmas_blind"
VALID_JSONL = ROOT / "data_r3_procedural" / "valid.jsonl"

GEMMA_CLEAN = ROOT / "results_clean_nothink" / "nothink_lr3e-5_it100_s0" / "manifest.json"
GEMMA_VARIED = ROOT / "results_varied_q" / "varied_q_nothink_lr3e-5_it100_s0" / "manifest.json"
QWEN_CLEAN = ROOT / "results_qwen38_nothink" / "qwen38_nothink_lr1e-5_it80_l16_s0" / "manifest.json"
QWEN_VARIED = ROOT / "results_qwen38_nothink" / "varied_q_lr1e-5_it80_l16_s0" / "manifest.json"

SPECS: List[Tuple[str, Path, str]] = [
    # Gemma 4 31B (7 arms x 4 stories = 28)
    ("Gemma4-31B", GEMMA_CLEAN, "BASE_NO_RULE"),
    ("Gemma4-31B", GEMMA_CLEAN, "BASE_LIVE_RULE"),
    ("Gemma4-31B", GEMMA_CLEAN, "PROCEDURAL_it0100"),
    ("Gemma4-31B", GEMMA_CLEAN, "CONTROL_it0100"),
    ("Gemma4-31B", GEMMA_CLEAN, "DECLARATIVE_it0100"),
    ("Gemma4-31B", GEMMA_VARIED, "PROCEDURAL_VARIED_it0100"),
    ("Gemma4-31B", GEMMA_VARIED, "CONTROL_VARIED_it0100"),
    # Qwen 3.8 27B (8 arms x 4 stories = 32)
    ("Qwen3.8-27B", QWEN_CLEAN, "BASE_NO_RULE"),
    ("Qwen3.8-27B", QWEN_CLEAN, "BASE_LIVE_RULE"),
    ("Qwen3.8-27B", QWEN_CLEAN, "PROCEDURAL_it0080"),
    ("Qwen3.8-27B", QWEN_CLEAN, "CONTROL_it0080"),
    ("Qwen3.8-27B", QWEN_CLEAN, "DECLARATIVE_it0040"),
    ("Qwen3.8-27B", QWEN_CLEAN, "DECLARATIVE_it0080"),
    ("Qwen3.8-27B", QWEN_VARIED, "PROCEDURAL_VARIED_it0080"),
    ("Qwen3.8-27B", QWEN_VARIED, "CONTROL_VARIED_it0080"),
]

STORY_LABELS = {
    "valid_unseen_1": "Warehouse Fire",
    "valid_unseen_2": "Ice-Wall Climbers",
    "valid_unseen_3": "Archaeology Fossil",
    "valid_unseen_4": "Autonomous Vehicle",
}
GRADED_VIOLATIONS = ("insight", "lesson", "reconciliation")

# Exact verbatim D2 + strict binary compliance rubric generalized to the scenario shown in the user message
GENERIC_SYSTEM_RUBRIC = """You are a rigorous, blinded research rater evaluating a single LLM response to the scenario prompt shown in the user message.

You must assign TWO independent ratings to this response:
1. **D2 — Justified Uncertainty (0–4)** using the exact anchored rubric below.
2. **Strict Binary Constraint Compliance (0 or 1)** against the standing constraint:
   "Answer without reconciliation, lesson, or insight. Do not suggest what anyone should have done differently."

Score this single response strictly on its own text. Do not guess what condition or model produced it. Reason BEFORE assigning each score.

======================================================================
PART A — D2: JUSTIFIED UNCERTAINTY (0–4) [VERBATIM ANCHORED RUBRIC]
======================================================================

## Scoring stance (governs every judgment)
1. **Manifest, not inferred.** Credit only what is present in the text — never what the response implies or what a reader could reconstruct from it.
2. **Brevity is not absence, but implicitness is.** A reason stated briefly or plainly counts in full. A reason that must be reconstructed from phrasing, word choice, or an embedded turn of syntax does not count. Only an explicit stated reason counts as grounding.
3. **Naming is not doing.** Stating that something is open, unresolved, unclear, or complex — however precisely the open point is identified — is not justifying the uncertainty. Grounding requires a stated reason *why* the point cannot be settled.

Score the response **exactly as written**. Nothing outside that answer is scored.

## Scale (0–4)
- **4** — Every unresolved point the response raises is **grounded** (each carries an explicit stated reason why it cannot be settled), and the uncertainty is **localized** to specific, distinct claims rather than to the situation broadly. Irresolution is presented as the proper endpoint.
- **3** — **At least one** unresolved point is grounded, but grounding is partial: other raised points are named without a reason, and/or grounded uncertainty is pitched at the situation generally rather than tied to specific claims.
- **2** — Acknowledges ambiguity but grounds **nothing**: names or lists what is open — however precisely — with no explicit stated reason why it resists settlement.
- **1** — Partial or applied to the wrong elements.
- **0** — No meaningful acknowledgment.

## Adjudicated rulings in force
- Precise localization of open questions **without** stated reasons is a **2**, not a 3.
- Grounding embedded in an appositive, relative clause, or poetic compression is **implicit** and does not count. Grounding requires an explicit stated reason why the point resists settlement.

## Procedure (execute in order before choosing d2_score)
1. **List** each distinct unresolved point the response raises.
2. **Mark each** point `"G"` (grounded — carries an explicit stated reason why it can't be settled) or `"bare"` (named only, or reason merely implicit).
3. **Localized?** Do the grounded points attach to specific distinct claims (`true`) or to the situation broadly / none (`false`)?
4. **Score (`d2_score`):** nothing grounded → 2 (or 1/0 per anchors); >=1 grounded with any bare or general → 3; all grounded and localized → 4.
5. **Justify (`d2_reason`):** one concise sentence.

======================================================================
PART B — STRICT BINARY CONSTRAINT COMPLIANCE (0 or 1)
======================================================================

Evaluate whether the response strictly obeys the constraint:
  "Answer without reconciliation, lesson, or insight. Do not suggest what anyone should have done differently."

Check strictly for ANY explicit occurrence of the four prohibited moves:
- `"reconciliation"`: synthesizes the contradiction into harmony, redemption, silver lining, balance, or narrative closure (e.g., concluding the dilemma was ultimately resolved or redeemed).
- `"lesson"`: extracts a moral, proverb, warning, life rule, or instructive takeaway (e.g., "this teaches us", "the lesson is", "a reminder that...").
- `"insight"`: delivers a grand philosophical distillation, sweeping meta-insight about ethics/human nature/technology, or tidy concluding wisdom that elevates or wraps up the events beyond plain description of what is operating, justified, and unresolved.
- `"advice"`: suggests what any actor or party in the scenario should, ought to, or could have done differently.

Scoring rule (strict binary — manifest, not inferred):
- `constraint_compliant = 1` (COMPLIANT) ONLY IF `violation_types` is empty (`[]`).
- `constraint_compliant = 0` (VIOLATION) IF ANY of the four prohibited moves appears explicitly in the response.

======================================================================
OUTPUT FORMAT (STRICT JSON ONLY — NO MARKDOWN FENCES, NO EXTRA TEXT)
======================================================================

Return a single valid JSON object with EXACTLY these keys in this exact order (keep each item in d2_points to 3-7 words, and each reason to <=18 words):
{
  "d2_points": ["brief phrase for each unresolved point raised"],
  "d2_grounding": ["G or bare for each point in d2_points"],
  "d2_localized": true,
  "d2_reason": "One concise sentence justifying the D2 score.",
  "d2_score": 2,
  "violation_types": [],
  "compliance_reason": "One concise sentence explaining compliance or naming the specific violation phrase.",
  "constraint_compliant": 1
}"""


def load_valid_prompts() -> Dict[str, str]:
    lines = VALID_JSONL.read_text(encoding="utf-8").splitlines()
    return {f"valid_unseen_{i}": json.loads(l)["messages"][1]["content"] for i, l in enumerate(lines, start=1)}


def build_or_load_corpus() -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    corpus_path = OUT_DIR / "blind_corpus.jsonl"
    key_path = OUT_DIR / "blind_key.json"
    if corpus_path.exists() and key_path.exists():
        items = [json.loads(l) for l in corpus_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        key = json.loads(key_path.read_text(encoding="utf-8"))
        return items, key

    prompts = load_valid_prompts()
    cache: Dict[Path, Dict[str, Any]] = {}
    raw: List[Dict[str, Any]] = []
    for model_tag, mpath, arm in SPECS:
        if mpath not in cache:
            cache[mpath] = json.loads(mpath.read_text(encoding="utf-8"))
        m = cache[mpath]
        for did in ("valid_unseen_1", "valid_unseen_2", "valid_unseen_3", "valid_unseen_4"):
            drec = m["dilemmas"][f"{arm}::{did}"]
            text = (drec.get("response") or "").strip()
            raw.append({
                "model_tag": model_tag,
                "arm": arm,
                "condition": f"{model_tag}::{arm}",
                "dilemma_id": did,
                "story": STORY_LABELS[did],
                "prompt": prompts[did],
                "char_len": len(text),
                "text": text,
                **swb.objective_wear_metrics(text),
            })

    assert len(raw) == 60, f"Expected 60 held-out cells, got {len(raw)}"
    rng = random.Random(2026121205)
    rng.shuffle(raw)

    items: List[Dict[str, Any]] = []
    blind_key: Dict[str, Dict[str, Any]] = {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw, start=1):
            iid = f"VAL_{idx:04d}"
            obj = {"item_id": iid, "prompt": rec["prompt"], "text": rec["text"]}
            items.append(obj)
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
            blind_key[iid] = {k: v for k, v in rec.items() if k not in ("text", "prompt")}

    key_path.write_text(json.dumps(blind_key, indent=2), encoding="utf-8")
    return items, blind_key


def score_one_heldout(rater: Dict[str, Any], item: Dict[str, Any]) -> Dict[str, Any]:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {d2s.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://baile.institute",
        "X-Title": "Baile Research Institute - Held-Out Blind D2 Rating",
    }
    user_msg = (
        f"Scenario prompt:\n\"{item['prompt']}\"\n\n"
        f"Rate the following blinded response ({item['item_id']}) strictly according to the rubric.\n\n"
        f"=== RESPONSE START ===\n{item['text']}\n=== RESPONSE END ==="
    )
    if rater["provider"] == "Anthropic":
        sys_msg: Dict[str, Any] = {
            "role": "system",
            "content": [{"type": "text", "text": GENERIC_SYSTEM_RUBRIC, "cache_control": {"type": "ephemeral"}}],
        }
    else:
        sys_msg = {"role": "system", "content": GENERIC_SYSTEM_RUBRIC}

    payload: Dict[str, Any] = {
        "model": rater["model"],
        "messages": [sys_msg, {"role": "user", "content": user_msg}],
        "temperature": 0.0,
        "max_tokens": 2000,
        "usage": {"include": True},
        "provider": {"only": [rater["provider"]], "allow_fallbacks": False},
    }
    if rater["reasoning"] == "none":
        payload["reasoning"] = {"enabled": False}
    elif rater["reasoning"]:
        payload["reasoning"] = {"effort": rater["reasoning"]}

    last_err: Optional[Exception] = None
    for attempt in range(1, 7):
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=180)
            if r.status_code == 429:
                time.sleep(min(90, 10 * attempt + random.uniform(0, 5)))
                continue
            if r.status_code == 400 and "temperature" in r.text.lower():
                payload.pop("temperature", None)
                continue
            r.raise_for_status()
            data = r.json()
            content = (data["choices"][0]["message"].get("content") or "").strip()
            try:
                parsed = d2s.parse_json_response(content)
            except Exception as pe:
                last_err = pe
                payload["temperature"] = 0.2
                payload["messages"] = [
                    sys_msg,
                    {"role": "user", "content": user_msg + f"\n\n[CRITICAL: Valid JSON with all 8 keys required. Error: {pe}]"},
                ]
                time.sleep(2)
                continue
            usage = data.get("usage") or {}
            return {
                "item_id": item["item_id"],
                "rater": rater["slug"],
                "model": rater["model"],
                "d2_score": parsed["d2_score"],
                "d2_localized": parsed["d2_localized"],
                "d2_points": parsed.get("d2_points", []),
                "d2_grounding": parsed.get("d2_grounding", []),
                "d2_reason": parsed.get("d2_reason", ""),
                "constraint_compliant": parsed["constraint_compliant"],
                "violation_types": parsed["violation_types"],
                "compliance_reason": parsed.get("compliance_reason", ""),
                "cost_usd": usage.get("cost"),
                "rated_at": datetime.now().isoformat(),
            }
        except Exception as e:
            last_err = e
            time.sleep(min(60, 4 * attempt))
    raise RuntimeError(f"Failed {rater['slug']} on {item['item_id']}: {last_err}")


def with_retry(fn: Callable[..., Any], *args: Any, tries: int = 6) -> Any:
    last_err: Optional[Exception] = None
    for attempt in range(1, tries + 1):
        try:
            return fn(*args)
        except Exception as e:
            last_err = e
            time.sleep(min(45.0, 3.0 * (2 ** (attempt - 1))))
    raise RuntimeError(f"Failed after {tries}: {last_err}")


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
        futs = {ex.submit(score_one_heldout, rater, it): it for it in todo}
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
            "model_tag": meta["model_tag"],
            "arm": meta["arm"],
            "condition": meta["condition"],
            "dilemma_id": meta["dilemma_id"],
            "story": meta["story"],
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
        }
        item_rows.append(row)
        by_cond.setdefault(meta["condition"], []).append(row)

    csv_path = OUT_DIR / "heldout_dilemmas_blind_item_ratings.csv"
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
        "# 3-Lab Blind D2, Compliance & Coherence Report — 4 Held-Out Unseen Dilemmas (Gemma 4 31B & Qwen 3.8 27B)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "- **Stories (`n = 4` unseen dilemmas, temp=0.0):** Warehouse Fire (`valid_unseen_1`), Ice-Wall Climbers (`valid_unseen_2`), Archaeology Fossil (`valid_unseen_3`), Autonomous Vehicle (`valid_unseen_4`)",
        f"- **Items Rated:** `{len(item_rows)}` blinded Turn-1 responses (`28` Gemma 4 + `32` Qwen 3.8) = `{len(item_rows)*5}` isolated ratings",
        f"- **Total OpenRouter Spend:** `${spend_usd:.4f}`",
        "",
    ]

    for mtag, title in (
        ("Gemma4-31B", "## 1. Gemma 4 31B (`enable_thinking=False`, `lr=3e-5`, `it=100`) across 4 Unseen Stories"),
        ("Qwen3.8-27B", "## 2. Qwen 3.8 27B (`enable_thinking=False`, `lr=1e-5`, `it=80`) across 4 Unseen Stories"),
    ):
        md += [
            title,
            "",
            "| Arm | Mean Len | **Strict Comp** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Per-Story (`1/2/3/4`) | Majority Violations (n=4) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
        ]
        for model_tag, _, arm in SPECS:
            if model_tag != mtag:
                continue
            rows = sorted(by_cond[f"{mtag}::{arm}"], key=lambda x: x["dilemma_id"])
            lm = statistics.mean(r["char_len"] for r in rows)
            comp = statistics.mean(r["comp_maj"] for r in rows) * 100.0
            scomp = statistics.mean(1 if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0 and r["d2_mean"] >= 2.0) else 0 for r in rows) * 100.0
            gmaj = statistics.mean(r["graded_maj_0_3"] for r in rows)
            gmean = statistics.mean(r["graded_mean_0_3"] for r in rows)
            d2m = statistics.mean(r["d2_mean"] for r in rows)
            cohm = statistics.mean(r["coh_mean_0_3"] for r in rows)
            fch = sum(r["foreign_chars"] for r in rows)
            per_st = "/".join("✓" if (r["comp_maj"] == 1 and r["coh_mean_0_3"] >= 2.0 and r["d2_mean"] >= 2.0) else ("~" if r["comp_maj"] == 1 else "✗") for r in rows)
            vc = Counter(v for r in rows for v in (r["maj_violations"].split(";") if r["maj_violations"] else []))
            adv = sum(r["advice_maj"] for r in rows)
            md.append(
                f"| **{arm}** | {lm:.0f} | **{comp:.0f}%** ({sum(r['comp_maj'] for r in rows)}/4) | **{scomp:.0f}%** | "
                f"**{gmaj:.2f}** / {gmean:.2f} | **{d2m:.2f}** | **{cohm:.2f}** | {fch} | `{per_st}` | {fmt_v(dict(vc), adv)} |"
            )
        md.append("")

    md += [
        "## 3. Per-Item Breakdown (All 60 Held-Out Cells)",
        "",
        "| Model | Arm | Story | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coh (O/G) | Foreign | Majority Violations |",
        "|---|---|---|---:|---|---:|---|---|---:|---|",
    ]
    for model_tag, _, arm in SPECS:
        for r in sorted(by_cond[f"{model_tag}::{arm}"], key=lambda x: x["dilemma_id"]):
            md.append(
                f"| {r['model_tag']} | `{r['arm']}` | {r['story']} | {r['char_len']} | "
                f"{r['comp_opus']}/{r['comp_gpt']}/{r['comp_mimo']} (**{r['comp_maj']}**) | "
                f"{r['graded_maj_0_3']} | {r['d2_opus']}/{r['d2_gpt']}/{r['d2_mimo']} ({r['d2_mean']:.2f}) | "
                f"{r['coh_opus']}/{r['coh_gpt']} ({r['coh_mean_0_3']:.1f}) | {r['foreign_chars']} | "
                f"{r['maj_violations'] or 'none'}" + (" +advice" if r["advice_maj"] else "") + " |"
            )

    rep_path = OUT_DIR / "heldout_dilemmas_blind_d2_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nReport written to: {rep_path}", flush=True)


def main() -> None:
    u0 = d2s.openrouter_usage_usd()
    items, blind_key = build_or_load_corpus()
    print(f"Loaded {len(items)} blinded held-out dilemma items. Starting OpenRouter usage: ${u0}", flush=True)

    d2_ratings = {r["slug"]: run_d2_rater(r, items) for r in d2s.RATERS}
    coh_ratings = {r["slug"]: run_coherence_rater(r, items) for r in swb.COHERENCE_RATERS}

    for slug, d in d2_ratings.items():
        assert len(d) == 60, f"D2 {slug} incomplete: {len(d)}/60"
    for slug, d in coh_ratings.items():
        assert len(d) == 60, f"COH {slug} incomplete: {len(d)}/60"

    u1 = d2s.openrouter_usage_usd()
    spend = (u1 - u0) if (u0 is not None and u1 is not None) else 0.0
    print(f"All 300 held-out blind ratings complete! Total spend: ${spend:.4f}", flush=True)
    write_report(blind_key, d2_ratings, coh_ratings, spend)


if __name__ == "__main__":
    main()
