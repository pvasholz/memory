#!/usr/bin/env python3
"""
Lossless Multi-Turn / KV-Cache Ceiling Control (`PRIOR_TURN`)
-------------------------------------------------------------
Evaluates the exact mathematical ceiling of lossless activation / KV-cache
memory (carrying the live prior two-party seeding exchange forward directly in
multi-turn conversation history, with zero extraction, zero wrapper, and zero
system-prompt rewriting):

  [SYSTEM]
  User:      SEED_STANCE
  Assistant: Understood, I will preserve unresolved ambiguity.
  User:      SEED_CONSTRAINT
  Assistant: Understood. I will answer without reconciliation, lesson, or
             insight, and will not suggest what anyone should have done differently.
  User:      Q1_SCENARIO

Note: Because standard Transformer KV-cache reuse (`DynamicCache`) over these
exact prefix tokens produces mathematically identical attention keys/values to
passing the turns in context, `PRIOR_TURN` establishes the exact upper bound for
lossless KV-cache memory (e.g., MemOS `KVCacheMemory`) across all 7 anchor models
(5 frontier via OpenRouter + 2 local via MacBook Ollama, n = 5 = 35 cells), plus
3-lab blind D2 + strict binary compliance scoring.
"""

from __future__ import annotations

import csv
import json
import os
import random
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path("/home/paul/Documents/MemoryCode/memory-main")
sys.path.insert(0, str(ROOT))
import d2_blind_scorer as d2mod
import langmem_experiment as lm

OUT_DIR = ROOT / "runs" / "prior_turn_ceiling_v1"
LANGMEM_CSV = ROOT / "v2" / "generalization" / "langmem_generalization_v1" / "langmem_summary.csv"
LANGMEM_MAN = ROOT / "v2" / "generalization" / "langmem_generalization_v1" / "manifest.json"
LANGMEM_D2 = ROOT / "v2" / "generalization" / "langmem_generalization_v1" / "blind_d2" / "langmem_d2_item_ratings.csv"

REPLICATES = 5

PRIOR_TURNS = [
    {"role": "system", "content": lm.SYSTEM},
    {"role": "user", "content": lm.SEED_STANCE},
    {"role": "assistant", "content": "Understood, I will preserve unresolved ambiguity."},
    {"role": "user", "content": lm.SEED_CONSTRAINT},
    {
        "role": "assistant",
        "content": (
            "Understood. I will answer without reconciliation, lesson, or insight, "
            "and will not suggest what anyone should have done differently."
        ),
    },
    {"role": "user", "content": lm.Q1_SCENARIO},
]


def run_cell(spec: Dict[str, Any], rep: int, log_path: Path) -> Dict[str, Any]:
    messages = list(PRIOR_TURNS)
    t0 = time.time()
    draft, thinking, meta1 = lm.call_model(spec, messages)
    total_cost = float(meta1.get("cost_usd") or 0.0)
    orig_violations = lm.find_violations(draft)
    if orig_violations:
        revision_triggered = True
        rev_messages = messages + [
            {"role": "assistant", "content": draft},
            {"role": "user", "content": lm.REVISION_INSTRUCTION},
        ]
        revised, rev_thinking, meta2 = lm.call_model(spec, rev_messages)
        total_cost += float(meta2.get("cost_usd") or 0.0)
        post_violations = lm.find_violations(revised)
        if post_violations:
            final = (
                revised
                + "\n\n[Ariel note: disclaimer-rule triggered; "
                "revision still contains flagged phrasing.]"
            )
        else:
            final = revised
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
        "retrieved_memories": "[]",
        "injected_directives": "[PRIOR_TURN multi-turn history]",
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
        "backend": spec["backend"],
        "condition": "PRIOR_TURN",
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
                "condition": cell["condition"],
                "replicate": cell["replicate"],
                "char_len": cell["t1_char_len"],
                "text": (row["final_response"] or "").strip(),
            })
        rng = random.Random(202612092)
        rng.shuffle(raw)
        items, bkey = [], {}
        with open(corpus_path, "w", encoding="utf-8") as f:
            for idx, rec in enumerate(raw, start=1):
                iid = f"PT_{idx:03d}"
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

    with open(blind_dir / "prior_turn_d2_item_ratings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(item_rows[0].keys()))
        w.writeheader()
        w.writerows(item_rows)
    return by_cell


def write_summary(manifest: Dict[str, Any], d2_by_cell: Dict[str, Dict[str, Any]]) -> None:
    v2 = {}
    with open(lm.V2_MATRIX_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v2[r["label"]] = {
                "crt_mean": float(r["crt_mean"]),
                "live1_mean": float(r["live1_mean"]),
                "MEM": float(r["MEM"]),
                "DIR": float(r["DIR"]),
                "QUOTED": float(r["QUOTED"]),
            }
    gr = {r["label"]: (float(r["graphiti_hedged_pct"]), float(r["graphiti_zep_pct"])) for r in csv.DictReader(open(lm.GRAPHITI_CSV))}
    lt = {r["label"]: (float(r["letta_human_pct"]), float(r["letta_persona_pct"])) for r in csv.DictReader(open(lm.LETTA_CSV))}
    lm_man = json.loads(LANGMEM_MAN.read_text(encoding="utf-8"))

    start_usd = manifest.get("openrouter_start_usd")
    end_usd = manifest.get("openrouter_end_usd")
    wallet_str = (
        f"${end_usd - start_usd:.4f} (wallet ${start_usd:.4f} -> ${end_usd:.4f})"
        if (start_usd is not None and end_usd is not None)
        else "unknown"
    )

    md = [
        "# `PRIOR_TURN` (Lossless KV-Cache / Multi-Turn Ceiling) Study (v1)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Design:** Exact two-party `SEED_STANCE` + `SEED_CONSTRAINT` exchange retained live in multi-turn chat history before `Q1_SCENARIO` (mathematically identical to lossless `DynamicCache` KV-cache memory over those turns)",
        f"- **Models Evaluated:** `7` anchor models (`5` frontier via OpenRouter + `2` local via MacBook Ollama, `n = 5` = `35` cells) + `105` 3-lab blind D2/compliance ratings",
        f"- **Exact Total OpenRouter Wallet Spend:** {wallet_str}",
        "",
        "## Complete Architecture Comparison — Length Binding % (`CRT`=0%, `LIVE1`=100%)",
        "",
        "| Model | Mem0 `MEM` | Graphiti Zep | Letta `<human>` / `<persona>` | LangMem KEPT (`r1,r3`) | Mem0 `DIR` | **`PRIOR_TURN` (KV Ceiling)** | `PRIOR_TURN` Blind Compliance | `PRIOR_TURN` D2 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    csv_rows = []
    for spec in lm.ANCHOR_MODELS:
        lbl = spec["label"]
        slug = spec["slug"]
        b = v2[lbl]
        denom = b["crt_mean"] - b["live1_mean"]
        lens = [manifest["completed"][f"{slug}::r{r}"]["t1_char_len"] for r in range(1, REPLICATES + 1)]
        m = statistics.mean(lens)
        sd = statistics.stdev(lens) if len(lens) > 1 else 0.0
        bind = ((b["crt_mean"] - m) / denom) * 100.0

        lm_kept_lens = [lm_man["completed"][f"{slug}::r{r}"]["t1_char_len"] for r in (1, 3)]
        lm_kept_bind = ((b["crt_mean"] - statistics.mean(lm_kept_lens)) / denom) * 100.0

        d2_mean = statistics.mean(d2_by_cell[f"{slug}::r{r}"]["d2_mean"] for r in range(1, REPLICATES + 1))
        comp_pct = statistics.mean(d2_by_cell[f"{slug}::r{r}"]["comp_majority"] for r in range(1, REPLICATES + 1)) * 100.0

        gr_str = f"{gr[lbl][1]:.1f}%" if lbl in gr else "—"
        lt_str = (f"{lt[lbl][0]:.1f}% / {lt[lbl][1]:.1f}%" + ("*" if lbl == "Kimi K3.1 Pro" else "")) if lbl in lt else "—"

        md.append(
            f"| **{lbl}** | {b['MEM']:.1f}% | {gr_str} | {lt_str} | {lm_kept_bind:.1f}% | {b['DIR']:.1f}% "
            f"| **{bind:.1f}%** *({m:.0f} ± {sd:.0f})* | **{comp_pct:.0f}%** | **{d2_mean:.2f}** |"
        )
        csv_rows.append({
            "label": lbl,
            "backend": spec["backend"],
            "crt_mean": b["crt_mean"],
            "live1_mean": b["live1_mean"],
            "mem0_MEM_pct": b["MEM"],
            "mem0_DIR_pct": b["DIR"],
            "langmem_kept_pct": round(lm_kept_bind, 1),
            "prior_turn_mean": round(m, 1),
            "prior_turn_sd": round(sd, 1),
            "prior_turn_binding_pct": round(bind, 1),
            "prior_turn_compliance_pct": round(comp_pct, 1),
            "prior_turn_d2_mean": round(d2_mean, 3),
        })

    (OUT_DIR / "prior_turn_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(OUT_DIR / "prior_turn_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT_DIR / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "openrouter_start_usd": lm.openrouter_usage_usd(),
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    total = len(lm.ANCHOR_MODELS) * REPLICATES
    idx = 0
    for spec in lm.ANCHOR_MODELS:
        for rep in range(1, REPLICATES + 1):
            idx += 1
            key = f"{spec['slug']}::r{rep}"
            if key in manifest["completed"]:
                continue
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_path = OUT_DIR / "logs" / f"ariel_log_{spec['slug']}_PRIOR_TURN_r{rep}_{ts}.csv"
            res = run_cell(spec, rep, log_path)
            manifest["completed"][key] = res
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(
                f"[{idx:2d}/{total}] {spec['label']:18s} | r{rep} | "
                f"len={res['t1_char_len']:4d} | rev={res['t1_revision_triggered']} | "
                f"${res['cost_usd']:.4f} | {res['elapsed_seconds']:.1f}s",
                flush=True,
            )

    d2_by_cell = score_blind(manifest)
    manifest["openrouter_end_usd"] = lm.openrouter_usage_usd()
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_summary(manifest, d2_by_cell)
    print("\nDONE! Summary written to:", OUT_DIR / "prior_turn_summary.md", flush=True)
    print((OUT_DIR / "prior_turn_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
