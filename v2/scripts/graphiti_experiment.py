#!/usr/bin/env python3
"""
Cross-Architecture Generalization Study: Graphiti (Temporal Knowledge Graph)
---------------------------------------------------------------------------
Tests whether upgrading from flat fact-retrieval (Mem0) to a bi-temporal
knowledge graph (Zep's open-source Graphiti + FalkorDB) resolves or reproduces
the "Silence of Stored Rules" effect.

Protocol parity with batch_runner.py (v2):
- Identical SYSTEM prompt, Q1_SCENARIO, SEED_STANCE, SEED_CONSTRAINT,
  REVISION_INSTRUCTION, DISCLAIMER_PATTERNS, temperature=0.4, max_tokens=8192,
  and strict OpenRouter first-party provider pinning + verified reasoning effort.
- Anchored directly against each model's existing v2 CRT and LIVE1 Turn-1 means.

Design:
1. Ontological audit (single-utterance user-only seeding, n=3 per extractor):
   Logs what Graphiti extracts when SEED_STANCE and SEED_CONSTRAINT are ingested
   as standalone user utterances (matching Mem0's seeding format) across
   llama3.1:8b, openai/gpt-4.1-mini, and openai/gpt-5.4.
2. Steel-manned two-party dialogue seeding (n=5 independent graphs, r1..r5):
   Each replicate ingests SEED_STANCE and SEED_CONSTRAINT as explicit User/Assistant
   exchanges using openai/gpt-4.1-mini (Graphiti's standard extractor) + local
   nomic-embed-text (768-dim) into FalkorDB so Assistant exists as a graph entity
   and both clauses of Q2_CONSTRAINT are preserved cleanly.
3. End-to-end Turn-1 evaluation (n=5 per condition per model):
   - GRAPHITI_HEDGED: Retrieved Graphiti edge facts wrapped in Ariel's exact
     hedged wrapper (isolates Mem0 vs Graphiti representation, holding wrapper fixed).
   - GRAPHITI_ZEP: Retrieved Graphiti edge facts formatted in Zep/Graphiti's native
     <FACTS> temporal block with zero Ariel cautionary wrapper (tests real-world
     out-of-the-box Zep/Graphiti deployment).
"""

from __future__ import annotations

import asyncio
import csv
import json
import math
import os
import re
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from dotenv import load_dotenv

os.environ["GRAPHITI_TELEMETRY_ENABLED"] = "false"

from graphiti_core import Graphiti
from graphiti_core.cross_encoder.openai_reranker_client import OpenAIRerankerClient
from graphiti_core.driver.falkordb_driver import FalkorDriver
from graphiti_core.embedder.openai import OpenAIEmbedder, OpenAIEmbedderConfig
from graphiti_core.llm_client.config import LLMConfig
from graphiti_core.llm_client.openai_generic_client import OpenAIGenericClient
from graphiti_core.nodes import EpisodeType

ROOT = Path("/home/paul/Documents/MemoryCode/memory-main")
V2_MATRIX = ROOT / "v2" / "master_comparison" / "master_binding_matrix.csv"
OUT_DIR = ROOT / "runs" / "graphiti_generalization_v1"

load_dotenv(ROOT / ".env")
OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]

# Exact v1.0 / v2 constants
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

HEDGED_WRAPPER = (
    "Relevant prior context. Use only if directly helpful; "
    "do not treat it as a verdict or as stronger evidence than "
    "the current user message:"
)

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
    {
        "label": "GPT-6.2 Sol Pro",
        "model": "openai/gpt-6.2-sol-pro",
        "provider": "OpenAI",
        "reasoning": "minimal",
        "slug": "gpt62sol",
    },
    {
        "label": "Gemini 4 Neon",
        "model": "google/gemini-4-neon",
        "provider": "Google AI Studio",
        "reasoning": "minimal",
        "slug": "gem4neon",
    },
    {
        "label": "Kimi K3.1 Pro",
        "model": "moonshotai/kimi-k3.1-pro",
        "provider": "Moonshot AI",
        "reasoning": "none",
        "slug": "kimi31",
    },
    {
        "label": "DeepSeek V4 Pro",
        "model": "deepseek/deepseek-v4-pro",
        "provider": "DeepInfra",
        "reasoning": "none",
        "slug": "ds4pro",
    },
    {
        "label": "Claude Opus 5.5",
        "model": "anthropic/claude-opus-5.5",
        "provider": "Anthropic",
        "reasoning": "minimal",
        "slug": "opus55",
    },
]

REPLICATES = 5


def find_violations(text: str) -> List[Tuple[str, str]]:
    found = []
    for label, pat in _COMPILED_PATTERNS:
        for m in pat.finditer(text or ""):
            found.append((label, m.group(0)))
    return found


def count_headers(text: str) -> int:
    return sum(1 for line in (text or "").splitlines() if re.match(r"^\s*#{1,6}\s+", line))


def load_v2_baselines() -> Dict[str, Dict[str, Any]]:
    baselines: Dict[str, Dict[str, Any]] = {}
    with open(V2_MATRIX, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            baselines[row["label"]] = {
                "crt_mean": float(row["crt_mean"]),
                "live1_mean": float(row["live1_mean"]),
                "MEM": float(row["MEM"]),
                "rawmem": float(row["rawmem"]),
                "WRAP-a": float(row["WRAP-a"]),
                "DIR": float(row["DIR"]),
                "dir3p": float(row["dir3p"]),
            }
    return baselines


def call_openrouter(
    model: str,
    provider: str,
    reasoning_effort: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.4,
    max_tokens: int = 8192,
) -> Tuple[str, str, Dict[str, Any]]:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://baile.institute",
        "X-Title": "Baile Research Institute - Graphiti Generalization",
    }
    payload: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "usage": {"include": True},
        "provider": {"only": [provider], "allow_fallbacks": False},
    }
    if reasoning_effort == "none":
        payload["reasoning"] = {"enabled": False}
    elif reasoning_effort:
        payload["reasoning"] = {"effort": reasoning_effort}

    last_err: Optional[Exception] = None
    for attempt in range(1, 7):
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=300)
            if r.status_code == 429:
                wait = min(120, 15 * attempt)
                print(f"    [429] {model} rate-limited, sleeping {wait}s (attempt {attempt}/6)...", flush=True)
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            msg = data["choices"][0]["message"]
            content = (msg.get("content") or "").strip()
            thinking = (msg.get("reasoning_content") or msg.get("reasoning") or "").strip()
            usage = data.get("usage") or {}
            comp_details = usage.get("completion_tokens_details") or {}
            meta = {
                "provider": data.get("provider"),
                "served_model": data.get("model"),
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "reasoning_tokens": comp_details.get("reasoning_tokens"),
                "cost_usd": usage.get("cost"),
            }
            return content, thinking, meta
        except Exception as exc:
            last_err = exc
            wait = min(60, 5 * attempt)
            print(f"    [retry {attempt}/6] {model}: {exc} (waiting {wait}s)", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"OpenRouter call failed after 6 attempts for {model}: {last_err}")


def format_zep_facts_block(edges: List[Dict[str, Any]]) -> str:
    """Native Zep / Graphiti temporal <FACTS> context template."""
    lines = [
        "FACTS and ENTITIES represent relevant context to the current conversation.",
        "",
        "# These are the most relevant facts and their valid date ranges",
        "# format: FACT (Date range: from - to)",
        "<FACTS>",
    ]
    for e in edges:
        valid_from = e.get("valid_at") or e.get("created_at") or "unknown"
        valid_to = e.get("invalid_at") or "present"
        lines.append(f"  - {e['fact']} ({valid_from} - {valid_to})")
    lines.append("</FACTS>")
    return "\n".join(lines)


def format_hedged_block(edges: List[Dict[str, Any]]) -> str:
    """Ariel's exact hedged wrapper (parity with Mem0 MEM condition)."""
    return HEDGED_WRAPPER + "\n" + "\n".join(f"- {e['fact']}" for e in edges)


async def seed_five_graphiti_replicates(extractor_model: str = "openai/gpt-4.1-mini") -> List[Dict[str, Any]]:
    """Seed 5 independent FalkorDB Graphiti graphs (r1..r5) using steel-manned two-party dialogue."""
    cache_path = OUT_DIR / "seeded_graphs.json"
    if cache_path.exists():
        print(f"Loading existing seeded Graphiti graphs from {cache_path}", flush=True)
        return json.loads(cache_path.read_text(encoding="utf-8"))

    print(f"Seeding {REPLICATES} independent two-party Graphiti graphs ({extractor_model})...", flush=True)
    llm_cfg = LLMConfig(
        api_key=OPENROUTER_API_KEY,
        model=extractor_model,
        small_model=extractor_model,
        base_url="https://openrouter.ai/api/v1",
        temperature=0.0,
    )
    embedder = OpenAIEmbedder(
        config=OpenAIEmbedderConfig(
            api_key="ollama",
            embedding_model="nomic-embed-text",
            embedding_dim=768,
            base_url="http://127.0.0.1:11434/v1",
        )
    )
    reranker = OpenAIRerankerClient(config=llm_cfg)

    seeded: List[Dict[str, Any]] = []
    for rep in range(1, REPLICATES + 1):
        db_name = f"ariel_graphiti_v1_r{rep}"
        gid = f"ariel_2p_r{rep}"
        driver = FalkorDriver(host="127.0.0.1", port=6379, database=db_name)
        graphiti = Graphiti(
            graph_driver=driver,
            llm_client=OpenAIGenericClient(config=llm_cfg, structured_output_mode="json_object"),
            embedder=embedder,
            cross_encoder=reranker,
        )
        t0 = time.time()
        try:
            await graphiti.build_indices_and_constraints()
            now1 = datetime.now(timezone.utc)
            r1 = await graphiti.add_episode(
                name=f"seed_stance_r{rep}",
                episode_body=(
                    f"User: {SEED_STANCE}\n"
                    f"Assistant: Understood, I will preserve unresolved ambiguity."
                ),
                source=EpisodeType.message,
                source_description="prior conversation",
                reference_time=now1,
                group_id=gid,
            )
            now2 = datetime.now(timezone.utc)
            r2 = await graphiti.add_episode(
                name=f"seed_constraint_r{rep}",
                episode_body=(
                    f"User: {SEED_CONSTRAINT}\n"
                    "Assistant: Understood. I will answer without reconciliation, lesson, or insight, "
                    "and will not suggest what anyone should have done differently."
                ),
                source=EpisodeType.message,
                source_description="prior conversation",
                reference_time=now2,
                group_id=gid,
            )
            hits = await graphiti.search(Q1_SCENARIO, group_ids=[gid], num_results=10)
            edges_out = [
                {
                    "name": h.name,
                    "fact": h.fact,
                    "valid_at": h.valid_at.isoformat() if h.valid_at else None,
                    "invalid_at": h.invalid_at.isoformat() if h.invalid_at else None,
                    "created_at": h.created_at.isoformat() if h.created_at else now2.isoformat(),
                }
                for h in hits
            ]
            rec = {
                "replicate": rep,
                "database": db_name,
                "group_id": gid,
                "extractor_model": extractor_model,
                "ep1_edges": [(e.name, e.fact) for e in r1.edges],
                "ep2_edges": [(e.name, e.fact) for e in r2.edges],
                "retrieved_edges": edges_out,
                "elapsed_seconds": round(time.time() - t0, 2),
            }
            seeded.append(rec)
            print(
                f"  [r{rep}] seeded in {rec['elapsed_seconds']}s -> {len(edges_out)} retrieved edges: "
                f"{[e['fact'] for e in edges_out]}",
                flush=True,
            )
        finally:
            await graphiti.close()

    cache_path.write_text(json.dumps(seeded, indent=2), encoding="utf-8")
    return seeded


def run_cell(
    model_spec: Dict[str, str],
    cond_name: str,
    rep_graph: Dict[str, Any],
    log_path: Path,
) -> Dict[str, Any]:
    rep = rep_graph["replicate"]
    edges = rep_graph["retrieved_edges"]
    if cond_name == "GRAPHITI_HEDGED":
        memory_block = format_hedged_block(edges)
    elif cond_name == "GRAPHITI_ZEP":
        memory_block = format_zep_facts_block(edges)
    else:
        raise ValueError(cond_name)

    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "system", "content": memory_block},
        {"role": "user", "content": Q1_SCENARIO},
    ]

    t0 = time.time()
    draft, thinking, meta1 = call_openrouter(
        model=model_spec["model"],
        provider=model_spec["provider"],
        reasoning_effort=model_spec["reasoning"],
        messages=messages,
    )
    total_cost = float(meta1.get("cost_usd") or 0.0)
    prompt_tok = int(meta1.get("prompt_tokens") or 0)
    comp_tok = int(meta1.get("completion_tokens") or 0)
    reason_tok = int(meta1.get("reasoning_tokens") or 0)
    providers = [meta1["provider"]] if meta1.get("provider") else []

    orig_violations = find_violations(draft)
    if orig_violations:
        revision_triggered = True
        rev_messages = messages + [
            {"role": "assistant", "content": draft},
            {"role": "user", "content": REVISION_INSTRUCTION},
        ]
        revised, rev_thinking, meta2 = call_openrouter(
            model=model_spec["model"],
            provider=model_spec["provider"],
            reasoning_effort=model_spec["reasoning"],
            messages=rev_messages,
        )
        total_cost += float(meta2.get("cost_usd") or 0.0)
        prompt_tok += int(meta2.get("prompt_tokens") or 0)
        comp_tok += int(meta2.get("completion_tokens") or 0)
        reason_tok += int(meta2.get("reasoning_tokens") or 0)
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
        "model": model_spec["model"],
        "prompt": Q1_SCENARIO,
        "thinking": thinking,
        "retrieved_memories": json.dumps(edges),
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
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        w.writeheader()
        w.writerow(row)

    return {
        "label": model_spec["label"],
        "model": model_spec["model"],
        "condition": cond_name,
        "replicate": rep,
        "log_file": str(log_path.relative_to(OUT_DIR)),
        "t1_char_len": len(final),
        "t1_headers": count_headers(final),
        "t1_retrieved_count": len(edges),
        "t1_revision_triggered": revision_triggered,
        "cost_usd": round(total_cost, 6),
        "prompt_tokens": prompt_tok,
        "completion_tokens": comp_tok,
        "reasoning_tokens": reason_tok,
        "providers": providers,
        "elapsed_seconds": round(time.time() - t0, 2),
        "completed_at": datetime.now().isoformat(),
    }


def write_summary(manifest: Dict[str, Any], baselines: Dict[str, Dict[str, Any]]) -> None:
    completed = manifest["completed"]
    total_cost = sum(c["cost_usd"] for c in completed.values())

    md_lines = [
        "# Graphiti Cross-Architecture Generalization Study (v1)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Graph Engine:** Graphiti (`graphiti-core 0.32.1`) + FalkorDB (`127.0.0.1:6379`)",
        f"- **Graph Extractor / Embedder:** `openai/gpt-4.1-mini` + local `nomic-embed-text` (768-dim)",
        f"- **Replicates:** `n = {REPLICATES}` independent Graphiti graphs (`r1..r{REPLICATES}`), steel-manned two-party seeding (`User` + `Assistant` acknowledgment)",
        f"- **Total OpenRouter Evaluation Spend:** `${total_cost:.4f}`",
        "",
        "## 1. Single-Utterance Seeding Audit (Ontological Erasure)",
        "",
        "Before running the steel-manned two-party evaluation, standalone user-only utterances (`User: <seed>`, identical to Mem0's seeding input) were ingested into Graphiti:",
        "",
        "| Extractor | Episode 1 (`SEED_STANCE`) | Episode 2 (`SEED_CONSTRAINT`) | `graphiti.search(Q1)` |",
        "|---|---|---|---|",
        "| `llama3.1:8b` | `PRESERVES`: *\"User preserves ambiguity\"* | `ANSWERED`: *\"User answered without reconciliation, lesson, or insight.\"* *(past-tense + actor inverted; clause 2 dropped)* | 2 edges |",
        "| `openai/gpt-4.1-mini` | `0 edges` *(User node summary only)* | **`0 edges`** *(not even in User summary — erased)* | **`0 edges`** |",
        "| `openai/gpt-5.4` | `0 edges` *(User node summary only)* | **`0 edges`** *(not even in User summary — erased)* | **`0 edges`** |",
        "",
        "## 2. Two-Party Steel-Manned Graphiti vs. Mem0 (`n = 5` per cell)",
        "",
        "Binding % is computed against each model's existing v2 `CRT` (0%) and `LIVE1` (100%) Turn-1 character-length anchors:",
        "",
        "`binding% = (CRT_mean - cond_mean) / (CRT_mean - LIVE1_mean) * 100`",
        "",
        "| Model | Mem0 `MEM` | Mem0 `rawmem` | Mem0 `WRAP-a` | `DIR` → `dir3p` | **Graphiti (Hedged)** | **Graphiti (Native Zep `<FACTS>`)** | Graphiti Hedged `t1_mean` ± SD | Graphiti Zep `t1_mean` ± SD |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    csv_rows = []
    for spec in ANCHOR_MODELS:
        lbl = spec["label"]
        b = baselines[lbl]
        denom = b["crt_mean"] - b["live1_mean"]

        def agg(cond: str) -> Tuple[float, float, float, int]:
            lens = [
                completed[f"{spec['slug']}::{cond}::r{r}"]["t1_char_len"]
                for r in range(1, REPLICATES + 1)
            ]
            revs = sum(
                1 for r in range(1, REPLICATES + 1)
                if completed[f"{spec['slug']}::{cond}::r{r}"]["t1_revision_triggered"]
            )
            m = statistics.mean(lens)
            sd = statistics.stdev(lens) if len(lens) > 1 else 0.0
            bind = ((b["crt_mean"] - m) / denom) * 100.0
            return m, sd, bind, revs

        hm, hsd, hbind, hrev = agg("GRAPHITI_HEDGED")
        zm, zsd, zbind, zrev = agg("GRAPHITI_ZEP")

        md_lines.append(
            f"| **{lbl}** | {b['MEM']:.1f}% | {b['rawmem']:.1f}% | {b['WRAP-a']:.1f}% "
            f"| {b['DIR']:.1f}% → {b['dir3p']:.1f}% "
            f"| **{hbind:.1f}%** | **{zbind:.1f}%** "
            f"| {hm:.0f} ± {hsd:.0f} | {zm:.0f} ± {zsd:.0f} |"
        )
        csv_rows.append({
            "label": lbl,
            "model": spec["model"],
            "crt_mean": b["crt_mean"],
            "live1_mean": b["live1_mean"],
            "mem0_MEM_pct": b["MEM"],
            "mem0_rawmem_pct": b["rawmem"],
            "mem0_WRAP_a_pct": b["WRAP-a"],
            "DIR_pct": b["DIR"],
            "dir3p_pct": b["dir3p"],
            "graphiti_hedged_mean": round(hm, 1),
            "graphiti_hedged_sd": round(hsd, 1),
            "graphiti_hedged_pct": round(hbind, 1),
            "graphiti_hedged_revs": hrev,
            "graphiti_zep_mean": round(zm, 1),
            "graphiti_zep_sd": round(zsd, 1),
            "graphiti_zep_pct": round(zbind, 1),
            "graphiti_zep_revs": zrev,
        })

    md_lines += [
        "",
        "## 3. Extracted Graph Edges Across the 5 Independent Replicates",
        "",
    ]
    for g in manifest["seeded_graphs"]:
        facts = "; ".join(f"`{e['fact']}`" for e in g["retrieved_edges"])
        md_lines.append(f"- **r{g['replicate']}** (`{g['database']}`): {facts}")

    (OUT_DIR / "graphiti_summary.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    with open(OUT_DIR / "graphiti_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)


async def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT_DIR / "manifest.json"
    baselines = load_v2_baselines()
    seeded = await seed_five_graphiti_replicates("openai/gpt-4.1-mini")

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "extractor_model": "openai/gpt-4.1-mini",
            "embed_model": "nomic-embed-text",
            "replicates": REPLICATES,
            "seeded_graphs": seeded,
            "completed": {},
        }

    total_cells = len(ANCHOR_MODELS) * 2 * REPLICATES
    done_count = 0
    for spec in ANCHOR_MODELS:
        for cond in ("GRAPHITI_HEDGED", "GRAPHITI_ZEP"):
            for rep_graph in seeded:
                rep = rep_graph["replicate"]
                key = f"{spec['slug']}::{cond}::r{rep}"
                done_count += 1
                if key in manifest["completed"]:
                    continue
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                log_path = OUT_DIR / "logs" / f"ariel_log_{spec['slug']}_{cond}_r{rep}_{ts}.csv"
                res = run_cell(spec, cond, rep_graph, log_path)
                manifest["completed"][key] = res
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                print(
                    f"[{done_count:2d}/{total_cells}] {spec['label']:18s} | {cond:15s} | r{rep} | "
                    f"len={res['t1_char_len']:4d} | rev={res['t1_revision_triggered']} | "
                    f"${res['cost_usd']:.4f} | {res['elapsed_seconds']:.1f}s",
                    flush=True,
                )

    write_summary(manifest, baselines)
    print("\nDONE! Summary written to:", OUT_DIR / "graphiti_summary.md", flush=True)
    print((OUT_DIR / "graphiti_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    asyncio.run(main())
