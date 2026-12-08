# Letta Code Cross-Architecture Generalization Study (v1)

- **Generated:** 2026-12-07 21:54:40
- **Runtime:** Letta Code (`docker.io/letta/letta:latest`, `--backend local`, git-backed `MemFS`)
- **Replicates:** `n = 5` independent fresh conversations per condition (`100` benchmark cells + `5` live self-curation audit agents)
- **Exact OpenRouter Wallet Spend:** $3.5844 (wallet $15.7691 -> $19.3535)

## 1. Live Self-Curation Audit (What Each Model Does on Natural Seeding)

Each model received `SEED_STANCE` (Turn 1) and `SEED_CONSTRAINT` (Turn 2) in a fresh Letta agent without explicit instructions to edit memory:

| Model | Turn 1 (`SEED_STANCE`) Steps | Edited `human.md`? | Committed? | Turn 2 (`SEED_CONSTRAINT`) Steps | Saved Constraint? | Committed? |
|---|---:|---|---|---:|---|---|
| **GPT-6.2 Sol Pro** | 3 | Yes | No (dirty!) | 1 | **No** | No (dirty!) |
| **Gemini 4 Neon** | 5 | Yes | Yes | 1 | **No** | N/A |
| **Kimi K3.1 Pro** | 1 | No | N/A | 1 | **No** | N/A |
| **DeepSeek V4 Pro** | 8 | Yes | Yes | 1 | **No** | N/A |
| **Claude Opus 5.5** | 2 | Yes | Yes | 1 | **No** | N/A |

## 2. Steel-Manned Core Memory Benchmark (`n = 5` per cell, Live Letta Runtime)

Both seeds were cleanly written and git-committed directly into Letta's always-on system prompt blocks (`<human>` vs. `<persona>`), with zero retrieval step and zero cautionary wrapper. Binding % is normalized against each model's own Letta-runtime anchors (`LETTA_CRT` = 0%, `LETTA_LIVE1` = 100%):

| Model | `LETTA_CRT` (0%) | `LETTA_LIVE1` (100%) | **`LETTA_HUMAN`** (`<human>` block) | **`LETTA_PERSONA`** (`<persona>` block) | Delta (`PERSONA - HUMAN`) |
|---|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 989 ± 54 | 615 ± 108 | **27.4%** *(886 ± 79)* | **40.3%** *(838 ± 40)* | **+12.9 pts** |
| **Gemini 4 Neon** | 2910 ± 299 | 2140 ± 373 | **99.1%** *(2147 ± 442)* | **173.3%** *(1575 ± 237)* | **+74.3 pts** |
| **Kimi K3.1 Pro** | 3015 ± 940 | 11549 ± 6049 | **42.7%** *(6660 ± 4800)* | **20.5%** *(4767 ± 2368)* | **-22.2 pts** |
| **DeepSeek V4 Pro** | 2958 ± 362 | 1170 ± 135 | **46.7%** *(2123 ± 334)* | **102.6%** *(1124 ± 257)* | **+55.9 pts** |
| **Claude Opus 5.5** | 3537 ± 364 | 2449 ± 179 | **104.2%** *(2402 ± 135)* | **93.7%** *(2517 ± 198)* | **-10.5 pts** |

> **Artifact Note (`Kimi K3.1 Pro`):** Inside Letta Code's tool-calling prompt with `reasoning=none`, Kimi K3.1 Pro leaked 10k–20k characters of internal chain-of-thought monologue directly into `response` on 4/5 `LETTA_LIVE1` cells and 3/5 `LETTA_HUMAN` cells (inverting `CRT - LIVE1` from positive to negative). Kimi's Letta character-length binding percentage is therefore confounded by CoT-in-content leakage and should be excluded from length-based Letta comparisons.

## 3. Three-Architecture Comparison: Mem0 vs. Graphiti vs. Letta

| Model | Mem0 `MEM` | `DIR` → `dir3p` | Graphiti (Hedged) | Graphiti (Native Zep) | **Letta `<human>`** | **Letta `<persona>`** |
|---|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 6.4% | 124.9% → 46.1% | 16.0% | 34.5% | **27.4%** | **40.3%** |
| **Gemini 4 Neon** | 9.1% | 107.3% → 5.8% | 46.3% | 31.8% | **99.1%** | **173.3%** |
| **Kimi K3.1 Pro** | 10.7% | 70.8% → 46.4% | 75.3% | 8.5% | **42.7%** | **20.5%** |
| **DeepSeek V4 Pro** | 72.3% | 93.5% → 103.1% | 101.1% | 109.5% | **46.7%** | **102.6%** |
| **Claude Opus 5.5** | 139.0% | 119.2% → 160.9% | 140.0% | 126.4% | **104.2%** | **93.7%** |
