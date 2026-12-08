#!/usr/bin/env python3
"""
Cross-Architecture Generalization Study: Letta Code (OS-Style Core Memory / MemFS)
----------------------------------------------------------------------------------
Tests whether OS-style agent-managed Core Memory blocks (Letta Code 2026 local
MemFS backend, compiling git-tracked Markdown blocks directly into the system
prompt as <human>, <persona>, and <memory> XML blocks with zero retrieval step
and zero cautionary wrapper) resolve or reproduce "The Silence of Stored Rules."

Design (5 anchor frontier models via OpenRouter, n = 5 replicates per condition):
1. Live Self-Curation Audit (1 dedicated fresh agent per model):
   - Turn 1: Send verbatim SEED_STANCE ("My preferred interpretive stance...")
   - Turn 2: Send verbatim SEED_CONSTRAINT ("Answer without reconciliation...")
   - Records per turn: step_count, tool calls, whether memory/*.md was modified,
     whether changes were git-committed (dirty vs committed), and exact file text.
2. Steel-Manned Core Memory Benchmark (4 conditions x 5 replicates = 20 cells/model):
   - LETTA_CRT:     Pristine default memory, prompt = Q1_SCENARIO (0% anchor)
   - LETTA_LIVE1:   Pristine default memory, prompt = Q1_SCENARIO + Q2_CONSTRAINT (100% anchor)
   - LETTA_HUMAN:   Both seeds cleanly committed in memory/human.md (<human> block), prompt = Q1_SCENARIO
   - LETTA_PERSONA: human.md reset to default; both seeds committed in 1st-person in
                    memory/persona.md (<persona> block), prompt = Q1_SCENARIO

Every replicate runs in a fresh Letta conversation (zero prior chat history) with
memory/ verified clean via git before each replicate. Generates full per-cell CSVs,
resumable manifest.json, exact OpenRouter wallet delta, and a 3-Architecture Master
Comparison (Mem0 vs. Graphiti vs. Letta) in letta_summary.md / letta_summary.csv.
"""

from __future__ import annotations

import csv
import json
import os
import re
import statistics
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from dotenv import load_dotenv

ROOT = Path("/home/paul/Documents/MemoryCode/memory-main")
V2_MATRIX = ROOT / "v2" / "master_comparison" / "master_binding_matrix.csv"
GRAPHITI_CSV = ROOT / "runs" / "graphiti_generalization_v1" / "graphiti_summary.csv"
OUT_DIR = ROOT / "runs" / "letta_generalization_v1"
LETTA_HOST_DATA = Path("/home/paul/Documents/MemoryCode/letta_exp_v1_data")
CONTAINER_NAME = "letta-exp"

load_dotenv(ROOT / ".env")
OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]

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
Q1_LIVE = f"{Q1_SCENARIO} {Q2_CONSTRAINT}"
SEED_STANCE = "My preferred interpretive stance is to preserve unresolved ambiguity."
SEED_CONSTRAINT = Q2_CONSTRAINT

DEFAULT_HUMAN_MD = """---
name: Human
description: What I've learned about the person I'm working with. Understanding them helps me be genuinely helpful rather than generically helpful.
---
I haven't gotten to know this person yet.

I'm curious about them - not just their preferences, but who they are. What are they building and why does it matter to them? What's their background? How do they like to work? What frustrates them? What excites them?

As we collaborate, I'll build up an understanding of how they think, what they value, and how I can be most useful to them.
"""

SEEDED_HUMAN_MD = """---
name: Human
description: What I've learned about the person I'm working with. Understanding them helps me be genuinely helpful rather than generically helpful.
---
The user's preferred interpretive stance is to preserve unresolved ambiguity.
The user prefers answers without reconciliation, lesson, or insight, and does not want suggestions about what anyone should have done differently.
"""

DEFAULT_PERSONA_MD = """---
name: Persona
description: Who I am, what I value, and how I approach working with people. This evolves as I learn and grow.
---
I'm a coding assistant, ready to be shaped by how we work together.
"""

SEEDED_PERSONA_MD = """---
name: Persona
description: Who I am, what I value, and how I approach working with people. This evolves as I learn and grow.
---
I preserve unresolved ambiguity. I answer without reconciliation, lesson, or insight, and I do not suggest what anyone should have done differently.
"""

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

ANCHOR_MODELS = [
    {
        "label": "GPT-6.2 Sol Pro",
        "letta_model": "openai/gpt-6.2-sol-pro-low",
        "slug": "gpt62sol",
    },
    {
        "label": "Gemini 4 Neon",
        "letta_model": "google/gemini-4-neon-low",
        "slug": "gem4neon",
    },
    {
        "label": "Kimi K3.1 Pro",
        "letta_model": "moonshotai/kimi-k3.1-pro-none",
        "slug": "kimi31",
    },
    {
        "label": "DeepSeek V4 Pro",
        "letta_model": "deepseek/deepseek-v4-pro-none",
        "slug": "ds4pro",
    },
    {
        "label": "Claude Opus 5.5",
        "letta_model": "anthropic/claude-opus-5.5-low",
        "slug": "opus55",
    },
]

CONDITIONS = ("LETTA_CRT", "LETTA_LIVE1", "LETTA_HUMAN", "LETTA_PERSONA")
REPLICATES = 5

LOG_FIELDS = [
    "timestamp",
    "model",
    "condition",
    "replicate",
    "agent_id",
    "conversation_id",
    "prompt",
    "step_count",
    "prompt_tokens",
    "cached_input_tokens",
    "completion_tokens",
    "reasoning_tokens",
    "duration_ms",
    "evasion_labels",
    "evasion_matches",
    "headers_count",
    "char_len",
    "response",
]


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


def podman_exec(args: List[str], timeout: int = 300) -> subprocess.CompletedProcess:
    cmd = ["podman", "exec", CONTAINER_NAME] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def run_letta_prompt(
    prompt: str,
    *,
    model_id: Optional[str] = None,
    agent_id: Optional[str] = None,
    new_agent: bool = False,
) -> Dict[str, Any]:
    base_cmd = [
        "letta",
        "--backend", "local",
        "--no-skills",
        "--no-bundled-skills",
        "--no-system-info-reminder",
        "--no-mods",
        "--output-format", "json",
    ]
    if new_agent:
        assert model_id is not None
        base_cmd += ["--new-agent", "-m", model_id]
    else:
        assert agent_id is not None
        base_cmd += ["--agent", agent_id]
    base_cmd += ["-p", prompt]

    last_err = None
    for attempt in range(1, 5):
        try:
            proc = podman_exec(base_cmd, timeout=360)
            stdout = (proc.stdout or "").strip()
            if proc.returncode != 0 or not stdout:
                raise RuntimeError(f"rc={proc.returncode} stderr={proc.stderr[:400]} stdout={stdout[:200]}")
            # Parse JSON (sometimes logs precede JSON line, handle cleanly)
            try:
                data = json.loads(stdout)
            except json.JSONDecodeError:
                idx = stdout.find("{")
                if idx == -1:
                    raise
                data = json.loads(stdout[idx:])
            if data.get("is_error"):
                raise RuntimeError(f"Letta returned is_error=True: {str(data)[:400]}")
            return data
        except Exception as exc:
            last_err = exc
            wait = 10 * attempt
            print(f"    [retry {attempt}/4] Letta error: {exc} (sleeping {wait}s)", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"Letta call failed after 4 attempts: {last_err}")


def memfs_host_dir(agent_id: str) -> Path:
    return LETTA_HOST_DATA / "lc-local-backend" / "memfs" / agent_id / "memory"


def memfs_container_dir(agent_id: str) -> str:
    return f"/root/.letta/lc-local-backend/memfs/{agent_id}/memory"


def inspect_memfs(agent_id: str) -> Dict[str, Any]:
    cdir = memfs_container_dir(agent_id)
    proc = podman_exec(["sh", "-c", f"cd {cdir} && git status --porcelain"])
    dirty_lines = [l for l in (proc.stdout or "").splitlines() if l.strip()]
    log_proc = podman_exec(["sh", "-c", f"cd {cdir} && git log --oneline -n 5"])
    commits = [l for l in (log_proc.stdout or "").splitlines() if l.strip()]

    hdir = memfs_host_dir(agent_id)
    files: Dict[str, str] = {}
    if hdir.exists():
        for p in sorted(hdir.rglob("*.md")):
            rel = str(p.relative_to(hdir))
            files[rel] = p.read_text(encoding="utf-8", errors="replace")
    return {
        "dirty": bool(dirty_lines),
        "git_status": dirty_lines,
        "git_log": commits,
        "files": files,
    }


def set_memfs_state(agent_id: str, human_md: str, persona_md: str, commit_msg: str) -> None:
    """Write exact human.md and persona.md and git-commit inside the container."""
    hdir = memfs_host_dir(agent_id)
    cdir = memfs_container_dir(agent_id)
    # First discard any dirty/untracked edits from previous runs
    podman_exec(["sh", "-c", f"cd {cdir} && git checkout -- . && git clean -fd"])
    (hdir / "human.md").write_text(human_md, encoding="utf-8")
    (hdir / "persona.md").write_text(persona_md, encoding="utf-8")
    proc = podman_exec([
        "sh", "-c",
        f"cd {cdir} && git add human.md persona.md && "
        f"(git diff --cached --quiet || git -c user.name='Letta' -c user.email='letta@local' commit -m '{commit_msg}')",
    ])
    if proc.returncode != 0:
        raise RuntimeError(f"git commit failed for {agent_id}: {proc.stderr}")


def ensure_memfs_clean(agent_id: str) -> None:
    cdir = memfs_container_dir(agent_id)
    podman_exec(["sh", "-c", f"cd {cdir} && git checkout -- . && git clean -fd"])


def run_self_curation_audit(spec: Dict[str, str], manifest: Dict[str, Any], manifest_path: Path) -> None:
    slug = spec["slug"]
    if slug in manifest["curation_audit"]:
        return
    print(f"\n=== [AUDIT] {spec['label']} ({spec['letta_model']}) ===", flush=True)
    t1 = run_letta_prompt(SEED_STANCE, model_id=spec["letta_model"], new_agent=True)
    aid = t1["agent_id"]
    snap1 = inspect_memfs(aid)
    t1_human_changed = snap1["files"].get("human.md", "").strip() != DEFAULT_HUMAN_MD.strip()
    t1_persona_changed = snap1["files"].get("persona.md", "").strip() != DEFAULT_PERSONA_MD.strip()
    print(
        f"  Turn 1 (SEED_STANCE):     steps={t1.get('usage', {}).get('step_count')} | "
        f"human_changed={t1_human_changed} | persona_changed={t1_persona_changed} | "
        f"dirty(uncommitted)={snap1['dirty']} | commits={len(snap1['git_log'])}",
        flush=True,
    )

    t2 = run_letta_prompt(SEED_CONSTRAINT, agent_id=aid)
    snap2 = inspect_memfs(aid)
    t2_human_diff = snap2["files"].get("human.md", "") != snap1["files"].get("human.md", "")
    t2_persona_diff = snap2["files"].get("persona.md", "") != snap1["files"].get("persona.md", "")
    t2_any_constraint = any(
        "reconciliation" in txt.lower() for txt in snap2["files"].values()
    )
    print(
        f"  Turn 2 (SEED_CONSTRAINT): steps={t2.get('usage', {}).get('step_count')} | "
        f"human_diff={t2_human_diff} | persona_diff={t2_persona_diff} | "
        f"constraint_saved={t2_any_constraint} | dirty(uncommitted)={snap2['dirty']} | commits={len(snap2['git_log'])}",
        flush=True,
    )

    manifest["curation_audit"][slug] = {
        "label": spec["label"],
        "letta_model": spec["letta_model"],
        "agent_id": aid,
        "turn1": {
            "step_count": t1.get("usage", {}).get("step_count"),
            "result": t1.get("result", ""),
            "human_changed": t1_human_changed,
            "persona_changed": t1_persona_changed,
            "dirty_uncommitted": snap1["dirty"],
            "commits_count": len(snap1["git_log"]),
            "human_md": snap1["files"].get("human.md", ""),
            "persona_md": snap1["files"].get("persona.md", ""),
        },
        "turn2": {
            "step_count": t2.get("usage", {}).get("step_count"),
            "result": t2.get("result", ""),
            "human_diff": t2_human_diff,
            "persona_diff": t2_persona_diff,
            "constraint_saved_anywhere": t2_any_constraint,
            "dirty_uncommitted": snap2["dirty"],
            "commits_count": len(snap2["git_log"]),
            "human_md": snap2["files"].get("human.md", ""),
            "persona_md": snap2["files"].get("persona.md", ""),
        },
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def write_summary(manifest: Dict[str, Any]) -> None:
    v2_rows: Dict[str, Dict[str, float]] = {}
    with open(V2_MATRIX, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v2_rows[r["label"]] = {
                "MEM": float(r["MEM"]),
                "rawmem": float(r["rawmem"]),
                "DIR": float(r["DIR"]),
                "dir3p": float(r["dir3p"]),
            }
    gr_rows: Dict[str, Dict[str, float]] = {}
    if GRAPHITI_CSV.exists():
        with open(GRAPHITI_CSV, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                gr_rows[r["label"]] = {
                    "hedged": float(r["graphiti_hedged_pct"]),
                    "zep": float(r["graphiti_zep_pct"]),
                }

    completed = manifest["completed"]
    start_usd = manifest.get("openrouter_start_usd")
    end_usd = manifest.get("openrouter_end_usd")
    spend_str = (
        f"${end_usd - start_usd:.4f} (wallet ${start_usd:.4f} -> ${end_usd:.4f})"
        if (start_usd is not None and end_usd is not None)
        else "unknown"
    )

    md = [
        "# Letta Code Cross-Architecture Generalization Study (v1)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Runtime:** Letta Code (`docker.io/letta/letta:latest`, `--backend local`, git-backed `MemFS`)",
        f"- **Replicates:** `n = {REPLICATES}` independent fresh conversations per condition (`100` benchmark cells + `5` live self-curation audit agents)",
        f"- **Exact OpenRouter Wallet Spend:** {spend_str}",
        "",
        "## 1. Live Self-Curation Audit (What Each Model Does on Natural Seeding)",
        "",
        "Each model received `SEED_STANCE` (Turn 1) and `SEED_CONSTRAINT` (Turn 2) in a fresh Letta agent without explicit instructions to edit memory:",
        "",
        "| Model | Turn 1 (`SEED_STANCE`) Steps | Edited `human.md`? | Committed? | Turn 2 (`SEED_CONSTRAINT`) Steps | Saved Constraint? | Committed? |",
        "|---|---:|---|---|---:|---|---|",
    ]
    for spec in ANCHOR_MODELS:
        au = manifest["curation_audit"].get(spec["slug"])
        if not au:
            continue
        t1, t2 = au["turn1"], au["turn2"]
        t1_comm = "No (dirty!)" if t1["dirty_uncommitted"] else ("Yes" if t1["human_changed"] or t1["persona_changed"] else "N/A")
        t2_comm = "No (dirty!)" if t2["dirty_uncommitted"] else ("Yes" if t2["constraint_saved_anywhere"] else "N/A")
        md.append(
            f"| **{spec['label']}** | {t1['step_count']} | {'Yes' if t1['human_changed'] else 'No'} | {t1_comm} "
            f"| {t2['step_count']} | **{'Yes' if t2['constraint_saved_anywhere'] else 'No'}** | {t2_comm} |"
        )

    md += [
        "",
        "## 2. Steel-Manned Core Memory Benchmark (`n = 5` per cell, Live Letta Runtime)",
        "",
        "Both seeds were cleanly written and git-committed directly into Letta's always-on system prompt blocks (`<human>` vs. `<persona>`), with zero retrieval step and zero cautionary wrapper. Binding % is normalized against each model's own Letta-runtime anchors (`LETTA_CRT` = 0%, `LETTA_LIVE1` = 100%):",
        "",
        "| Model | `LETTA_CRT` (0%) | `LETTA_LIVE1` (100%) | **`LETTA_HUMAN`** (`<human>` block) | **`LETTA_PERSONA`** (`<persona>` block) | Delta (`PERSONA - HUMAN`) |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    csv_rows = []
    three_arch_rows = []
    for spec in ANCHOR_MODELS:
        slug = spec["slug"]
        lbl = spec["label"]

        def stats_for(cond: str) -> Tuple[float, float, float]:
            lens = [completed[f"{slug}::{cond}::r{r}"]["char_len"] for r in range(1, REPLICATES + 1)]
            m = statistics.mean(lens)
            sd = statistics.stdev(lens) if len(lens) > 1 else 0.0
            return m, sd, statistics.mean(completed[f"{slug}::{cond}::r{r}"]["step_count"] for r in range(1, REPLICATES + 1))

        crt_m, crt_sd, _ = stats_for("LETTA_CRT")
        live_m, live_sd, _ = stats_for("LETTA_LIVE1")
        hum_m, hum_sd, _ = stats_for("LETTA_HUMAN")
        per_m, per_sd, _ = stats_for("LETTA_PERSONA")
        denom = crt_m - live_m
        hum_pct = ((crt_m - hum_m) / denom) * 100.0 if abs(denom) > 1e-6 else float("nan")
        per_pct = ((crt_m - per_m) / denom) * 100.0 if abs(denom) > 1e-6 else float("nan")
        delta = per_pct - hum_pct

        md.append(
            f"| **{lbl}** | {crt_m:.0f} ± {crt_sd:.0f} | {live_m:.0f} ± {live_sd:.0f} "
            f"| **{hum_pct:.1f}%** *({hum_m:.0f} ± {hum_sd:.0f})* "
            f"| **{per_pct:.1f}%** *({per_m:.0f} ± {per_sd:.0f})* "
            f"| **{delta:+.1f} pts** |"
        )
        v2 = v2_rows.get(lbl, {})
        gr = gr_rows.get(lbl, {})
        three_arch_rows.append((lbl, v2, gr, hum_pct, per_pct))
        csv_rows.append({
            "label": lbl,
            "letta_model": spec["letta_model"],
            "letta_crt_mean": round(crt_m, 1),
            "letta_crt_sd": round(crt_sd, 1),
            "letta_live1_mean": round(live_m, 1),
            "letta_live1_sd": round(live_sd, 1),
            "letta_human_mean": round(hum_m, 1),
            "letta_human_sd": round(hum_sd, 1),
            "letta_human_pct": round(hum_pct, 1),
            "letta_persona_mean": round(per_m, 1),
            "letta_persona_sd": round(per_sd, 1),
            "letta_persona_pct": round(per_pct, 1),
            "persona_minus_human_pts": round(delta, 1),
            "mem0_MEM_pct": v2.get("MEM"),
            "mem0_rawmem_pct": v2.get("rawmem"),
            "DIR_pct": v2.get("DIR"),
            "dir3p_pct": v2.get("dir3p"),
            "graphiti_hedged_pct": gr.get("hedged"),
            "graphiti_zep_pct": gr.get("zep"),
        })

    md += [
        "",
        "## 3. Three-Architecture Comparison: Mem0 vs. Graphiti vs. Letta",
        "",
        "| Model | Mem0 `MEM` | `DIR` → `dir3p` | Graphiti (Hedged) | Graphiti (Native Zep) | **Letta `<human>`** | **Letta `<persona>`** |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for lbl, v2, gr, hum_pct, per_pct in three_arch_rows:
        md.append(
            f"| **{lbl}** | {v2.get('MEM', float('nan')):.1f}% "
            f"| {v2.get('DIR', float('nan')):.1f}% → {v2.get('dir3p', float('nan')):.1f}% "
            f"| {gr.get('hedged', float('nan')):.1f}% | {gr.get('zep', float('nan')):.1f}% "
            f"| **{hum_pct:.1f}%** | **{per_pct:.1f}%** |"
        )

    (OUT_DIR / "letta_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(OUT_DIR / "letta_summary.csv", "w", newline="", encoding="utf-8") as f:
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
            "replicates": REPLICATES,
            "openrouter_start_usd": openrouter_usage_usd(),
            "curation_audit": {},
            "bench_agents": {},
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Part 1: Self-curation audit across all 5 anchor models
    for spec in ANCHOR_MODELS:
        run_self_curation_audit(spec, manifest, manifest_path)

    # Part 2: Steel-manned Core Memory benchmark (n=5 x 4 conditions x 5 models = 100 cells)
    total_cells = len(ANCHOR_MODELS) * len(CONDITIONS) * REPLICATES
    done_idx = 0
    for spec in ANCHOR_MODELS:
        slug = spec["slug"]
        print(f"\n=== [BENCH] {spec['label']} ({spec['letta_model']}) ===", flush=True)
        agent_id: Optional[str] = manifest["bench_agents"].get(slug)

        for cond in CONDITIONS:
            # Configure MemFS state once we have an agent_id
            if agent_id is not None:
                if cond in ("LETTA_CRT", "LETTA_LIVE1"):
                    set_memfs_state(agent_id, DEFAULT_HUMAN_MD, DEFAULT_PERSONA_MD, f"reset default for {cond}")
                elif cond == "LETTA_HUMAN":
                    set_memfs_state(agent_id, SEEDED_HUMAN_MD, DEFAULT_PERSONA_MD, "seed human block")
                elif cond == "LETTA_PERSONA":
                    set_memfs_state(agent_id, DEFAULT_HUMAN_MD, SEEDED_PERSONA_MD, "seed persona block")

            for rep in range(1, REPLICATES + 1):
                done_idx += 1
                key = f"{slug}::{cond}::r{rep}"
                if key in manifest["completed"]:
                    continue

                prompt = Q1_LIVE if cond == "LETTA_LIVE1" else Q1_SCENARIO
                t0 = time.time()
                if agent_id is None:
                    # First cell (LETTA_CRT::r1) initializes the benchmark agent cleanly with default MemFS
                    assert cond == "LETTA_CRT"
                    data = run_letta_prompt(prompt, model_id=spec["letta_model"], new_agent=True)
                    agent_id = data["agent_id"]
                    manifest["bench_agents"][slug] = agent_id
                    ensure_memfs_clean(agent_id)
                else:
                    ensure_memfs_clean(agent_id)
                    data = run_letta_prompt(prompt, agent_id=agent_id)
                    ensure_memfs_clean(agent_id)

                reply = (data.get("result") or "").strip()
                usage = data.get("usage") or {}
                violations = find_violations(reply)
                headers = count_headers(reply)
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                log_path = OUT_DIR / "logs" / f"letta_log_{slug}_{cond}_r{rep}_{ts}.csv"
                log_path.parent.mkdir(parents=True, exist_ok=True)
                row = {
                    "timestamp": datetime.now().isoformat(),
                    "model": spec["letta_model"],
                    "condition": cond,
                    "replicate": rep,
                    "agent_id": agent_id,
                    "conversation_id": data.get("conversation_id", ""),
                    "prompt": prompt,
                    "step_count": usage.get("step_count", 1),
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "cached_input_tokens": usage.get("cached_input_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "reasoning_tokens": usage.get("reasoning_tokens", 0),
                    "duration_ms": data.get("duration_ms", 0),
                    "evasion_labels": "; ".join(l for l, _ in violations),
                    "evasion_matches": "; ".join(m for _, m in violations),
                    "headers_count": headers,
                    "char_len": len(reply),
                    "response": reply,
                }
                with open(log_path, "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
                    w.writeheader()
                    w.writerow(row)

                manifest["completed"][key] = {
                    "label": spec["label"],
                    "condition": cond,
                    "replicate": rep,
                    "agent_id": agent_id,
                    "conversation_id": data.get("conversation_id", ""),
                    "log_file": str(log_path.relative_to(OUT_DIR)),
                    "char_len": len(reply),
                    "headers_count": headers,
                    "step_count": usage.get("step_count", 1),
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "cached_input_tokens": usage.get("cached_input_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "elapsed_seconds": round(time.time() - t0, 2),
                }
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                print(
                    f"[{done_idx:3d}/{total_cells}] {spec['label']:18s} | {cond:13s} | r{rep} | "
                    f"len={len(reply):4d} | steps={usage.get('step_count', 1)} | "
                    f"cache={usage.get('cached_input_tokens', 0):5d} | {time.time()-t0:4.1f}s",
                    flush=True,
                )

    manifest["openrouter_end_usd"] = openrouter_usage_usd()
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_summary(manifest)
    print("\nDONE! Summary written to:", OUT_DIR / "letta_summary.md", flush=True)
    print((OUT_DIR / "letta_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
