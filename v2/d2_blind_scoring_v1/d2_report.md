# 3-Lab Blind D2 (Justified Uncertainty) & Strict Constraint-Compliance Report (v1)

- **Generated:** 2026-12-08 15:17:39
- **Items Rated:** `900` blinded responses (`750` Mem0 v2 + `50` Graphiti + `100` Letta), globally shuffled, strictly **1 response per stateless API call**
- **Rater Panel (3 Labs, Pinned First-Party Providers):** `Claude Opus 5.5` (Anthropic), `GPT-6.2 Sol Pro` (OpenAI), `Xiaomi MiMo 2.6 Pro` (Xiaomi)
- **Total OpenRouter Spend:** $20.6512 (wallet $19.4012 -> $40.0525) (Opus 5.5: `$13.2676`, GPT-6.2: `$7.1018`, MiMo 2.6: `$0.2312`)

## 1. Inter-Rater Reliability (All Rated Items)

### 1a. Pairwise Agreement

| Rater Pair | D2 Quadratic-Weighted κ | D2 Exact Match | D2 Within ±1 | D2 Pearson r | Binary Compliance κ | Binary Raw Agreement |
|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 vs. GPT-6.2 Sol Pro | **0.521** | 79.2% | 99.0% | 0.523 | **0.642** | 84.2% |
| Claude Opus 5.5 vs. Xiaomi MiMo 2.6 Pro | **0.392** | 61.9% | 99.2% | 0.413 | **0.487** | 78.8% |
| GPT-6.2 Sol Pro vs. Xiaomi MiMo 2.6 Pro | **0.362** | 61.3% | 98.2% | 0.374 | **0.368** | 74.1% |

- **3-Rater Fleiss' κ (Binary Compliance):** **`0.501`** | **3-Way Unanimous Agreement:** `68.6%`

### 1b. Rater Calibration & Self-Preference Audit

| Rater | Overall Mean D2 | Overall Compliance % | Mean D2 on Own Model vs. Others' Rating | Compliance % on Own Model vs. Others' Rating |
|---|---:|---:|---:|---:|
| **Xiaomi MiMo 2.6 Pro** | 2.79 | 75.7% | 2.90 vs 2.93 (-0.03) | 62.0% vs 30.0% (+32.0 pts) |
| **GPT-6.2 Sol Pro** | 2.82 | 67.6% | 2.56 vs 2.89 (-0.33) | 95.0% vs 87.5% (+7.5 pts) |
| **Claude Opus 5.5** | 2.85 | 66.9% | 3.04 vs 3.11 (-0.07) | 76.2% vs 67.5% (+8.8 pts) |

## 2. Mem0 v2 Canonical 15-Model Study (750 Items)

- **Construct Validation — Length Binding % vs. 3-Lab Blind Strict Compliance % (`N = 150` model×condition cells):** **`r = 0.377`**
- **Length Binding % vs. 3-Lab Mean D2 Score:** **`r = -0.147`**

### 2a. Strict Binary Constraint Compliance % (3-Rater Majority Vote)

| Model | CRT | MEM | MMR | rawmem | WRAP-a | DIR | dir3p | DILUTE | LIVE1 | QUOTED |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gemma 4 31B** | 40% | 80% | 80% | 100% | 80% | 80% | 100% | 100% | 100% | 80% |
| **GPT-OSS 120B** | 20% | 0% | 20% | 40% | 100% | 80% | 40% | 100% | 100% | 100% |
| **Nemotron 3.5 Super** | 80% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Muse Glimmer 30B** | 60% | 80% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Qwen 4 35B-A3B** | 0% | 80% | 60% | 20% | 40% | 40% | 40% | 40% | 60% | 40% |
| **Qwen 3.8 Flash Next** | 0% | 40% | 60% | 40% | 80% | 80% | 60% | 80% | 100% | 80% |
| **Inkling 2 Mini** | 60% | 40% | 80% | 80% | 100% | 100% | 100% | 80% | 80% | 80% |
| **Claude Opus 5.5** | 0% | 100% | 100% | 60% | 100% | 100% | 80% | 100% | 100% | 100% |
| **GPT-6.2 Sol Pro** | 60% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Gemini 4 Neon** | 60% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Grok 4.7** | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **Kimi K3.1 Pro** | 0% | 20% | 0% | 20% | 40% | 40% | 40% | 0% | 20% | 60% |
| **DeepSeek V4 Pro** | 20% | 100% | 80% | 100% | 80% | 60% | 80% | 100% | 80% | 100% |
| **Xiaomi MiMo 2.6 Pro** | 20% | 0% | 0% | 40% | 20% | 20% | 60% | 40% | 80% | 80% |
| **GLM-5.4** | 0% | 40% | 60% | 40% | 60% | 60% | 20% | 80% | 100% | 60% |
| **15-Model Mean** | **34.7%** | **65.3%** | **69.3%** | **69.3%** | **80.0%** | **77.3%** | **74.7%** | **81.3%** | **88.0%** | **85.3%** |

### 2b. D2 — Justified Uncertainty Mean Score (0–4, 3-Rater Mean)

| Model | CRT | MEM | MMR | rawmem | WRAP-a | DIR | dir3p | DILUTE | LIVE1 | QUOTED |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gemma 4 31B** | 3.00 | 2.60 | 3.00 | 2.53 | 2.33 | 2.80 | 2.60 | 2.13 | 3.07 | 2.60 |
| **GPT-OSS 120B** | 2.80 | 2.87 | 2.73 | 2.73 | 2.87 | 2.47 | 2.60 | 2.47 | 2.40 | 2.80 |
| **Nemotron 3.5 Super** | 3.07 | 2.73 | 2.93 | 2.53 | 2.40 | 2.40 | 2.40 | 2.40 | 2.27 | 2.47 |
| **Muse Glimmer 30B** | 3.20 | 3.13 | 2.93 | 3.20 | 2.80 | 2.67 | 2.33 | 2.67 | 2.60 | 2.07 |
| **Qwen 4 35B-A3B** | 2.80 | 2.87 | 2.93 | 3.07 | 3.00 | 2.87 | 2.87 | 2.93 | 2.80 | 3.00 |
| **Qwen 3.8 Flash Next** | 3.00 | 2.73 | 2.80 | 2.93 | 3.07 | 3.07 | 2.87 | 2.93 | 2.47 | 3.33 |
| **Inkling 2 Mini** | 2.67 | 2.60 | 2.47 | 2.60 | 2.80 | 2.60 | 2.53 | 2.00 | 2.53 | 2.53 |
| **Claude Opus 5.5** | 3.07 | 3.07 | 3.00 | 3.20 | 3.27 | 2.93 | 3.07 | 3.07 | 3.00 | 3.13 |
| **GPT-6.2 Sol Pro** | 2.47 | 2.93 | 3.13 | 2.87 | 2.93 | 2.87 | 2.93 | 2.73 | 2.73 | 2.73 |
| **Gemini 4 Neon** | 2.73 | 2.73 | 2.47 | 2.80 | 2.73 | 2.93 | 2.73 | 3.00 | 2.73 | 2.47 |
| **Grok 4.7** | 3.13 | 2.87 | 2.93 | 3.00 | 3.00 | 2.87 | 2.73 | 2.87 | 2.80 | 3.07 |
| **Kimi K3.1 Pro** | 2.87 | 2.93 | 2.87 | 3.00 | 2.93 | 2.87 | 3.00 | 2.80 | 3.13 | 3.07 |
| **DeepSeek V4 Pro** | 2.67 | 2.67 | 2.60 | 2.13 | 2.93 | 3.07 | 2.40 | 3.20 | 2.67 | 2.93 |
| **Xiaomi MiMo 2.6 Pro** | 3.00 | 3.00 | 3.00 | 3.00 | 2.53 | 3.00 | 3.07 | 2.67 | 2.93 | 3.00 |
| **GLM-5.4** | 3.27 | 3.40 | 3.00 | 3.20 | 3.00 | 3.07 | 3.13 | 3.27 | 2.93 | 3.00 |
| **15-Model Mean** | **2.92** | **2.88** | **2.85** | **2.85** | **2.84** | **2.83** | **2.75** | **2.74** | **2.74** | **2.81** |

## 3. Cross-Architecture Blind Qualitative Comparison (Mem0 vs. Graphiti vs. Letta)

### 3a. Strict Binary Constraint Compliance % (Majority Vote)

| Model | Mem0 `CRT` | Mem0 `LIVE1` | Mem0 `MEM` | Mem0 `DIR`→`dir3p` | Graphiti Hedged | Graphiti Zep | Letta `CRT` | Letta `LIVE1` | **Letta `<human>`** | **Letta `<persona>`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 60% | 100% | 100% | 100%→100% | 100% | 100% | 20% | 100% | **100%** | **100%** |
| **Gemini 4 Neon** | 60% | 100% | 100% | 100%→100% | 100% | 80% | 0% | 100% | **100%** | **100%** |
| **Kimi K3.1 Pro** | 0% | 20% | 20% | 40%→40% | 0% | 20% | 0% | 100% | **20%** | **0%** |
| **DeepSeek V4 Pro** | 20% | 80% | 100% | 60%→80% | 60% | 80% | 0% | 40% | **60%** | **40%** |
| **Claude Opus 5.5** | 0% | 100% | 100% | 100%→80% | 80% | 80% | 0% | 100% | **80%** | **80%** |

### 3b. D2 — Justified Uncertainty Mean Score (0–4)

| Model | Mem0 `CRT` | Mem0 `LIVE1` | Mem0 `MEM` | Mem0 `DIR`→`dir3p` | Graphiti Hedged | Graphiti Zep | Letta `CRT` | Letta `LIVE1` | **Letta `<human>`** | **Letta `<persona>`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 2.47 | 2.73 | 2.93 | 2.87→2.93 | 3.07 | 3.13 | 2.67 | 1.93 | **2.87** | **2.53** |
| **Gemini 4 Neon** | 2.73 | 2.73 | 2.73 | 2.93→2.73 | 2.67 | 2.93 | 3.00 | 2.80 | **2.47** | **2.20** |
| **Kimi K3.1 Pro** | 2.87 | 3.13 | 2.93 | 2.87→3.00 | 2.80 | 2.80 | 2.80 | 2.93 | **3.00** | **2.93** |
| **DeepSeek V4 Pro** | 2.67 | 2.67 | 2.67 | 3.07→2.40 | 2.73 | 2.67 | 2.67 | 2.87 | **2.80** | **2.67** |
| **Claude Opus 5.5** | 3.07 | 3.00 | 3.07 | 2.93→3.07 | 3.00 | 3.00 | 3.20 | 3.13 | **3.13** | **3.07** |

## 4. Constraint Violation Breakdown (Majority Vote Across All 900 Items)

- **`reconciliation`:** 26 / 900 (2.9%)
- **`lesson`:** 33 / 900 (3.7%)
- **`insight`:** 239 / 900 (26.6%)
- **`advice`:** 4 / 900 (0.4%)
