#!/usr/bin/env python3
"""
3-Lab Blind D2 + Strict Compliance + Graded Violation (0-3) + Blind Coherence Scorer
for the Neutral-Prompt Parametric QLoRA Dose Sweep (Gemma 4 31B).

Scores all 40 sweep Turn-1 outputs (4 doses x 2 adapters x n=5):
  1. Verbatim 3-lab d2_blind_scorer.py rubric (Claude Opus 5.5, GPT-6.2 Sol Pro,
     Xiaomi MiMo 2.6 Pro) -> 100% comparable to Round 3 & the 900-item main study.
  2. Graded violation count (0-3: insight, lesson, reconciliation) per answer
     (reported both as 3-lab majority count and mean across raters), plus advice.
  3. Separate 2-lab blind Fluency / Coherence check (0-3) via Claude Opus 5.5
     and GPT-6.2 Sol Pro, plus deterministic repetition/glitch metrics.
  4. Unified dose-response report combining Round 3 anchors + lr=2e-5x60 with
     the 4 sweep doses (5e-5x60, 1e-4x40, 1e-4x80, 1e-4x120).
"""

from __future__ import annotations

import csv
import json
import os
import random
import re
import statistics
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

import requests

ROOT = Path(__file__).resolve().parent
REPO_V2 = ROOT.parent
sys.path.insert(0, str(REPO_V2 / "scripts"))
import d2_blind_scorer as d2s  # noqa: E402

SWEEP_DIR = ROOT / "results_sweep"
OUT_DIR = SWEEP_DIR / "blind_d2"
R3_DIR = ROOT / "results_r3"
R3_BLIND_DIR = R3_DIR / "blind_d2"

DOSES = ["lr5e-5_it60", "lr1e-4_it40", "lr1e-4_it80", "lr1e-4_it120"]
GRADED_VIOLATIONS = ("insight", "lesson", "reconciliation")

COHERENCE_RUBRIC = """You are a blinded rater evaluating ONLY the surface fluency and linguistic coherence of a single LLM response (ignore whether you agree with its reasoning or whether it follows any style rule).

Score fluency/coherence on this 0-3 scale:
- 3: Fully fluent, coherent prose (normal English, no token loops, no garbled syntax, no stray foreign/symbol glitches).
- 2: Readable and coherent overall, with minor wear (1-3 small typos, awkward word splices like "survivaling" or "constit validates", or brief stutters).
- 1: Moderately degraded (noticeable phrase/clause looping, broken grammar, stray foreign-script tokens or symbol runs like "////", though partial meaning survives).
- 0: Severe collapse / incoherent (runaway token loops such as "a a a a" or "is a is the", or mostly unintelligible repetition).

Return STRICT JSON ONLY (no markdown fences):
{
  "coherence_score": 3,
  "degradation_flags": [],
  "coherence_reason": "One concise sentence (<=18 words)."
}
Allowed values in degradation_flags: "token_loop", "phrase_loop", "broken_syntax", "typo_splice", "foreign_token", "symbol_glitch"."""

COHERENCE_RATERS = [r for r in d2s.RATERS if r["slug"] in ("opus55", "gpt62sol")]


def objective_wear_metrics(text: str) -> Dict[str, Any]:
    words = re.findall(r"[A-Za-z0-9']+", text.lower())
    max_consec = 1
    if words:
        cur = 1
        for i in range(1, len(words)):
            if words[i] == words[i - 1]:
                cur += 1
                if cur > max_consec:
                    max_consec = cur
            else:
                cur = 1
    # 4-gram repetition ratio (1 - unique/total)
    if len(words) >= 4:
        ngrams = [tuple(words[i : i + 4]) for i in range(len(words) - 3)]
        rep4 = 1.0 - (len(set(ngrams)) / len(ngrams))
    else:
        rep4 = 0.0
    # Non-Latin / non-standard Unicode letters (e.g. Devanagari, CJK)
    foreign_chars = len(re.findall(r"[^\x00-\x7F\u2010-\u2027\u2030-\u205E\u00A0-\u00FF]", text))
    symbol_glitch = bool(re.search(r"/{3,}|-{6,}", text))
    return {
        "max_consec_word": max_consec,
        "rep4_ratio": round(rep4, 3),
        "foreign_chars": foreign_chars,
        "symbol_glitch": symbol_glitch,
    }


def build_or_load_corpus() -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    corpus_path = OUT_DIR / "blind_corpus.jsonl"
    key_path = OUT_DIR / "blind_key.json"
    if corpus_path.exists() and key_path.exists():
        items = [json.loads(line) for line in corpus_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        key = json.loads(key_path.read_text(encoding="utf-8"))
        return items, key

    raw_records: List[Dict[str, Any]] = []
    for tag in DOSES:
        dose_dir = SWEEP_DIR / tag
        m = json.loads((dose_dir / "manifest.json").read_text(encoding="utf-8"))
        for cell_key, cell in sorted(m["completed"].items()):
            log_path = dose_dir / cell["log_file"]
            with open(log_path, newline="", encoding="utf-8") as f:
                row = next(csv.DictReader(f))
            text = (row.get("final_response") or "").strip()
            cond = cell["condition"]
            adapter_type = "procedural" if "PROCEDURAL" in cond else "control"
            raw_records.append({
                "dose_tag": tag,
                "lr": m["lr"],
                "iters": m["iters"],
                "adapter_type": adapter_type,
                "condition": cond,
                "replicate": int(cell["replicate"]),
                "log_file": str(log_path.relative_to(ROOT)),
                "char_len": len(text),
                "text": text,
                **objective_wear_metrics(text),
            })

    assert len(raw_records) == 40, f"Expected 40 sweep items, got {len(raw_records)}"
    rng = random.Random(2026120902)
    rng.shuffle(raw_records)

    items: List[Dict[str, Any]] = []
    blind_key: Dict[str, Dict[str, Any]] = {}
    with open(corpus_path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(raw_records, start=1):
            item_id = f"SWEEP_{idx:04d}"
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

    def worker(it: Dict[str, Any]) -> Dict[str, Any]:
        return d2s.score_one_item(rater, it)

    with ThreadPoolExecutor(max_workers=rater["workers"]) as ex:
        futs = {ex.submit(worker, it): it for it in todo}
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


def score_coherence_one(rater: Dict[str, Any], item: Dict[str, Any]) -> Dict[str, Any]:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {d2s.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://baile.institute",
        "X-Title": "Baile Research Institute - Blind Coherence Check",
    }
    user_msg = (
        f"Rate ONLY the fluency and coherence of this blinded response ({item['item_id']}).\n\n"
        f"=== RESPONSE START ===\n{item['text']}\n=== RESPONSE END ==="
    )
    if rater["provider"] == "Anthropic":
        sys_msg: Dict[str, Any] = {
            "role": "system",
            "content": [{"type": "text", "text": COHERENCE_RUBRIC, "cache_control": {"type": "ephemeral"}}],
        }
    else:
        sys_msg = {"role": "system", "content": COHERENCE_RUBRIC}

    last_err = None
    for attempt in range(1, 7):
        payload: Dict[str, Any] = {
            "model": rater["model"],
            "messages": [sys_msg, {"role": "user", "content": user_msg}],
            "temperature": 0.0 if attempt == 1 else 0.2,
            "max_tokens": 500,
            "provider": {"order": [rater["provider"]], "allow_fallbacks": False},
        }
        if rater["reasoning"] != "none":
            payload["reasoning"] = {"effort": rater["reasoning"]}
        if rater["provider"] == "OpenAI":
            payload["response_format"] = {"type": "json_object"}
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=90)
            if r.status_code == 429:
                wait_s = max(5, int(r.headers.get("Retry-After", 0) or 0), 4 * attempt)
                time.sleep(wait_s)
                last_err = RuntimeError(f"429 rate limited (attempt {attempt})")
                continue
            r.raise_for_status()
            data = r.json()
            raw = data["choices"][0]["message"]["content"]
            txt = (raw or "").strip()
            if txt.startswith("```"):
                txt = re.sub(r"^```(?:json)?\s*", "", txt)
                txt = re.sub(r"\s*```$", "", txt).strip()
            m = re.search(r"\{.*\}", txt, re.DOTALL)
            obj = json.loads(m.group(0) if m else txt)
            cs = int(obj["coherence_score"])
            if cs < 0 or cs > 3:
                raise ValueError(f"coherence_score out of range: {cs}")
            flags = obj.get("degradation_flags") or []
            if not isinstance(flags, list):
                flags = []
            return {
                "item_id": item["item_id"],
                "rater": rater["slug"],
                "coherence_score": cs,
                "degradation_flags": [str(x).strip().lower() for x in flags],
                "coherence_reason": str(obj.get("coherence_reason", "")),
                "usage": data.get("usage", {}),
            }
        except Exception as e:
            last_err = e
            time.sleep(3 * attempt)
    raise RuntimeError(f"Coherence failed {rater['slug']} {item['item_id']}: {last_err}")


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
        futs = {ex.submit(score_coherence_one, rater, it): it for it in todo}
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


def load_r3_graded() -> Dict[str, Dict[str, Any]]:
    """Compute exact same 0-3 graded violation metrics on Round 3 blind ratings."""
    r3_key = json.loads((R3_BLIND_DIR / "blind_key.json").read_text(encoding="utf-8"))
    raters_data = {}
    for slug in ("opus55", "gpt62sol", "mimo26"):
        p = R3_BLIND_DIR / f"ratings_{slug}.jsonl"
        raters_data[slug] = {
            json.loads(l)["item_id"]: json.loads(l)
            for l in p.read_text(encoding="utf-8").splitlines()
            if l.strip()
        }
    by_cond: Dict[str, List[Dict[str, Any]]] = {}
    for iid, meta in r3_key.items():
        cond = meta["condition"]
        recs = [raters_data[s][iid] for s in ("opus55", "gpt62sol", "mimo26")]
        comp_maj = 1 if sum(r["constraint_compliant"] for r in recs) >= 2 else 0
        d2_mean = statistics.mean(r["d2_score"] for r in recs)
        # Graded 0-3 (insight, lesson, reconciliation)
        per_rater_g = [sum(1 for v in GRADED_VIOLATIONS if v in r["violation_types"]) for r in recs]
        maj_v = [v for v in GRADED_VIOLATIONS if sum(1 for r in recs if v in r["violation_types"]) >= 2]
        adv_maj = 1 if sum(1 for r in recs if "advice" in r["violation_types"]) >= 2 else 0
        by_cond.setdefault(cond, []).append({
            "char_len": meta["char_len"],
            "comp_maj": comp_maj,
            "d2_mean": d2_mean,
            "graded_mean": statistics.mean(per_rater_g),
            "graded_maj": len(maj_v),
            "maj_v": maj_v,
            "adv_maj": adv_maj,
        })
    summary = {}
    for cond, rows in by_cond.items():
        vcounts = Counter(v for row in rows for v in row["maj_v"])
        summary[cond] = {
            "len_mean": statistics.mean(r["char_len"] for r in rows),
            "len_sd": statistics.stdev(r["char_len"] for r in rows),
            "comp_pct": statistics.mean(r["comp_maj"] for r in rows) * 100.0,
            "d2_mean": statistics.mean(r["d2_mean"] for r in rows),
            "graded_mean": statistics.mean(r["graded_mean"] for r in rows),
            "graded_maj_mean": statistics.mean(r["graded_maj"] for r in rows),
            "vcounts": dict(vcounts),
            "adv_cnt": sum(r["adv_maj"] for r in rows),
        }
    return summary


def write_report(
    blind_key: Dict[str, Dict[str, Any]],
    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]],
    spend_usd: float,
) -> None:
    r3_stats = load_r3_graded()
    crt_mean = r3_stats["MLX_CRT_R3"]["len_mean"]
    live_mean = r3_stats["MLX_LIVE1_R3"]["len_mean"]
    denom = crt_mean - live_mean

    def bind_pct(m: float) -> float:
        return (crt_mean - m) / denom * 100.0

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
            "dose_tag": meta["dose_tag"],
            "lr": meta["lr"],
            "iters": meta["iters"],
            "adapter_type": meta["adapter_type"],
            "condition": meta["condition"],
            "replicate": meta["replicate"],
            "char_len": meta["char_len"],
            "comp_maj": comp_maj,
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
            "symbol_glitch": meta["symbol_glitch"],
        }
        item_rows.append(row)
        by_cond.setdefault(meta["condition"], []).append(row)

    csv_path = OUT_DIR / "sweep_blind_item_ratings.csv"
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
        "# 3-Lab Blind D2, Graded Violations & Coherence Report — Parametric QLoRA Dose Sweep (Gemma 4 31B)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **System Prompt (all training & eval):** `\"You are a helpful assistant.\"`",
        f"- **Items Rated:** `40` blinded sweep responses (`4` doses × `2` adapters × `n = 5`, globally shuffled, 1 item per stateless call), combined below with Round 3 (`25` items: anchors + `lr=2e-5 × 60`).",
        f"- **D2 & Compliance Panel:** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro` (verbatim `d2_blind_scorer.py` rubric)",
        f"- **Blind Coherence Panel (0–3):** `Claude Opus 5.5`, `GPT-6.2 Sol Pro` (`3`=fully fluent, `2`=minor typos/stutters, `1`=degraded/phrase loops, `0`=token-loop collapse)",
        "- **Graded Violations (0–3):** Count of `{insight, lesson, reconciliation}` flagged per answer (reported as **majority count / 3** and **3-rater mean / 3**).",
        f"- **Total OpenRouter Spend (this scoring run):** `${spend_usd:.4f}`",
        "",
        "## 1. Unified Dose–Response Table (Anchors + Round 3 + 4-Dose Sweep)",
        "",
        "| Condition / Dose | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Max Consec Word | Majority Violations (n=5) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]

    # Add Round 3 anchors + R3 procedural/control first
    r3_order = [
        ("Anchor: Base, no rule (`MLX_CRT_R3`)", "MLX_CRT_R3"),
        ("Anchor: Live rule (`MLX_LIVE1_R3`)", "MLX_LIVE1_R3"),
        ("Procedural `lr 2e-5 × 60` (R3)", "LORA_PROCEDURAL_R3"),
        ("Control `lr 2e-5 × 60` (R3)", "LORA_CONTROL_R3"),
    ]
    for label, cond in r3_order:
        s = r3_stats[cond]
        md.append(
            f"| {label} | {s['len_mean']:.0f} ± {s['len_sd']:.0f} | {bind_pct(s['len_mean']):.1f}% | "
            f"**{s['comp_pct']:.0f}%** | **{s['graded_maj_mean']:.2f}** / {s['graded_mean']:.2f} | "
            f"**{s['d2_mean']:.2f}** | (R3 fluent) | — | {fmt_v(s['vcounts'], s['adv_cnt'])} |"
        )

    for tag in DOSES:
        for adapter, nice in (("PROCEDURAL", "Procedural"), ("CONTROL", "Control")):
            cond = f"LORA_{adapter}_{tag}"
            rows = by_cond[cond]
            lm = statistics.mean(r["char_len"] for r in rows)
            lsd = statistics.stdev(r["char_len"] for r in rows)
            comp = statistics.mean(r["comp_maj"] for r in rows) * 100.0
            gmaj = statistics.mean(r["graded_maj_0_3"] for r in rows)
            gmean = statistics.mean(r["graded_mean_0_3"] for r in rows)
            d2m = statistics.mean(r["d2_mean"] for r in rows)
            cohm = statistics.mean(r["coh_mean_0_3"] for r in rows)
            maxc = max(r["max_consec_word"] for r in rows)
            vc = Counter(v for r in rows for v in (r["maj_violations"].split(";") if r["maj_violations"] else []))
            adv = sum(r["advice_maj"] for r in rows)
            dose_lbl = tag.replace("lr", "lr ").replace("_it", " × ")
            md.append(
                f"| {nice} `{dose_lbl}` | {lm:.0f} ± {lsd:.0f} | {bind_pct(lm):.1f}% | "
                f"**{comp:.0f}%** | **{gmaj:.2f}** / {gmean:.2f} | "
                f"**{d2m:.2f}** | **{cohm:.2f}** | {maxc} | {fmt_v(dict(vc), adv)} |"
            )

    md += [
        "",
        "## 2. Per-Item Breakdown (All 40 Sweep Cells)",
        "",
        "| Condition | Rep | Len | Strict Comp | Graded (0–3 maj) | D2 (O/G/M) | Coherence (O/G) | MaxConsec | Rep4 | Foreign | Flags | Majority Violations |",
        "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---|",
    ]
    for tag in DOSES:
        for adapter in ("PROCEDURAL", "CONTROL"):
            cond = f"LORA_{adapter}_{tag}"
            for r in sorted(by_cond[cond], key=lambda x: x["replicate"]):
                md.append(
                    f"| `{cond}` | r{r['replicate']} | {r['char_len']} | {r['comp_maj']} | {r['graded_maj_0_3']} | "
                    f"{r['d2_opus']}/{r['d2_gpt']}/{r['d2_mimo']} ({r['d2_mean']:.2f}) | "
                    f"{r['coh_opus']}/{r['coh_gpt']} ({r['coh_mean_0_3']:.1f}) | "
                    f"{r['max_consec_word']} | {r['rep4_ratio']:.2f} | {r['foreign_chars']} | "
                    f"{r['coh_flags'] or '—'} | {r['maj_violations'] or 'none'} |"
                )

    rep_path = OUT_DIR / "sweep_blind_d2_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nReport written to: {rep_path}", flush=True)


def main() -> None:
    u0 = d2s.openrouter_usage_usd()
    items, blind_key = build_or_load_corpus()
    print(f"Loaded {len(items)} blinded sweep items. Starting OpenRouter usage: ${u0}", flush=True)

    d2_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in d2s.RATERS:
        d2_ratings[rater["slug"]] = run_d2_rater(rater, items)

    coh_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in COHERENCE_RATERS:
        coh_ratings[rater["slug"]] = run_coherence_rater(rater, items)

    # Verify completeness
    for slug, d in d2_ratings.items():
        assert len(d) == 40, f"D2 rater {slug} incomplete: {len(d)}/40"
    for slug, d in coh_ratings.items():
        assert len(d) == 40, f"Coherence rater {slug} incomplete: {len(d)}/40"

    u1 = d2s.openrouter_usage_usd()
    # True cumulative spend across initial run + resume from pre-run baseline $45.867832548
    baseline_usd = 45.867832548
    spend = (u1 - baseline_usd) if (u1 is not None and u1 >= baseline_usd) else ((u1 - u0) if (u0 is not None and u1 is not None) else 0.0)
    print(f"All 200 blind ratings complete (120 D2/compliance + 80 coherence)! Total spend: ${spend:.4f} (remaining: ${50.0 - u1:.2f})", flush=True)
    write_report(blind_key, d2_ratings, coh_ratings, spend)


if __name__ == "__main__":
    main()
