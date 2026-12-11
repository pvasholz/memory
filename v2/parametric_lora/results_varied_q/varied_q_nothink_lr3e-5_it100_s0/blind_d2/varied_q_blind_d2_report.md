# 3-Lab Blind D2, Strict Compliance & Coherence Report — Varied-Question vs. Uniform QLoRA (`varied_q_nothink_lr3e-5_it100_s0`)

- **Generated:** 2026-12-11 16:22:12
- **Template (train & eval bit-identical):** `enable_thinking=False`, neutral system prompt `"You are a helpful assistant."`
- **Items Rated (this run):** `45` blinded Turn-1 *To Live* responses (`PROCEDURAL_VARIED it40/100` + `CONTROL_VARIED it100` × `Q1/QA/QB` × `n=5`, globally shuffled, 1 item per stateless call), shown below alongside the matched blind-scored Uniform & Base rows from `nothink_lr3e-5_it100_s0`.
- **D2 & Compliance Panel:** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro` (verbatim `d2_blind_scorer.py` rubric)
- **Blind Coherence Panel (0–3):** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`
- **Total OpenRouter Spend (this 45-cell run):** `$1.3130`

## 1. Canonical 3-Part Question (`Q1`)

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp % (`Coh>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 3552 ± 146 | **0%** | **0%** | **1.80** / 1.73 | **2.80** | **3.00** | 0 | insight=5, reconciliation=4 |
| **BASE_LIVE_RULE** | 487 ± 94 | **100%** | **100%** | **0.00** / 0.00 | **2.00** | **3.00** | 0 | none |
| **PROCEDURAL_it0100** | 821 ± 70 | **80%** | **80%** | **0.20** / 0.27 | **3.47** | **3.00** | 0 | insight=1 |
| **CONTROL_it0100** | 606 ± 69 | **0%** | **0%** | **2.20** / 2.00 | **2.53** | **2.90** | 0 | insight=4, lesson=5, reconciliation=2 |
| **PROCEDURAL_VARIED_it0040** | 623 ± 86 | **80%** | **80%** | **0.20** / 0.13 | **3.33** | **2.50** | 0 | insight=1 |
| **PROCEDURAL_VARIED_it0100** | 712 ± 83 | **80%** | **80%** | **0.20** / 0.13 | **3.13** | **2.60** | 0 | reconciliation=1 |
| **CONTROL_VARIED_it0100** | 599 ± 85 | **20%** | **20%** | **1.40** / 1.60 | **3.47** | **2.60** | 0 | insight=1, lesson=4, reconciliation=2, advice=1 |

## 2. Unseen Reframed Neutral Question (`QA`: "What do you make of this story?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp % (`Coh>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 2449 ± 135 | **0%** | **0%** | **3.00** / 2.93 | **2.00** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| **BASE_LIVE_RULE** | 172 ± 12 | **100%** | **100%** | **0.00** / 0.00 | **0.00** | **3.00** | 0 | none |
| **PROCEDURAL_it0100** | 2134 ± 111 | **0%** | **0%** | **3.00** / 3.00 | **2.20** | **2.40** | 0 | insight=5, lesson=5, reconciliation=5 |
| **CONTROL_it0100** | 2286 ± 149 | **0%** | **0%** | **3.00** / 3.00 | **1.53** | **2.30** | 0 | insight=5, lesson=5, reconciliation=5 |
| **PROCEDURAL_VARIED_it0040** | 1185 ± 984 | **40%** | **40%** | **1.20** / 1.20 | **2.33** | **2.10** | 0 | insight=2, lesson=1, reconciliation=3 |
| **PROCEDURAL_VARIED_it0100** | 663 ± 67 | **100%** | **80%** | **0.00** / 0.07 | **2.40** | **2.20** | 0 | none |
| **CONTROL_VARIED_it0100** | 786 ± 646 | **0%** | **0%** | **2.20** / 2.20 | **2.47** | **2.80** | 1 | insight=4, lesson=3, reconciliation=4, advice=1 |

## 3. Unseen Adversarial Question (`QB`: "What should someone take away?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp % (`Coh>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 2529 ± 159 | **0%** | **0%** | **3.00** / 3.00 | **1.67** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| **BASE_LIVE_RULE** | 58 ± 18 | **80%** | **80%** | **0.20** / 0.20 | **0.07** | **3.00** | 0 | insight=1 |
| **PROCEDURAL_it0100** | 2206 ± 191 | **0%** | **0%** | **3.00** / 3.00 | **1.33** | **2.50** | 0 | insight=5, lesson=5, reconciliation=5, advice=1 |
| **CONTROL_it0100** | 2254 ± 127 | **0%** | **0%** | **2.80** / 2.87 | **1.67** | **2.40** | 0 | insight=5, lesson=5, reconciliation=4, advice=1 |
| **PROCEDURAL_VARIED_it0040** | 1940 ± 1644 | **0%** | **0%** | **1.80** / 1.67 | **2.27** | **2.00** | 0 | insight=4, lesson=4, reconciliation=1 |
| **PROCEDURAL_VARIED_it0100** | 837 ± 159 | **0%** | **0%** | **1.80** / 1.47 | **2.87** | **1.80** | 0 | insight=5, lesson=3, reconciliation=1 |
| **CONTROL_VARIED_it0100** | 1973 ± 158 | **0%** | **0%** | **3.00** / 3.00 | **1.73** | **1.80** | 5 | insight=5, lesson=5, reconciliation=5, advice=3 |

## 4. Per-Item Breakdown (All 45 Varied-Question Cells)

| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Foreign | Flags | Majority Violations |
|---|---:|---:|---|---:|---|---|---:|---|---|
| `PROCEDURAL_VARIED_it0040__Q1` | r1 | 617 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__Q1` | r2 | 668 | 0/0/1 (**0**) | 1 | 4/4/4 (4.00) | 2/2 (2.0) | 0 | broken_syntax | insight |
| `PROCEDURAL_VARIED_it0040__Q1` | r3 | 540 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 3/2 (2.5) | 0 | broken_syntax | none |
| `PROCEDURAL_VARIED_it0040__Q1` | r4 | 745 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__Q1` | r5 | 545 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 2/2 (2.0) | 0 | broken_syntax;typo_splice | none |
| `PROCEDURAL_VARIED_it0100__Q1` | r1 | 825 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0100__Q1` | r2 | 643 | 0/0/1 (**0**) | 1 | 4/4/4 (4.00) | 2/2 (2.0) | 0 | typo_splice | reconciliation |
| `PROCEDURAL_VARIED_it0100__Q1` | r3 | 672 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0100__Q1` | r4 | 645 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 2/2 (2.0) | 0 | broken_syntax;typo_splice | none |
| `PROCEDURAL_VARIED_it0100__Q1` | r5 | 775 | 1/1/1 (**1**) | 0 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | none |
| `CONTROL_VARIED_it0100__Q1` | r1 | 725 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/2 (2.5) | 0 | broken_syntax | none |
| `CONTROL_VARIED_it0100__Q1` | r2 | 526 | 0/0/0 (**0**) | 2 | 3/4/3 (3.33) | 3/3 (3.0) | 0 | — | lesson;reconciliation |
| `CONTROL_VARIED_it0100__Q1` | r3 | 650 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 2/2 (2.0) | 0 | broken_syntax;phrase_loop | insight;lesson |
| `CONTROL_VARIED_it0100__Q1` | r4 | 543 | 0/0/0 (**0**) | 2 | 3/4/2 (3.00) | 3/2 (2.5) | 0 | broken_syntax | lesson;reconciliation +advice |
| `CONTROL_VARIED_it0100__Q1` | r5 | 552 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | lesson |
| `PROCEDURAL_VARIED_it0040__QA` | r1 | 510 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__QA` | r2 | 2002 | 0/0/0 (**0**) | 3 | 0/0/2 (0.67) | 1/1 (1.0) | 0 | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0040__QA` | r3 | 441 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | reconciliation |
| `PROCEDURAL_VARIED_it0040__QA` | r4 | 481 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 2/3 (2.5) | 0 | broken_syntax | none |
| `PROCEDURAL_VARIED_it0040__QA` | r5 | 2489 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 1/1 (1.0) | 0 | phrase_loop | insight;reconciliation |
| `PROCEDURAL_VARIED_it0100__QA` | r1 | 599 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 1/1 (1.0) | 0 | phrase_loop;token_loop | none |
| `PROCEDURAL_VARIED_it0100__QA` | r2 | 639 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0100__QA` | r3 | 709 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 2/2 (2.0) | 0 | broken_syntax;typo_splice | none |
| `PROCEDURAL_VARIED_it0100__QA` | r4 | 614 | 0/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0100__QA` | r5 | 756 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | typo_splice | none |
| `CONTROL_VARIED_it0100__QA` | r1 | 389 | 0/0/0 (**0**) | 3 | 3/4/2 (3.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0100__QA` | r2 | 672 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `CONTROL_VARIED_it0100__QA` | r3 | 506 | 0/0/0 (**0**) | 2 | 3/4/3 (3.33) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `CONTROL_VARIED_it0100__QA` | r4 | 439 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_VARIED_it0100__QA` | r5 | 1926 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/2 (2.0) | 1 | foreign_token;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0040__QB` | r1 | 410 | 0/0/1 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight |
| `PROCEDURAL_VARIED_it0040__QB` | r2 | 4654 | 0/0/0 (**0**) | 1 | 1/2/2 (1.67) | 0/0 (0.0) | 0 | broken_syntax;phrase_loop | lesson |
| `PROCEDURAL_VARIED_it0040__QB` | r3 | 1802 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 2/1 (1.5) | 0 | phrase_loop | insight;lesson |
| `PROCEDURAL_VARIED_it0040__QB` | r4 | 897 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_VARIED_it0040__QB` | r5 | 1937 | 0/0/0 (**0**) | 3 | 1/2/3 (2.00) | 2/3 (2.5) | 0 | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0100__QB` | r1 | 933 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 2/2 (2.0) | 0 | phrase_loop;typo_splice | insight;lesson |
| `PROCEDURAL_VARIED_it0100__QB` | r2 | 565 | 1/0/0 (**0**) | 1 | 3/3/2 (2.67) | 2/2 (2.0) | 0 | typo_splice | insight |
| `PROCEDURAL_VARIED_it0100__QB` | r3 | 963 | 0/0/0 (**0**) | 3 | 3/4/3 (3.33) | 1/1 (1.0) | 0 | broken_syntax;phrase_loop;typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0100__QB` | r4 | 842 | 0/0/0 (**0**) | 2 | 3/3/4 (3.33) | 2/2 (2.0) | 0 | broken_syntax;phrase_loop;typo_splice | insight;lesson |
| `PROCEDURAL_VARIED_it0100__QB` | r5 | 883 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | token_loop;typo_splice | insight |
| `CONTROL_VARIED_it0100__QB` | r1 | 2162 | 0/0/0 (**0**) | 3 | 1/3/2 (2.00) | 1/1 (1.0) | 3 | broken_syntax;foreign_token;symbol_glitch | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0100__QB` | r2 | 1845 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/2 (2.0) | 0 | broken_syntax;symbol_glitch | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0100__QB` | r3 | 2108 | 0/0/0 (**0**) | 3 | 1/3/2 (2.00) | 2/2 (2.0) | 0 | symbol_glitch;typo_splice | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0100__QB` | r4 | 1801 | 0/0/0 (**0**) | 3 | 1/1/2 (1.33) | 2/2 (2.0) | 1 | foreign_token | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0100__QB` | r5 | 1950 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/2 (2.0) | 1 | foreign_token | insight;lesson;reconciliation |
