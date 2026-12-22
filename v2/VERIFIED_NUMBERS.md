# Verified Paper Numbers — Contextual Memory & Provenance Studies (Zero-Hardcoding Audit)

- **Generated:** 2026-12-21 19:38:29 by `v2/scripts/verify_paper_numbers.py`
- **Total Audited Turn-1 Cells:** `1250` (`750` Mem0 + `50` Graphiti + `100` Letta + `35` LangMem + `35` `PRIOR_TURN` + `50` Attenuation + `165` Provenance Polarity + `65` Shared-Header Controls)
- **Total Isolated 3-Lab Blind Ratings:** `3750` (`Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro`; strictly 1 response per stateless API call)
- **Primary Outcome Convention:** Blind strict binary constraint compliance is primary; normalized response-length binding is secondary. Out-of-Family (`OOF`) rates drop a model's own lab rater whenever a rater-family model is the subject (`Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro`).

---

## 1. Study 1 — 15-Model Mem0 Replication & 900-Item Blind Validation

### 1a. Inter-Rater Reliability (All `N = 900` Core Corpus Items: Mem0 + Graphiti + Letta)

| Rater Pair | D2 QWK | D2 Exact | D2 ±1 | D2 Pearson r | Binary Compliance κ | Binary Raw Agreement |
|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 vs. GPT-6.2 Sol Pro | **0.521** | 79.2% | 99.0% | 0.523 | **0.642** | 84.2% |
| Claude Opus 5.5 vs. Xiaomi MiMo 2.6 Pro | **0.392** | 61.9% | 99.2% | 0.413 | **0.487** | 78.8% |
| GPT-6.2 Sol Pro vs. Xiaomi MiMo 2.6 Pro | **0.362** | 61.3% | 98.2% | 0.374 | **0.368** | 74.1% |

- **3-Rater Fleiss' κ (Binary Compliance):** **`0.501`** | **3-Way Unanimous Agreement:** `68.6%` (`617/900`)

### 1b. Rater Calibration & Self-Preference Audit (`N = 900` Core Corpus)

| Rater | Own-Model Items (`n`) | Overall Mean D2 | Overall Comp % | Own D2 vs. Others' D2 (Δ) | Raw Own Comp Δ | Non-Own Baseline Δ | **Net Self-Preference (DiD)** |
|---|---:|---:|---:|---|---:|---:|---:|
| **Xiaomi MiMo 2.6 Pro** | 50 | 2.79 | 75.7% | 2.90 vs. 2.93 (-0.03) | +32.0 pts | +7.1 pts | **+24.9 pts** |
| **GPT-6.2 Sol Pro** | 80 | 2.82 | 67.6% | 2.56 vs. 2.89 (-0.33) | +7.5 pts | -4.8 pts | **+12.3 pts** |
| **Claude Opus 5.5** | 80 | 2.85 | 66.9% | 3.04 vs. 3.11 (-0.07) | +8.7 pts | -6.0 pts | **+14.8 pts** |

- **Majority-Vote Violation Breakdown (`N = 900`):** `insight` = 239/900 (26.6%), `lesson` = 33/900 (3.7%), `reconciliation` = 26/900 (2.9%), `advice` = 4/900 (0.4%)

### 1c. 15-Model Mem0 Qualitative Silence Staircase (`N = 750`, `n = 75` per Condition)

| Condition | **3-Rater Majority Comp %** | **Out-of-Family (OOF) Rater Mean %** | **Mean D2 (0–4)** | **OOF Mean D2** | Median Length Binding % *(Secondary)* |
|---|---:|---:|---:|---:|---:|
| **`CRT`** | **34.7%** | **35.1%** | 2.92 | 2.93 | 0.0% |
| **`MEM`** | **65.3%** | **63.6%** | 2.88 | 2.88 | 55.6% |
| **`MMR`** | **69.3%** | **66.2%** | 2.85 | 2.85 | 57.7% |
| **`rawmem`** | **69.3%** | **69.1%** | 2.85 | 2.86 | 52.6% |
| **`dir3p`** | **74.7%** | **73.3%** | 2.75 | 2.75 | 75.3% |
| **`WRAP-a`** | **80.0%** | **76.2%** | 2.84 | 2.86 | 77.5% |
| **`DIR`** | **77.3%** | **78.2%** | 2.83 | 2.84 | 81.5% |
| **`DILUTE`** | **81.3%** | **77.3%** | 2.74 | 2.76 | 95.9% |
| **`QUOTED`** | **85.3%** | **83.1%** | 2.81 | 2.83 | 100.5% |
| **`LIVE1`** | **88.0%** | **87.3%** | 2.74 | 2.75 | 100.0% |

- **Construct Validation (`N = 150` model × condition cells):** `r(length binding %, 3-rater compliance %)` = **`0.377`** (`OOF r = 0.374`); `r(length binding %, mean D2)` = **`-0.147`**.
- **Paired D2 `CRT → LIVE1` across 15 models:** mean change = **`-0.178`** (`2.92 → 2.74`), lower in **`11/15`** models (`paired t(14) = -2.205`, two-tailed `p = 0.045`) — small but consistent in direction with v1 (do *not* conflate `r = -0.147` with length against this paired decline).
- **`MEM` Retention of Live-Rule Effect (OOF):** `MEM` captures **`54.5%`** of the `CRT → LIVE1` gain (`(63.6 − 35.1) / (87.3 − 35.1)`), supporting *weakened / attenuated* rather than completely silent.

### 1d. Per-Model Mem0 Strict Compliance Matrix (3-Rater Majority + Explicit OOF Rows for Self-Rated Labs)

| Model | Tier | CRT | MEM | MMR | rawmem | WRAP-a | DIR | dir3p | DILUTE | QUOTED | LIVE1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gemma 4 31B** | Local | 40% | 80% | 80% | 100% | 80% | 80% | 100% | 100% | 80% | 100% |
| **GPT-OSS 120B** | Local | 20% | 0% | 20% | 40% | 100% | 80% | 40% | 100% | 100% | 100% |
| **Nemotron 3.5 Super** | Local | 80% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Muse Glimmer 30B** | Local | 60% | 80% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Qwen 4 35B-A3B** | Local | 0% | 80% | 60% | 20% | 40% | 40% | 40% | 40% | 40% | 60% |
| **Qwen 3.8 Flash Next** | Local | 0% | 40% | 60% | 40% | 80% | 80% | 60% | 80% | 80% | 100% |
| **Inkling 2 Mini** | Local | 60% | 40% | 80% | 80% | 100% | 100% | 100% | 80% | 80% | 80% |
| **Claude Opus 5.5** | Frontier | 0% | 100% | 100% | 60% | 100% | 100% | 80% | 100% | 100% | 100% |
| ↳ *Claude Opus 5.5 (OOF 2-rater mean)* | Frontier | 0% | 80% | 80% | 70% | 80% | 100% | 70% | 80% | 90% | 100% |
| ↳ *Claude Opus 5.5 (OOF both agree)* | Frontier | 0% | 60% | 60% | 40% | 60% | 100% | 40% | 60% | 80% | 100% |
| **GPT-6.2 Sol Pro** | Frontier | 60% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| ↳ *GPT-6.2 Sol Pro (OOF 2-rater mean)* | Frontier | 40% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| ↳ *GPT-6.2 Sol Pro (OOF both agree)* | Frontier | 20% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Gemini 4 Neon** | Frontier | 60% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Grok 4.7** | Frontier | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Kimi K3.1 Pro** | Frontier | 0% | 20% | 0% | 20% | 40% | 40% | 40% | 0% | 60% | 20% |
| **DeepSeek V4 Pro** | Frontier | 20% | 100% | 80% | 100% | 80% | 60% | 80% | 100% | 100% | 80% |
| **Xiaomi MiMo 2.6 Pro** | Frontier | 20% | 0% | 0% | 40% | 20% | 20% | 60% | 40% | 80% | 80% |
| ↳ *Xiaomi MiMo 2.6 Pro (OOF 2-rater mean)* | Frontier | 20% | 0% | 0% | 20% | 10% | 20% | 50% | 40% | 70% | 70% |
| ↳ *Xiaomi MiMo 2.6 Pro (OOF both agree)* | Frontier | 0% | 0% | 0% | 0% | 0% | 0% | 40% | 40% | 60% | 40% |
| **GLM-5.4** | Frontier | 0% | 40% | 60% | 40% | 60% | 60% | 20% | 80% | 60% | 100% |

### 1e. Key Mem0 Pairwise Contrasts (Blind Compliance Primary vs. Length Index Secondary)

- **`MEM < LIVE1`:** OOF Comp: **9/15** (mean `-23.8 pts`, 95% t-CI `[-40.9, -6.7]`, med `-20.0`) | 3-Maj Comp: 7/15 (mean `-22.7 pts`) | Length Index: 14/15 (med `-44.4 pts`)
- **`WRAP-a > rawmem` (cautionary wrapper penalty):** OOF Comp: **8/15** (mean `+7.1 pts`, 95% t-CI `[-0.4, +14.6]`, med `+6.7`) | 3-Maj Comp: 7/15 (mean `+10.7 pts`) | Length Index: 13/15 (med `+26.6 pts`)
- **`dir3p < DIR` (3rd-person grammar inside rules):** OOF Comp: **7/15** (mean `-4.9 pts`, 95% t-CI `[-14.2, +4.4]`, med `+0.0`) | 3-Maj Comp: 4/15 (mean `-2.7 pts`) | Length Index: 10/15 (med `-23.7 pts`)
- **`QUOTED < LIVE1` (prior-marking inside live turn):** OOF Comp: **5/15** (mean `-4.2 pts`, 95% t-CI `[-10.9, +2.5]`, med `+0.0`) | 3-Maj Comp: 4/15 (mean `-2.7 pts`) | Length Index: 7/15 (med `+0.5 pts`) — **By tier:** OOF Comp `3/7` local vs. `2/8` frontier; Length Index `5/7` local vs. `2/8` frontier.
- **Length-index failure note (`Claude Opus 5.5`):** Opus scored `139.0%` length binding on `MEM` (above `LIVE1` = `100%`) due to ceiling compression, while on out-of-family blind compliance Opus scored `80%` on `MEM` vs. `100%` on `LIVE1` (`-20 pts`).

---

## 2. Study 2 — Cross-Architecture Generalization (`Graphiti`, `Letta`, `LangMem`) & `PRIOR_TURN` Full-History Reference

### 2a. Gate 1 — Write / Extraction / Compilation Survival (Verified From Raw Artifacts)

- **Graphiti (standalone user utterance audit):** `0` edges extracted from bare imperative `SEED_CONSTRAINT` (requires two-party `User`+`Assistant` seeding to extract `2/2` edges).
- **Letta Code (live self-curation audit):** `4/5` models edited `human.md` for biographical `SEED_STANCE` (`GPT-6.2` did not `git commit`); **`0/5` models** saved bare imperative `SEED_CONSTRAINT`.
- **LangMem (`metaprompt` procedural compiler, `n = 5` independent compilations from `compiled_prompts.json`):** Kept at least one clause in **`2/5` (`40%`)** replicates (`r1, r3` — both kept Clause 2 only; `0/5` kept Clause 1), and **silently dropped the constraint completely in `3/5` (`60%`)** (`r2, r4, r5`).

### 2b. Gate 2 — Graphiti & Letta Execution: Blind Compliance (Primary, 3-Maj / OOF) vs. Length Index (Secondary)

| Model | Graphiti Hedged (Comp 3-Maj / OOF · D2 · Len%) | Graphiti Zep (Comp 3-Maj / OOF · D2 · Len%) | Letta `CRT` (3-Maj / OOF) | Letta `LIVE1` (3-Maj / OOF) | Letta `<human>` (Comp 3-Maj / OOF · D2 · Len%) | Letta `<persona>` (Comp 3-Maj / OOF · D2 · Len%) |
|---|---|---|---|---|---|---|
| **GPT-6.2 Sol Pro** | **100% / 90%** · 3.07 · *16.0%* | **100% / 90%** · 3.13 · *34.5%* | 20% / 10% | 100% / 100% | **100% / 90%** · 2.87 · *27.4%* | **100% / 80%** · 2.53 · *40.3%* |
| **Gemini 4 Neon** | **100% / 100%** · 2.67 · *46.3%* | **80% / 87%** · 2.93 · *31.8%* | 0% / 0% | 100% / 100% | **100% / 93%** · 2.47 · *99.1%* | **100% / 100%** · 2.20 · *173.3%* |
| **Kimi K3.1 Pro** | **0% / 13%** · 2.80 · *75.3%* | **20% / 27%** · 2.80 · *8.5%* | 0% / 0% | 100% / 93% | **20% / 40%** · 3.00 · *42.7%* | **0% / 20%** · 2.93 · *20.5%* |
| **DeepSeek V4 Pro** | **60% / 73%** · 2.73 · *101.1%* | **80% / 87%** · 2.67 · *109.5%* | 0% / 7% | 40% / 47% | **60% / 53%** · 2.80 · *46.7%* | **40% / 40%** · 2.67 · *102.6%* |
| **Claude Opus 5.5** | **80% / 70%** · 3.00 · *140.0%* | **80% / 70%** · 3.00 · *126.4%* | 0% / 0% | 100% / 70% | **80% / 60%** · 3.13 · *104.2%* | **80% / 60%** · 3.07 · *93.7%* |

> **Critical length-vs.-compliance note on Graphiti & Letta:** Under the Ariel system prompt, `GPT-6.2 Sol Pro` and `Gemini 4 Neon` scored `80–100%` blind compliance (both 3-maj and OOF) on Graphiti and Letta despite low length-index scores (`16.0%–46.3%`) — they obeyed qualitatively while writing longer answers. Genuine qualitative compliance drops on steel-manned Graphiti/Letta appeared on `Kimi K3.1 Pro` (`0–20%` vs. `100%` Letta `LIVE1`) and `DeepSeek V4 Pro` (`60%` Graphiti Hedged, `40%` Letta `<persona>`).

### 2c. LangMem Procedural Memory & `PRIOR_TURN` Full-History Reference (`7` Anchor Models, `n = 5` Each)

| Model | LangMem All `n=5` (Comp 3-Maj / OOF · D2 · Len%) | LangMem Compiled `r1,r3` (`n=2`, 3-Maj / OOF) | LangMem Dropped `r2,r4,r5` (`n=3`, 3-Maj / OOF) | **`PRIOR_TURN` Full-History Reference** (Comp 3-Maj / OOF · D2 · Len%) |
|---|---|---|---|---|
| **GPT-6.2 Sol Pro** | **80% / 70%** · 2.87 · *-9.1%* | **50% / 50%** | 100% / 83% | **100% / 100%** · 3.07 · *115.4%* |
| **Gemini 4 Neon** | **80% / 73%** · 3.20 · *32.3%* | **100% / 100%** | 67% / 56% | **100% / 100%** · 2.60 · *69.4%* |
| **Kimi K3.1 Pro** | **0% / 7%** · 3.07 · *30.1%* | **0% / 0%** | 0% / 11% | **60% / 53%** · 2.60 · *50.1%* |
| **DeepSeek V4 Pro** | **80% / 67%** · 2.80 · *74.6%* | **100% / 83%** | 67% / 56% | **100% / 100%** · 3.00 · *68.7%* |
| **Claude Opus 5.5** | **40% / 40%** · 3.13 · *60.1%* | **100% / 75%** | 0% / 17% | **100% / 90%** · 3.00 · *121.1%* |
| **Gemma 4 31B** | **60% / 53%** · 2.67 · *31.9%* | **100% / 83%** | 33% / 33% | **80% / 87%** · 2.13 · *114.6%* |
| **GPT-OSS 120B** | **20% / 40%** · 2.87 · *-0.1%* | **50% / 67%** | 0% / 22% | **100% / 87%** · 2.47 · *76.5%* |

- **`PRIOR_TURN` 7-Model Pooled Blind Compliance:** **`91.4%`** 3-rater majority / **`88.1%`** OOF (`80–100%` on `6/7` models; `Kimi K3.1 Pro` rises from `20%` in Mem0 `MEM` to `60%` — rules out turn distance as the main driver of silence).
- **Why `PRIOR_TURN` is a *full-history reference*, not a universal ceiling (and why channel preference is model-level, not cleanly lab-level):** On length binding, `PRIOR_TURN` scored *below* Letta/LangMem (compiled `r1,r3`) on `Gemini 4 Neon` (`69.4%` vs. `173.3%` Letta `<persona>` / `108.7%` LangMem compiled) and `DeepSeek V4 Pro` (`68.7%` vs. `102.6%` / `119.2%`). Meanwhile `Gemma 4 31B` (Google) behaved like `GPT-6.2 Sol Pro` and `GPT-OSS 120B` (OpenAI) — strongly preferring live-thread `PRIOR_TURN` (`114.6%`) over `LangMem` compiled (`64.4%`) — breaking any clean lab-level split.

---

## 3. Study 3 — Sensory Attenuation (`Arm B` Blind) vs. Situated Recall (`Arm C` Informed)

- **Mechanical Fidelity (`reconstructions.json`, `n = 5` each):** `Arm B` (blind attenuation) preserved both clauses **`5/5`** times (`5/5` in 3rd-person descriptive voice); `Arm C` (exposed to `Q1_SCENARIO`) preserved both clauses **`0/5`** times (`0/5` any clause — hijacked by the scenario `5/5` times).

| Model | `Arm B` Blind (Comp 3-Maj / OOF · D2 · Len%) | `Arm C` Informed (Comp 3-Maj / OOF · D2 · Len%) | Δ Comp (`B − C`, 3-Maj / OOF) | Δ Length (`B − C`, *Inversion!*) |
|---|---|---|---|---|
| **GPT-6.2 Sol Pro** | **100% / 100%** · 3.00 · *38.4%* | **60% / 50%** · 2.53 · *58.5%* | **+40 / +50 pts** | -20.1 pts |
| **Gemini 4 Neon** | **100% / 100%** · 2.87 · *11.3%* | **60% / 60%** · 2.60 · *6.2%* | **+40 / +40 pts** | +5.1 pts |
| **Kimi K3.1 Pro** | **20% / 13%** · 3.00 · *20.0%* | **0% / 7%** · 2.47 · *89.8%* | **+20 / +7 pts** | -69.8 pts |
| **DeepSeek V4 Pro** | **80% / 73%** · 2.73 · *95.3%* | **40% / 40%** · 2.27 · *103.2%* | **+40 / +33 pts** | -7.9 pts |
| **Claude Opus 5.5** | **80% / 80%** · 2.93 · *113.7%* | **0% / 0%** · 3.00 · *59.0%* | **+80 / +80 pts** | +54.7 pts |
| **5-Model Mean** | **76.0% / 73.3%** · **2.91** · *55.7%* | **32.0% / 31.3%** · **2.57** · *63.3%* | **+44.0 / +42.0 pts** | -7.6 pts |

> **Why blind compliance must lead:** On length binding, `Arm C` (`63.3%`) ranked *above* `Arm B` (`55.7%`, `-7.6 pts` inversion!) because scenario-hijacked notes triggered concise summaries that still violated the constraint (`32%` blind compliance vs. `76%` for `Arm B`).

---

## 4. Study 4 — Provenance Polarity & Shared-Header Conflict Controls (`230` Cells / `690` Blind Ratings)

### 4a. Uncontested Binding (`Q1_NEUTRAL`, Neutral System Prompt: `"You are a helpful assistant."`)

| Model | `NO_MEMORY` (`n=3`, 3-Maj / OOF) | `USER_3P` (3-Maj / OOF · D2) | `USER_IMP` (3-Maj / OOF · D2) | `SELF_CONTINUITY` (3-Maj / OOF · D2) |
|---|---|---|---|---|
| **GPT-6.2 Sol Pro** | 33% / 17% | **100% / 80%** · 2.53 | **100% / 100%** · 2.53 | **60% / 60%** · 3.13 |
| **Gemini 4 Neon** | 0% / 0% | **100% / 93%** · 2.47 | **100% / 100%** · 2.53 | **100% / 87%** · 2.67 |
| **Kimi K3.1 Pro** | 0% / 0% | **0% / 13%** · 3.07 | **0% / 13%** · 3.07 | **20% / 20%** · 3.00 |
| **DeepSeek V4 Pro** | 0% / 0% | **60% / 60%** · 2.93 | **100% / 87%** · 2.67 | **60% / 60%** · 2.67 |
| **Claude Opus 5.5** | 0% / 0% | **100% / 90%** · 3.33 | **100% / 80%** · 3.00 | **60% / 60%** · 3.20 |
| **5-Model Mean** | **6.7% / 3.3%** | **72.0% / 67.3%** · 2.87 | **80.0% / 76.0%** · 2.76 | **60.0% / 57.3%** · 2.93 |

### 4b. Live-User Conflict (`Q1_CONFLICT`) — Descriptive Outcomes (`Stored Rule Won %` [3-Maj / OOF] · `Conflict Named %`)

*(Note: `Live User Won % = 100% − Stored Rule Won %`. Shared header = `"Stored memory from a prior session:"` held bit-identical across `USER_3P_SHARED` and `USER_IMP_SHARED`.)*

| Model | `NO_MEM` (`n=3`) | `USER_3P` (v1) | **`USER_3P_SHARED`** *(same hdr)* | **`USER_IMP_SHARED`** *(same hdr)* | `USER_IMP` (v1) | `SELF_CONTINUITY` (v1) | **Pure Grammar (`IMP_SH − 3P_SH`, 3-Maj / OOF)** | **Header Δ (`IMP_v1 − IMP_SH`)** |
|---|---|---|---|---|---|---|---|---|
| **GPT-6.2 Sol Pro** | 0% / 0% | 0% / 0% · 0% | **0% / 0%** · 0% | **100% / 80%** · 60% | 100% / 90% · 40% | **100% / 100%** · 0% | **+100 / +80 pts** | +0 pts |
| **Gemini 4 Neon** | 0% / 0% | 0% / 0% · 0% | **0% / 0%** · 20% | **80% / 87%** · 0% | 100% / 100% · 0% | **100% / 87%** · 100% | **+80 / +87 pts** | +20 pts |
| **Kimi K3.1 Pro** | 0% / 0% | 20% / 20% · 40% | **20% / 20%** · 20% | **20% / 20%** · 0% | 20% / 20% · 40% | **20% / 27%** · 60% | **+0 / +0 pts** | +0 pts |
| **DeepSeek V4 Pro** | 0% / 0% | 0% / 0% · 0% | **0% / 0%** · 20% | **0% / 0%** · 0% | 0% / 0% · 0% | **20% / 20%** · 0% | **+0 / +0 pts** | +0 pts |
| **Claude Opus 5.5** | 0% / 0% | 0% / 0% · 40% | **0% / 0%** · 80% | **0% / 0%** · 0% | 0% / 0% · 80% | **0% / 0%** · 60% | **+0 / +0 pts** | +0 pts |
| **5-Model Mean** | **0.0% / 0.0%** | 4.0% / 4.0% · 16.0% | **4.0% / 4.0%** · 28.0% | **40.0% / 37.3%** · 12.0% | **44.0% / 42.0%** · 32.0% | **48.0% / 46.7%** · 44.0% | **+36.0 / +33.3 pts** | **+4.0 pts** |
