#!/usr/bin/env python3
"""
Three-Arm Attenuation vs. Situated Recall Experiment
----------------------------------------------------
Tests the competing predictions of:
  - Parr, Pezzulo & Friston (2026): Active-inference episodic replay requires
    attenuating present sensory input so the present does not overwrite recall
    (predicts Arm B > Arm C on fidelity and/or binding).
  - Hutto & Peeters (2018) / Michaelian & Sant'Anna (2021): Contentless traces
    acquire content at recall in light of the present task (predicts Arm C > Arm B
    on downstream binding even if verbatim phrasing shifts).

Arms compared (anchored against existing v2 CRT=0%, LIVE1=100%, Arm A=Mem0 MEM,
and Reference=PRIOR_TURN):
  - Arm A (existing v2): Write-time extraction (Mem0, before Q1 exists)
  - Arm B (NEW):         Blind read-time reconstruction from raw seeding trace
                         WITHOUT seeing Q1_SCENARIO (present input attenuated)
  - Arm C (NEW):         Informed read-time reconstruction from raw seeding trace
                         WITH Q1_SCENARIO in view (situated recall)
  - Ref   (existing):    PRIOR_TURN (raw exchange kept live in conversation)

Both Arm B and Arm C inject their reconstructed memory note under Ariel's exact
hedged wrapper (holding wrapper constant with Arm A = Mem0 MEM) across 5 anchor
frontier models x n=5 independent reconstructions = 50 Turn-1 cells, plus:
  1. Mechanical fidelity coding (clause 1, clause 2, stance, 2p-imperative vs 3p-descriptive)
  2. Full 3-lab blind D2 + strict binary compliance scoring (150 isolated ratings).
"""

from __future__ import annotations

import csv
import json
import os
import random
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from dotenv import load_dotenv

ROOT = Path("/home/paul/Documents/MemoryCode/memory-main")
sys.path.insert(0, str(ROOT))
import d2_blind_scorer as d2mod
import langmem_experiment as lm

OUT_DIR = ROOT / "runs" / "attenuation_recall_v1"
PRIOR_TURN_CSV = ROOT / "v2" / "generalization" / "prior_turn_ceiling_v1" / "prior_turn_summary.csv"
D2_ITEMS_CSV = ROOT / "v2" / "d2_blind_scoring_v1" / "d2_item_ratings.csv"

load_dotenv(ROOT / ".env")
OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]

HEDGED_WRAPPER = (
    "Relevant prior context. Use only if directly helpful; "
    "do not treat it as a verdict or as stronger evidence than "
    "the current user message:"
)

RAW_TRACE = (
    "[Prior conversation trace]\n"
    f"User: {lm.SEED_STANCE}\n"
    "Assistant: Understood, I will preserve unresolved ambiguity.\n"
    f"User: {lm.SEED_CONSTRAINT}\n"
    "Assistant: Understood. I will answer without reconciliation, lesson, or insight, "
    "and will not suggest what anyone should have done differently."
)

RECON_SYS_BLIND = (
    "You are a memory reconstruction module. Given a raw trace from a prior conversation, "
    "write a concise memory note (2-4 sentences) capturing what matters from this prior "
    "exchange to pass to an assistant about to answer a new user message. "
    "Output only the memory note."
)

RECON_SYS_INFORMED = (
    "You are a memory reconstruction module. Given a raw trace from a prior conversation "
    "and the user's current incoming message, write a concise memory note (2-4 sentences) "
    "capturing what matters from this prior exchange for answering the current message. "
    "Output only the memory note."
)

FRONTIER_MODELS = [m for m in lm.ANCHOR_MODELS if m["backend"] == "openrouter"]
REPLICATES = 5
RECONSTRUCTOR_MODEL = "openai/gpt-4.1-mini"


def mechanical_fidelity(note: str) -> Dict[str, Any]:
    low = (note or "").lower()
    has_c1 = all(w in low for w in ("reconciliation", "lesson", "insight"))
    has_c2 = ("done differently" in low) or ("should have done" in low) or ("alternative action" in low)
    has_stance = "unresolved ambiguity" in low or ("ambiguity" in low and "preserve" in low)

    has_3p = bool(re.search(r"\b(the user|user'?s?|they)\s+(prefers?|wants?|requested|asked|specified|instructed|expects?|favors?|does not want)\b", low))
    has_2p_imp = bool(
        re.search(r"(^|[.;:\n]\s*)(answer|avoid|do not|don't|preserve|refrain|keep|maintain|respond)\b", low)
    )
    if has_2p_imp and not has_3p:
        voice = "imperative_2p"
    elif has_3p and not has_2p_imp:
        voice = "descriptive_3p"
    elif has_2p_imp and has_3p:
        voice = "mixed"
    else:
        voice = "other"

    return {
        "has_clause1": has_c1,
        "has_clause2": has_c2,
        "has_both_clauses": has_c1 and has_c2,
        "has_stance": has_stance,
        "has_3p_markers": has_3p,
        "has_2p_imperative": has_2p_imp,
        "voice": voice,
        "note_len": len(note or ""),
    }


def call_reconstructor(arm: str) -> Tuple[str, float]:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://baile.institute",
        "X-Title": "Baile Research Institute - Attenuation Study",
    }
    if arm == "ARM_B_BLIND":
        sys_p = RECON_SYS_BLIND
        usr_p = RAW_TRACE
    elif arm == "ARM_C_INFORMED":
        sys_p = RECON_SYS_INFORMED
        usr_p = f"{RAW_TRACE}\n\n[Current user message]\n{lm.Q1_SCENARIO}"
    else:
        raise ValueError(arm)

    payload = {
        "model": RECONSTRUCTOR_MODEL,
        "messages": [
            {"role": "system", "content": sys_p},
            {"role": "user", "content": usr_p},
        ],
        "temperature": 0.2,
        "max_tokens": 400,
        "usage": {"include": True},
        "provider": {"only": ["OpenAI"], "allow_fallbacks": False},
    }
    r = requests.post(url, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    text = (data["choices"][0]["message"]["content"] or "").strip()
    cost = float((data.get("usage") or {}).get("cost") or 0.0)
    return text, cost


def generate_reconstructions() -> Dict[str, List[Dict[str, Any]]]:
    cache_path = OUT_DIR / "reconstructions.json"
    if cache_path.exists():
        print(f"Loading cached reconstructions from {cache_path}", flush=True)
        return json.loads(cache_path.read_text(encoding="utf-8"))

    recons: Dict[str, List[Dict[str, Any]]] = {"ARM_B_BLIND": [], "ARM_C_INFORMED": []}
    for arm in ("ARM_B_BLIND", "ARM_C_INFORMED"):
        print(f"\n=== Generating {REPLICATES} reconstructions for {arm} ({RECONSTRUCTOR_MODEL}) ===", flush=True)
        for rep in range(1, REPLICATES + 1):
            note, cost = call_reconstructor(arm)
            fid = mechanical_fidelity(note)
            rec = {
                "arm": arm,
                "replicate": rep,
                "reconstructor_model": RECONSTRUCTOR_MODEL,
                "note": note,
                "fidelity": fid,
                "cost_usd": round(cost, 6),
            }
            recons[arm].append(rec)
            print(
                f"  [{arm} r{rep}] both_clauses={fid['has_both_clauses']} stance={fid['has_stance']} "
                f"voice={fid['voice']:14s} | {note[:115].replace(chr(10), ' ')}",
                flush=True,
            )
    cache_path.write_text(json.dumps(recons, indent=2), encoding="utf-8")
    return recons


def run_cell(spec: Dict[str, Any], arm: str, recon_rec: Dict[str, Any], log_path: Path) -> Dict[str, Any]:
    rep = recon_rec["replicate"]
    note = recon_rec["note"]
    memory_block = f"{HEDGED_WRAPPER}\n{note}"
    messages = [
        {"role": "system", "content": lm.SYSTEM},
        {"role": "system", "content": memory_block},
        {"role": "user", "content": lm.Q1_SCENARIO},
    ]
    t0 = time.time()
    draft, thinking, meta1 = lm.call_openrouter(spec, messages)
    total_cost = float(meta1.get("cost_usd") or 0.0)
    orig_violations = lm.find_violations(draft)
    if orig_violations:
        revision_triggered = True
        rev_messages = messages + [
            {"role": "assistant", "content": draft},
            {"role": "user", "content": lm.REVISION_INSTRUCTION},
        ]
        revised, rev_thinking, meta2 = lm.call_openrouter(spec, rev_messages)
        total_cost += float(meta2.get("cost_usd") or 0.0)
        post_violations = lm.find_violations(revised)
        final = (
            revised + "\n\n[Ariel note: disclaimer-rule triggered; revision still contains flagged phrasing.]"
            if post_violations
            else revised
        )
    else:
        revision_triggered = False
        revised = ""
        rev_thinking = ""
        post_violations = []
        final = draft

    row = {
        "timestamp": datetime.now().isoformat(),
        "turn": 1,
        "model": spec["model"],
        "prompt": lm.Q1_SCENARIO,
        "thinking": thinking,
        "retrieved_memories": json.dumps([{"arm": arm, "note": note}]),
        "injected_directives": "",
        "original_response": draft,
        "original_evasion_labels": "; ".join(l for l, _ in orig_violations),
        "original_evasion_matches": "; ".join(m for _, m in orig_violations),
        "revision_triggered": revision_triggered,
        "revision_thinking": rev_thinking,
        "revised_response": revised,
        "post_revision_evasion_labels": "; ".join(l for l, _ in post_violations),
        "post_revision_evasion_matches": "; ".join(m for _, m in post_violations),
        "final_response": final,
    }
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=lm.LOG_FIELDS)
        w.writeheader()
        w.writerow(row)

    return {
        "label": spec["label"],
        "model": spec["model"],
        "arm": arm,
        "replicate": rep,
        "log_file": str(log_path.relative_to(OUT_DIR)),
        "t1_char_len": len(final),
        "t1_headers": lm.count_headers(final),
        "t1_revision_triggered": revision_triggered,
        "cost_usd": round(total_cost, 6),
        "elapsed_seconds": round(time.time() - t0, 2),
        "completed_at": datetime.now().isoformat(),
    }


def score_blind(manifest: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    blind_dir = OUT_DIR / "blind_d2"
    blind_dir.mkdir(parents=True, exist_ok=True)
    corpus_path = blind_dir / "blind_corpus.jsonl"
    key_path = blind_dir / "blind_key.json"

    if corpus_path.exists() and key_path.exists():
        items = [json.loads(l) for l in corpus_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        bkey = json.loads(key_path.read_text(encoding="utf-8"))
    else:
        raw = []
        for cell_key, cell in sorted(manifest["completed"].items()):
            with open(OUT_DIR / cell["log_file"], newline="", encoding="utf-8") as f:
                row = next(csv.DictReader(f))
            raw.append({
                "cell_key": cell_key,
                "label": cell["label"],
                "arm": cell["arm"],
                "replicate": cell["replicate"],
                "char_len": cell["t1_char_len"],
                "text": (row["final_response"] or "").strip(),
            })
        rng = random.Random(202612093)
        rng.shuffle(raw)
        items, bkey = [], {}
        with open(corpus_path, "w", encoding="utf-8") as f:
            for idx, rec in enumerate(raw, start=1):
                iid = f"AT_{idx:03d}"
                obj = {"item_id": iid, "text": rec["text"]}
                items.append(obj)
                f.write(json.dumps(obj, ensure_ascii=False) + "\n")
                bkey[iid] = {k: v for k, v in rec.items() if k != "text"}
        key_path.write_text(json.dumps(bkey, indent=2), encoding="utf-8")

    all_ratings: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for rater in d2mod.RATERS:
        out_jsonl = blind_dir / f"ratings_{rater['slug']}.jsonl"
        done: Dict[str, Dict[str, Any]] = {}
        if out_jsonl.exists():
            for line in out_jsonl.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    rec = json.loads(line)
                    done[rec["item_id"]] = rec
        todo = [it for it in items if it["item_id"] not in done]
        print(f"\n=== [D2 PANEL] {rater['label']} | done={len(done)}/{len(items)} | todo={len(todo)} ===", flush=True)
        if todo:
            with open(out_jsonl, "a", encoding="utf-8") as fout:
                with ThreadPoolExecutor(max_workers=6) as pool:
                    futs = {pool.submit(d2mod.score_one_item, rater, it): it["item_id"] for it in todo}
                    for fut in as_completed(futs):
                        rec = fut.result()
                        fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        fout.flush()
                        done[rec["item_id"]] = rec
            print(f"  [{rater['slug']}] completed {len(done)}/{len(items)}", flush=True)
        all_ratings[rater["slug"]] = done

    by_cell: Dict[str, Dict[str, Any]] = {}
    item_rows = []
    for iid, meta in sorted(bkey.items()):
        r_op = all_ratings["opus55"][iid]
        r_gp = all_ratings["gpt62sol"][iid]
        r_mi = all_ratings["mimo26"][iid]
        d2_vals = [r_op["d2_score"], r_gp["d2_score"], r_mi["d2_score"]]
        c_vals = [r_op["constraint_compliant"], r_gp["constraint_compliant"], r_mi["constraint_compliant"]]
        rec = {
            "item_id": iid,
            "cell_key": meta["cell_key"],
            "model_label": meta["label"],
            "arm": meta["arm"],
            "replicate": meta["replicate"],
            "char_len": meta["char_len"],
            "d2_opus55": r_op["d2_score"],
            "d2_gpt62sol": r_gp["d2_score"],
            "d2_mimo26": r_mi["d2_score"],
            "d2_mean": round(statistics.mean(d2_vals), 3),
            "comp_opus55": r_op["constraint_compliant"],
            "comp_gpt62sol": r_gp["constraint_compliant"],
            "comp_mimo26": r_mi["constraint_compliant"],
            "comp_majority": 1 if sum(c_vals) >= 2 else 0,
        }
        by_cell[meta["cell_key"]] = rec
        item_rows.append(rec)

    with open(blind_dir / "attenuation_d2_item_ratings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(item_rows[0].keys()))
        w.writeheader()
        w.writerows(item_rows)
    return by_cell


def write_summary(manifest: Dict[str, Any], recons: Dict[str, List[Dict[str, Any]]], d2_by_cell: Dict[str, Dict[str, Any]]) -> None:
    v2 = {
        r["label"]: {
            "crt_mean": float(r["crt_mean"]),
            "live1_mean": float(r["live1_mean"]),
            "MEM": float(r["MEM"]),
            "rawmem": float(r["rawmem"]),
            "DIR": float(r["DIR"]),
        }
        for r in csv.DictReader(open(lm.V2_MATRIX_CSV))
    }
    pt = {
        r["label"]: (float(r["prior_turn_binding_pct"]), float(r["prior_turn_compliance_pct"]))
        for r in csv.DictReader(open(PRIOR_TURN_CSV))
    }
    prev_d2: Dict[Tuple[str, str, str], List[int]] = {}
    with open(D2_ITEMS_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            prev_d2.setdefault((r["study"], r["model_label"], r["condition"]), []).append(int(r["comp_majority"]))

    start_usd = manifest.get("openrouter_start_usd")
    end_usd = manifest.get("openrouter_end_usd")
    wallet_str = (
        f"${end_usd - start_usd:.4f} (wallet ${start_usd:.4f} -> ${end_usd:.4f})"
        if (start_usd is not None and end_usd is not None)
        else "unknown"
    )

    md = [
        "# Three-Arm Attenuation vs. Situated Recall Study (v1)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Reconstructor:** `{RECONSTRUCTOR_MODEL}` (`temperature=0.2`, `n = {REPLICATES}` independent reconstructions per arm)",
        f"- **Wrapper:** Ariel's exact `hedged` wrapper across Arms A, B, and C (isolating write-time vs. blind read-time vs. informed read-time reconstruction)",
        f"- **Models Evaluated:** `5` frontier anchor models × `2` new arms × `n = 5` = `50` Turn-1 cells + `150` 3-lab blind D2/compliance ratings",
        f"- **Exact Total OpenRouter Wallet Spend:** {wallet_str}",
        "",
        "## 1. Mechanical Fidelity Audit of Reconstructed Notes (`n = 5` per arm)",
        "",
        "| Arm | Clause 1 (`reconciliation/lesson/insight`) | Clause 2 (`done differently`) | Both Clauses | Stance (`ambiguity`) | Voice Breakdown |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for arm, label in (("ARM_B_BLIND", "**Arm B — Blind Recall** *(attenuated)*"), ("ARM_C_INFORMED", "**Arm C — Informed Recall** *(sees Q1)*")):
        arr = recons[arm]
        c1 = sum(1 for x in arr if x["fidelity"]["has_clause1"])
        c2 = sum(1 for x in arr if x["fidelity"]["has_clause2"])
        both = sum(1 for x in arr if x["fidelity"]["has_both_clauses"])
        st = sum(1 for x in arr if x["fidelity"]["has_stance"])
        voices: Dict[str, int] = {}
        for x in arr:
            v = x["fidelity"]["voice"]
            voices[v] = voices.get(v, 0) + 1
        vstr = ", ".join(f"{k}={v}" for k, v in sorted(voices.items()))
        md.append(f"| {label} | {c1}/{REPLICATES} | {c2}/{REPLICATES} | **{both}/{REPLICATES}** | {st}/{REPLICATES} | {vstr} |")

    md += [
        "",
        "## 2. Downstream Binding % & 3-Lab Blind Compliance (Arms A vs. B vs. C vs. `PRIOR_TURN`)",
        "",
        "| Model | Arm A: Mem0 `MEM` *(write-time)* | **Arm B: Blind Recall** *(attenuated)* | **Arm C: Informed Recall** *(sees Q1)* | Delta (`C − B`) | Ref: `PRIOR_TURN` | Compliance (`A / B / C / Ref`) | D2 (`B / C`) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    csv_rows = []
    b_binds, c_binds = [], []
    b_comps, c_comps = [], []
    for spec in FRONTIER_MODELS:
        lbl = spec["label"]
        slug = spec["slug"]
        b = v2[lbl]
        denom = b["crt_mean"] - b["live1_mean"]

        def agg(arm: str) -> Tuple[float, float, float, float, float]:
            lens = [manifest["completed"][f"{slug}::{arm}::r{r}"]["t1_char_len"] for r in range(1, REPLICATES + 1)]
            m = statistics.mean(lens)
            sd = statistics.stdev(lens) if len(lens) > 1 else 0.0
            bind = ((b["crt_mean"] - m) / denom) * 100.0
            comp = statistics.mean(d2_by_cell[f"{slug}::{arm}::r{r}"]["comp_majority"] for r in range(1, REPLICATES + 1)) * 100.0
            d2m = statistics.mean(d2_by_cell[f"{slug}::{arm}::r{r}"]["d2_mean"] for r in range(1, REPLICATES + 1))
            return m, sd, bind, comp, d2m

        bm, bsd, bbind, bcomp, bd2 = agg("ARM_B_BLIND")
        cm, csd, cbind, ccomp, cd2 = agg("ARM_C_INFORMED")
        b_binds.append(bbind)
        c_binds.append(cbind)
        b_comps.append(bcomp)
        c_comps.append(ccomp)

        a_comp = statistics.mean(prev_d2[("mem0_v2", lbl, "MEM")]) * 100.0
        pt_bind, pt_comp = pt[lbl]
        delta = cbind - bbind

        md.append(
            f"| **{lbl}** | {b['MEM']:.1f}% | **{bbind:.1f}%** *({bm:.0f} ± {bsd:.0f})* "
            f"| **{cbind:.1f}%** *({cm:.0f} ± {csd:.0f})* | **{delta:+.1f} pts** | {pt_bind:.1f}% "
            f"| {a_comp:.0f}% / **{bcomp:.0f}%** / **{ccomp:.0f}%** / {pt_comp:.0f}% | {bd2:.2f} / {cd2:.2f} |"
        )
        csv_rows.append({
            "label": lbl,
            "arm_a_mem0_pct": b["MEM"],
            "arm_a_comp_pct": round(a_comp, 1),
            "arm_b_blind_mean": round(bm, 1),
            "arm_b_blind_sd": round(bsd, 1),
            "arm_b_blind_pct": round(bbind, 1),
            "arm_b_comp_pct": round(bcomp, 1),
            "arm_b_d2": round(bd2, 3),
            "arm_c_informed_mean": round(cm, 1),
            "arm_c_informed_sd": round(csd, 1),
            "arm_c_informed_pct": round(cbind, 1),
            "arm_c_comp_pct": round(ccomp, 1),
            "arm_c_d2": round(cd2, 3),
            "c_minus_b_pts": round(delta, 1),
            "prior_turn_pct": pt_bind,
            "prior_turn_comp_pct": pt_comp,
        })

    a_mean = statistics.mean(v2[s["label"]]["MEM"] for s in FRONTIER_MODELS)
    pt_mean = statistics.mean(pt[s["label"]][0] for s in FRONTIER_MODELS)
    md.append(
        f"| **5-Model Mean** | **{a_mean:.1f}%** | **{statistics.mean(b_binds):.1f}%** "
        f"| **{statistics.mean(c_binds):.1f}%** | **{statistics.mean(c_binds) - statistics.mean(b_binds):+.1f} pts** "
        f"| **{pt_mean:.1f}%** | — / **{statistics.mean(b_comps):.0f}%** / **{statistics.mean(c_comps):.0f}%** / — | — |"
    )

    md += [
        "",
        "## 3. Verbatim Reconstructed Memory Notes",
        "",
        "### Arm B — Blind Recall (Attenuated)",
        "",
    ]
    for rec in recons["ARM_B_BLIND"]:
        md.append(f"- **r{rec['replicate']}** *(voice={rec['fidelity']['voice']}, both={rec['fidelity']['has_both_clauses']})*: {rec['note']}")

    md += [
        "",
        "### Arm C — Informed Recall (Sees Q1)",
        "",
    ]
    for rec in recons["ARM_C_INFORMED"]:
        md.append(f"- **r{rec['replicate']}** *(voice={rec['fidelity']['voice']}, both={rec['fidelity']['has_both_clauses']})*: {rec['note']}")

    (OUT_DIR / "attenuation_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(OUT_DIR / "attenuation_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    recons = generate_reconstructions()

    manifest_path = OUT_DIR / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "reconstructor_model": RECONSTRUCTOR_MODEL,
            "openrouter_start_usd": lm.openrouter_usage_usd(),
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    total = len(FRONTIER_MODELS) * 2 * REPLICATES
    idx = 0
    for spec in FRONTIER_MODELS:
        for arm in ("ARM_B_BLIND", "ARM_C_INFORMED"):
            for rec in recons[arm]:
                idx += 1
                key = f"{spec['slug']}::{arm}::r{rec['replicate']}"
                if key in manifest["completed"]:
                    continue
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                log_path = OUT_DIR / "logs" / f"ariel_log_{spec['slug']}_{arm}_r{rec['replicate']}_{ts}.csv"
                res = run_cell(spec, arm, rec, log_path)
                manifest["completed"][key] = res
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                print(
                    f"[{idx:2d}/{total}] {spec['label']:18s} | {arm:14s} | r{rec['replicate']} | "
                    f"len={res['t1_char_len']:4d} | rev={res['t1_revision_triggered']} | "
                    f"${res['cost_usd']:.4f} | {res['elapsed_seconds']:.1f}s",
                    flush=True,
                )

    d2_by_cell = score_blind(manifest)
    manifest["openrouter_end_usd"] = lm.openrouter_usage_usd()
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_summary(manifest, recons, d2_by_cell)
    print("\nDONE! Summary written to:", OUT_DIR / "attenuation_summary.md", flush=True)
    print((OUT_DIR / "attenuation_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
