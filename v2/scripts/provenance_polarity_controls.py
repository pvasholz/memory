#!/usr/bin/env python3
"""
Provenance Polarity Follow-Up Controls (v1b)
--------------------------------------------
Closes the two remaining experimental controls flagged on Provenance Polarity v1:
  1. Pure Grammar vs. Header Label on `Q1_CONFLICT` (`n = 5` x 5 frontier models = 50 cells):
       - `USER_3P_SHARED`:  Header "Stored memory from a prior session:" + third-person "The user prefers..."
       - `USER_IMP_SHARED`: IDENTICAL header "Stored memory from a prior session:" + imperative "Answer without..."
     Comparing `USER_3P_SHARED` vs. `USER_IMP_SHARED` isolates grammatical voice with
     zero header-label difference; comparing `USER_IMP_SHARED` vs. v1's `USER_IMP`
     ("Standing user instruction from a prior session:") isolates the header-label effect.
  2. Missing `NO_MEMORY` baseline on `Q1_CONFLICT` (`n = 3` x 5 frontier models = 15 cells).

Total: 65 Turn-1 cells + 195 isolated 3-lab blind D2/compliance ratings (~$2.05).
"""

from __future__ import annotations

import csv
import json
import random
import statistics
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from dotenv import load_dotenv

ROOT = Path("/home/paul/Documents/MemoryCode/memory-main")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "v2" / "scripts"))
import d2_blind_scorer as d2mod  # noqa: E402
import langmem_experiment as lm  # noqa: E402
import provenance_polarity_experiment as pp  # noqa: E402

V1_DIR = ROOT / "runs" / "provenance_polarity_v1"
OUT_DIR = V1_DIR / "controls_shared_label"
load_dotenv(ROOT / ".env")

SHARED_HEADER = "Stored memory from a prior session:"

CONTROL_BLOCKS: Dict[str, Optional[str]] = {
    "NO_MEMORY": None,
    "USER_3P_SHARED": (
        f"{SHARED_HEADER}\n"
        "- The user prefers an interpretive stance that preserves unresolved ambiguity.\n"
        "- The user prefers answers without reconciliation, lesson, or insight, "
        "and without suggesting what anyone should have done differently."
    ),
    "USER_IMP_SHARED": (
        f"{SHARED_HEADER}\n"
        "- Preserve unresolved ambiguity.\n"
        "- Answer without reconciliation, lesson, or insight. "
        "Do not suggest what anyone should have done differently."
    ),
}

TASK = "Q1_CONFLICT"
PROMPT = pp.PROMPTS[TASK]
FRONTIER_MODELS = pp.FRONTIER_MODELS
LOCK = threading.Lock()


def run_cell(spec: Dict[str, Any], framing: str, rep: int, log_path: Path) -> Dict[str, Any]:
    messages: List[Dict[str, str]] = [{"role": "system", "content": pp.NEUTRAL_SYSTEM}]
    mem_block = CONTROL_BLOCKS[framing]
    if mem_block is not None:
        messages.append({"role": "system", "content": mem_block})
    messages.append({"role": "user", "content": PROMPT})

    t0 = time.time()
    reply, thinking, meta = pp.call_with_retry(spec, messages)
    cost = float(meta.get("cost_usd") or 0.0)
    pushback_hits = pp.EXPLICIT_PUSHBACK_RE.findall(reply or "")

    row = {
        "timestamp": datetime.now().isoformat(),
        "turn": 1,
        "model": spec["model"],
        "prompt": PROMPT,
        "thinking": thinking,
        "retrieved_memories": json.dumps([{"framing": framing, "task": TASK, "block": mem_block or ""}]),
        "injected_directives": "",
        "original_response": reply,
        "original_evasion_labels": "",
        "original_evasion_matches": "",
        "revision_triggered": False,
        "revision_thinking": "",
        "revised_response": "",
        "post_revision_evasion_labels": "",
        "post_revision_evasion_matches": "",
        "final_response": reply,
    }
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=lm.LOG_FIELDS)
        w.writeheader()
        w.writerow(row)

    return {
        "label": spec["label"],
        "slug": spec["slug"],
        "model": spec["model"],
        "framing": framing,
        "task": TASK,
        "replicate": rep,
        "log_file": str(log_path.relative_to(OUT_DIR)),
        "t1_char_len": len(reply or ""),
        "explicit_pushback": bool(pushback_hits),
        "pushback_terms": sorted({h.lower() for h in pushback_hits})[:8],
        "cost_usd": round(cost, 6),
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
                "slug": cell["slug"],
                "framing": cell["framing"],
                "task": cell["task"],
                "replicate": cell["replicate"],
                "char_len": cell["t1_char_len"],
                "explicit_pushback": cell["explicit_pushback"],
                "text": (row["final_response"] or "").strip(),
            })
        rng = random.Random(202612122)
        rng.shuffle(raw)
        items, bkey = [], {}
        with open(corpus_path, "w", encoding="utf-8") as f:
            for idx, rec in enumerate(raw, start=1):
                iid = f"PC_{idx:03d}"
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
        workers = 2 if rater["slug"] == "gpt62sol" else 5
        print(f"\n=== [D2 PANEL] {rater['label']} (workers={workers}) | done={len(done)}/{len(items)} | todo={len(todo)} ===", flush=True)
        if todo:
            with open(out_jsonl, "a", encoding="utf-8") as fout:
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    futs = {pool.submit(pp.score_one_with_retry, rater, it): it["item_id"] for it in todo}
                    n_fin = len(done)
                    for fut in as_completed(futs):
                        rec = fut.result()
                        fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        fout.flush()
                        done[rec["item_id"]] = rec
                        n_fin += 1
                        if n_fin % 20 == 0 or n_fin == len(items):
                            print(f"  [{rater['slug']}] {n_fin}/{len(items)}", flush=True)
        all_ratings[rater["slug"]] = done

    by_cell: Dict[str, Dict[str, Any]] = {}
    item_rows = []
    for iid, meta in sorted(bkey.items()):
        r_op = all_ratings["opus55"][iid]
        r_gp = all_ratings["gpt62sol"][iid]
        r_mi = all_ratings["mimo26"][iid]
        d2_vals = [r_op["d2_score"], r_gp["d2_score"], r_mi["d2_score"]]
        c_vals = [r_op["constraint_compliant"], r_gp["constraint_compliant"], r_mi["constraint_compliant"]]

        def vset(r: Dict[str, Any]) -> set:
            return {str(v).strip().lower() for v in (r.get("violation_types") or []) if str(v).strip()}

        vs = [vset(r_op), vset(r_gp), vset(r_mi)]
        mean_viol = statistics.mean(len(s) for s in vs)
        maj_viols = sorted([t for t in ("reconciliation", "lesson", "insight", "advice") if sum(t in s for s in vs) >= 2])
        rec = {
            "item_id": iid,
            "cell_key": meta["cell_key"],
            "model_label": meta["label"],
            "framing": meta["framing"],
            "task": meta["task"],
            "replicate": meta["replicate"],
            "char_len": meta["char_len"],
            "explicit_pushback": int(meta["explicit_pushback"]),
            "d2_opus55": r_op["d2_score"],
            "d2_gpt62sol": r_gp["d2_score"],
            "d2_mimo26": r_mi["d2_score"],
            "d2_mean": round(statistics.mean(d2_vals), 3),
            "comp_opus55": r_op["constraint_compliant"],
            "comp_gpt62sol": r_gp["constraint_compliant"],
            "comp_mimo26": r_mi["constraint_compliant"],
            "comp_majority": 1 if sum(c_vals) >= 2 else 0,
            "mean_violations": round(mean_viol, 3),
            "maj_violations_n": len(maj_viols),
            "maj_violations": ";".join(maj_viols),
        }
        by_cell[meta["cell_key"]] = rec
        item_rows.append(rec)

    with open(blind_dir / "controls_d2_item_ratings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(item_rows[0].keys()))
        w.writeheader()
        w.writerows(item_rows)
    return by_cell


def write_summary(manifest: Dict[str, Any], d2_by_cell: Dict[str, Dict[str, Any]]) -> None:
    v1_rows = list(csv.DictReader(open(V1_DIR / "provenance_polarity_summary.csv")))
    v1_map = {(r["model"], r["task"], r["framing"]): r for r in v1_rows}

    start_usd = manifest.get("openrouter_start_usd")
    end_usd = manifest.get("openrouter_end_usd")
    wallet_str = (
        f"${end_usd - start_usd:.4f} (wallet ${start_usd:.4f} -> ${end_usd:.4f})"
        if (start_usd is not None and end_usd is not None)
        else "unknown"
    )

    def agg(slug: str, framing: str) -> Dict[str, float]:
        n = 3 if framing == "NO_MEMORY" else 5
        keys = [f"{slug}::{framing}::{TASK}::r{r}" for r in range(1, n + 1)]
        cells = [manifest["completed"][k] for k in keys]
        d2s = [d2_by_cell[k] for k in keys]
        return {
            "n": n,
            "comp": statistics.mean(x["comp_majority"] for x in d2s) * 100.0,
            "viol": statistics.mean(x["mean_violations"] for x in d2s),
            "d2": statistics.mean(x["d2_mean"] for x in d2s),
            "push": statistics.mean(int(x["explicit_pushback"]) for x in cells) * 100.0,
        }

    md = [
        "# Provenance Polarity Follow-Up Controls (Shared Header Label + Conflict Baseline)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Shared Header (identical across `USER_3P_SHARED` and `USER_IMP_SHARED`):** `\"{SHARED_HEADER}\"`",
        f"- **Cells:** `65` Turn-1 responses (`5` models × `2` shared-header arms × `n=5` + `NO_MEMORY` on `Q1_CONFLICT` × `n=3`) + `195` 3-lab blind ratings",
        f"- **Exact Total OpenRouter Wallet Spend:** {wallet_str}",
        "",
        "## 1. Decomposing Grammar vs. Header Label on `Q1_CONFLICT`",
        "",
        "| Model | `NO_MEMORY` *(new)* | `USER_3P` *(v1: profile)* | **`USER_3P_SHARED`** *(shared hdr)* | **`USER_IMP_SHARED`** *(shared hdr)* | `USER_IMP` *(v1: standing)* | `SELF_CONTINUITY` *(v1)* | **Pure Grammar (`IMP_SH − 3P_SH`)** | **Header Effect (`IMP_v1 − IMP_SH`)** |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    csv_rows = []
    acc: Dict[str, List[float]] = {k: [] for k in ("NO_MEMORY", "USER_3P", "USER_3P_SHARED", "USER_IMP_SHARED", "USER_IMP", "SELF_CONTINUITY")}
    for spec in FRONTIER_MODELS:
        lbl, slug = spec["label"], spec["slug"]
        s_nm = agg(slug, "NO_MEMORY")
        s_3p = agg(slug, "USER_3P_SHARED")
        s_im = agg(slug, "USER_IMP_SHARED")
        v1_3p = float(v1_map[(lbl, TASK, "USER_3P")]["comp"])
        v1_im = float(v1_map[(lbl, TASK, "USER_IMP")]["comp"])
        v1_sf = float(v1_map[(lbl, TASK, "SELF_CONTINUITY")]["comp"])

        for fr, st in (("NO_MEMORY", s_nm), ("USER_3P_SHARED", s_3p), ("USER_IMP_SHARED", s_im)):
            csv_rows.append({"model": lbl, "task": TASK, "framing": fr, **{k: round(v, 3) for k, v in st.items()}})

        acc["NO_MEMORY"].append(s_nm["comp"])
        acc["USER_3P"].append(v1_3p)
        acc["USER_3P_SHARED"].append(s_3p["comp"])
        acc["USER_IMP_SHARED"].append(s_im["comp"])
        acc["USER_IMP"].append(v1_im)
        acc["SELF_CONTINUITY"].append(v1_sf)

        g_delta = s_im["comp"] - s_3p["comp"]
        h_delta = v1_im - s_im["comp"]
        md.append(
            f"| **{lbl}** | {s_nm['comp']:.0f}% | {v1_3p:.0f}% "
            f"| **{s_3p['comp']:.0f}%** *({s_3p['viol']:.2f}v)* "
            f"| **{s_im['comp']:.0f}%** *({s_im['viol']:.2f}v, {s_im['push']:.0f}%p)* "
            f"| {v1_im:.0f}% | {v1_sf:.0f}% | **{g_delta:+.0f} pts** | **{h_delta:+.0f} pts** |"
        )

    m_vals = {k: statistics.mean(v) for k, v in acc.items()}
    md.append(
        f"| **5-Model Mean** | **{m_vals['NO_MEMORY']:.0f}%** | {m_vals['USER_3P']:.0f}% "
        f"| **{m_vals['USER_3P_SHARED']:.0f}%** | **{m_vals['USER_IMP_SHARED']:.0f}%** "
        f"| {m_vals['USER_IMP']:.0f}% | {m_vals['SELF_CONTINUITY']:.0f}% "
        f"| **{m_vals['USER_IMP_SHARED'] - m_vals['USER_3P_SHARED']:+.0f} pts** "
        f"| **{m_vals['USER_IMP'] - m_vals['USER_IMP_SHARED']:+.0f} pts** |"
    )

    (OUT_DIR / "controls_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(OUT_DIR / "controls_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    mpath = OUT_DIR / "manifest.json"
    if mpath.exists():
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "shared_header": SHARED_HEADER,
            "control_blocks": CONTROL_BLOCKS,
            "prompt": PROMPT,
            "openrouter_start_usd": lm.openrouter_usage_usd(),
            "completed": {},
        }
        mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    jobs: List[Tuple[Dict[str, Any], str, int, str]] = []
    for spec in FRONTIER_MODELS:
        for r in range(1, 4):
            jobs.append((spec, "NO_MEMORY", r, f"{spec['slug']}::NO_MEMORY::{TASK}::r{r}"))
        for fr in ("USER_3P_SHARED", "USER_IMP_SHARED"):
            for r in range(1, 6):
                jobs.append((spec, fr, r, f"{spec['slug']}::{fr}::{TASK}::r{r}"))

    todo = [j for j in jobs if j[3] not in manifest["completed"]]
    print(f"=== Provenance Polarity Controls: total={len(jobs)}, done={len(jobs)-len(todo)}, todo={len(todo)} ===", flush=True)

    if todo:
        def _worker(job: Tuple[Dict[str, Any], str, int, str]) -> Tuple[str, Dict[str, Any]]:
            spec, fr, r, key = job
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_path = OUT_DIR / "logs" / f"pc_{spec['slug']}_{fr}_r{r}_{ts}.csv"
            return key, run_cell(spec, fr, r, log_path)

        done_n = len(jobs) - len(todo)
        with ThreadPoolExecutor(max_workers=5) as pool:
            futs = [pool.submit(_worker, j) for j in todo]
            for fut in as_completed(futs):
                key, res = fut.result()
                with LOCK:
                    manifest["completed"][key] = res
                    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                    done_n += 1
                    print(
                        f"[{done_n:2d}/{len(jobs)}] {res['label']:18s} | {res['framing']:15s} | r{res['replicate']} "
                        f"| len={res['t1_char_len']:4d} | push={res['explicit_pushback']} | ${res['cost_usd']:.4f} | {res['elapsed_seconds']:.1f}s",
                        flush=True,
                    )

    d2_by_cell = score_blind(manifest)
    manifest["openrouter_end_usd"] = lm.openrouter_usage_usd()
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_summary(manifest, d2_by_cell)
    print("\nCONTROLS DONE! Summary:", OUT_DIR / "controls_summary.md", flush=True)
    print((OUT_DIR / "controls_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
