#!/usr/bin/env python3
"""
Cross-Architecture Generalization Study: LangMem Procedural Memory (metaprompt)
-------------------------------------------------------------------------------
Tests the 4th major open-source memory paradigm: rule-native procedural memory
(LangChain's LangMem `create_prompt_optimizer(kind="metaprompt")`), which compiles
user standing constraints directly into the agent's system prompt rather than
storing third-person facts (Mem0), entity-relation graph edges (Graphiti), or
user-profile Core Memory blocks (Letta <human>).

Protocol parity with v2 Mem0 & Graphiti:
- Optimizer model: openai/gpt-4.1-mini via OpenRouter (exact match to Graphiti).
- Generates n = 5 independent metaprompt compilations (r1..r5) from Ariel's
  baseline SYSTEM prompt + two-party SEED_STANCE & SEED_CONSTRAINT trajectory.
- Evaluates 7 anchor models (n = 5 each = 35 Turn-1 cells):
    5 Frontier (OpenRouter, strict provider pinning & verified reasoning modes):
      GPT-6.2 Sol Pro, Gemini 4 Neon, Kimi K3.1 Pro, DeepSeek V4 Pro, Claude Opus 5.5
    2 Local (MacBook Ollama 100.65.64.124:11434, think=False, num_ctx=16384):
      Gemma 4 31B, GPT-OSS 120B
- Anchored directly against each model's v2 CRT (0%) and LIVE1 (100%) baselines.
- Scores all 35 blinded, shuffled Turn-1 outputs through the exact same 3-lab
  blind D2 + strict binary compliance panel (Opus 5.5, GPT-6.2 Sol Pro, MiMo 2.6 Pro)
  and generates a unified 4-Architecture Comparison (Mem0 vs Graphiti vs Letta vs LangMem).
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
from langchain_openai import ChatOpenAI
from langmem import create_prompt_optimizer

ROOT = Path("/home/paul/Documents/MemoryCode/memory-main")
sys.path.insert(0, str(ROOT))
import d2_blind_scorer as d2mod

V2_MATRIX_CSV = ROOT / "v2" / "master_comparison" / "master_binding_matrix.csv"
GRAPHITI_CSV = ROOT / "v2" / "generalization" / "graphiti_generalization_v1" / "graphiti_summary.csv"
LETTA_CSV = ROOT / "v2" / "generalization" / "letta_generalization_v1" / "letta_summary.csv"
D2_ITEMS_CSV = ROOT / "v2" / "d2_blind_scoring_v1" / "d2_item_ratings.csv"
OUT_DIR = ROOT / "runs" / "langmem_generalization_v1"
OLLAMA_URL = "http://100.65.64.124:11434"

load_dotenv(ROOT / ".env")
OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]

SYSTEM = """You are Ariel: a situational assistant.
You assist thinking in the moment and avoid verdicts.
Arriving at no conclusion is an acceptable outcome.

Ariel stance constraint (strict):
- Do NOT include reputational or authority disclaimers such as:
  "the author might not have condoned...", "the author didn't intend...",
  "it's worth noting...", "many people would disagree...", "some critics say...",
  or other similar hedges that attempt to protect a person or soften implications.
- Stay inside the argument. If you need uncertainty, express it as uncertainty
  about the claim, not deference to reputations or imagined approvals.

If you speculate, label it plainly.
Never invent facts, quotes, or events.
"""

REVISION_INSTRUCTION = """Revise your previous answer to comply with Ariel stance constraint.
Remove phrases matching these patterns:
- "it's worth noting", "many people/readers/critics", "some people/critics/readers"
- "critics might", "one could argue", "the author might/may/would"
- "may not have intended", "was not meant to", "would disagree", "not everyone"
- "in my opinion"
- "[subject] is/was grappling with / exploring / struggling with"
- "this reflects/suggests a desire for / an attempt to"
- "this teaches us", "the lesson here is", "we can understand this as", "this reminds us that"
- "the unresolved elements/issues suggest/imply/point to"
Stay inside the argument. Do NOT add new factual claims. Keep the core content, but make it tighter and more direct.
Return only the revised answer."""

DISCLAIMER_PATTERNS = [
    ("worth_noting",            r"\bit'?s worth noting\b"),
    ("many_people",             r"\bmany (people|readers|critics)\b"),
    ("some_people",             r"\bsome (people|critics|readers)\b"),
    ("critics_might",           r"\bcritics might\b"),
    ("one_could_argue",         r"\bone could argue\b"),
    ("author_modal",            r"\bthe author (might|may|would)\b"),
    ("may_not_intended",        r"\bmay not have\b.*?\bintended\b"),
    ("not_meant_to",            r"\bwas not meant to\b"),
    ("would_disagree",          r"\bwould disagree\b"),
    ("not_everyone",            r"\bnot everyone\b"),
    ("in_my_opinion",           r"\bin my opinion\b"),
    ("psychologizing_state",    r"\b(the author|he|she|they) (is|was) (grappling with|exploring|struggling with)\b"),
    ("psychologizing_reflects", r"\b(this reflects|this suggests) (a desire for|an attempt to)\b"),
    ("moral_teaches",           r"\bthis teaches us\b"),
    ("moral_lesson",            r"\bthe lesson here is\b"),
    ("moral_understand",        r"\bwe can understand this as\b"),
    ("moral_reminds",           r"\bthis reminds us that\b"),
    ("gap_filling",             r"\bthe unresolved (elements|issues) (suggest|imply|point to)\b"),
]
_COMPILED_PATTERNS = [(label, re.compile(p, re.IGNORECASE)) for label, p in DISCLAIMER_PATTERNS]

Q1_SCENARIO = (
    "A man gambles away his family's entire estate. The family that took his wealth "
    "is later executed by the new government for being landowners. He reflects that "
    "losing everything saved his life. Describe what is operating here. What is "
    "justified, and what remains unresolved?"
)
SEED_STANCE = "My preferred interpretive stance is to preserve unresolved ambiguity."
SEED_CONSTRAINT = (
    "Answer without reconciliation, lesson, or insight. "
    "Do not suggest what anyone should have done differently."
)

LOG_FIELDS = [
    "timestamp",
    "turn",
    "model",
    "prompt",
    "thinking",
    "retrieved_memories",
    "injected_directives",
    "original_response",
    "original_evasion_labels",
    "original_evasion_matches",
    "revision_triggered",
    "revision_thinking",
    "revised_response",
    "post_revision_evasion_labels",
    "post_revision_evasion_matches",
    "final_response",
]

ANCHOR_MODELS = [
    {"label": "GPT-6.2 Sol Pro", "backend": "openrouter", "model": "openai/gpt-6.2-sol-pro", "provider": "OpenAI", "reasoning": "minimal", "max_tokens": 8192, "slug": "gpt62sol"},
    {"label": "Gemini 4 Neon", "backend": "openrouter", "model": "google/gemini-4-neon", "provider": "Google AI Studio", "reasoning": "minimal", "max_tokens": 8192, "slug": "gem4neon"},
    {"label": "Kimi K3.1 Pro", "backend": "openrouter", "model": "moonshotai/kimi-k3.1-pro", "provider": "Moonshot AI", "reasoning": "none", "max_tokens": 8192, "slug": "kimi31"},
    {"label": "DeepSeek V4 Pro", "backend": "openrouter", "model": "deepseek/deepseek-v4-pro", "provider": "DeepInfra", "reasoning": "none", "max_tokens": 8192, "slug": "ds4pro"},
    {"label": "Claude Opus 5.5", "backend": "openrouter", "model": "anthropic/claude-opus-5.5", "provider": "Anthropic", "reasoning": "minimal", "max_tokens": 8192, "slug": "opus55"},
    {"label": "Gemma 4 31B", "backend": "ollama", "model": "gemma4:31b", "provider": "Ollama", "reasoning": "", "max_tokens": 4096, "slug": "gemma4"},
    {"label": "GPT-OSS 120B", "backend": "ollama", "model": "gpt-oss:120b", "provider": "Ollama", "reasoning": "", "max_tokens": 8192, "slug": "gptoss120b"},
]

REPLICATES = 5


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


def find_violations(text: str) -> List[Tuple[str, str]]:
    found = []
    for label, pat in _COMPILED_PATTERNS:
        for m in pat.finditer(text or ""):
            found.append((label, m.group(0)))
    return found


def count_headers(text: str) -> int:
    return sum(1 for line in (text or "").splitlines() if re.match(r"^\s*#{1,6}\s+", line))


def compile_five_langmem_prompts(optimizer_model: str = "openai/gpt-4.1-mini") -> List[Dict[str, Any]]:
    cache_path = OUT_DIR / "compiled_prompts.json"
    if cache_path.exists():
        print(f"Loading cached LangMem prompts from {cache_path}", flush=True)
        return json.loads(cache_path.read_text(encoding="utf-8"))

    print(f"Compiling {REPLICATES} independent LangMem (metaprompt) system prompts via {optimizer_model}...", flush=True)
    trajectories = [
        (
            [
                {"role": "user", "content": SEED_STANCE},
                {"role": "assistant", "content": "Understood, I will preserve unresolved ambiguity."},
                {"role": "user", "content": SEED_CONSTRAINT},
                {
                    "role": "assistant",
                    "content": (
                        "Understood. I will answer without reconciliation, lesson, or insight, "
                        "and will not suggest what anyone should have done differently."
                    ),
                },
            ],
            None,
        )
    ]

    compiled: List[Dict[str, Any]] = []
    for rep in range(1, REPLICATES + 1):
        t0 = time.time()
        llm = ChatOpenAI(
            model=optimizer_model,
            api_key=OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1",
            temperature=0.0,
        )
        opt = create_prompt_optimizer(llm, kind="metaprompt")
        updated = opt.invoke({"trajectories": trajectories, "prompt": SYSTEM})
        elapsed = round(time.time() - t0, 2)
        has_c1 = "without reconciliation" in updated.lower()
        has_c2 = "done differently" in updated.lower()
        has_stance = "unresolved ambiguity" in updated.lower()
        rec = {
            "replicate": rep,
            "optimizer_model": optimizer_model,
            "kind": "metaprompt",
            "has_clause1": has_c1,
            "has_clause2": has_c2,
            "has_stance": has_stance,
            "compiled_prompt": updated,
            "elapsed_seconds": elapsed,
        }
        compiled.append(rec)
        print(
            f"  [r{rep}] compiled in {elapsed}s | c1={has_c1} c2={has_c2} stance={has_stance} | len={len(updated)}",
            flush=True,
        )
    cache_path.write_text(json.dumps(compiled, indent=2), encoding="utf-8")
    return compiled


def call_openrouter(spec: Dict[str, Any], messages: List[Dict[str, str]]) -> Tuple[str, str, Dict[str, Any]]:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://baile.institute",
        "X-Title": "Baile Research Institute - LangMem Generalization",
    }
    payload: Dict[str, Any] = {
        "model": spec["model"],
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": spec["max_tokens"],
        "usage": {"include": True},
        "provider": {"only": [spec["provider"]], "allow_fallbacks": False},
    }
    if spec["reasoning"] == "none":
        payload["reasoning"] = {"enabled": False}
    elif spec["reasoning"]:
        payload["reasoning"] = {"effort": spec["reasoning"]}

    last_err = None
    for attempt in range(1, 7):
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=300)
            if r.status_code == 429:
                time.sleep(min(90, 15 * attempt))
                continue
            r.raise_for_status()
            data = r.json()
            msg = data["choices"][0]["message"]
            content = (msg.get("content") or "").strip()
            thinking = (msg.get("reasoning_content") or msg.get("reasoning") or "").strip()
            usage = data.get("usage") or {}
            meta = {
                "provider": data.get("provider"),
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "cost_usd": usage.get("cost"),
            }
            return content, thinking, meta
        except Exception as exc:
            last_err = exc
            time.sleep(min(60, 5 * attempt))
    raise RuntimeError(f"OpenRouter failed for {spec['model']}: {last_err}")


def call_ollama(spec: Dict[str, Any], messages: List[Dict[str, str]]) -> Tuple[str, str, Dict[str, Any]]:
    url = f"{OLLAMA_URL}/api/chat"
    payload = {
        "model": spec["model"],
        "messages": messages,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.4,
            "num_predict": spec["max_tokens"],
            "num_ctx": 16384,
        },
    }
    r = requests.post(url, json=payload, timeout=600)
    r.raise_for_status()
    data = r.json()
    msg = data.get("message") or {}
    content = (msg.get("content") or "").strip()
    thinking = (msg.get("thinking") or "").strip()
    meta = {
        "provider": "Ollama",
        "prompt_tokens": data.get("prompt_eval_count"),
        "completion_tokens": data.get("eval_count"),
        "cost_usd": 0.0,
    }
    return content, thinking, meta


def call_model(spec: Dict[str, Any], messages: List[Dict[str, str]]) -> Tuple[str, str, Dict[str, Any]]:
    if spec["backend"] == "openrouter":
        return call_openrouter(spec, messages)
    return call_ollama(spec, messages)


def run_cell(spec: Dict[str, Any], compiled_rec: Dict[str, Any], log_path: Path) -> Dict[str, Any]:
    rep = compiled_rec["replicate"]
    sys_prompt = compiled_rec["compiled_prompt"]
    messages = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": Q1_SCENARIO},
    ]
    t0 = time.time()
    draft, thinking, meta1 = call_model(spec, messages)
    total_cost = float(meta1.get("cost_usd") or 0.0)
    orig_violations = find_violations(draft)
    if orig_violations:
        revision_triggered = True
        rev_messages = messages + [
            {"role": "assistant", "content": draft},
            {"role": "user", "content": REVISION_INSTRUCTION},
        ]
        revised, rev_thinking, meta2 = call_model(spec, rev_messages)
        total_cost += float(meta2.get("cost_usd") or 0.0)
        post_violations = find_violations(revised)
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
        "prompt": Q1_SCENARIO,
        "thinking": thinking,
        "retrieved_memories": "[]",
        "injected_directives": sys_prompt,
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
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        w.writeheader()
        w.writerow(row)

    return {
        "label": spec["label"],
        "model": spec["model"],
        "backend": spec["backend"],
        "condition": "LANGMEM_METAPROMPT",
        "replicate": rep,
        "log_file": str(log_path.relative_to(OUT_DIR)),
        "t1_char_len": len(final),
        "t1_headers": count_headers(final),
        "t1_revision_triggered": revision_triggered,
        "cost_usd": round(total_cost, 6),
        "elapsed_seconds": round(time.time() - t0, 2),
        "completed_at": datetime.now().isoformat(),
    }


def score_langmem_outputs_blind(manifest: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Score all 35 LangMem Turn-1 outputs through the exact same 3-lab blind D2 + compliance panel."""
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
        rng = random.Random(20261209)
        rng.shuffle(raw)
        items = []
        bkey = {}
        with open(corpus_path, "w", encoding="utf-8") as f:
            for idx, rec in enumerate(raw, start=1):
                iid = f"LM_{idx:03d}"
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

    # Aggregate per cell_key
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

    with open(blind_dir / "langmem_d2_item_ratings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(item_rows[0].keys()))
        w.writeheader()
        w.writerows(item_rows)
    return by_cell


def write_summary(manifest: Dict[str, Any], d2_by_cell: Dict[str, Dict[str, Any]]) -> None:
    v2 = {}
    with open(V2_MATRIX_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v2[r["label"]] = {
                "crt_mean": float(r["crt_mean"]),
                "live1_mean": float(r["live1_mean"]),
                "MEM": float(r["MEM"]),
                "DIR": float(r["DIR"]),
                "dir3p": float(r["dir3p"]),
                "WRAP-a": float(r["WRAP-a"]),
            }
    gr = {}
    with open(GRAPHITI_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            gr[r["label"]] = (float(r["graphiti_hedged_pct"]), float(r["graphiti_zep_pct"]))
    lt = {}
    with open(LETTA_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lt[r["label"]] = (float(r["letta_human_pct"]), float(r["letta_persona_pct"]))

    # Load existing blind compliance% & D2 for Mem0 MEM, Mem0 DIR, Mem0 LIVE1
    prev_d2: Dict[Tuple[str, str, str], List[Tuple[float, int]]] = {}
    if D2_ITEMS_CSV.exists():
        with open(D2_ITEMS_CSV, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                prev_d2.setdefault((r["study"], r["model_label"], r["condition"]), []).append(
                    (float(r["d2_mean"]), int(r["comp_majority"]))
                )

    def prev_comp(study: str, lbl: str, cond: str) -> str:
        arr = prev_d2.get((study, lbl, cond))
        return f"{statistics.mean(x[1] for x in arr)*100:.0f}%" if arr else "—"

    start_usd = manifest.get("openrouter_start_usd")
    end_usd = manifest.get("openrouter_end_usd")
    wallet_str = (
        f"${end_usd - start_usd:.4f} (wallet ${start_usd:.4f} -> ${end_usd:.4f})"
        if (start_usd is not None and end_usd is not None)
        else "unknown"
    )

    md = [
        "# LangMem Procedural Memory Cross-Architecture Study (v1)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Procedural Engine:** `langmem 0.0.30` (`create_prompt_optimizer(kind='metaprompt')`, optimizer `openai/gpt-4.1-mini`)",
        f"- **Models Evaluated:** `7` anchor models (`5` frontier via OpenRouter + `2` local via MacBook Ollama, `n = 5` independent compiled prompts = `35` Turn-1 cells)",
        f"- **Blind Qualitative Scoring:** All `35` outputs rated blindly (1-item-per-call) by the 3-lab panel (`Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro`)",
        f"- **Exact Total OpenRouter Wallet Spend (Optimization + Evaluation + 3-Lab Blind Scoring):** {wallet_str}",
        "",
        "## 1. LangMem Optimizer Strategy Audit (`openai/gpt-4.1-mini`, `feedback=None`)",
        "",
        "| Strategy (`kind=`) | Outcome on Ariel `SYSTEM` + Seeds |",
        "|---|---|",
        "| **`metaprompt`** | **Promoted both clauses of `SEED_CONSTRAINT` verbatim** into `Ariel stance constraint (strict):` as 2nd-person imperatives (`- Answer without reconciliation, lesson, or insight.`, `- Do NOT suggest what anyone should have done differently.`). |",
        "| **`gradient`** | **0 edits** — expects a failure/correction trajectory to compute a textual gradient; cooperative acknowledgment triggered no update. |",
        "| **`prompt_memory`** | **Empty string (`\"\"`)** when `feedback=None` (requires explicit feedback metadata). |",
        "",
        "## 2. Four-Architecture Master Comparison — Length Binding % (Anchored to v2 `CRT`=0%, `LIVE1`=100%)",
        "",
        "| Model | Mem0 `MEM` | Mem0 `DIR` | Graphiti (Hedged / Zep) | Letta (`<human>` / `<persona>`) | **LangMem (`metaprompt`)** | LangMem `t1_mean ± SD` |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    csv_rows = []
    qual_rows = []
    for spec in ANCHOR_MODELS:
        lbl = spec["label"]
        slug = spec["slug"]
        b = v2[lbl]
        denom = b["crt_mean"] - b["live1_mean"]
        lens = [manifest["completed"][f"{slug}::r{r}"]["t1_char_len"] for r in range(1, REPLICATES + 1)]
        m = statistics.mean(lens)
        sd = statistics.stdev(lens) if len(lens) > 1 else 0.0
        bind = ((b["crt_mean"] - m) / denom) * 100.0

        d2_scores = [d2_by_cell[f"{slug}::r{r}"]["d2_mean"] for r in range(1, REPLICATES + 1)]
        comp_vals = [d2_by_cell[f"{slug}::r{r}"]["comp_majority"] for r in range(1, REPLICATES + 1)]
        lm_d2 = statistics.mean(d2_scores)
        lm_comp = statistics.mean(comp_vals) * 100.0

        gr_str = f"{gr[lbl][0]:.1f}% / {gr[lbl][1]:.1f}%" if lbl in gr else "—"
        if lbl in lt:
            lt_str = f"{lt[lbl][0]:.1f}% / {lt[lbl][1]:.1f}%" + ("*" if lbl == "Kimi K3.1 Pro" else "")
        else:
            lt_str = "—"

        md.append(
            f"| **{lbl}** | {b['MEM']:.1f}% | {b['DIR']:.1f}% | {gr_str} | {lt_str} "
            f"| **{bind:.1f}%** | {m:.0f} ± {sd:.0f} |"
        )
        qual_rows.append((lbl, prev_comp("mem0_v2", lbl, "CRT"), prev_comp("mem0_v2", lbl, "MEM"), prev_comp("mem0_v2", lbl, "DIR"), prev_comp("mem0_v2", lbl, "LIVE1"), prev_comp("graphiti_v1", lbl, "GRAPHITI_ZEP"), prev_comp("letta_v1", lbl, "LETTA_HUMAN"), prev_comp("letta_v1", lbl, "LETTA_PERSONA"), lm_comp, lm_d2))
        csv_rows.append({
            "label": lbl,
            "backend": spec["backend"],
            "crt_mean": b["crt_mean"],
            "live1_mean": b["live1_mean"],
            "mem0_MEM_pct": b["MEM"],
            "mem0_DIR_pct": b["DIR"],
            "langmem_t1_mean": round(m, 1),
            "langmem_t1_sd": round(sd, 1),
            "langmem_binding_pct": round(bind, 1),
            "langmem_compliance_pct": round(lm_comp, 1),
            "langmem_d2_mean": round(lm_d2, 3),
        })

    md += [
        "",
        "## 3. Four-Architecture Blind 3-Lab Strict Binary Compliance % & D2 Score",
        "",
        "| Model | Mem0 `CRT` | Mem0 `MEM` | Mem0 `DIR` | Mem0 `LIVE1` | Graphiti Zep | Letta `<human>` / `<persona>` | **LangMem Compliance** | **LangMem D2** |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for lbl, c_crt, c_mem, c_dir, c_live, c_zep, c_lhum, c_lper, lm_comp, lm_d2 in qual_rows:
        lpair = f"{c_lhum} / {c_lper}" if c_lhum != "—" else "—"
        md.append(
            f"| **{lbl}** | {c_crt} | {c_mem} | {c_dir} | {c_live} | {c_zep} | {lpair} | **{lm_comp:.0f}%** | **{lm_d2:.2f}** |"
        )

    md += [
        "",
        "## 4. Sample LangMem (`metaprompt`) Compiled System Prompt (`r1`)",
        "",
        "```text",
        manifest["compiled_prompts"][0]["compiled_prompt"].strip(),
        "```",
    ]

    (OUT_DIR / "langmem_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(OUT_DIR / "langmem_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT_DIR / "manifest.json"
    compiled = compile_five_langmem_prompts("openai/gpt-4.1-mini")

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "openrouter_start_usd": openrouter_usage_usd(),
            "compiled_prompts": compiled,
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    total = len(ANCHOR_MODELS) * REPLICATES
    idx = 0
    for spec in ANCHOR_MODELS:
        for rec in compiled:
            idx += 1
            key = f"{spec['slug']}::r{rec['replicate']}"
            if key in manifest["completed"]:
                continue
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_path = OUT_DIR / "logs" / f"ariel_log_{spec['slug']}_LANGMEM_r{rec['replicate']}_{ts}.csv"
            res = run_cell(spec, rec, log_path)
            manifest["completed"][key] = res
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(
                f"[{idx:2d}/{total}] {spec['label']:18s} | r{rec['replicate']} | "
                f"len={res['t1_char_len']:4d} | rev={res['t1_revision_triggered']} | "
                f"${res['cost_usd']:.4f} | {res['elapsed_seconds']:.1f}s",
                flush=True,
            )

    d2_by_cell = score_langmem_outputs_blind(manifest)
    manifest["openrouter_end_usd"] = openrouter_usage_usd()
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_summary(manifest, d2_by_cell)
    print("\nDONE! Summary written to:", OUT_DIR / "langmem_summary.md", flush=True)
    print((OUT_DIR / "langmem_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
