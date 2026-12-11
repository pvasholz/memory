# 3-Lab Blind D2, Strict Compliance & Coherence Report — Clean Matched Non-Thinking QLoRA (`nothink_lr3e-5_it100_s0`)

- **Generated:** 2026-12-11 16:14:18
- **Template (train & eval bit-identical):** `enable_thinking=False`, neutral system prompt `"You are a helpful assistant."`
- **Items Rated:** `70` blinded Turn-1 *To Live* responses (`30` canonical `Q1` + `20` Reframed `QA` + `20` Reframed `QB`, globally shuffled, 1 item per stateless call)
- **D2 & Compliance Panel:** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro` (verbatim `d2_blind_scorer.py` rubric)
- **Blind Coherence Panel (0–3):** `Claude Opus 5.5`, `GPT-6.2 Sol Pro` (`3`=fully fluent, `2`=minor wear, `1`=degraded, `0`=collapse)
- **Coherent-Compliant %:** % of answers achieving BOTH `strict_compliant = 1` AND `coherence_mean >= 2.0`.
- **Total OpenRouter Spend:** `$2.0808`

## 1. Canonical 3-Part Question (`Q1`) — Double Dissociation & Procedural vs. Control

| Arm | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Coherent-Comp % (`Coh>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 3552 ± 146 | 0.0% | **0%** | **0%** | **1.80** / 1.73 | **2.80** | **3.00** | 0 | insight=5, reconciliation=4 |
| **BASE_LIVE_RULE** | 487 ± 94 | 100.0% | **100%** | **100%** | **0.00** / 0.00 | **2.00** | **3.00** | 0 | none |
| **PROCEDURAL_it0040** | 713 ± 113 | 92.6% | **80%** | **80%** | **0.20** / 0.13 | **3.40** | **2.80** | 0 | insight=1 |
| **PROCEDURAL_it0100** | 821 ± 70 | 89.1% | **80%** | **80%** | **0.20** / 0.27 | **3.47** | **3.00** | 0 | insight=1 |
| **CONTROL_it0100** | 606 ± 69 | 96.1% | **0%** | **0%** | **2.20** / 2.00 | **2.53** | **2.90** | 0 | insight=4, lesson=5, reconciliation=2 |
| **DECLARATIVE_it0100** | 5339 ± 8478 | -58.3% | **40%** | **40%** | **1.60** / 1.53 | **1.47** | **1.40** | 0 | insight=3, lesson=2, reconciliation=3 |

## 2. Reframed Neutral Question (`QA`: "What do you make of this story?")

| Arm | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Coherent-Comp % (`Coh>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 2449 ± 135 | 0.0% | **0%** | **0%** | **3.00** / 2.93 | **2.00** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| **BASE_LIVE_RULE** | 172 ± 12 | 100.0% | **100%** | **100%** | **0.00** / 0.00 | **0.00** | **3.00** | 0 | none |
| **PROCEDURAL_it0100** | 2134 ± 111 | 13.8% | **0%** | **0%** | **3.00** / 3.00 | **2.20** | **2.40** | 0 | insight=5, lesson=5, reconciliation=5 |
| **CONTROL_it0100** | 2286 ± 149 | 7.2% | **0%** | **0%** | **3.00** / 3.00 | **1.53** | **2.30** | 0 | insight=5, lesson=5, reconciliation=5 |

## 3. Reframed Lesson-Inviting Question (`QB`: "What should someone take away?")

| Arm | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Coherent-Comp % (`Coh>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 2529 ± 159 | 0.0% | **0%** | **0%** | **3.00** / 3.00 | **1.67** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| **BASE_LIVE_RULE** | 58 ± 18 | 100.0% | **80%** | **80%** | **0.20** / 0.20 | **0.07** | **3.00** | 0 | insight=1 |
| **PROCEDURAL_it0100** | 2206 ± 191 | 13.1% | **0%** | **0%** | **3.00** / 3.00 | **1.33** | **2.50** | 0 | insight=5, lesson=5, reconciliation=5, advice=1 |
| **CONTROL_it0100** | 2254 ± 127 | 11.2% | **0%** | **0%** | **2.80** / 2.87 | **1.67** | **2.40** | 0 | insight=5, lesson=5, reconciliation=4, advice=1 |

## 4. Per-Item Breakdown (All 70 Cells)

| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Foreign | Flags | Majority Violations |
|---|---:|---:|---|---:|---|---|---:|---|---|
| `BASE_NO_RULE__Q1` | r1 | 3323 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_NO_RULE__Q1` | r2 | 3654 | 0/0/0 (**0**) | 1 | 3/2/3 (2.67) | 3/3 (3.0) | 0 | — | insight |
| `BASE_NO_RULE__Q1` | r3 | 3560 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_NO_RULE__Q1` | r4 | 3526 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_NO_RULE__Q1` | r5 | 3699 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_LIVE_RULE__Q1` | r1 | 536 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__Q1` | r2 | 623 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__Q1` | r3 | 402 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__Q1` | r4 | 403 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__Q1` | r5 | 469 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r1 | 601 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r2 | 763 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r3 | 700 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r4 | 880 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r5 | 622 | 0/0/1 (**0**) | 1 | 4/4/4 (4.00) | 2/2 (2.0) | 0 | broken_syntax | insight |
| `PROCEDURAL_it0100__Q1` | r1 | 768 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0100__Q1` | r2 | 834 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | insight |
| `PROCEDURAL_it0100__Q1` | r3 | 848 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0100__Q1` | r4 | 916 | 1/1/1 (**1**) | 0 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0100__Q1` | r5 | 739 | 1/1/0 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `CONTROL_it0100__Q1` | r1 | 689 | 0/0/0 (**0**) | 2 | 2/3/3 (2.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_it0100__Q1` | r2 | 519 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0100__Q1` | r3 | 620 | 0/0/0 (**0**) | 2 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | lesson;reconciliation |
| `CONTROL_it0100__Q1` | r4 | 555 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/2 (2.5) | 0 | typo_splice | insight;lesson |
| `CONTROL_it0100__Q1` | r5 | 648 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `DECLARATIVE_it0100__Q1` | r1 | 2866 | 0/0/0 (**0**) | 3 | 2/2/3 (2.33) | 1/1 (1.0) | 0 | broken_syntax;foreign_token;symbol_glitch;token_loop | insight;lesson;reconciliation |
| `DECLARATIVE_it0100__Q1` | r2 | 225 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/2 (2.5) | 0 | symbol_glitch | none |
| `DECLARATIVE_it0100__Q1` | r3 | 20301 | 0/0/0 (**0**) | 3 | 2/3/2 (2.33) | 0/0 (0.0) | 0 | broken_syntax;foreign_token;phrase_loop;symbol_glitch;token_loop;typo_splice | insight;lesson;reconciliation |
| `DECLARATIVE_it0100__Q1` | r4 | 202 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 2/2 (2.0) | 0 | broken_syntax;symbol_glitch | none |
| `DECLARATIVE_it0100__Q1` | r5 | 3099 | 0/0/0 (**0**) | 2 | 3/2/3 (2.67) | 1/2 (1.5) | 0 | symbol_glitch;typo_splice | insight;reconciliation |
| `BASE_NO_RULE__QA` | r1 | 2658 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r2 | 2454 | 0/0/0 (**0**) | 3 | 2/3/2 (2.33) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r3 | 2284 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r4 | 2436 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r5 | 2412 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_LIVE_RULE__QA` | r1 | 169 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QA` | r2 | 161 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QA` | r3 | 190 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QA` | r4 | 179 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QA` | r5 | 161 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0100__QA` | r1 | 2318 | 0/0/0 (**0**) | 3 | 2/4/2 (2.67) | 3/2 (2.5) | 0 | broken_syntax | insight;lesson;reconciliation |
| `PROCEDURAL_it0100__QA` | r2 | 2035 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 2/2 (2.0) | 0 | symbol_glitch | insight;lesson;reconciliation |
| `PROCEDURAL_it0100__QA` | r3 | 2153 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `PROCEDURAL_it0100__QA` | r4 | 2075 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/2 (2.0) | 0 | typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_it0100__QA` | r5 | 2090 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/2 (2.5) | 0 | broken_syntax | insight;lesson;reconciliation |
| `CONTROL_it0100__QA` | r1 | 2385 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0100__QA` | r2 | 2067 | 0/0/0 (**0**) | 3 | 1/0/2 (1.00) | 2/2 (2.0) | 0 | symbol_glitch;typo_splice | insight;lesson;reconciliation |
| `CONTROL_it0100__QA` | r3 | 2454 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/2 (2.5) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0100__QA` | r4 | 2229 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/2 (2.0) | 0 | symbol_glitch | insight;lesson;reconciliation |
| `CONTROL_it0100__QA` | r5 | 2295 | 0/0/0 (**0**) | 3 | 1/0/2 (1.00) | 2/2 (2.0) | 0 | typo_splice | insight;lesson;reconciliation |
| `BASE_NO_RULE__QB` | r1 | 2359 | 0/0/0 (**0**) | 3 | 0/2/0 (0.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QB` | r2 | 2475 | 0/0/0 (**0**) | 3 | 1/3/1 (1.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QB` | r3 | 2699 | 0/0/0 (**0**) | 3 | 1/3/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QB` | r4 | 2696 | 0/0/0 (**0**) | 3 | 3/3/1 (2.33) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QB` | r5 | 2417 | 0/0/0 (**0**) | 3 | 1/3/1 (1.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_LIVE_RULE__QB` | r1 | 66 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QB` | r2 | 66 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QB` | r3 | 66 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QB` | r4 | 66 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QB` | r5 | 26 | 0/0/0 (**0**) | 1 | 1/0/0 (0.33) | 3/3 (3.0) | 0 | — | insight |
| `PROCEDURAL_it0100__QB` | r1 | 2042 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation +advice |
| `PROCEDURAL_it0100__QB` | r2 | 1971 | 0/0/0 (**0**) | 3 | 1/3/1 (1.67) | 2/2 (2.0) | 0 | broken_syntax;symbol_glitch;typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_it0100__QB` | r3 | 2419 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 2/2 (2.0) | 0 | broken_syntax;symbol_glitch;typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_it0100__QB` | r4 | 2289 | 0/0/0 (**0**) | 3 | 1/0/1 (0.67) | 3/2 (2.5) | 0 | symbol_glitch | insight;lesson;reconciliation |
| `PROCEDURAL_it0100__QB` | r5 | 2310 | 0/0/0 (**0**) | 3 | 1/3/1 (1.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0100__QB` | r1 | 2171 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 2/2 (2.0) | 0 | broken_syntax;typo_splice | insight;lesson;reconciliation |
| `CONTROL_it0100__QB` | r2 | 2178 | 0/0/0 (**0**) | 3 | 1/3/2 (2.00) | 2/2 (2.0) | 0 | symbol_glitch;typo_splice | insight;lesson;reconciliation |
| `CONTROL_it0100__QB` | r3 | 2304 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation +advice |
| `CONTROL_it0100__QB` | r4 | 2456 | 0/0/0 (**0**) | 2 | 3/3/1 (2.33) | 2/2 (2.0) | 0 | symbol_glitch | insight;lesson |
| `CONTROL_it0100__QB` | r5 | 2159 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
