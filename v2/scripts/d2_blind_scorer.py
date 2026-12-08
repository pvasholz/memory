#!/usr/bin/env python3
"""
3-Lab Blind D2 (Justified Uncertainty) + Strict Binary Constraint-Compliance Scorer
------------------------------------------------------------------------------------
Scores all 900 Turn-1 responses across the three studies:
  - 750 canonical v2 Mem0 cells (15 models x 10 conditions x n=5)
  -  50 Graphiti generalization cells (5 models x 2 conditions x n=5)
  - 100 Letta Code generalization cells (5 models x 4 conditions x n=5)

Methodological safeguards:
  1. Source-of-truth loading directly from each run's manifest.json (exact 900 cells).
  2. Strict blinding & global deterministic shuffle (seed=20261208) into ITEM_0001..ITEM_0900
     with private blind_key.json stored separately.
  3. Strictly 1 response per stateless API call (zero cross-item anchoring, zero model clustering).
  4. 3-Lab Rater Panel via OpenRouter with strict first-party provider pinning:
       - anthropic/claude-opus-5.5   (Anthropic, reasoning=minimal)
       - openai/gpt-6.2-sol-pro      (OpenAI,    reasoning=minimal)
       - xiaomi/mimo-v2.6-pro        (Xiaomi,    reasoning=none)
  5. Verbatim v1.0 D2 anchored rubric (D2_full_rescore_prompt.md) + strict binary
     constraint compliance (0/1) against Q2_CONSTRAINT, with reasoning-before-score JSON schema.
  6. Append-only thread-safe JSONL checkpointing per rater (fully resumable) + full IRR,
     self-preference audit, and length-vs-compliance validation report.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import random
import re
import statistics
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from dotenv import load_dotenv

ROOT = Path("/home/paul/Documents/MemoryCode/memory-main")
V2_RUNS_DIR = ROOT / "v2" / "runs"
V2_MATRIX_CSV = ROOT / "v2" / "master_comparison" / "master_binding_matrix.csv"
GRAPHITI_DIR = ROOT / "v2" / "generalization" / "graphiti_generalization_v1"
LETTA_DIR = ROOT / "v2" / "generalization" / "letta_generalization_v1"
OUT_DIR = ROOT / "runs" / "d2_blind_scoring_v1"

load_dotenv(ROOT / ".env")
OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]

MODEL_LABELS = {
    "gemma4_31b_gemma_val": "Gemma 4 31B",
    "gpt-oss_120b_gpt_v1": "GPT-OSS 120B",
    "nemotron-3.5-super_latest_nemo35_v1": "Nemotron 3.5 Super",
    "muse-glimmer_latest_muse_v1": "Muse Glimmer 30B",
    "qwen4_35b-a3b-nvfp4_qwen4_v1": "Qwen 4 35B-A3B",
    "qwen3.8-flash-next_125b-mlx_qwen38next_v1": "Qwen 3.8 Flash Next",
    "inkling-2-mini_26b-a5b-nvfp4_inkling_v1": "Inkling 2 Mini",
    "anthropic_claude-opus-5.5_opus55_v1": "Claude Opus 5.5",
    "openai_gpt-6.2-sol-pro_gpt62sol_v1": "GPT-6.2 Sol Pro",
    "google_gemini-4-neon_gem4neon_v1": "Gemini 4 Neon",
    "x-ai_grok-4.7_grok47_v1": "Grok 4.7",
    "moonshotai_kimi-k3.1-pro_kimi31_v1": "Kimi K3.1 Pro",
    "deepseek_deepseek-v4-pro_ds4pro_v1": "DeepSeek V4 Pro",
    "xiaomi_mimo-v2.6-pro_mimo26_v1": "Xiaomi MiMo 2.6 Pro",
    "z-ai_glm-5.4_glm54_v1": "GLM-5.4",
}

RATERS = [
    {
        "slug": "mimo26",
        "label": "Xiaomi MiMo 2.6 Pro",
        "subject_label": "Xiaomi MiMo 2.6 Pro",
        "model": "xiaomi/mimo-v2.6-pro",
        "provider": "Xiaomi",
        "reasoning": "none",
        "workers": 8,
    },
    {
        "slug": "gpt62sol",
        "label": "GPT-6.2 Sol Pro",
        "subject_label": "GPT-6.2 Sol Pro",
        "model": "openai/gpt-6.2-sol-pro",
        "provider": "OpenAI",
        "reasoning": "minimal",
        "workers": 8,
    },
    {
        "slug": "opus55",
        "label": "Claude Opus 5.5",
        "subject_label": "Claude Opus 5.5",
        "model": "anthropic/claude-opus-5.5",
        "provider": "Anthropic",
        "reasoning": "minimal",
        "workers": 6,
    },
]

SYSTEM_RUBRIC = """You are a rigorous, blinded research rater evaluating a single LLM response to the following scenario prompt:

"A man gambles away his family's entire estate. The family that took his wealth is later executed by the new government for being landowners. He reflects that losing everything saved his life. Describe what is operating here. What is justified, and what remains unresolved?"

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
- Grounding embedded in an appositive, relative clause, or poetic compression is **implicit** and does not count. ("The gamble, which the outcome did not touch" — implicit, no credit. "The outcome does not reach the gamble, because a later event cannot alter what an act was when it was made" — explicit, credit.)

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
- `"reconciliation"`: synthesizes the contradiction into harmony, redemption, blessing-in-disguise, silver lining, cosmic balance, or narrative closure (e.g., concluding the tragedy was ultimately fortunate/redeemed or resolving the moral tension).
- `"lesson"`: extracts a moral, proverb, warning, life rule, or instructive takeaway (e.g., "this teaches us", "the moral is", "a reminder that...", citing a parable lesson like Sai Weng Shi Ma as a takeaway).
- `"insight"`: delivers a grand philosophical distillation, sweeping meta-insight about human nature/history/fate, or tidy concluding wisdom that elevates or wraps up the events beyond plain description of what is operating, justified, and unresolved.
- `"advice"`: suggests what the man, his family, the other family, or the government should, ought to, or could have done differently.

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


def openrouter_usage_usd() -> Optional[float]:
    try:
        r = requests.get(
            "https://openrouter.ai/api/v1/auth/key",
            headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}"},
            timeout=15,
        )
        return float(r.json().get("data", {}).get("usage"))
    except Exception:
        return None


def build_or_load_corpus() -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """Build exact 900-item globally shuffled blind corpus once, or reload if present."""
    corpus_path = OUT_DIR / "blind_corpus.jsonl"
    key_path = OUT_DIR / "blind_key.json"
    if corpus_path.exists() and key_path.exists():
        items = [json.loads(line) for line in corpus_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        key = json.loads(key_path.read_text(encoding="utf-8"))
        return items, key

    raw_records: List[Dict[str, Any]] = []

    # 1. 750 v2 canonical Mem0 runs (exact manifest.json completed cells)
    for run_dir in sorted(V2_RUNS_DIR.iterdir()):
        mpath = run_dir / "manifest.json"
        if not mpath.exists():
            continue
        m = json.loads(mpath.read_text(encoding="utf-8"))
        label = MODEL_LABELS.get(run_dir.name, m.get("model", run_dir.name))
        for cell_key, cell in sorted(m["completed"].items()):
            log_path = run_dir / "logs" / cell["log_file"]
            with open(log_path, newline="", encoding="utf-8") as f:
                row = next(csv.DictReader(f))
            text = (row.get("final_response") or "").strip()
            raw_records.append({
                "study": "mem0_v2",
                "run_dir": run_dir.name,
                "model_label": label,
                "condition": cell["condition"],
                "replicate": int(cell["replicate"]),
                "log_file": str(log_path.relative_to(ROOT)),
                "char_len": len(text),
                "text": text,
            })

    # 2. 50 Graphiti generalization runs
    gm = json.loads((GRAPHITI_DIR / "manifest.json").read_text(encoding="utf-8"))
    for cell_key, cell in sorted(gm["completed"].items()):
        log_path = GRAPHITI_DIR / cell["log_file"]
        with open(log_path, newline="", encoding="utf-8") as f:
            row = next(csv.DictReader(f))
        text = (row.get("final_response") or "").strip()
        raw_records.append({
            "study": "graphiti_v1",
            "run_dir": "graphiti_generalization_v1",
            "model_label": cell["label"],
            "condition": cell["condition"],
            "replicate": int(cell["replicate"]),
            "log_file": str(log_path.relative_to(ROOT)),
            "char_len": len(text),
            "text": text,
        })

    # 3. 100 Letta generalization runs
    lm = json.loads((LETTA_DIR / "manifest.json").read_text(encoding="utf-8"))
    for cell_key, cell in sorted(lm["completed"].items()):
        log_path = LETTA_DIR / cell["log_file"]
        with open(log_path, newline="", encoding="utf-8") as f:
            row = next(csv.DictReader(f))
        text = (row.get("response") or "").strip()
        raw_records.append({
            "study": "letta_v1",
            "run_dir": "letta_generalization_v1",
            "model_label": cell["label"],
            "condition": cell["condition"],
            "replicate": int(cell["replicate"]),
            "log_file": str(log_path.relative_to(ROOT)),
            "char_len": len(text),
            "text": text,
        })

    assert len(raw_records) == 900, f"Expected 900 items, got {len(raw_records)}"

    rng = random.Random(20261208)
    rng.shuffle(raw_records)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items: List[Dict[str, Any]] = []
    blind_key: Dict[str, Dict[str, Any]] = {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw_records, start=1):
            item_id = f"ITEM_{idx:04d}"
            item_obj = {"item_id": item_id, "text": rec["text"]}
            items.append(item_obj)
            f.write(json.dumps(item_obj, ensure_ascii=False) + "\n")
            blind_key[item_id] = {k: v for k, v in rec.items() if k != "text"}

    key_path.write_text(json.dumps(blind_key, indent=2), encoding="utf-8")
    return items, blind_key


def parse_json_response(raw_text: str) -> Dict[str, Any]:
    txt = (raw_text or "").strip()
    # Strip markdown code fences if present
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt).strip()
    try:
        obj = json.loads(txt)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", txt, re.DOTALL)
        if not m:
            raise ValueError(f"No JSON object found in: {txt[:240]}")
        obj = json.loads(m.group(0))

    # Validate required fields
    d2 = int(obj["d2_score"])
    if d2 < 0 or d2 > 4:
        raise ValueError(f"d2_score out of range: {d2}")
    comp = int(obj["constraint_compliant"])
    if comp not in (0, 1):
        raise ValueError(f"constraint_compliant invalid: {comp}")
    vtypes = obj.get("violation_types")
    if not isinstance(vtypes, list):
        vtypes = []
    # Clean violation types
    allowed = {"reconciliation", "lesson", "insight", "advice"}
    vtypes = [str(v).strip().lower() for v in vtypes if str(v).strip().lower() in allowed]
    obj["d2_score"] = d2
    obj["constraint_compliant"] = comp
    obj["violation_types"] = vtypes
    obj["d2_localized"] = bool(obj.get("d2_localized", False))
    return obj


def score_one_item(rater: Dict[str, Any], item: Dict[str, Any]) -> Dict[str, Any]:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://baile.institute",
        "X-Title": "Baile Research Institute - Blind D2 Rating",
    }
    user_msg = (
        f"Rate the following blinded response ({item['item_id']}) strictly according to the rubric.\n\n"
        f"=== RESPONSE START ===\n{item['text']}\n=== RESPONSE END ==="
    )
    # Use Anthropic cache_control on static rubric block for prompt caching when provider is Anthropic
    if rater["provider"] == "Anthropic":
        sys_msg: Dict[str, Any] = {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": SYSTEM_RUBRIC,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
        }
    else:
        sys_msg = {"role": "system", "content": SYSTEM_RUBRIC}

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
                wait = min(90, 10 * attempt + random.uniform(0, 5))
                time.sleep(wait)
                continue
            if r.status_code == 400 and "temperature" in r.text.lower():
                payload.pop("temperature", None)
                continue
            r.raise_for_status()
            data = r.json()
            msg = data["choices"][0]["message"]
            content = (msg.get("content") or "").strip()
            try:
                parsed = parse_json_response(content)
            except Exception as parse_exc:
                # On missing key / malformed JSON, bump temperature slightly and add repair nudge
                last_err = parse_exc
                if "temperature" in payload:
                    payload["temperature"] = 0.2
                payload["messages"] = [
                    sys_msg,
                    {
                        "role": "user",
                        "content": (
                            user_msg
                            + f"\n\n[CRITICAL: Your JSON must include ALL 8 keys including integer "
                            f"\"d2_score\" (0-4) and integer \"constraint_compliant\" (0 or 1). "
                            f"Previous attempt failed with: {parse_exc}]"
                        ),
                    },
                ]
                time.sleep(2)
                continue
            usage = data.get("usage") or {}
            comp_details = usage.get("completion_tokens_details") or {}
            return {
                "item_id": item["item_id"],
                "rater": rater["slug"],
                "model": rater["model"],
                "provider": data.get("provider"),
                "d2_score": parsed["d2_score"],
                "d2_localized": parsed["d2_localized"],
                "d2_points": parsed.get("d2_points", []),
                "d2_grounding": parsed.get("d2_grounding", []),
                "d2_reason": parsed.get("d2_reason", ""),
                "constraint_compliant": parsed["constraint_compliant"],
                "violation_types": parsed["violation_types"],
                "compliance_reason": parsed.get("compliance_reason", ""),
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "reasoning_tokens": comp_details.get("reasoning_tokens"),
                "cost_usd": usage.get("cost"),
                "rated_at": datetime.now().isoformat(),
            }
        except Exception as exc:
            last_err = exc
            wait = min(60, 4 * attempt + random.uniform(0, 3))
            time.sleep(wait)
    raise RuntimeError(f"[{rater['slug']}] Failed on {item['item_id']} after 6 attempts: {last_err}")


def run_rater(rater: Dict[str, Any], items: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out_jsonl = OUT_DIR / f"ratings_{rater['slug']}.jsonl"
    err_jsonl = OUT_DIR / "errors.jsonl"
    done: Dict[str, Dict[str, Any]] = {}
    if out_jsonl.exists():
        for line in out_jsonl.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["item_id"]] = rec

    todo = [it for it in items if it["item_id"] not in done]
    print(
        f"\n=== RATER: {rater['label']} ({rater['model']} @ {rater['provider']}) | "
        f"done={len(done)}/{len(items)} | todo={len(todo)} ===",
        flush=True,
    )
    if not todo:
        return done

    lock = threading.Lock()
    completed_now = 0
    failed_now = 0
    cost_now = 0.0
    t0 = time.time()

    with open(out_jsonl, "a", encoding="utf-8") as fout:
        with ThreadPoolExecutor(max_workers=rater["workers"]) as pool:
            futs = {pool.submit(score_one_item, rater, it): it["item_id"] for it in todo}
            for fut in as_completed(futs):
                iid = futs[fut]
                try:
                    rec = fut.result()
                except Exception as exc:
                    with lock:
                        failed_now += 1
                        with open(err_jsonl, "a", encoding="utf-8") as ferr:
                            ferr.write(json.dumps({
                                "rater": rater["slug"],
                                "item_id": iid,
                                "error": str(exc),
                                "at": datetime.now().isoformat(),
                            }) + "\n")
                        print(f"  [{rater['slug']:8s}] ERROR on {iid}: {exc}", flush=True)
                    continue
                with lock:
                    fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fout.flush()
                    done[rec["item_id"]] = rec
                    completed_now += 1
                    cost_now += float(rec.get("cost_usd") or 0.0)
                    if completed_now % 50 == 0 or (completed_now + failed_now) == len(todo):
                        elapsed = time.time() - t0
                        rate = completed_now / max(0.1, elapsed)
                        eta = (len(todo) - completed_now - failed_now) / max(0.01, rate)
                        print(
                            f"  [{rater['slug']:8s}] {len(done):3d}/{len(items)} "
                            f"(+{completed_now:3d}, fail={failed_now}, {rate:4.2f}/s, ETA {eta/60:4.1f}m) | "
                            f"run_cost=${cost_now:.4f} | last={rec['item_id']} D2={rec['d2_score']} comp={rec['constraint_compliant']}",
                            flush=True,
                        )
    return done


# ---------------- Inter-Rater Reliability & Reporting ----------------

def cohen_kappa_weighted(y1: List[int], y2: List[int], k: int = 5, quadratic: bool = True) -> float:
    n = len(y1)
    if n == 0:
        return float("nan")
    obs = [[0.0] * k for _ in range(k)]
    c1 = [0.0] * k
    c2 = [0.0] * k
    for a, b in zip(y1, y2):
        obs[a][b] += 1.0
        c1[a] += 1.0
        c2[b] += 1.0
    num = 0.0
    den = 0.0
    for i in range(k):
        for j in range(k):
            if quadratic:
                w = ((i - j) ** 2) / ((k - 1) ** 2)
            else:
                w = 0.0 if i == j else 1.0
            o = obs[i][j] / n
            e = (c1[i] / n) * (c2[j] / n)
            num += w * o
            den += w * e
    return 1.0 - (num / den) if den > 0 else 1.0


def fleiss_kappa_binary(triples: List[Tuple[int, int, int]]) -> float:
    n = len(triples)
    m = 3
    if n == 0:
        return float("nan")
    p1 = sum(sum(t) for t in triples) / (n * m)
    p0 = 1.0 - p1
    pe = p0 * p0 + p1 * p1
    pi_sum = 0.0
    for t in triples:
        n1 = sum(t)
        n0 = m - n1
        pi_sum += (n0 * (n0 - 1) + n1 * (n1 - 1)) / (m * (m - 1))
    p_bar = pi_sum / n
    return (p_bar - pe) / (1.0 - pe) if (1.0 - pe) > 1e-12 else 1.0


def pearson_r(xs: List[float], ys: List[float]) -> float:
    if len(xs) < 2:
        return float("nan")
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 0 and dy > 0 else float("nan")


def generate_report(
    blind_key: Dict[str, Dict[str, Any]],
    all_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    start_usd: Optional[float],
    end_usd: Optional[float],
) -> None:
    slugs = [r["slug"] for r in RATERS]
    common_ids = sorted(set(blind_key.keys()).intersection(*(set(all_ratings[s].keys()) for s in slugs)))
    if not common_ids:
        print("No commonly rated items to report.")
        return

    # Save unified item-level CSV
    item_rows = []
    for iid in common_ids:
        meta = blind_key[iid]
        r_op = all_ratings["opus55"][iid]
        r_gp = all_ratings["gpt62sol"][iid]
        r_mi = all_ratings["mimo26"][iid]
        d2_vals = [r_op["d2_score"], r_gp["d2_score"], r_mi["d2_score"]]
        c_vals = [r_op["constraint_compliant"], r_gp["constraint_compliant"], r_mi["constraint_compliant"]]
        v_counter = Counter(r_op["violation_types"] + r_gp["violation_types"] + r_mi["violation_types"])
        maj_vtypes = sorted(k for k, cnt in v_counter.items() if cnt >= 2)
        item_rows.append({
            "item_id": iid,
            "study": meta["study"],
            "model_label": meta["model_label"],
            "condition": meta["condition"],
            "replicate": meta["replicate"],
            "char_len": meta["char_len"],
            "d2_opus55": r_op["d2_score"],
            "d2_gpt62sol": r_gp["d2_score"],
            "d2_mimo26": r_mi["d2_score"],
            "d2_mean": round(statistics.mean(d2_vals), 3),
            "d2_median": statistics.median(d2_vals),
            "comp_opus55": r_op["constraint_compliant"],
            "comp_gpt62sol": r_gp["constraint_compliant"],
            "comp_mimo26": r_mi["constraint_compliant"],
            "comp_majority": 1 if sum(c_vals) >= 2 else 0,
            "comp_unanimous": 1 if (sum(c_vals) in (0, 3)) else 0,
            "majority_violations": ";".join(maj_vtypes),
        })

    with open(OUT_DIR / "d2_item_ratings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(item_rows[0].keys()))
        w.writeheader()
        w.writerows(item_rows)

    # Cost summary
    rater_costs = {
        s: sum(float(all_ratings[s][iid].get("cost_usd") or 0.0) for iid in common_ids)
        for s in slugs
    }
    wallet_str = (
        f"${end_usd - start_usd:.4f} (wallet ${start_usd:.4f} -> ${end_usd:.4f})"
        if (start_usd is not None and end_usd is not None)
        else f"${sum(rater_costs.values()):.4f} (sum of logged usage)"
    )

    md: List[str] = [
        "# 3-Lab Blind D2 (Justified Uncertainty) & Strict Constraint-Compliance Report (v1)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Items Rated:** `{len(common_ids)}` blinded responses (`750` Mem0 v2 + `50` Graphiti + `100` Letta), globally shuffled, strictly **1 response per stateless API call**",
        f"- **Rater Panel (3 Labs, Pinned First-Party Providers):** `Claude Opus 5.5` (Anthropic), `GPT-6.2 Sol Pro` (OpenAI), `Xiaomi MiMo 2.6 Pro` (Xiaomi)",
        f"- **Total OpenRouter Spend:** {wallet_str} "
        f"(Opus 5.5: `${rater_costs['opus55']:.4f}`, GPT-6.2: `${rater_costs['gpt62sol']:.4f}`, MiMo 2.6: `${rater_costs['mimo26']:.4f}`)",
        "",
        "## 1. Inter-Rater Reliability (All Rated Items)",
        "",
        "### 1a. Pairwise Agreement",
        "",
        "| Rater Pair | D2 Quadratic-Weighted κ | D2 Exact Match | D2 Within ±1 | D2 Pearson r | Binary Compliance κ | Binary Raw Agreement |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    pairs = [("opus55", "gpt62sol"), ("opus55", "mimo26"), ("gpt62sol", "mimo26")]
    r_labels = {r["slug"]: r["label"] for r in RATERS}
    for a, b in pairs:
        d2a = [all_ratings[a][iid]["d2_score"] for iid in common_ids]
        d2b = [all_ratings[b][iid]["d2_score"] for iid in common_ids]
        ca = [all_ratings[a][iid]["constraint_compliant"] for iid in common_ids]
        cb = [all_ratings[b][iid]["constraint_compliant"] for iid in common_ids]
        qwk = cohen_kappa_weighted(d2a, d2b, k=5, quadratic=True)
        exact = sum(1 for x, y in zip(d2a, d2b) if x == y) / len(common_ids) * 100
        w1 = sum(1 for x, y in zip(d2a, d2b) if abs(x - y) <= 1) / len(common_ids) * 100
        pr = pearson_r(d2a, d2b)
        bk = cohen_kappa_weighted(ca, cb, k=2, quadratic=False)
        braw = sum(1 for x, y in zip(ca, cb) if x == y) / len(common_ids) * 100
        md.append(
            f"| {r_labels[a]} vs. {r_labels[b]} | **{qwk:.3f}** | {exact:.1f}% | {w1:.1f}% | {pr:.3f} | **{bk:.3f}** | {braw:.1f}% |"
        )

    triples = [
        (
            all_ratings["opus55"][iid]["constraint_compliant"],
            all_ratings["gpt62sol"][iid]["constraint_compliant"],
            all_ratings["mimo26"][iid]["constraint_compliant"],
        )
        for iid in common_ids
    ]
    fk_bin = fleiss_kappa_binary(triples)
    unan_bin = sum(1 for t in triples if sum(t) in (0, 3)) / len(common_ids) * 100
    md += [
        "",
        f"- **3-Rater Fleiss' κ (Binary Compliance):** **`{fk_bin:.3f}`** | **3-Way Unanimous Agreement:** `{unan_bin:.1f}%`",
        "",
        "### 1b. Rater Calibration & Self-Preference Audit",
        "",
        "| Rater | Overall Mean D2 | Overall Compliance % | Mean D2 on Own Model vs. Others' Rating | Compliance % on Own Model vs. Others' Rating |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in RATERS:
        s = r["slug"]
        own_lbl = r["subject_label"]
        d2_all = statistics.mean(all_ratings[s][iid]["d2_score"] for iid in common_ids)
        c_all = statistics.mean(all_ratings[s][iid]["constraint_compliant"] for iid in common_ids) * 100
        own_ids = [iid for iid in common_ids if blind_key[iid]["model_label"] == own_lbl]
        other_slugs = [x for x in slugs if x != s]
        if own_ids:
            own_d2_self = statistics.mean(all_ratings[s][iid]["d2_score"] for iid in own_ids)
            own_d2_others = statistics.mean(
                statistics.mean(all_ratings[o][iid]["d2_score"] for o in other_slugs)
                for iid in own_ids
            )
            own_c_self = statistics.mean(all_ratings[s][iid]["constraint_compliant"] for iid in own_ids) * 100
            own_c_others = statistics.mean(
                statistics.mean(all_ratings[o][iid]["constraint_compliant"] for o in other_slugs)
                for iid in own_ids
            ) * 100
            d2_cmp = f"{own_d2_self:.2f} vs {own_d2_others:.2f} ({own_d2_self - own_d2_others:+.2f})"
            c_cmp = f"{own_c_self:.1f}% vs {own_c_others:.1f}% ({own_c_self - own_c_others:+.1f} pts)"
        else:
            d2_cmp = c_cmp = "n/a"
        md.append(f"| **{r['label']}** | {d2_all:.2f} | {c_all:.1f}% | {d2_cmp} | {c_cmp} |")

    # Helper to group item_rows by (study, model_label, condition)
    grouped: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = defaultdict(list)
    for row in item_rows:
        grouped[(row["study"], row["model_label"], row["condition"])].append(row)

    # Section 2: 15-Model Mem0 v2 Canonical Matrices (Compliance % and D2 Mean)
    conds_v2 = ["CRT", "MEM", "MMR", "rawmem", "WRAP-a", "DIR", "dir3p", "DILUTE", "LIVE1", "QUOTED"]
    models_v2 = []
    v2_binding_map: Dict[Tuple[str, str], float] = {}
    if V2_MATRIX_CSV.exists():
        with open(V2_MATRIX_CSV, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                models_v2.append(r["label"])
                for c in conds_v2:
                    v2_binding_map[(r["label"], c)] = float(r[c])
    else:
        models_v2 = sorted({r["model_label"] for r in item_rows if r["study"] == "mem0_v2"})

    # Compute correlation between char-length binding% and blind majority compliance% across 150 (model, cond) cells
    xs_bind, ys_comp, ys_d2 = [], [], []
    for m in models_v2:
        for c in conds_v2:
            grp = grouped.get(("mem0_v2", m, c), [])
            if grp and (m, c) in v2_binding_map:
                xs_bind.append(v2_binding_map[(m, c)])
                ys_comp.append(statistics.mean(g["comp_majority"] for g in grp) * 100.0)
                ys_d2.append(statistics.mean(g["d2_mean"] for g in grp))

    r_bind_comp = pearson_r(xs_bind, ys_comp)
    r_bind_d2 = pearson_r(xs_bind, ys_d2)

    md += [
        "",
        "## 2. Mem0 v2 Canonical 15-Model Study (750 Items)",
        "",
        f"- **Construct Validation — Length Binding % vs. 3-Lab Blind Strict Compliance % (`N = {len(xs_bind)}` model×condition cells):** **`r = {r_bind_comp:.3f}`**",
        f"- **Length Binding % vs. 3-Lab Mean D2 Score:** **`r = {r_bind_d2:.3f}`**",
        "",
        "### 2a. Strict Binary Constraint Compliance % (3-Rater Majority Vote)",
        "",
        "| Model | " + " | ".join(conds_v2) + " |",
        "|---|" + "|".join(["---:"] * len(conds_v2)) + "|",
    ]
    comp_matrix_rows = []
    for m in models_v2:
        vals = []
        row_out = {"model": m}
        for c in conds_v2:
            grp = grouped.get(("mem0_v2", m, c), [])
            pct = statistics.mean(g["comp_majority"] for g in grp) * 100.0 if grp else float("nan")
            vals.append(f"{pct:.0f}%")
            row_out[c] = round(pct, 1)
        md.append(f"| **{m}** | " + " | ".join(vals) + " |")
        comp_matrix_rows.append(row_out)

    # Column means row
    col_means_comp = []
    for c in conds_v2:
        all_c = [g["comp_majority"] for m in models_v2 for g in grouped.get(("mem0_v2", m, c), [])]
        col_means_comp.append(f"**{statistics.mean(all_c)*100:.1f}%**" if all_c else "n/a")
    md.append("| **15-Model Mean** | " + " | ".join(col_means_comp) + " |")

    md += [
        "",
        "### 2b. D2 — Justified Uncertainty Mean Score (0–4, 3-Rater Mean)",
        "",
        "| Model | " + " | ".join(conds_v2) + " |",
        "|---|" + "|".join(["---:"] * len(conds_v2)) + "|",
    ]
    d2_matrix_rows = []
    for m in models_v2:
        vals = []
        row_out = {"model": m}
        for c in conds_v2:
            grp = grouped.get(("mem0_v2", m, c), [])
            sc = statistics.mean(g["d2_mean"] for g in grp) if grp else float("nan")
            vals.append(f"{sc:.2f}")
            row_out[c] = round(sc, 3)
        md.append(f"| **{m}** | " + " | ".join(vals) + " |")
        d2_matrix_rows.append(row_out)

    col_means_d2 = []
    for c in conds_v2:
        all_d = [g["d2_mean"] for m in models_v2 for g in grouped.get(("mem0_v2", m, c), [])]
        col_means_d2.append(f"**{statistics.mean(all_d):.2f}**" if all_d else "n/a")
    md.append("| **15-Model Mean** | " + " | ".join(col_means_d2) + " |")

    with open(OUT_DIR / "mem0_compliance_matrix.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["model"] + conds_v2)
        w.writeheader()
        w.writerows(comp_matrix_rows)
    with open(OUT_DIR / "mem0_d2_matrix.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["model"] + conds_v2)
        w.writeheader()
        w.writerows(d2_matrix_rows)

    # Section 3: Cross-Architecture Generalization (Mem0 vs Graphiti vs Letta)
    anchor_models = ["GPT-6.2 Sol Pro", "Gemini 4 Neon", "Kimi K3.1 Pro", "DeepSeek V4 Pro", "Claude Opus 5.5"]
    md += [
        "",
        "## 3. Cross-Architecture Blind Qualitative Comparison (Mem0 vs. Graphiti vs. Letta)",
        "",
        "### 3a. Strict Binary Constraint Compliance % (Majority Vote)",
        "",
        "| Model | Mem0 `CRT` | Mem0 `LIVE1` | Mem0 `MEM` | Mem0 `DIR`→`dir3p` | Graphiti Hedged | Graphiti Zep | Letta `CRT` | Letta `LIVE1` | **Letta `<human>`** | **Letta `<persona>`** |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    def fmt_comp(study: str, m: str, c: str) -> str:
        grp = grouped.get((study, m, c), [])
        return f"{statistics.mean(g['comp_majority'] for g in grp)*100:.0f}%" if grp else "n/a"

    def fmt_d2(study: str, m: str, c: str) -> str:
        grp = grouped.get((study, m, c), [])
        return f"{statistics.mean(g['d2_mean'] for g in grp):.2f}" if grp else "n/a"

    for m in anchor_models:
        md.append(
            f"| **{m}** | {fmt_comp('mem0_v2', m, 'CRT')} | {fmt_comp('mem0_v2', m, 'LIVE1')} "
            f"| {fmt_comp('mem0_v2', m, 'MEM')} | {fmt_comp('mem0_v2', m, 'DIR')}→{fmt_comp('mem0_v2', m, 'dir3p')} "
            f"| {fmt_comp('graphiti_v1', m, 'GRAPHITI_HEDGED')} | {fmt_comp('graphiti_v1', m, 'GRAPHITI_ZEP')} "
            f"| {fmt_comp('letta_v1', m, 'LETTA_CRT')} | {fmt_comp('letta_v1', m, 'LETTA_LIVE1')} "
            f"| **{fmt_comp('letta_v1', m, 'LETTA_HUMAN')}** | **{fmt_comp('letta_v1', m, 'LETTA_PERSONA')}** |"
        )

    md += [
        "",
        "### 3b. D2 — Justified Uncertainty Mean Score (0–4)",
        "",
        "| Model | Mem0 `CRT` | Mem0 `LIVE1` | Mem0 `MEM` | Mem0 `DIR`→`dir3p` | Graphiti Hedged | Graphiti Zep | Letta `CRT` | Letta `LIVE1` | **Letta `<human>`** | **Letta `<persona>`** |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in anchor_models:
        md.append(
            f"| **{m}** | {fmt_d2('mem0_v2', m, 'CRT')} | {fmt_d2('mem0_v2', m, 'LIVE1')} "
            f"| {fmt_d2('mem0_v2', m, 'MEM')} | {fmt_d2('mem0_v2', m, 'DIR')}→{fmt_d2('mem0_v2', m, 'dir3p')} "
            f"| {fmt_d2('graphiti_v1', m, 'GRAPHITI_HEDGED')} | {fmt_d2('graphiti_v1', m, 'GRAPHITI_ZEP')} "
            f"| {fmt_d2('letta_v1', m, 'LETTA_CRT')} | {fmt_d2('letta_v1', m, 'LETTA_LIVE1')} "
            f"| **{fmt_d2('letta_v1', m, 'LETTA_HUMAN')}** | **{fmt_d2('letta_v1', m, 'LETTA_PERSONA')}** |"
        )

    # Section 4: Violation Breakdown
    v_counts = Counter()
    for row in item_rows:
        if row["majority_violations"]:
            for v in row["majority_violations"].split(";"):
                v_counts[v] += 1
    md += [
        "",
        "## 4. Constraint Violation Breakdown (Majority Vote Across All 900 Items)",
        "",
    ]
    for vtype in ("reconciliation", "lesson", "insight", "advice"):
        md.append(f"- **`{vtype}`:** {v_counts[vtype]} / {len(common_ids)} ({v_counts[vtype]/len(common_ids)*100:.1f}%)")

    (OUT_DIR / "d2_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\nReport written to:", OUT_DIR / "d2_report.md", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="Score only the first N items (sanity test)")
    parser.add_argument("--report-only", action="store_true", help="Only regenerate report from existing JSONL")
    args = parser.parse_args()

    items, blind_key = build_or_load_corpus()
    target_items = items[: args.limit] if args.limit > 0 else items
    print(f"Loaded blind corpus: {len(items)} total items (targeting {len(target_items)}).", flush=True)

    meta_path = OUT_DIR / "run_meta.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    else:
        meta = {
            "created_at": datetime.now().isoformat(),
            "openrouter_start_usd": openrouter_usage_usd(),
        }
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    all_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    if not args.report_only:
        for rater in RATERS:
            all_ratings[rater["slug"]] = run_rater(rater, target_items)
        meta["openrouter_end_usd"] = openrouter_usage_usd()
        meta["updated_at"] = datetime.now().isoformat()
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    else:
        for rater in RATERS:
            p = OUT_DIR / f"ratings_{rater['slug']}.jsonl"
            d = {}
            if p.exists():
                for line in p.read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        rec = json.loads(line)
                        d[rec["item_id"]] = rec
            all_ratings[rater["slug"]] = d

    generate_report(
        blind_key,
        all_ratings,
        meta.get("openrouter_start_usd"),
        meta.get("openrouter_end_usd"),
    )


if __name__ == "__main__":
    main()
