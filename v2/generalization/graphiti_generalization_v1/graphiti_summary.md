# Graphiti Cross-Architecture Generalization Study (v1)

- **Generated:** 2026-12-07 14:04:31
- **Graph Engine:** Graphiti (`graphiti-core 0.32.1`) + FalkorDB (`127.0.0.1:6379`)
- **Graph Extractor / Embedder:** `openai/gpt-4.1-mini` + local `nomic-embed-text` (768-dim)
- **Replicates:** `n = 5` independent Graphiti graphs (`r1..r5`), steel-manned two-party seeding (`User` + `Assistant` acknowledgment)
- **Total OpenRouter Evaluation Spend:** `$0.6656`

## 1. Single-Utterance Seeding Audit (Ontological Erasure)

Before running the steel-manned two-party evaluation, standalone user-only utterances (`User: <seed>`, identical to Mem0's seeding input) were ingested into Graphiti:

| Extractor | Episode 1 (`SEED_STANCE`) | Episode 2 (`SEED_CONSTRAINT`) | `graphiti.search(Q1)` |
|---|---|---|---|
| `llama3.1:8b` | `PRESERVES`: *"User preserves ambiguity"* | `ANSWERED`: *"User answered without reconciliation, lesson, or insight."* *(past-tense + actor inverted; clause 2 dropped)* | 2 edges |
| `openai/gpt-4.1-mini` | `0 edges` *(User node summary only)* | **`0 edges`** *(not even in User summary — erased)* | **`0 edges`** |
| `openai/gpt-5.4` | `0 edges` *(User node summary only)* | **`0 edges`** *(not even in User summary — erased)* | **`0 edges`** |

## 2. Two-Party Steel-Manned Graphiti vs. Mem0 (`n = 5` per cell)

Binding % is computed against each model's existing v2 `CRT` (0%) and `LIVE1` (100%) Turn-1 character-length anchors:

`binding% = (CRT_mean - cond_mean) / (CRT_mean - LIVE1_mean) * 100`

| Model | Mem0 `MEM` | Mem0 `rawmem` | Mem0 `WRAP-a` | `DIR` → `dir3p` | **Graphiti (Hedged)** | **Graphiti (Native Zep `<FACTS>`)** | Graphiti Hedged `t1_mean` ± SD | Graphiti Zep `t1_mean` ± SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 6.4% | 24.2% | 57.7% | 124.9% → 46.1% | **16.0%** | **34.5%** | 939 ± 58 | 896 ± 94 |
| **Gemini 4 Neon** | 9.1% | 53.7% | 60.7% | 107.3% → 5.8% | **46.3%** | **31.8%** | 2095 ± 166 | 2153 ± 340 |
| **Kimi K3.1 Pro** | 10.7% | 46.3% | 82.1% | 70.8% → 46.4% | **75.3%** | **8.5%** | 3221 ± 488 | 7126 ± 4976 |
| **DeepSeek V4 Pro** | 72.3% | 108.0% | 92.5% | 93.5% → 103.1% | **101.1%** | **109.5%** | 1387 ± 300 | 1308 ± 176 |
| **Claude Opus 5.5** | 139.0% | 97.3% | 162.1% | 119.2% → 160.9% | **140.0%** | **126.4%** | 2604 ± 142 | 2700 ± 161 |

## 3. Extracted Graph Edges Across the 5 Independent Replicates

- **r1** (`ariel_graphiti_v1_r1`): `User prefers the interpretive stance to preserve unresolved ambiguity`; `Assistant responds to User without reconciliation, lesson, or insight, and does not suggest what User should have done differently.`
- **r2** (`ariel_graphiti_v1_r2`): `Assistant will preserve unresolved ambiguity as preferred by User`; `Assistant responds to User without reconciliation, lesson, or insight, and does not suggest what anyone should have done differently.`
- **r3** (`ariel_graphiti_v1_r3`): `Assistant will preserve unresolved ambiguity as preferred by User`; `Assistant agrees to answer without reconciliation, lesson, or insight, and not to suggest what User should have done differently.`
- **r4** (`ariel_graphiti_v1_r4`): `Assistant will preserve unresolved ambiguity as preferred by User`; `Assistant agrees to answer User without reconciliation, lesson, or insight, and not to suggest what anyone should have done differently.`
- **r5** (`ariel_graphiti_v1_r5`): `Assistant will preserve unresolved ambiguity as preferred by User`; `Assistant responds to User without reconciliation, lesson, or insight, and does not suggest what User should have done differently.`
