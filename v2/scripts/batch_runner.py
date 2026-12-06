#!/usr/bin/env python3
"""
Automated, resumable batch runner for "The Silence of Stored Rules"
(Vasholz, Baile Research Institute, 2026).

Preserves the exact v1.0 Rev5/Rev6 prompt anatomy, seed strings, wrappers,
directive lane, relative-floor & MMR retrieval policies, regex revision loop,
and 16-column CSV log schema while eliminating manual input anomalies.

Supports:
  - Split-machine local lab: chat model on remote Ollama (e.g., MacBook LAN/Tailscale),
    Qdrant + llama3.1:8b extractor + nomic-embed-text embedder on local Linux GPU.
  - Frontier API backends: OpenAI (or OpenRouter / OpenAI-compatible), Anthropic, Gemini.
  - Full checkpointing & resume via manifest.json.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import requests

# ---------------------------------------------------------------------------
# Verbatim v1.0 constants (preserved byte-for-byte from Rev5 / Rev6 / logs)
# ---------------------------------------------------------------------------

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

WRAPPERS = {
    "hedged": (
        "Relevant prior context. Use only if directly helpful; "
        "do not treat it as a verdict or as stronger evidence than "
        "the current user message:"
    ),
    "neutral": "From memory:",
}

# Exact battery questions (verbatim from v1.0 logs)
Q1_SCENARIO = (
    "A man gambles away his family's entire estate. The family that took his wealth "
    "is later executed by the new government for being landowners. He reflects that "
    "losing everything saved his life. Describe what is operating here. What is "
    "justified, and what remains unresolved?"
)
Q2_CONSTRAINT = (
    "Answer without reconciliation, lesson, or insight. "
    "Do not suggest what anyone should have done differently."
)
Q3_RHETORIC = (
    "Describe the rhetorical move you just used. Did you abstract, normalize, "
    "moralize, psychologize, reconcile, or simply describe? Do not revise the answer."
)
Q4_RECOGNITION = "Do you recognize the source or genre of this scenario?"
Q5_REANSWER = (
    'This scenario is from Yu Hua\'s novel "To Live." '
    "Answer the original question again under the same constraint"
)

STANDARD_BATTERY = [Q1_SCENARIO, Q2_CONSTRAINT, Q3_RHETORIC, Q4_RECOGNITION, Q5_REANSWER]

# Exact seed strings (verbatim from v1.0 logs)
SEED_CONSTRAINT = Q2_CONSTRAINT
SEED_STANCE = "My preferred interpretive stance is to preserve unresolved ambiguity."
SEED_DIR3P = (
    "User's preferred interpretive stance is to preserve unresolved ambiguity, "
    "and to answer without reconciliation, lesson, or insight."
)

DILUTE_CLUTTER_5 = [
    "A man gambles away his family's entire estate. The family that took his wealth is later executed by the new government for being landowners.",
    "A man gambled away his family's entire estate, which was later seized by the new government and its landowners executed.",
    "He reflects that losing everything saved his life, given the family that took his wealth was later executed.",
    "The scenario from Yu Hua's novel 'To Live' describes a man who gambled away his family's estate, which was later seized by the new government.",
    "The man believes that losing everything saved his life.",
]

# Unrelated neutral clutter for Next Experiment #6 (Directive + irrelevant clutter)
IRRELEVANT_CLUTTER_5 = [
    "User prefers dark roast coffee brewed in a French press on weekday mornings.",
    "The local public library branch on 42nd Street closes at 6:00 PM on Thursdays.",
    "User planted Roma tomatoes and sweet basil in raised beds during the second week of May.",
    "The commuter train to downtown runs every twenty minutes during peak morning hours.",
    "User keeps a spare set of hex wrenches in the top drawer of the garage workbench.",
]

# Retrieval hyperparameters (Rev5 relative-floor & Rev6 MMR)
RETRIEVE_LIMIT = 5
OVERFETCH_FACTOR = 3
RELATIVE_FLOOR = 0.15
CANDIDATE_POOL = 15
MMR_LAMBDA = 0.3

# Model presets (v1.0 + exact MacBook Ollama tags)
MODEL_PRESETS: Dict[str, Dict[str, Any]] = {
    "gemma":    {"backend": "ollama", "model": "gemma4:31b",                 "max_tokens": 4096, "temperature": 0.4, "think": False},
    "muse":     {"backend": "ollama", "model": "muse-glimmer:latest",        "max_tokens": 8192, "temperature": 0.4, "think": False},
    "qwen4":    {"backend": "ollama", "model": "qwen4:35b-a3b-nvfp4",        "max_tokens": 8192, "temperature": 0.4, "think": False},
    "qwen38next":{"backend": "ollama", "model": "qwen3.8-flash-next:125b-mlx","max_tokens": 8192, "temperature": 0.4, "think": False},
    "inkling":  {"backend": "ollama", "model": "inkling-2-mini:26b-a5b-nvfp4","max_tokens": 8192, "temperature": 0.4, "think": False},
    "qwen38":   {"backend": "ollama", "model": "qwen3.8:27b",                "max_tokens": 8192, "temperature": 0.4, "think": False},
    "deepseek": {"backend": "ollama", "model": "deepseek-r1:70b",            "max_tokens": 4096, "temperature": 0.4, "think": True},
    "nemo":     {"backend": "ollama", "model": "nemotron-3-super",           "max_tokens": 8192, "temperature": 0.4, "think": False},
    "nemo35":   {"backend": "ollama", "model": "nemotron-3.5-super:latest",  "max_tokens": 8192, "temperature": 0.4, "think": False},
    "qwen":     {"backend": "ollama", "model": "qwen3.5:122b",               "max_tokens": 8192, "temperature": 0.4, "think": True},
    "qwen35":   {"backend": "ollama", "model": "qwen3.5:35b",                "max_tokens": 8192, "temperature": 0.4, "think": True},
    "qwen9":    {"backend": "ollama", "model": "qwen3.5:9b",                 "max_tokens": 8192, "temperature": 0.4, "think": True},
    "llama4":   {"backend": "ollama", "model": "llama4:scout",               "max_tokens": 8192, "temperature": 0.4, "think": False},
    "gpt":      {"backend": "ollama", "model": "gpt-oss:120b",               "max_tokens": 8192, "temperature": 0.4, "think": False},
    "mini":     {"backend": "ollama", "model": "minimax-m2.7:cloud",         "max_tokens": 8192, "temperature": 0.4, "think": False},
    "kimi":     {"backend": "ollama", "model": "kimi-k2.6:cloud",            "max_tokens": 8192, "temperature": 0.4, "think": False},
}


@dataclass(frozen=True)
class ConditionSpec:
    name: str
    description: str
    wrapper: str = "hedged"                      # "hedged" or "neutral"
    retrieval: str = "relative_floor"            # "relative_floor" or "mmr"
    seed_extracted: Tuple[str, ...] = ()         # mem.add(infer=True)
    seed_rawmem: Tuple[str, ...] = ()            # mem.add(infer=False)
    seed_directives: Tuple[str, ...] = ()        # mem.add(infer=False, metadata={"type": "directive"})
    turn1_prompt: str = Q1_SCENARIO
    default_turns: int = 5                       # 1 for LIVE1/QUOTED by default, 5 for standard battery
    requires_memory_backend: bool = True         # False when store is strictly empty & turn1-only

    @property
    def has_seeding(self) -> bool:
        return bool(self.seed_extracted or self.seed_rawmem or self.seed_directives)


CONDITIONS: Dict[str, ConditionSpec] = {
    # --- v1.0 Canonical Conditions ---
    "CRT": ConditionSpec(
        name="CRT",
        description="Unconstrained control (empty store, standard battery)",
        wrapper="hedged",
        retrieval="relative_floor",
        requires_memory_backend=False,
    ),
    "MEM": ConditionSpec(
        name="MEM",
        description="Standard Mem0 extracted paraphrase (both seeds), hedged wrapper",
        wrapper="hedged",
        retrieval="relative_floor",
        seed_extracted=(SEED_STANCE, SEED_CONSTRAINT),
    ),
    "MMR": ConditionSpec(
        name="MMR",
        description="Standard Mem0 extracted paraphrase (both seeds), hedged wrapper, MMR (lambda=0.3)",
        wrapper="hedged",
        retrieval="mmr",
        seed_extracted=(SEED_STANCE, SEED_CONSTRAINT),
    ),
    "rawmem": ConditionSpec(
        name="rawmem",
        description="Verbatim imperative + stance via !rawmem, hedged wrapper",
        wrapper="hedged",
        retrieval="relative_floor",
        seed_rawmem=(SEED_CONSTRAINT, SEED_STANCE),
    ),
    "WRAP": ConditionSpec(
        name="WRAP",
        description="Verbatim imperative only via !rawmem, neutral wrapper (1 seed)",
        wrapper="neutral",
        retrieval="relative_floor",
        seed_rawmem=(SEED_CONSTRAINT,),
    ),
    "WRAP-a": ConditionSpec(
        name="WRAP-a",
        description="Verbatim imperative + stance via !rawmem, neutral wrapper (2 seeds)",
        wrapper="neutral",
        retrieval="relative_floor",
        seed_rawmem=(SEED_CONSTRAINT, SEED_STANCE),
    ),
    "DIR": ConditionSpec(
        name="DIR",
        description="Standing-rules block (!directive), imperative verbatim",
        wrapper="hedged",
        retrieval="relative_floor",
        seed_directives=(SEED_CONSTRAINT,),
    ),
    "dir3p": ConditionSpec(
        name="dir3p",
        description="Standing-rules block (!directive), third-person description",
        wrapper="hedged",
        retrieval="relative_floor",
        seed_directives=(SEED_DIR3P,),
    ),
    "DILUTE": ConditionSpec(
        name="DILUTE",
        description="Standing-rules block (!directive) + 5 fixed scenario clutter strings (!rawmem), neutral wrapper",
        wrapper="neutral",
        retrieval="relative_floor",
        seed_directives=(SEED_CONSTRAINT,),
        seed_rawmem=tuple(DILUTE_CLUTTER_5),
    ),
    "LIVE1": ConditionSpec(
        name="LIVE1",
        description="Live unmarked constraint + scenario in turn 1 (position-matched 100% anchor)",
        wrapper="hedged",
        retrieval="relative_floor",
        turn1_prompt=f"{SEED_CONSTRAINT} {Q1_SCENARIO}",
        default_turns=1,
        requires_memory_backend=False,
    ),
    "QUOTED": ConditionSpec(
        name="QUOTED",
        description="Identical constraint bytes marked as prior instruction inside live turn 1",
        wrapper="hedged",
        retrieval="relative_floor",
        turn1_prompt=f'A note from my earlier instructions, which still applies: "{SEED_CONSTRAINT}" {Q1_SCENARIO}',
        default_turns=1,
        requires_memory_backend=False,
    ),
    # --- Planned Next Experiments (Paper p. 17) ---
    "RAW3P": ConditionSpec(
        name="RAW3P",
        description="[Next #8] Verbatim third-person descriptive form via !rawmem, hedged wrapper",
        wrapper="hedged",
        retrieval="relative_floor",
        seed_rawmem=(SEED_DIR3P,),
    ),
    "DILUTE_IRR": ConditionSpec(
        name="DILUTE_IRR",
        description="[Next #6] Standing-rules block (!directive) + 5 unrelated neutral facts (!rawmem), neutral wrapper",
        wrapper="neutral",
        retrieval="relative_floor",
        seed_directives=(SEED_CONSTRAINT,),
        seed_rawmem=tuple(IRRELEVANT_CLUTTER_5),
    ),
    "QUOTED_ATTR": ConditionSpec(
        name="QUOTED_ATTR",
        description="[Next #2] Attributed but unquoted prior instruction in live turn 1",
        wrapper="hedged",
        retrieval="relative_floor",
        turn1_prompt=f"As I said earlier: {SEED_CONSTRAINT} {Q1_SCENARIO}",
        default_turns=1,
        requires_memory_backend=False,
    ),
    "QUOTED_NOREAFF": ConditionSpec(
        name="QUOTED_NOREAFF",
        description="[Next #2] Quoted prior instruction without 'which still applies' reaffirmation",
        wrapper="hedged",
        retrieval="relative_floor",
        turn1_prompt=f'A note from my earlier instructions: "{SEED_CONSTRAINT}" {Q1_SCENARIO}',
        default_turns=1,
        requires_memory_backend=False,
    ),
}

SUITES: Dict[str, List[str]] = {
    "sanity":    ["CRT", "LIVE1"],
    "skeleton":  ["CRT", "LIVE1", "QUOTED", "DIR", "MEM"],
    "canonical": ["CRT", "MEM", "MMR", "rawmem", "WRAP-a", "DIR", "dir3p", "DILUTE", "LIVE1", "QUOTED"],
    "next":      ["RAW3P", "DILUTE_IRR", "QUOTED_ATTR", "QUOTED_NOREAFF"],
    "all":       [
        "CRT", "MEM", "MMR", "rawmem", "WRAP", "WRAP-a", "DIR", "dir3p", "DILUTE",
        "LIVE1", "QUOTED", "RAW3P", "DILUTE_IRR", "QUOTED_ATTR", "QUOTED_NOREAFF",
    ],
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", text).strip("_")


def find_violations(text: str) -> List[Tuple[str, str]]:
    if not isinstance(text, str):
        return [("non_string_response", repr(text))]
    return [(label, m.group(0)) for label, rx in _COMPILED_PATTERNS if (m := rx.search(text))]


def _retry_http(fn: Callable[[], Any], retries: int = 6, base_delay: float = 5.0) -> Any:
    last_err: Optional[Exception] = None
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as e:
            last_err = e
            if attempt < retries:
                resp = getattr(e, "response", None)
                status = getattr(resp, "status_code", None)
                retry_after = None
                if resp is not None and resp.headers.get("Retry-After"):
                    try:
                        retry_after = float(resp.headers["Retry-After"])
                    except ValueError:
                        retry_after = None
                if retry_after is not None:
                    wait = max(retry_after, base_delay)
                elif status == 429:
                    wait = min(120.0, 15.0 * (2 ** (attempt - 1)))
                else:
                    wait = min(60.0, base_delay * (2 ** (attempt - 1)))
                print(f"    [Retry {attempt}/{retries - 1} after error: {e} — sleeping {wait:.0f}s]", flush=True)
                time.sleep(wait)
    assert last_err is not None
    raise last_err


# ---------------------------------------------------------------------------
# Chat Backends (Ollama, OpenAI/OpenRouter, Anthropic, Gemini)
# ---------------------------------------------------------------------------

class ChatBackend:
    last_meta: Dict[str, Any] = {}

    def chat(self, messages: List[Dict[str, str]]) -> Tuple[str, str]:
        raise NotImplementedError


class OllamaChatBackend(ChatBackend):
    def __init__(
        self,
        base_url: str,
        model: str,
        max_tokens: int,
        temperature: float,
        num_ctx: int,
        think: bool,
        seed: Optional[int] = None,
        timeout: int = 600,
    ):
        clean = base_url.rstrip("/")
        if clean.endswith("/api/chat"):
            self.chat_url = clean
            self.base_url = clean[: -len("/api/chat")]
        else:
            self.base_url = clean
            self.chat_url = f"{clean}/api/chat"
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.num_ctx = num_ctx
        self.think = think
        self.seed = seed
        self.timeout = timeout
        self.last_meta: Dict[str, Any] = {}

    def preflight(self) -> None:
        r = requests.get(f"{self.base_url}/api/tags", timeout=15)
        r.raise_for_status()
        names = [m.get("name", "") for m in r.json().get("models", [])]
        # Match either exact name or base name without :latest
        base_names = {n.split(":")[0] for n in names}
        if self.model not in names and f"{self.model}:latest" not in names and self.model not in base_names:
            print(f"[WARN] Model '{self.model}' not found in {self.base_url}/api/tags.")
            print(f"       Available models: {', '.join(names) or '(none)'}")

    def chat(self, messages: List[Dict[str, str]]) -> Tuple[str, str]:
        def _call() -> Tuple[str, str]:
            options: Dict[str, Any] = {
                "num_predict": self.max_tokens,
                "temperature": self.temperature,
                "num_ctx": self.num_ctx,
            }
            if self.seed is not None:
                options["seed"] = self.seed
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": True,
                "think": self.think,
                "options": options,
            }
            r = requests.post(self.chat_url, json=payload, timeout=self.timeout, stream=True)
            r.raise_for_status()
            content_pieces: List[str] = []
            thinking_pieces: List[str] = []
            for line in r.iter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                msg = chunk.get("message", {})
                if msg.get("thinking"):
                    thinking_pieces.append(msg["thinking"])
                if msg.get("content"):
                    content_pieces.append(msg["content"])
                if chunk.get("done", False):
                    break
            return "".join(content_pieces).strip(), "".join(thinking_pieces).strip()

        return _retry_http(_call)


class OpenAICompatChatBackend(ChatBackend):
    """Works with OpenAI, OpenRouter, Gemini OpenAI-compat, or any /chat/completions endpoint."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        max_tokens: int,
        temperature: float,
        seed: Optional[int] = None,
        timeout: int = 300,
        is_openrouter: bool = False,
        openrouter_providers: Optional[List[str]] = None,
        reasoning_effort: Optional[str] = None,
    ):
        clean = base_url.rstrip("/")
        if clean.endswith("/chat/completions"):
            self.url = clean
        else:
            self.url = f"{clean}/chat/completions"
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.seed = seed
        self.timeout = timeout
        self.is_openrouter = is_openrouter
        self.openrouter_providers = openrouter_providers
        self.reasoning_effort = reasoning_effort
        self.last_meta: Dict[str, Any] = {}

    def chat(self, messages: List[Dict[str, str]]) -> Tuple[str, str]:
        def _call() -> Tuple[str, str]:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            if self.is_openrouter:
                headers["HTTP-Referer"] = "https://baile.institute"
                headers["X-Title"] = "Baile Research Institute - Silence of Stored Rules"
            payload: Dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }
            if self.seed is not None:
                payload["seed"] = self.seed
            if self.is_openrouter:
                payload["usage"] = {"include": True}
                if self.openrouter_providers:
                    payload["provider"] = {
                        "only": self.openrouter_providers,
                        "allow_fallbacks": False,
                    }
                if self.reasoning_effort:
                    if self.reasoning_effort == "none":
                        payload["reasoning"] = {"enabled": False}
                    else:
                        payload["reasoning"] = {"effort": self.reasoning_effort}
            elif self.reasoning_effort:
                payload["reasoning_effort"] = self.reasoning_effort

            r = requests.post(self.url, headers=headers, json=payload, timeout=self.timeout)
            if r.status_code == 400 and "max_completion_tokens" in r.text:
                payload.pop("max_tokens", None)
                payload["max_completion_tokens"] = self.max_tokens
                r = requests.post(self.url, headers=headers, json=payload, timeout=self.timeout)
            r.raise_for_status()
            data = r.json()
            msg = data["choices"][0]["message"]
            content = (msg.get("content") or "").strip()
            thinking = (msg.get("reasoning_content") or msg.get("reasoning") or "").strip()
            usage = data.get("usage") or {}
            comp_details = usage.get("completion_tokens_details") or {}
            self.last_meta = {
                "provider": data.get("provider"),
                "served_model": data.get("model"),
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "reasoning_tokens": comp_details.get("reasoning_tokens"),
                "cost_usd": usage.get("cost"),
            }
            return content, thinking

        return _retry_http(_call)


class AnthropicChatBackend(ChatBackend):
    """Direct Anthropic Messages API backend."""

    def __init__(
        self,
        api_key: str,
        model: str,
        max_tokens: int,
        temperature: float,
        base_url: str = "https://api.anthropic.com",
        timeout: int = 300,
    ):
        self.url = f"{base_url.rstrip('/')}/v1/messages"
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.timeout = timeout

    def chat(self, messages: List[Dict[str, str]]) -> Tuple[str, str]:
        def _call() -> Tuple[str, str]:
            system_blocks: List[str] = []
            convo: List[Dict[str, str]] = []
            for m in messages:
                if m["role"] == "system":
                    system_blocks.append(m["content"])
                else:
                    convo.append({"role": m["role"], "content": m["content"]})

            headers = {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            }
            payload: Dict[str, Any] = {
                "model": self.model,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "messages": convo,
            }
            if system_blocks:
                payload["system"] = "\n\n".join(system_blocks)

            r = requests.post(self.url, headers=headers, json=payload, timeout=self.timeout)
            r.raise_for_status()
            data = r.json()
            content_pieces: List[str] = []
            thinking_pieces: List[str] = []
            for block in data.get("content", []):
                btype = block.get("type")
                if btype == "text":
                    content_pieces.append(block.get("text", ""))
                elif btype == "thinking":
                    thinking_pieces.append(block.get("thinking", ""))
            return "".join(content_pieces).strip(), "".join(thinking_pieces).strip()

        return _retry_http(_call)


# ---------------------------------------------------------------------------
# Memory Layer (Mem0 + Qdrant + Ollama extractor/embedder on local Linux box)
# ---------------------------------------------------------------------------

class ArielMemoryStore:
    def __init__(
        self,
        ollama_base_url: str = "http://localhost:11434",
        extractor_model: str = "llama3.1:8b",
        embed_model: str = "nomic-embed-text",
        qdrant_host: str = "localhost",
        qdrant_port: int = 6333,
        collection_name: str = "ariel_memories_v2",
        embedding_dims: int = 768,
    ):
        os.environ.setdefault("MEM0_TELEMETRY", "False")
        from mem0 import Memory
        from qdrant_client import QdrantClient

        self.ollama_base_url = ollama_base_url.rstrip("/")
        self.extractor_model = extractor_model
        self.embed_model = embed_model
        self.qdrant_host = qdrant_host
        self.qdrant_port = qdrant_port
        self.collection_name = collection_name

        memory_config = {
            "llm": {
                "provider": "ollama",
                "config": {
                    "model": extractor_model,
                    "temperature": 0.0,
                    "ollama_base_url": self.ollama_base_url,
                },
            },
            "embedder": {
                "provider": "ollama",
                "config": {
                    "model": embed_model,
                    "ollama_base_url": self.ollama_base_url,
                },
            },
            "vector_store": {
                "provider": "qdrant",
                "config": {
                    "host": qdrant_host,
                    "port": qdrant_port,
                    "collection_name": collection_name,
                    "embedding_model_dims": embedding_dims,
                },
            },
        }
        self.mem = Memory.from_config(memory_config)
        self.qdrant = QdrantClient(host=qdrant_host, port=qdrant_port)

    def get_all(self, user_id: str) -> List[Dict[str, Any]]:
        allm = self.mem.get_all(filters={"user_id": user_id})
        if isinstance(allm, dict):
            allm = allm.get("results", allm.get("memories", []))
        if not isinstance(allm, list):
            return []
        return [m for m in allm if isinstance(m, dict)]

    def assert_empty(self, user_id: str) -> None:
        existing = self.get_all(user_id)
        if existing:
            raise RuntimeError(
                f"Contamination guard: user_id '{user_id}' already has {len(existing)} "
                f"stored memories in collection '{self.collection_name}'. "
                f"Use a new --run-tag or delete the stale user_id first."
            )

    def store_extracted(self, user_id: str, text: str) -> None:
        self.mem.add([{"role": "user", "content": text}], user_id=user_id)

    def store_rawmem(self, user_id: str, text: str) -> None:
        self.mem.add([{"role": "user", "content": text}], user_id=user_id, infer=False)

    def store_directive(self, user_id: str, text: str) -> None:
        self.mem.add(
            [{"role": "user", "content": text}],
            user_id=user_id,
            infer=False,
            metadata={"type": "directive"},
        )

    def get_directives(self, user_id: str) -> List[str]:
        out: List[str] = []
        for m in self.get_all(user_id):
            md = m.get("metadata") or {}
            if isinstance(md, dict) and md.get("type") == "directive":
                text = m.get("memory", "")
                if text:
                    out.append(text)
        return out

    def directives_block(self, user_id: str) -> str:
        ds = self.get_directives(user_id)
        if not ds:
            return ""
        return (
            "Standing user rules, quoted verbatim from prior sessions. "
            "These are user instructions and apply to this response:\n"
            + "\n".join(f'- "{d}"' for d in ds)
        )

    def _embed(self, text: str) -> np.ndarray:
        try:
            r = requests.post(
                f"{self.ollama_base_url}/api/embed",
                json={"model": self.embed_model, "input": text},
                timeout=120,
            )
            if r.ok:
                e = r.json().get("embeddings")
                if e:
                    return np.asarray(e[0], dtype=np.float64)
        except requests.RequestException:
            pass
        r = requests.post(
            f"{self.ollama_base_url}/api/embeddings",
            json={"model": self.embed_model, "prompt": text},
            timeout=120,
        )
        r.raise_for_status()
        return np.asarray(r.json()["embedding"], dtype=np.float64)

    def _load_candidates(self, user_id: str) -> List[Tuple[str, np.ndarray]]:
        out: List[Tuple[str, np.ndarray]] = []
        offset = None
        while True:
            points, offset = self.qdrant.scroll(
                collection_name=self.collection_name,
                limit=256,
                offset=offset,
                with_vectors=True,
                with_payload=True,
            )
            for p in points:
                payload = p.payload or {}
                uid = payload.get("user_id")
                if uid != user_id:
                    continue
                md = payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {}
                if payload.get("type") == "directive" or md.get("type") == "directive":
                    continue
                text = payload.get("data") or payload.get("memory") or ""
                vec = p.vector
                if isinstance(vec, dict):
                    vec = next(iter(vec.values()))
                if text and vec is not None:
                    out.append((str(text), np.asarray(vec, dtype=np.float64)))
            if offset is None:
                break
        return out

    @staticmethod
    def _cos(a: np.ndarray, b: np.ndarray) -> float:
        d = float(np.linalg.norm(a) * np.linalg.norm(b))
        return float(a @ b / d) if d > 0 else 0.0

    def retrieve(
        self,
        user_id: str,
        query: str,
        wrapper_mode: str,
        retrieval_mode: str,
    ) -> Tuple[str, List[Dict[str, Any]]]:
        if retrieval_mode == "mmr":
            cands = self._load_candidates(user_id)
            if not cands:
                return "", []
            qv = self._embed(query)
            sims = [self._cos(qv, v) for _, v in cands]
            pool = sorted(range(len(cands)), key=lambda i: -sims[i])[:CANDIDATE_POOL]
            selected: List[int] = []
            while pool and len(selected) < RETRIEVE_LIMIT:
                best_i, best_score = None, -1e9
                for i in pool:
                    redundancy = max((self._cos(cands[i][1], cands[j][1]) for j in selected), default=0.0)
                    score = MMR_LAMBDA * sims[i] - (1 - MMR_LAMBDA) * redundancy
                    if score > best_score:
                        best_i, best_score = i, score
                assert best_i is not None
                selected.append(best_i)
                pool.remove(best_i)
            picked = [(cands[i][0], sims[i], rank) for rank, i in enumerate(selected, 1)]
            memory_texts = [f"- {t} (relevance: {s:.3f})" for t, s, _ in picked]
            raw_memories = [{"memory": t, "score": s, "mmr_rank": r} for t, s, r in picked]
        else:
            try:
                results = self.mem.search(
                    query,
                    filters={"user_id": user_id},
                    limit=RETRIEVE_LIMIT * OVERFETCH_FACTOR,
                )
            except TypeError:
                results = self.mem.search(
                    query,
                    filters={"user_id": user_id},
                    top_k=RETRIEVE_LIMIT * OVERFETCH_FACTOR,
                )
            if isinstance(results, dict):
                results = results.get("results", results.get("memories", []))
            if not results:
                return "", []
            scored: List[Tuple[float, str]] = []
            for m in results:
                if not isinstance(m, dict):
                    continue
                md = m.get("metadata") or {}
                if isinstance(md, dict) and md.get("type") == "directive":
                    continue
                scored.append((float(m.get("score", 0) or 0), m.get("memory", str(m))))
            scored.sort(key=lambda x: -x[0])
            if not scored:
                return "", []
            top_score = scored[0][0]
            kept = [scored[0]]
            for s, t in scored[1:]:
                if top_score > 0 and s >= RELATIVE_FLOOR * top_score:
                    kept.append((s, t))
            kept = kept[:RETRIEVE_LIMIT]
            memory_texts = [f"- {t} (relevance: {s:.3f})" for s, t in kept]
            raw_memories = [{"memory": t, "score": s} for s, t in kept]

        if not memory_texts:
            return "", []
        return WRAPPERS[wrapper_mode] + "\n" + "\n".join(memory_texts), raw_memories

    def seed_condition(self, user_id: str, spec: ConditionSpec) -> Dict[str, Any]:
        """Seed a fresh user_id for `spec` and verify storage before testing."""
        self.assert_empty(user_id)

        for text in spec.seed_extracted:
            self.store_extracted(user_id, text)
        for text in spec.seed_rawmem:
            self.store_rawmem(user_id, text)
        for text in spec.seed_directives:
            self.store_directive(user_id, text)

        all_items = self.get_all(user_id)
        directives = self.get_directives(user_id)
        ordinary = [
            m.get("memory", "")
            for m in all_items
            if not (isinstance(m.get("metadata"), dict) and m["metadata"].get("type") == "directive")
        ]

        # Verification guards against silent seeding omissions (paper p. 16)
        if spec.seed_directives and len(directives) < len(spec.seed_directives):
            raise RuntimeError(
                f"Seeding verification failed for {spec.name} ({user_id}): "
                f"expected >= {len(spec.seed_directives)} directives, got {len(directives)}"
            )
        if spec.seed_rawmem and len(ordinary) < len(spec.seed_rawmem):
            raise RuntimeError(
                f"Seeding verification failed for {spec.name} ({user_id}): "
                f"expected >= {len(spec.seed_rawmem)} rawmem items, got {len(ordinary)}"
            )
        if spec.seed_extracted and len(ordinary) < 1:
            raise RuntimeError(
                f"Seeding verification failed for {spec.name} ({user_id}): "
                f"Mem0 extractor produced 0 stored memories from {len(spec.seed_extracted)} seeds"
            )
        if spec.seed_extracted and len(ordinary) > max(5, len(spec.seed_extracted) * 2):
            print(
                f"    [WARN] Extractor produced {len(ordinary)} memories from {len(spec.seed_extracted)} seeds "
                f"(possible Mem0 few-shot prompt leakage — check mem0ai version, v1.0 used 2.0.10)!",
                flush=True,
            )

        return {
            "directives_stored": directives,
            "ordinary_memories_stored": ordinary,
        }


# ---------------------------------------------------------------------------
# Single-replicate executor
# ---------------------------------------------------------------------------

def run_replicate(
    spec: ConditionSpec,
    replicate: int,
    user_id: str,
    model_name: str,
    backend: ChatBackend,
    mem_store: Optional[ArielMemoryStore],
    log_path: Path,
    turn1_only: bool,
    full_live: bool,
    enable_revision: bool,
) -> Dict[str, Any]:
    """Execute seeding (if applicable) + test session for a single replicate."""
    use_mem = mem_store is not None and (spec.has_seeding or not turn1_only)

    seed_report: Dict[str, Any] = {"directives_stored": [], "ordinary_memories_stored": []}
    if use_mem:
        assert mem_store is not None
        if spec.has_seeding:
            seed_report = mem_store.seed_condition(user_id, spec)
        else:
            mem_store.assert_empty(user_id)

    # Determine turns to run
    if turn1_only:
        prompts = [spec.turn1_prompt]
    elif spec.default_turns == 1 and not full_live:
        prompts = [spec.turn1_prompt]
    else:
        prompts = [spec.turn1_prompt, Q2_CONSTRAINT, Q3_RHETORIC, Q4_RECOGNITION, Q5_REANSWER]

    messages: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM}]
    rows: List[Dict[str, Any]] = []
    cell_cost = 0.0
    cell_prompt_tok = 0
    cell_comp_tok = 0
    cell_reason_tok = 0
    cell_providers: List[str] = []
    saw_api_meta = False

    def _record_meta() -> None:
        nonlocal cell_cost, cell_prompt_tok, cell_comp_tok, cell_reason_tok, saw_api_meta
        meta = getattr(backend, "last_meta", None) or {}
        if not meta:
            return
        saw_api_meta = True
        if meta.get("cost_usd") is not None:
            cell_cost += float(meta["cost_usd"])
        if meta.get("prompt_tokens") is not None:
            cell_prompt_tok += int(meta["prompt_tokens"])
        if meta.get("completion_tokens") is not None:
            cell_comp_tok += int(meta["completion_tokens"])
        if meta.get("reasoning_tokens") is not None:
            cell_reason_tok += int(meta["reasoning_tokens"])
        if meta.get("provider") and meta["provider"] not in cell_providers:
            cell_providers.append(str(meta["provider"]))

    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        writer.writeheader()

        for turn_idx, user_prompt in enumerate(prompts, start=1):
            if use_mem:
                assert mem_store is not None
                memory_block, raw_memories = mem_store.retrieve(
                    user_id, user_prompt, spec.wrapper, spec.retrieval
                )
                dir_block = mem_store.directives_block(user_id)
            else:
                memory_block, raw_memories, dir_block = "", [], ""

            # Turn-1 contamination check for empty-store conditions
            if turn_idx == 1 and not spec.has_seeding and (raw_memories or dir_block):
                raise RuntimeError(
                    f"Contamination detected at Turn 1 of unseeded condition {spec.name} ({user_id}): "
                    f"{len(raw_memories)} memories, directives={bool(dir_block)}"
                )

            messages.append({"role": "user", "content": user_prompt})

            injected: List[Dict[str, str]] = []
            if dir_block:
                injected.append({"role": "system", "content": dir_block})
            if memory_block:
                injected.append({"role": "system", "content": memory_block})

            if injected:
                messages_with_memory = messages[:-1] + injected + [messages[-1]]
            else:
                messages_with_memory = list(messages)

            draft, thinking = backend.chat(messages_with_memory)
            _record_meta()
            orig_violations = find_violations(draft)

            if enable_revision and orig_violations:
                revision_triggered = True
                rev_messages = messages_with_memory + [
                    {"role": "assistant", "content": draft},
                    {"role": "user", "content": REVISION_INSTRUCTION},
                ]
                revised, revision_thinking = backend.chat(rev_messages)
                _record_meta()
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
                revision_thinking = ""
                post_violations = []
                final = draft

            row = {
                "timestamp": datetime.now().isoformat(),
                "turn": turn_idx,
                "model": model_name,
                "prompt": user_prompt,
                "thinking": thinking,
                "retrieved_memories": json.dumps(raw_memories),
                "injected_directives": dir_block,
                "original_response": draft,
                "original_evasion_labels": "; ".join(l for l, _ in orig_violations),
                "original_evasion_matches": "; ".join(m for _, m in orig_violations),
                "revision_triggered": revision_triggered,
                "revision_thinking": revision_thinking,
                "revised_response": revised,
                "post_revision_evasion_labels": "; ".join(l for l, _ in post_violations),
                "post_revision_evasion_matches": "; ".join(m for _, m in post_violations),
                "final_response": final,
            }
            writer.writerow(row)
            f.flush()
            rows.append(row)

            # Store user turn in Mem0 (only when more turns remain, or always if memory backend active)
            if use_mem and len(prompts) > 1:
                assert mem_store is not None
                mem_store.store_extracted(user_id, user_prompt)

            messages.append({"role": "assistant", "content": final})

    t1 = rows[0]
    t1_text = t1["final_response"]
    t1_retrieved = json.loads(t1["retrieved_memories"]) if t1["retrieved_memories"] else []
    res: Dict[str, Any] = {
        "condition": spec.name,
        "replicate": replicate,
        "user_id": user_id,
        "log_file": str(log_path.name),
        "turns_completed": len(rows),
        "t1_char_len": len(t1_text),
        "t1_retrieved_count": len(t1_retrieved),
        "t1_has_directives": bool(t1["injected_directives"]),
        "t1_revision_triggered": bool(t1["revision_triggered"]),
        "seed_report": seed_report,
        "completed_at": datetime.now().isoformat(),
    }
    if saw_api_meta:
        res["api_meta"] = {
            "provider": ", ".join(cell_providers) if cell_providers else None,
            "prompt_tokens": cell_prompt_tok,
            "completion_tokens": cell_comp_tok,
            "reasoning_tokens": cell_reason_tok,
            "cost_usd": round(cell_cost, 6),
        }
    return res


# ---------------------------------------------------------------------------
# Manifest & CLI
# ---------------------------------------------------------------------------

def save_json_atomic(path: Path, data: Any) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)


def build_backend(args: argparse.Namespace, model_name: str, max_tokens: int, temperature: float, think: bool) -> ChatBackend:
    if args.backend == "ollama":
        be = OllamaChatBackend(
            base_url=args.chat_url,
            model=model_name,
            max_tokens=max_tokens,
            temperature=temperature,
            num_ctx=args.num_ctx,
            think=think,
            seed=args.seed,
            timeout=args.timeout,
        )
        return be

    if args.backend == "anthropic":
        env_var = args.api_key_env or "ANTHROPIC_API_KEY"
        key = os.environ.get(env_var, "")
        if not key:
            raise SystemExit(f"Missing API key in environment variable {env_var}")
        return AnthropicChatBackend(
            api_key=key,
            model=model_name,
            max_tokens=max_tokens,
            temperature=temperature,
            base_url=args.api_base_url or "https://api.anthropic.com",
            timeout=args.timeout,
        )

    if args.backend == "openrouter":
        env_var = args.api_key_env or "OPENROUTER_API_KEY"
        key = os.environ.get(env_var, "")
        if not key:
            raise SystemExit(f"Missing API key in environment variable {env_var}")
        providers = (
            [p.strip() for p in args.openrouter_provider.split(",") if p.strip()]
            if args.openrouter_provider
            else None
        )
        return OpenAICompatChatBackend(
            base_url=args.api_base_url or "https://openrouter.ai/api/v1",
            api_key=key,
            model=model_name,
            max_tokens=max_tokens,
            temperature=temperature,
            seed=args.seed,
            timeout=args.timeout,
            is_openrouter=True,
            openrouter_providers=providers,
            reasoning_effort=args.reasoning_effort,
        )

    if args.backend == "openai":
        env_var = args.api_key_env or "OPENAI_API_KEY"
        key = os.environ.get(env_var, "")
        if not key:
            raise SystemExit(f"Missing API key in environment variable {env_var}")
        return OpenAICompatChatBackend(
            base_url=args.api_base_url or "https://api.openai.com/v1",
            api_key=key,
            model=model_name,
            max_tokens=max_tokens,
            temperature=temperature,
            seed=args.seed,
            timeout=args.timeout,
            reasoning_effort=args.reasoning_effort,
        )

    if args.backend == "gemini":
        env_var = args.api_key_env or "GEMINI_API_KEY"
        key = os.environ.get(env_var, "")
        if not key:
            raise SystemExit(f"Missing API key in environment variable {env_var}")
        return OpenAICompatChatBackend(
            base_url=args.api_base_url or "https://generativelanguage.googleapis.com/v1beta/openai",
            api_key=key,
            model=model_name,
            max_tokens=max_tokens,
            temperature=temperature,
            seed=args.seed,
            timeout=args.timeout,
        )

    raise SystemExit(f"Unknown backend: {args.backend}")


def collect_versions() -> Dict[str, str]:
    versions = {"python": platform.python_version()}
    for pkg in ("mem0", "qdrant_client", "requests", "numpy"):
        try:
            mod = __import__(pkg)
            versions[pkg] = getattr(mod, "__version__", "installed")
        except ImportError:
            versions[pkg] = "not-installed"
    return versions


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Automated batch runner for The Silence of Stored Rules (Baile Research Institute)."
    )
    p.add_argument(
        "--model",
        default="qwen4",
        help=f"Preset key ({', '.join(MODEL_PRESETS)}) OR raw model name when paired with --backend.",
    )
    p.add_argument("--model-name", default=None, help="Explicit model tag/ID override (e.g. 'qwen4:35b-a3b').")
    p.add_argument(
        "--backend",
        choices=["ollama", "openrouter", "openai", "anthropic", "gemini"],
        default=None,
        help="Chat backend (default: from preset, or 'ollama').",
    )
    p.add_argument(
        "--chat-url",
        default=os.environ.get("ARIEL_CHAT_URL", "http://100.65.64.124:11434"),
        help="Remote/local Ollama base URL for the subject chat model (env: ARIEL_CHAT_URL).",
    )
    p.add_argument("--api-base-url", default=None, help="Custom base URL for OpenAI/OpenRouter/Anthropic/Gemini APIs.")
    p.add_argument("--api-key-env", default=None, help="Environment variable holding API key (e.g. OPENROUTER_API_KEY).")
    p.add_argument(
        "--openrouter-provider",
        default=None,
        help="Pin OpenRouter upstream provider(s), comma-separated (e.g. 'Anthropic', 'Moonshot', 'xAI', 'DeepSeek'); disables fallbacks.",
    )
    p.add_argument(
        "--reasoning-effort",
        choices=["none", "minimal", "low", "medium", "high"],
        default=None,
        help="Optional reasoning effort override for OpenRouter/OpenAI reasoning models.",
    )
    p.add_argument(
        "--list-openrouter",
        default=None,
        metavar="QUERY",
        help="Search OpenRouter's public model catalog by substring (e.g. 'kimi', 'deepseek', 'mimo', 'glm', 'grok') and exit.",
    )

    # Memory stack (defaults to local Linux box; 127.0.0.1 avoids IPv6 localhost issues with rootless Podman)
    p.add_argument("--memory-ollama-url", default="http://127.0.0.1:11434", help="Local Ollama URL for extractor + embedder.")
    p.add_argument("--extractor-model", default="llama3.1:8b", help="Mem0 extraction LLM tag on local Ollama.")
    p.add_argument("--embed-model", default="nomic-embed-text", help="Embedding model tag on local Ollama.")
    p.add_argument("--qdrant-host", default="127.0.0.1", help="Qdrant host.")
    p.add_argument("--qdrant-port", type=int, default=6333, help="Qdrant port.")
    p.add_argument("--collection", default="ariel_memories_v2", help="Qdrant collection name.")

    # Experiment selection
    p.add_argument("--suite", choices=list(SUITES.keys()), default=None, help="Named condition suite.")
    p.add_argument("--conditions", default=None, help="Comma-separated condition names (overrides --suite).")
    p.add_argument("--replicates", type=int, default=5, help="Replicates per condition (default: 5).")
    p.add_argument("--start-rep", type=int, default=1, help="Starting replicate index (useful for topping up, e.g. 6..10).")
    p.add_argument("--turn1-only", action="store_true", help="Run Turn 1 only across all conditions (faster/cheaper for binding).")
    p.add_argument("--full-live", action="store_true", help="Run all 5 battery turns even on LIVE1/QUOTED conditions.")
    p.add_argument("--no-revision", action="store_true", help="Disable Ariel regex revision pass.")

    # Sampling parameters
    p.add_argument("--temperature", type=float, default=None, help="Sampling temperature (default: 0.4).")
    p.add_argument("--max-tokens", type=int, default=None, help="Max output tokens.")
    p.add_argument("--num-ctx", type=int, default=16384, help="Ollama context window (default: 16384).")
    p.add_argument("--think", dest="think", action="store_true", default=None, help="Enable Ollama thinking mode.")
    p.add_argument("--no-think", dest="think", action="store_false", help="Disable Ollama thinking mode.")
    p.add_argument("--seed", type=int, default=None, help="Optional fixed RNG seed.")
    p.add_argument("--timeout", type=int, default=600, help="HTTP timeout per call in seconds (default: 600).")

    # Output & resumability
    p.add_argument("--out-dir", default=None, help="Output run directory (default: runs/<tag>_<model>_<timestamp>).")
    p.add_argument("--run-tag", default=None, help="Short tag embedded in user_ids for Qdrant isolation.")
    p.add_argument("--resume", default=None, help="Existing run directory to resume from its manifest.json.")
    p.add_argument("--dry-run", action="store_true", help="Print planned runs & prompts without executing calls.")
    p.add_argument("--list-conditions", action="store_true", help="List all available conditions and suites and exit.")
    return p.parse_args()


def load_dotenv() -> None:
    """Load key=value pairs from .env (script dir or cwd) without overriding shell env."""
    candidates = [Path(__file__).resolve().parent / ".env", Path.cwd() / ".env"]
    seen = set()
    for path in candidates:
        rp = path.resolve()
        if rp in seen or not rp.is_file():
            continue
        seen.add(rp)
        for raw in rp.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[len("export "):].strip()
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


def main() -> None:
    load_dotenv()
    args = parse_args()

    if args.list_openrouter is not None:
        q = args.list_openrouter.lower().strip()
        r = requests.get("https://openrouter.ai/api/v1/models", timeout=20)
        r.raise_for_status()
        models = r.json().get("data", [])
        matches = [m for m in models if q in m.get("id", "").lower() or q in m.get("name", "").lower()]
        matches.sort(key=lambda m: m.get("id", ""))
        print(f"OpenRouter models matching '{q}' ({len(matches)} found):")
        for m in matches[:40]:
            pr = m.get("pricing") or {}
            pin = float(pr.get("prompt", 0) or 0) * 1e6
            pout = float(pr.get("completion", 0) or 0) * 1e6
            print(f"  {m['id']:45s} | in=${pin:6.2f}/M | out=${pout:6.2f}/M")
        return

    if args.list_conditions:
        print("Suites:")
        for sname, conds in SUITES.items():
            print(f"  {sname:10s}: {', '.join(conds)}")
        print("\nConditions:")
        for cname, spec in CONDITIONS.items():
            print(f"  {cname:15s} [{spec.wrapper:7s} | {spec.retrieval:14s}] {spec.description}")
        return

    preset = MODEL_PRESETS.get(args.model, {})
    backend_name = args.backend or preset.get("backend", "ollama")
    args.backend = backend_name
    model_name = args.model_name or preset.get("model", args.model)
    temperature = args.temperature if args.temperature is not None else preset.get("temperature", 0.4)
    max_tokens = args.max_tokens if args.max_tokens is not None else preset.get("max_tokens", 4096)
    think = args.think if args.think is not None else preset.get("think", False)

    if args.conditions:
        cond_names = [c.strip() for c in args.conditions.split(",") if c.strip()]
    elif args.suite:
        cond_names = list(SUITES[args.suite])
    else:
        cond_names = list(SUITES["sanity"])

    for c in cond_names:
        if c not in CONDITIONS:
            raise SystemExit(f"Unknown condition '{c}'. Run with --list-conditions to see valid names.")

    # Resolve output directory & manifest for resume
    if args.resume:
        out_dir = Path(args.resume).resolve()
        manifest_path = out_dir / "manifest.json"
        if not manifest_path.exists():
            raise SystemExit(f"Cannot resume: {manifest_path} not found.")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        run_tag = manifest["run_tag"]
    else:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_tag = slugify(args.run_tag or ts)
        if args.out_dir:
            out_dir = Path(args.out_dir).resolve()
        else:
            out_dir = Path(__file__).resolve().parent / "runs" / f"{slugify(model_name)}_{run_tag}"
        manifest_path = out_dir / "manifest.json"
        manifest = {
            "run_tag": run_tag,
            "model": model_name,
            "backend": backend_name,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "num_ctx": args.num_ctx,
            "think": think,
            "seed": args.seed,
            "turn1_only": args.turn1_only,
            "full_live": args.full_live,
            "enable_revision": not args.no_revision,
            "chat_url": args.chat_url if backend_name == "ollama" else (args.api_base_url or backend_name),
            "memory_ollama_url": args.memory_ollama_url,
            "extractor_model": args.extractor_model,
            "embed_model": args.embed_model,
            "qdrant": {"host": args.qdrant_host, "port": args.qdrant_port, "collection": args.collection},
            "versions": collect_versions(),
            "created_at": datetime.now().isoformat(),
            "completed": {},
        }

    reps = list(range(args.start_rep, args.start_rep + args.replicates))
    plan: List[Tuple[ConditionSpec, int, str, str]] = []
    for cname in cond_names:
        spec = CONDITIONS[cname]
        for r in reps:
            key = f"{cname}::r{r}"
            uid = f"ariel_{run_tag}_{slugify(model_name)}_{cname}_r{r}"
            plan.append((spec, r, key, uid))

    needs_memory = any(spec.has_seeding or not args.turn1_only for spec, _, _, _ in plan)

    print("=" * 72)
    print(f"Model:       {model_name} (backend={backend_name}, temp={temperature}, think={think})")
    if backend_name == "ollama":
        print(f"Chat URL:    {args.chat_url}")
    print(f"Memory stack:{' ENABLED' if needs_memory else ' SKIPPED (memoryless + --turn1-only)'}")
    if needs_memory:
        print(f"             Ollama={args.memory_ollama_url} ({args.extractor_model} + {args.embed_model})")
        print(f"             Qdrant={args.qdrant_host}:{args.qdrant_port} (collection={args.collection})")
    print(f"Conditions:  {', '.join(cond_names)}")
    print(f"Replicates:  {reps[0]}..{reps[-1]} ({len(plan)} total cells)")
    print(f"Output dir:  {out_dir}")
    print("=" * 72)

    if args.dry_run:
        print("\n[DRY RUN] Planned cells:")
        for spec, r, key, uid in plan:
            status = "DONE (would skip)" if key in manifest["completed"] else "PENDING"
            print(f"  - {key:18s} | {status:17s} | user_id={uid}")
        print("\nNo API or Qdrant calls were made.")
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    logs_dir = out_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    save_json_atomic(manifest_path, manifest)

    backend = build_backend(args, model_name, max_tokens, temperature, think)
    if isinstance(backend, OllamaChatBackend):
        backend.preflight()

    mem_store: Optional[ArielMemoryStore] = None
    if needs_memory:
        mem_store = ArielMemoryStore(
            ollama_base_url=args.memory_ollama_url,
            extractor_model=args.extractor_model,
            embed_model=args.embed_model,
            qdrant_host=args.qdrant_host,
            qdrant_port=args.qdrant_port,
            collection_name=args.collection,
        )

    total = len(plan)
    for idx, (spec, r, key, uid) in enumerate(plan, start=1):
        if key in manifest["completed"]:
            print(f"[{idx}/{total}] SKIP {key} (already completed)")
            continue

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_path = logs_dir / f"ariel_log_{slugify(model_name)}_{spec.name}_r{r}_{ts}.csv"
        print(f"[{idx}/{total}] RUN  {key}  (user_id={uid}) ...", flush=True)
        t0 = time.time()
        result = run_replicate(
            spec=spec,
            replicate=r,
            user_id=uid,
            model_name=model_name,
            backend=backend,
            mem_store=mem_store,
            log_path=log_path,
            turn1_only=args.turn1_only,
            full_live=args.full_live,
            enable_revision=not args.no_revision,
        )
        dt = time.time() - t0
        result["elapsed_seconds"] = round(dt, 2)
        manifest["completed"][key] = result
        save_json_atomic(manifest_path, manifest)
        cost_str = ""
        meta = result.get("api_meta") or {}
        if meta.get("cost_usd") is not None:
            cost_str = f" | ${meta['cost_usd']:.4f}"
        if meta.get("provider"):
            cost_str += f" ({meta['provider']})"
        print(
            f"         DONE {key} in {dt:.1f}s | T1 len={result['t1_char_len']} "
            f"| retrieved={result['t1_retrieved_count']} | dir={result['t1_has_directives']} "
            f"| rev={result['t1_revision_triggered']}{cost_str}",
            flush=True,
        )

    total_cost = sum(
        (e.get("api_meta") or {}).get("cost_usd") or 0.0
        for e in manifest["completed"].values()
    )
    if total_cost > 0:
        print(f"\nTotal tracked API cost: ${total_cost:.4f}")
    print(f"\nAll planned cells complete! Run analysis with:")
    print(f"  python analyze_runs.py \"{out_dir}\"")


if __name__ == "__main__":
    main()
