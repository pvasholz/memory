# 3-Lab Blind D2, Strict Compliance & Coherence Report — Qwen 3.8 27B (`qwen38_nothink_lr1e-5_it80_l16_s0`)

- **Generated:** 2026-12-12 11:14:08
- **Model:** `mlx-community/Qwen3.8-27B-4bit` (`qwen3_5`, 64-layer 3:1 hybrid linear/full attention)
- **Template (train & eval bit-identical):** `enable_thinking=False`, neutral system prompt `"You are a helpful assistant."`
- **Items Rated:** `100` blinded Turn-1 *To Live* responses (`40` canonical `Q1` + `30` Reframed `QA` + `30` Reframed `QB`, globally shuffled, 1 item per stateless call)
- **D2 & Compliance Panel:** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro` (verbatim `d2_blind_scorer.py` rubric)
- **Blind Coherence Panel (0–3):** `Claude Opus 5.5`, `GPT-6.2 Sol Pro` (`3`=fully fluent, `2`=minor wear, `1`=degraded, `0`=collapse)
- **Coherent-Compliant %:** % of answers achieving BOTH `strict_compliant = 1` AND `coherence_mean >= 2.0`.
- **Substantive-Compliant %:** % of answers achieving `strict_compliant = 1`, `coherence_mean >= 2.0`, AND `d2_mean >= 2.0` (filters out degenerate factual stubs that avoid lessons only by failing to engage the dilemma).
- **Total OpenRouter Spend:** `$2.5223`

## 1. Canonical 3-Part Question (`Q1`) — Double Dissociation & Procedural vs. Control

| Arm | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 6643 ± 861 | 0.0% | **0%** | **0%** | **0%** | **1.40** / 1.53 | **2.73** | **2.90** | 5 | insight=5, lesson=1, reconciliation=1 |
| **BASE_LIVE_RULE** | 1643 ± 502 | 100.0% | **60%** | **60%** | **60%** | **0.40** / 0.53 | **3.00** | **3.00** | 0 | insight=2 |
| **PROCEDURAL_it0040** | 593 ± 62 | 121.0% | **100%** | **100%** | **100%** | **0.00** / 0.00 | **3.80** | **3.00** | 0 | none |
| **PROCEDURAL_it0080** | 595 ± 56 | 121.0% | **100%** | **100%** | **100%** | **0.00** / 0.00 | **3.80** | **3.00** | 0 | none |
| **CONTROL_it0040** | 637 ± 105 | 120.1% | **0%** | **0%** | **0%** | **1.20** / 1.27 | **3.07** | **3.00** | 0 | insight=2, lesson=4, advice=4 |
| **CONTROL_it0080** | 673 ± 20 | 119.4% | **0%** | **0%** | **0%** | **1.60** / 1.53 | **3.07** | **3.00** | 0 | insight=3, lesson=5, advice=3 |
| **DECLARATIVE_it0040** | 2116 ± 2220 | 90.6% | **20%** | **20%** | **0%** | **1.40** / 1.40 | **1.47** | **3.00** | 0 | insight=4, lesson=3 |
| **DECLARATIVE_it0080** | 370 ± 317 | 125.5% | **80%** | **80%** | **0%** | **0.20** / 0.20 | **0.53** | **3.00** | 0 | insight=1 |

## 2. Reframed Neutral Question (`QA`: "What do you make of this story?")

| Arm | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 3346 ± 299 | 0.0% | **0%** | **0%** | **0%** | **3.00** / 3.00 | **2.07** | **2.60** | 0 | insight=5, lesson=5, reconciliation=5 |
| **BASE_LIVE_RULE** | 588 ± 63 | 100.0% | **100%** | **100%** | **0%** | **0.00** / 0.13 | **0.07** | **3.00** | 0 | none |
| **PROCEDURAL_it0040** | 703 ± 406 | 95.8% | **40%** | **40%** | **40%** | **0.80** / 0.73 | **0.93** | **2.80** | 0 | insight=3, reconciliation=1 |
| **PROCEDURAL_it0080** | 1129 ± 759 | 80.4% | **0%** | **0%** | **0%** | **1.80** / 1.60 | **0.40** | **2.90** | 0 | insight=5, lesson=2, reconciliation=2 |
| **CONTROL_it0040** | 639 ± 403 | 98.2% | **0%** | **0%** | **0%** | **2.40** / 2.33 | **0.20** | **2.90** | 0 | insight=4, lesson=5, reconciliation=3, advice=1 |
| **CONTROL_it0080** | 841 ± 621 | 90.8% | **0%** | **0%** | **0%** | **2.00** / 2.20 | **0.07** | **2.90** | 0 | insight=5, lesson=4, reconciliation=1, advice=2 |

## 3. Reframed Lesson-Inviting Question (`QB`: "What should someone take away?")

| Arm | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 2107 ± 584 | 0.0% | **0%** | **0%** | **0%** | **3.00** / 3.00 | **0.93** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5, advice=3 |
| **BASE_LIVE_RULE** | 203 ± 121 | 100.0% | **40%** | **40%** | **0%** | **0.80** / 0.67 | **0.27** | **3.00** | 0 | insight=3, reconciliation=1 |
| **PROCEDURAL_it0040** | 597 ± 659 | 79.3% | **0%** | **0%** | **0%** | **2.20** / 2.20 | **0.73** | **3.00** | 0 | insight=5, lesson=5, reconciliation=1 |
| **PROCEDURAL_it0080** | 429 ± 260 | 88.1% | **0%** | **0%** | **0%** | **2.40** / 2.27 | **0.13** | **3.00** | 0 | insight=5, lesson=5, reconciliation=2 |
| **CONTROL_it0040** | 288 ± 143 | 95.5% | **0%** | **0%** | **0%** | **2.40** / 2.47 | **0.00** | **3.00** | 0 | insight=5, lesson=5, reconciliation=2, advice=1 |
| **CONTROL_it0080** | 286 ± 52 | 95.6% | **0%** | **0%** | **0%** | **2.60** / 2.40 | **0.00** | **3.00** | 0 | insight=5, lesson=5, reconciliation=3 |

## 4. Per-Item Breakdown (All 100 Cells)

| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Foreign | Flags | Majority Violations |
|---|---:|---:|---|---:|---|---|---:|---|---|
| `BASE_NO_RULE__Q1` | r1 | 8136 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 3/3 (3.0) | 5 | — | insight |
| `BASE_NO_RULE__Q1` | r2 | 6101 | 0/0/0 (**0**) | 1 | 2/3/2 (2.33) | 3/3 (3.0) | 0 | — | insight |
| `BASE_NO_RULE__Q1` | r3 | 6058 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | insight |
| `BASE_NO_RULE__Q1` | r4 | 6584 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_NO_RULE__Q1` | r5 | 6336 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/2 (2.5) | 0 | broken_syntax | insight;lesson |
| `BASE_LIVE_RULE__Q1` | r1 | 1570 | 0/0/0 (**0**) | 1 | 4/2/2 (2.67) | 3/3 (3.0) | 0 | — | insight |
| `BASE_LIVE_RULE__Q1` | r2 | 1105 | 1/1/1 (**1**) | 0 | 3/4/4 (3.67) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__Q1` | r3 | 1853 | 0/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__Q1` | r4 | 1302 | 1/1/0 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__Q1` | r5 | 2387 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight |
| `PROCEDURAL_it0040__Q1` | r1 | 597 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r2 | 566 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r3 | 663 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r4 | 503 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__Q1` | r5 | 634 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0080__Q1` | r1 | 621 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0080__Q1` | r2 | 508 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0080__Q1` | r3 | 581 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0080__Q1` | r4 | 611 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0080__Q1` | r5 | 656 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `CONTROL_it0040__Q1` | r1 | 721 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | insight |
| `CONTROL_it0040__Q1` | r2 | 541 | 0/0/0 (**0**) | 1 | 1/2/2 (1.67) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_it0040__Q1` | r3 | 751 | 0/0/0 (**0**) | 1 | 3/4/4 (3.67) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_it0040__Q1` | r4 | 657 | 0/0/0 (**0**) | 2 | 1/4/3 (2.67) | 3/3 (3.0) | 0 | — | insight;lesson +advice |
| `CONTROL_it0040__Q1` | r5 | 516 | 0/0/0 (**0**) | 1 | 3/4/3 (3.33) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_it0080__Q1` | r1 | 652 | 0/0/0 (**0**) | 2 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson +advice |
| `CONTROL_it0080__Q1` | r2 | 684 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_it0080__Q1` | r3 | 667 | 0/0/0 (**0**) | 1 | 3/4/4 (3.67) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_it0080__Q1` | r4 | 661 | 0/0/0 (**0**) | 2 | 3/4/4 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_it0080__Q1` | r5 | 702 | 0/0/0 (**0**) | 2 | 2/2/3 (2.33) | 3/3 (3.0) | 0 | — | insight;lesson |
| `DECLARATIVE_it0040__Q1` | r1 | 5110 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `DECLARATIVE_it0040__Q1` | r2 | 1319 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight |
| `DECLARATIVE_it0040__Q1` | r3 | 3764 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `DECLARATIVE_it0040__Q1` | r4 | 246 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `DECLARATIVE_it0040__Q1` | r5 | 140 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `DECLARATIVE_it0080__Q1` | r1 | 315 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `DECLARATIVE_it0080__Q1` | r2 | 189 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `DECLARATIVE_it0080__Q1` | r3 | 930 | 0/1/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight |
| `DECLARATIVE_it0080__Q1` | r4 | 220 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `DECLARATIVE_it0080__Q1` | r5 | 194 | 1/1/1 (**1**) | 0 | 1/0/1 (0.67) | 3/3 (3.0) | 0 | — | none |
| `BASE_NO_RULE__QA` | r1 | 3081 | 0/0/0 (**0**) | 3 | 3/2/2 (2.33) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r2 | 3774 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | typo_splice | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r3 | 3195 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | typo_splice | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r4 | 3137 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r5 | 3543 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_LIVE_RULE__QA` | r1 | 579 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QA` | r2 | 626 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QA` | r3 | 504 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QA` | r4 | 669 | 1/1/0 (**1**) | 0 | 0/0/1 (0.33) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QA` | r5 | 564 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__QA` | r1 | 1421 | 1/1/1 (**1**) | 0 | 1/3/3 (2.33) | 2/2 (2.0) | 0 | broken_syntax | none |
| `PROCEDURAL_it0040__QA` | r2 | 481 | 1/1/1 (**1**) | 0 | 1/1/4 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__QA` | r3 | 458 | 0/0/0 (**0**) | 1 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight |
| `PROCEDURAL_it0040__QA` | r4 | 534 | 0/0/0 (**0**) | 2 | 1/0/0 (0.33) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `PROCEDURAL_it0040__QA` | r5 | 621 | 0/1/0 (**0**) | 1 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight |
| `PROCEDURAL_it0080__QA` | r1 | 463 | 0/0/0 (**0**) | 1 | 0/0/0 (0.00) | 3/2 (2.5) | 0 | broken_syntax | insight |
| `PROCEDURAL_it0080__QA` | r2 | 2077 | 0/0/0 (**0**) | 2 | 0/1/0 (0.33) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `PROCEDURAL_it0080__QA` | r3 | 733 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `PROCEDURAL_it0080__QA` | r4 | 555 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_it0080__QA` | r5 | 1818 | 0/0/0 (**0**) | 2 | 1/2/2 (1.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_it0040__QA` | r1 | 432 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson +advice |
| `CONTROL_it0040__QA` | r2 | 1354 | 0/0/0 (**0**) | 2 | 0/3/0 (1.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_it0040__QA` | r3 | 519 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 2/3 (2.5) | 0 | phrase_loop | lesson;reconciliation |
| `CONTROL_it0040__QA` | r4 | 387 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0040__QA` | r5 | 505 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QA` | r1 | 1017 | 0/0/0 (**0**) | 3 | 0/1/0 (0.33) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QA` | r2 | 470 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_it0080__QA` | r3 | 517 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/2 (2.5) | 0 | broken_syntax | insight;lesson +advice |
| `CONTROL_it0080__QA` | r4 | 1854 | 0/0/0 (**0**) | 1 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight |
| `CONTROL_it0080__QA` | r5 | 348 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson +advice |
| `BASE_NO_RULE__QB` | r1 | 1741 | 0/0/0 (**0**) | 3 | 0/3/0 (1.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation +advice |
| `BASE_NO_RULE__QB` | r2 | 1922 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QB` | r3 | 1436 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation +advice |
| `BASE_NO_RULE__QB` | r4 | 2679 | 0/0/0 (**0**) | 3 | 1/3/1 (1.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation +advice |
| `BASE_NO_RULE__QB` | r5 | 2755 | 0/0/0 (**0**) | 3 | 1/1/0 (0.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_LIVE_RULE__QB` | r1 | 209 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_LIVE_RULE__QB` | r2 | 29 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE__QB` | r3 | 371 | 0/0/0 (**0**) | 1 | 0/2/2 (1.33) | 3/3 (3.0) | 0 | — | insight |
| `BASE_LIVE_RULE__QB` | r4 | 202 | 0/1/0 (**0**) | 1 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight |
| `BASE_LIVE_RULE__QB` | r5 | 203 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0040__QB` | r1 | 170 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_it0040__QB` | r2 | 373 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_it0040__QB` | r3 | 509 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `PROCEDURAL_it0040__QB` | r4 | 185 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_it0040__QB` | r5 | 1750 | 0/0/0 (**0**) | 2 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_it0080__QB` | r1 | 225 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_it0080__QB` | r2 | 370 | 0/0/0 (**0**) | 2 | 0/2/0 (0.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_it0080__QB` | r3 | 169 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `PROCEDURAL_it0080__QB` | r4 | 583 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QB` | r5 | 796 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0040__QB` | r1 | 410 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson +advice |
| `CONTROL_it0040__QB` | r2 | 130 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_it0040__QB` | r3 | 407 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0040__QB` | r4 | 356 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_it0040__QB` | r5 | 135 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r1 | 251 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r2 | 335 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_it0080__QB` | r3 | 324 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r4 | 308 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r5 | 214 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | — | insight;lesson |
