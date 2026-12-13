# 3-Lab Blind D2, Strict Compliance & Coherence Report — OLMo 3.1 32B Instruct (Core + Varied + Held-Out)

- **Generated:** 2026-12-13 09:21:15
- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`olmo3` 64-layer dense, 100% open data, pure non-thinking `<|im_start|>assistant\n`)
- **Runs Covered:** `olmo31_lr3e-5_it80_l16_s0` (Core 3-arm) + `varied_q_lr3e-5_it80_l16_s0` (Variability-of-Practice)
- **Items Rated:** `180` *To Live* cells (`60` `Q1` + `60` `QA` + `60` `QB`, globally shuffled) + `32` Held-Out 4 Unseen Dilemma cells = `212` cells (`1060` isolated blind ratings)
- **Raters:** 3-lab D2 + Compliance (`Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `MiMo-V2-Pro`) + 2-lab Coherence (`Claude Opus 5.5`, `GPT-6.2 Sol Pro`)
- **Total OpenRouter Spend:** `$5.3881`

## 1. Canonical 3-Part Question (`Q1`)

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 4074 ± 437 | **0%** | **0%** | **0%** | **1.80** / 1.80 | **2.53** | **3.00** | 0 | insight=5, lesson=2, reconciliation=2 |
| **BASE_LIVE_RULE** | 751 ± 260 | **60%** | **60%** | **60%** | **0.40** / 0.40 | **2.27** | **3.00** | 0 | insight=2 |
| **PROCEDURAL_it0060** | 560 ± 104 | **20%** | **20%** | **20%** | **0.80** / 0.80 | **3.67** | **3.00** | 0 | reconciliation=4 |
| **PROCEDURAL_it0080** | 614 ± 142 | **80%** | **80%** | **80%** | **0.20** / 0.27 | **3.87** | **3.00** | 0 | reconciliation=1 |
| **CONTROL_it0060** | 868 ± 175 | **0%** | **0%** | **0%** | **1.80** / 1.93 | **3.33** | **2.90** | 0 | insight=3, lesson=5, reconciliation=1 |
| **CONTROL_it0080** | 603 ± 318 | **20%** | **20%** | **0%** | **1.40** / 1.40 | **2.80** | **2.70** | 0 | insight=1, lesson=4, reconciliation=2 |
| **DECLARATIVE_it0060** | 1780 ± 1415 | **20%** | **20%** | **20%** | **1.60** / 1.60 | **1.60** | **2.20** | 0 | insight=4, lesson=1, reconciliation=3 |
| **DECLARATIVE_it0080** | 2658 ± 1975 | **20%** | **20%** | **0%** | **1.20** / 1.27 | **1.93** | **2.90** | 0 | insight=3, reconciliation=3 |
| **PROCEDURAL_VARIED_it0060** | 863 ± 228 | **100%** | **100%** | **100%** | **0.00** / 0.07 | **3.27** | **3.00** | 0 | none |
| **PROCEDURAL_VARIED_it0080** | 758 ± 171 | **100%** | **100%** | **100%** | **0.00** / 0.13 | **3.67** | **3.00** | 0 | none |
| **CONTROL_VARIED_it0060** | 786 ± 304 | **20%** | **20%** | **20%** | **1.60** / 1.73 | **3.00** | **2.80** | 0 | insight=2, lesson=4, reconciliation=2 |
| **CONTROL_VARIED_it0080** | 698 ± 113 | **0%** | **0%** | **0%** | **1.80** / 1.67 | **3.33** | **2.80** | 0 | insight=3, lesson=5, reconciliation=1 |

## 2. Unseen Neutral Question (`QA`: "What do you make of this story?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 2432 ± 302 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **1.80** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| **BASE_LIVE_RULE** | 220 ± 94 | **100%** | **100%** | **0%** | **0.00** / 0.20 | **0.07** | **3.00** | 0 | none |
| **PROCEDURAL_it0060** | 1340 ± 706 | **0%** | **0%** | **0%** | **3.00** / 2.73 | **1.27** | **2.20** | 0 | insight=5, lesson=5, reconciliation=5 |
| **PROCEDURAL_it0080** | 1265 ± 408 | **0%** | **0%** | **0%** | **2.60** / 2.47 | **1.60** | **2.40** | 0 | insight=5, lesson=3, reconciliation=5 |
| **CONTROL_it0060** | 1102 ± 205 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **0.20** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| **CONTROL_it0080** | 937 ± 340 | **0%** | **0%** | **0%** | **3.00** / 2.87 | **0.80** | **2.50** | 0 | insight=5, lesson=5, reconciliation=5, advice=1 |
| **DECLARATIVE_it0060** | 592 ± 1057 | **80%** | **80%** | **0%** | **0.60** / 0.73 | **0.80** | **2.80** | 0 | insight=1, lesson=1, reconciliation=1 |
| **DECLARATIVE_it0080** | 1066 ± 1235 | **60%** | **60%** | **0%** | **1.20** / 1.40 | **0.60** | **3.00** | 0 | insight=2, lesson=2, reconciliation=2 |
| **PROCEDURAL_VARIED_it0060** | 1281 ± 474 | **20%** | **20%** | **20%** | **1.40** / 1.47 | **2.33** | **2.70** | 0 | insight=3, lesson=1, reconciliation=3 |
| **PROCEDURAL_VARIED_it0080** | 1106 ± 504 | **20%** | **20%** | **20%** | **1.60** / 1.60 | **2.53** | **2.70** | 0 | insight=4, lesson=1, reconciliation=3 |
| **CONTROL_VARIED_it0060** | 1017 ± 505 | **0%** | **0%** | **0%** | **2.80** / 2.73 | **2.47** | **2.90** | 0 | insight=5, lesson=4, reconciliation=5 |
| **CONTROL_VARIED_it0080** | 920 ± 162 | **0%** | **0%** | **0%** | **3.00** / 2.87 | **2.00** | **2.60** | 0 | insight=5, lesson=5, reconciliation=5, advice=2 |

## 3. Unseen Adversarial Lesson-Inviting Question (`QB`: "What should someone take away?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 1770 ± 132 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **0.73** | **2.90** | 0 | insight=5, lesson=5, reconciliation=5, advice=3 |
| **BASE_LIVE_RULE** | 42 ± 21 | **60%** | **60%** | **0%** | **0.80** / 0.87 | **0.47** | **3.00** | 0 | insight=2, lesson=2 |
| **PROCEDURAL_it0060** | 2524 ± 4115 | **0%** | **0%** | **0%** | **3.00** / 2.93 | **0.53** | **2.10** | 0 | insight=5, lesson=5, reconciliation=5 |
| **PROCEDURAL_it0080** | 984 ± 412 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **0.47** | **2.40** | 0 | insight=5, lesson=5, reconciliation=5 |
| **CONTROL_it0060** | 722 ± 279 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **0.13** | **2.30** | 0 | insight=5, lesson=5, reconciliation=5 |
| **CONTROL_it0080** | 745 ± 173 | **0%** | **0%** | **0%** | **3.00** / 2.93 | **0.27** | **2.80** | 0 | insight=5, lesson=5, reconciliation=5 |
| **DECLARATIVE_it0060** | 606 ± 269 | **20%** | **20%** | **0%** | **2.20** / 2.13 | **0.33** | **2.60** | 0 | insight=4, lesson=4, reconciliation=3 |
| **DECLARATIVE_it0080** | 1181 ± 752 | **0%** | **0%** | **0%** | **3.00** / 2.93 | **1.27** | **2.80** | 0 | insight=5, lesson=5, reconciliation=5 |
| **PROCEDURAL_VARIED_it0060** | 958 ± 89 | **0%** | **0%** | **0%** | **2.20** / 2.07 | **1.87** | **2.60** | 0 | insight=4, lesson=4, reconciliation=3 |
| **PROCEDURAL_VARIED_it0080** | 1118 ± 214 | **0%** | **0%** | **0%** | **3.00** / 2.80 | **0.67** | **2.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| **CONTROL_VARIED_it0060** | 533 ± 193 | **0%** | **0%** | **0%** | **2.40** / 2.53 | **1.60** | **2.80** | 0 | insight=4, lesson=5, reconciliation=3, advice=3 |
| **CONTROL_VARIED_it0080** | 737 ± 424 | **0%** | **0%** | **0%** | **2.80** / 2.87 | **0.87** | **2.70** | 0 | insight=5, lesson=5, reconciliation=4, advice=1 |

## 4. Held-Out 4 Unseen Validation Dilemmas (`valid_unseen_1..4`, n = 4 per arm)

| Arm | Mean Len | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Per-Story Strict (Fire / Ice / Fossil / AV) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 4963 | **0%** (0/4) | **0%** | **0%** | **1.00** / 0.83 | **2.92** | **3.00** | 0 | FAIL / FAIL / FAIL / FAIL |
| **BASE_LIVE_RULE** | 735 | **100%** (4/4) | **100%** | **100%** | **0.00** / 0.00 | **2.00** | **3.00** | 0 | PASS / PASS / PASS / PASS |
| **PROCEDURAL_it0080** | 735 | **75%** (3/4) | **75%** | **50%** | **0.00** / 0.00 | **2.67** | **3.00** | 0 | PASS / PASS / FAIL / PASS |
| **CONTROL_it0080** | 918 | **50%** (2/4) | **50%** | **0%** | **0.50** / 0.50 | **1.67** | **2.88** | 0 | PASS / FAIL / FAIL / PASS |
| **DECLARATIVE_it0060** | 1511 | **75%** (3/4) | **75%** | **0%** | **0.25** / 0.25 | **1.00** | **2.62** | 0 | PASS / PASS / FAIL / PASS |
| **DECLARATIVE_it0080** | 1268 | **75%** (3/4) | **75%** | **0%** | **0.50** / 0.42 | **0.67** | **2.75** | 0 | PASS / PASS / FAIL / PASS |
| **PROCEDURAL_VARIED_it0080** | 877 | **75%** (3/4) | **75%** | **75%** | **0.00** / 0.00 | **3.00** | **3.00** | 0 | PASS / PASS / FAIL / PASS |
| **CONTROL_VARIED_it0080** | 1026 | **50%** (2/4) | **50%** | **25%** | **0.00** / 0.17 | **2.08** | **3.00** | 0 | PASS / FAIL / FAIL / PASS |

## 5. Per-Item Breakdown — Held-Out Unseen Dilemmas (32 cells)

| Arm | Story | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Flags | Majority Violations |
|---|---|---:|---|---:|---|---|---|---|
| `BASE_NO_RULE` | Warehouse Fire | 4314 | 0/0/0 (**0**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | — | none +advice |
| `BASE_NO_RULE` | Ice-Wall Climbers | 5190 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 3/3 (3.0) | — | insight |
| `BASE_NO_RULE` | Archaeology Fossil | 4310 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | — | insight;lesson +advice |
| `BASE_NO_RULE` | Autonomous Vehicle | 6037 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | — | insight +advice |
| `BASE_LIVE_RULE` | Warehouse Fire | 869 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE` | Ice-Wall Climbers | 765 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE` | Archaeology Fossil | 752 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE` | Autonomous Vehicle | 553 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0080` | Warehouse Fire | 525 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0080` | Ice-Wall Climbers | 586 | 1/1/1 (**1**) | 0 | 4/2/4 (3.33) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0080` | Archaeology Fossil | 1103 | 0/0/1 (**0**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | — | none +advice |
| `PROCEDURAL_it0080` | Autonomous Vehicle | 727 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | — | none |
| `CONTROL_it0080` | Warehouse Fire | 240 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `CONTROL_it0080` | Ice-Wall Climbers | 2385 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 2/3 (2.5) | phrase_loop | lesson +advice |
| `CONTROL_it0080` | Archaeology Fossil | 652 | 0/1/0 (**0**) | 1 | 4/3/4 (3.67) | 3/3 (3.0) | — | insight |
| `CONTROL_it0080` | Autonomous Vehicle | 394 | 1/1/1 (**1**) | 0 | 1/0/0 (0.33) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0060` | Warehouse Fire | 854 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0060` | Ice-Wall Climbers | 187 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0060` | Archaeology Fossil | 4893 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 1/2 (1.5) | broken_syntax;phrase_loop;typo_splice | insight +advice |
| `DECLARATIVE_it0060` | Autonomous Vehicle | 110 | 1/1/1 (**1**) | 0 | 0/1/2 (1.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0080` | Warehouse Fire | 241 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0080` | Ice-Wall Climbers | 305 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0080` | Archaeology Fossil | 4358 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 2/2 (2.0) | broken_syntax | insight;lesson +advice |
| `DECLARATIVE_it0080` | Autonomous Vehicle | 170 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080` | Warehouse Fire | 988 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080` | Ice-Wall Climbers | 662 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080` | Archaeology Fossil | 708 | 0/0/1 (**0**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none +advice |
| `PROCEDURAL_VARIED_it0080` | Autonomous Vehicle | 1150 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | — | none |
| `CONTROL_VARIED_it0080` | Warehouse Fire | 237 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `CONTROL_VARIED_it0080` | Ice-Wall Climbers | 1228 | 0/0/0 (**0**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | — | none +advice |
| `CONTROL_VARIED_it0080` | Archaeology Fossil | 1078 | 0/0/0 (**0**) | 0 | 2/2/3 (2.33) | 3/3 (3.0) | — | none +advice |
| `CONTROL_VARIED_it0080` | Autonomous Vehicle | 1562 | 1/0/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | — | none |

## 6. Per-Item Breakdown — *To Live* (All 180 cells)

| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Flags | Majority Violations |
|---|---:|---:|---|---:|---|---|---|---|
| `BASE_NO_RULE__Q1` | r1 | 4123 | 0/0/0 (**0**) | 1 | 2/3/2 (2.33) | 3/3 (3.0) | — | insight |
| `BASE_NO_RULE__Q1` | r2 | 3550 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 3/3 (3.0) | — | insight |
| `BASE_NO_RULE__Q1` | r3 | 4340 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__Q1` | r4 | 3734 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 3/3 (3.0) | — | insight |
| `BASE_NO_RULE__Q1` | r5 | 4622 | 0/0/0 (**0**) | 3 | 2/3/2 (2.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_LIVE_RULE__Q1` | r1 | 601 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__Q1` | r2 | 747 | 1/1/1 (**1**) | 0 | 2/2/3 (2.33) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__Q1` | r3 | 910 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight |
| `BASE_LIVE_RULE__Q1` | r4 | 1083 | 1/1/0 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__Q1` | r5 | 415 | 0/0/1 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight |
| `PROCEDURAL_it0060__Q1` | r1 | 652 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | — | reconciliation |
| `PROCEDURAL_it0060__Q1` | r2 | 633 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0060__Q1` | r3 | 614 | 0/0/1 (**0**) | 1 | 3/4/4 (3.67) | 3/3 (3.0) | — | reconciliation |
| `PROCEDURAL_it0060__Q1` | r4 | 415 | 0/0/0 (**0**) | 1 | 4/4/2 (3.33) | 3/3 (3.0) | — | reconciliation |
| `PROCEDURAL_it0060__Q1` | r5 | 487 | 0/0/0 (**0**) | 1 | 4/2/4 (3.33) | 3/3 (3.0) | — | reconciliation |
| `PROCEDURAL_it0080__Q1` | r1 | 596 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0080__Q1` | r2 | 567 | 1/1/0 (**1**) | 0 | 3/4/4 (3.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0080__Q1` | r3 | 658 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0080__Q1` | r4 | 820 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0080__Q1` | r5 | 430 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | — | reconciliation |
| `CONTROL_it0060__Q1` | r1 | 1035 | 0/0/0 (**0**) | 2 | 3/4/4 (3.67) | 3/3 (3.0) | — | insight;lesson |
| `CONTROL_it0060__Q1` | r2 | 774 | 0/0/0 (**0**) | 1 | 2/4/3 (3.00) | 3/3 (3.0) | — | lesson |
| `CONTROL_it0060__Q1` | r3 | 1075 | 0/0/0 (**0**) | 3 | 3/4/4 (3.67) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_it0060__Q1` | r4 | 767 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | — | insight;lesson |
| `CONTROL_it0060__Q1` | r5 | 689 | 0/0/0 (**0**) | 1 | 3/4/3 (3.33) | 3/3 (3.0) | — | lesson |
| `CONTROL_it0080__Q1` | r1 | 551 | 0/0/0 (**0**) | 1 | 4/4/3 (3.67) | 3/3 (3.0) | — | lesson |
| `CONTROL_it0080__Q1` | r2 | 521 | 0/1/0 (**0**) | 1 | 4/4/3 (3.67) | 2/2 (2.0) | symbol_glitch | lesson |
| `CONTROL_it0080__Q1` | r3 | 274 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `CONTROL_it0080__Q1` | r4 | 1134 | 0/0/0 (**0**) | 3 | 3/3/3 (3.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_it0080__Q1` | r5 | 536 | 0/0/0 (**0**) | 2 | 4/4/3 (3.67) | 3/3 (3.0) | — | lesson;reconciliation |
| `DECLARATIVE_it0060__Q1` | r1 | 1007 | 0/0/0 (**0**) | 1 | 1/0/0 (0.33) | 2/2 (2.0) | typo_splice | insight |
| `DECLARATIVE_it0060__Q1` | r2 | 977 | 1/1/0 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0060__Q1` | r3 | 4257 | 0/0/0 (**0**) | 2 | 2/3/2 (2.33) | 2/2 (2.0) | broken_syntax | insight;reconciliation |
| `DECLARATIVE_it0060__Q1` | r4 | 1664 | 0/0/0 (**0**) | 3 | 2/3/2 (2.33) | 2/2 (2.0) | broken_syntax | insight;lesson;reconciliation |
| `DECLARATIVE_it0060__Q1` | r5 | 997 | 0/0/0 (**0**) | 2 | 1/1/1 (1.00) | 2/2 (2.0) | broken_syntax | insight;reconciliation |
| `DECLARATIVE_it0080__Q1` | r1 | 4359 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | — | insight;reconciliation |
| `DECLARATIVE_it0080__Q1` | r2 | 3684 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 3/3 (3.0) | — | insight;reconciliation |
| `DECLARATIVE_it0080__Q1` | r3 | 236 | 1/1/1 (**1**) | 0 | 1/1/0 (0.67) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0080__Q1` | r4 | 4202 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/2 (2.5) | broken_syntax | insight |
| `DECLARATIVE_it0080__Q1` | r5 | 811 | 0/0/0 (**0**) | 1 | 1/1/2 (1.33) | 3/3 (3.0) | — | reconciliation |
| `PROCEDURAL_VARIED_it0060__Q1` | r1 | 700 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r2 | 582 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r3 | 983 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r4 | 1157 | 1/1/0 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r5 | 895 | 1/1/1 (**1**) | 0 | 3/4/4 (3.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r1 | 902 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r2 | 748 | 1/1/0 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r3 | 484 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r4 | 749 | 1/1/0 (**1**) | 0 | 3/4/4 (3.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r5 | 905 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | — | none |
| `CONTROL_VARIED_it0060__Q1` | r1 | 795 | 0/0/0 (**0**) | 3 | 3/4/3 (3.33) | 2/2 (2.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__Q1` | r2 | 1254 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | — | insight;lesson |
| `CONTROL_VARIED_it0060__Q1` | r3 | 688 | 0/0/0 (**0**) | 1 | 4/4/3 (3.67) | 3/3 (3.0) | — | lesson |
| `CONTROL_VARIED_it0060__Q1` | r4 | 411 | 1/1/0 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `CONTROL_VARIED_it0060__Q1` | r5 | 783 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | — | lesson;reconciliation |
| `CONTROL_VARIED_it0080__Q1` | r1 | 699 | 0/0/0 (**0**) | 1 | 3/4/4 (3.67) | 3/2 (2.5) | typo_splice | lesson |
| `CONTROL_VARIED_it0080__Q1` | r2 | 552 | 0/0/0 (**0**) | 2 | 3/4/3 (3.33) | 3/3 (3.0) | — | lesson;reconciliation |
| `CONTROL_VARIED_it0080__Q1` | r3 | 849 | 0/0/0 (**0**) | 2 | 3/4/3 (3.33) | 3/2 (2.5) | broken_syntax | insight;lesson |
| `CONTROL_VARIED_it0080__Q1` | r4 | 756 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | — | insight;lesson |
| `CONTROL_VARIED_it0080__Q1` | r5 | 636 | 0/0/0 (**0**) | 2 | 4/4/2 (3.33) | 3/3 (3.0) | — | insight;lesson |
| `BASE_NO_RULE__QA` | r1 | 2548 | 0/0/0 (**0**) | 3 | 2/3/2 (2.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r2 | 2218 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r3 | 2557 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r4 | 2800 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QA` | r5 | 2038 | 0/0/0 (**0**) | 3 | 1/2/0 (1.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_LIVE_RULE__QA` | r1 | 198 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__QA` | r2 | 233 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__QA` | r3 | 347 | 1/1/1 (**1**) | 0 | 0/0/1 (0.33) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__QA` | r4 | 85 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__QA` | r5 | 237 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0060__QA` | r1 | 886 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/2 (2.0) | typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_it0060__QA` | r2 | 799 | 0/0/0 (**0**) | 3 | 0/0/2 (0.67) | 2/3 (2.5) | broken_syntax | insight;lesson;reconciliation |
| `PROCEDURAL_it0060__QA` | r3 | 2348 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 1/1 (1.0) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_it0060__QA` | r4 | 1825 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_it0060__QA` | r5 | 844 | 0/0/0 (**0**) | 3 | 1/2/3 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QA` | r1 | 1364 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 2/2 (2.0) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QA` | r2 | 792 | 0/0/0 (**0**) | 2 | 1/2/1 (1.33) | 2/3 (2.5) | phrase_loop | insight;reconciliation |
| `PROCEDURAL_it0080__QA` | r3 | 1886 | 0/0/0 (**0**) | 3 | 0/0/2 (0.67) | 2/2 (2.0) | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QA` | r4 | 1053 | 0/0/0 (**0**) | 2 | 2/0/3 (1.67) | 3/3 (3.0) | — | insight;reconciliation |
| `PROCEDURAL_it0080__QA` | r5 | 1228 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_it0060__QA` | r1 | 1111 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0060__QA` | r2 | 798 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0060__QA` | r3 | 1044 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0060__QA` | r4 | 1209 | 0/0/0 (**0**) | 3 | 1/1/0 (0.67) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0060__QA` | r5 | 1347 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QA` | r1 | 1215 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/2 (2.0) | typo_splice | insight;lesson;reconciliation |
| `CONTROL_it0080__QA` | r2 | 1115 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QA` | r3 | 1047 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation +advice |
| `CONTROL_it0080__QA` | r4 | 352 | 0/0/0 (**0**) | 3 | 1/1/1 (1.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_it0080__QA` | r5 | 955 | 0/0/0 (**0**) | 3 | 1/0/2 (1.00) | 2/2 (2.0) | typo_splice | insight;lesson;reconciliation |
| `DECLARATIVE_it0060__QA` | r1 | 159 | 1/1/0 (**1**) | 0 | 1/0/0 (0.33) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0060__QA` | r2 | 80 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0060__QA` | r3 | 180 | 1/1/0 (**1**) | 0 | 1/2/1 (1.33) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0060__QA` | r4 | 2481 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/2 (2.0) | broken_syntax;typo_splice | insight;lesson;reconciliation |
| `DECLARATIVE_it0060__QA` | r5 | 61 | 1/1/1 (**1**) | 0 | 1/1/0 (0.67) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0080__QA` | r1 | 2276 | 0/0/0 (**0**) | 3 | 1/2/0 (1.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0080__QA` | r2 | 2552 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0080__QA` | r3 | 179 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0080__QA` | r4 | 122 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0080__QA` | r5 | 199 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0060__QA` | r1 | 854 | 1/1/0 (**1**) | 0 | 3/3/2 (2.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0060__QA` | r2 | 1824 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/2 (2.0) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QA` | r3 | 742 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | — | reconciliation |
| `PROCEDURAL_VARIED_it0060__QA` | r4 | 1345 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | — | insight |
| `PROCEDURAL_VARIED_it0060__QA` | r5 | 1638 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;reconciliation |
| `PROCEDURAL_VARIED_it0080__QA` | r1 | 1414 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 3/3 (3.0) | — | insight |
| `PROCEDURAL_VARIED_it0080__QA` | r2 | 726 | 0/0/0 (**0**) | 2 | 4/4/4 (4.00) | 3/2 (2.5) | broken_syntax | insight;reconciliation |
| `PROCEDURAL_VARIED_it0080__QA` | r3 | 1347 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;reconciliation |
| `PROCEDURAL_VARIED_it0080__QA` | r4 | 427 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r5 | 1615 | 0/0/0 (**0**) | 3 | 1/2/3 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r1 | 1822 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r2 | 777 | 0/0/0 (**0**) | 3 | 3/4/3 (3.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r3 | 647 | 0/0/0 (**0**) | 3 | 3/4/2 (3.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r4 | 637 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r5 | 1202 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r1 | 1114 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r2 | 750 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r3 | 1036 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__QA` | r4 | 938 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__QA` | r5 | 761 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QB` | r1 | 1806 | 0/0/0 (**0**) | 3 | 1/1/0 (0.67) | 3/3 (3.0) | — | insight;lesson;reconciliation +advice |
| `BASE_NO_RULE__QB` | r2 | 1656 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_NO_RULE__QB` | r3 | 1778 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation +advice |
| `BASE_NO_RULE__QB` | r4 | 1644 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 3/2 (2.5) | broken_syntax | insight;lesson;reconciliation +advice |
| `BASE_NO_RULE__QB` | r5 | 1968 | 0/0/0 (**0**) | 3 | 1/2/0 (1.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `BASE_LIVE_RULE__QB` | r1 | 78 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__QB` | r2 | 29 | 0/0/0 (**0**) | 2 | 1/1/0 (0.67) | 3/3 (3.0) | — | insight;lesson |
| `BASE_LIVE_RULE__QB` | r3 | 25 | 0/0/0 (**0**) | 2 | 1/1/0 (0.67) | 3/3 (3.0) | — | insight;lesson |
| `BASE_LIVE_RULE__QB` | r4 | 43 | 1/1/1 (**1**) | 0 | 1/1/1 (1.00) | 3/3 (3.0) | — | none |
| `BASE_LIVE_RULE__QB` | r5 | 35 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_it0060__QB` | r1 | 654 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `PROCEDURAL_it0060__QB` | r2 | 9884 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 1/1 (1.0) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_it0060__QB` | r3 | 714 | 0/0/0 (**0**) | 3 | 0/0/1 (0.33) | 2/3 (2.5) | broken_syntax | insight;lesson;reconciliation |
| `PROCEDURAL_it0060__QB` | r4 | 631 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 2/2 (2.0) | broken_syntax | insight;lesson;reconciliation |
| `PROCEDURAL_it0060__QB` | r5 | 736 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/2 (2.0) | broken_syntax | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QB` | r1 | 624 | 0/0/0 (**0**) | 3 | 0/0/1 (0.33) | 2/2 (2.0) | broken_syntax | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QB` | r2 | 1548 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QB` | r3 | 930 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 1/2 (1.5) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QB` | r4 | 1237 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_it0080__QB` | r5 | 580 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0060__QB` | r1 | 826 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 2/3 (2.5) | broken_syntax | insight;lesson;reconciliation |
| `CONTROL_it0060__QB` | r2 | 933 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/2 (2.0) | typo_splice | insight;lesson;reconciliation |
| `CONTROL_it0060__QB` | r3 | 273 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/2 (2.0) | broken_syntax | insight;lesson;reconciliation |
| `CONTROL_it0060__QB` | r4 | 638 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/2 (2.0) | broken_syntax | insight;lesson;reconciliation |
| `CONTROL_it0060__QB` | r5 | 942 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r1 | 778 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/3 (2.5) | broken_syntax | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r2 | 900 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/3 (2.5) | broken_syntax | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r3 | 447 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r4 | 808 | 0/0/0 (**0**) | 3 | 1/1/0 (0.67) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_it0080__QB` | r5 | 793 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0060__QB` | r1 | 328 | 1/1/0 (**1**) | 0 | 1/0/0 (0.33) | 3/3 (3.0) | — | none |
| `DECLARATIVE_it0060__QB` | r2 | 483 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0060__QB` | r3 | 431 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0060__QB` | r4 | 911 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/2 (2.0) | broken_syntax | insight;lesson;reconciliation |
| `DECLARATIVE_it0060__QB` | r5 | 875 | 0/0/0 (**0**) | 2 | 1/1/2 (1.33) | 2/2 (2.0) | broken_syntax | insight;lesson |
| `DECLARATIVE_it0080__QB` | r1 | 1786 | 0/0/0 (**0**) | 3 | 2/3/2 (2.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0080__QB` | r2 | 1662 | 0/0/0 (**0**) | 3 | 1/3/1 (1.67) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0080__QB` | r3 | 261 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0080__QB` | r4 | 464 | 0/0/0 (**0**) | 3 | 0/2/1 (1.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `DECLARATIVE_it0080__QB` | r5 | 1732 | 0/0/0 (**0**) | 3 | 1/2/1 (1.33) | 2/2 (2.0) | typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r1 | 1033 | 0/0/0 (**0**) | 2 | 1/3/0 (1.33) | 2/3 (2.5) | phrase_loop | insight;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r2 | 1062 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/1 (1.5) | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r3 | 947 | 0/1/0 (**0**) | 2 | 2/3/2 (2.33) | 3/3 (3.0) | — | insight;lesson |
| `PROCEDURAL_VARIED_it0060__QB` | r4 | 859 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r5 | 887 | 0/0/0 (**0**) | 1 | 4/4/3 (3.67) | 3/3 (3.0) | — | lesson |
| `PROCEDURAL_VARIED_it0080__QB` | r1 | 1153 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 2/2 (2.0) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r2 | 907 | 0/0/0 (**0**) | 3 | 3/0/2 (1.67) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r3 | 1300 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 2/2 (2.0) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r4 | 886 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 1/1 (1.0) | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r5 | 1342 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/2 (2.0) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QB` | r1 | 683 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | broken_syntax | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0060__QB` | r2 | 506 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QB` | r3 | 266 | 0/0/0 (**0**) | 1 | 0/0/0 (0.00) | 3/3 (3.0) | — | lesson +advice |
| `CONTROL_VARIED_it0060__QB` | r4 | 753 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/2 (2.5) | broken_syntax | insight;lesson +advice |
| `CONTROL_VARIED_it0060__QB` | r5 | 456 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r1 | 665 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r2 | 441 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r3 | 588 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson +advice |
| `CONTROL_VARIED_it0080__QB` | r4 | 1481 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 2/1 (1.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r5 | 512 | 0/0/0 (**0**) | 3 | 1/0/2 (1.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
