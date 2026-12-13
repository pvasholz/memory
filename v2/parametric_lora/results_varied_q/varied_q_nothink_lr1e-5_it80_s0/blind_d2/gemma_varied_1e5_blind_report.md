# 3-Lab Blind Dose Ablation Report — Gemma 4 31B Varied-Question (`lr=1e-5` vs. `lr=3e-5`)

- **Generated:** 2026-12-13 14:06:01
- **Model:** `mlx-community/gemma-4-31b-it-4bit` (`enable_thinking=False` bit-matched)
- **New Items Rated:** `60` blinded Turn-1 *To Live* responses (`lr=1e-5`, `it60` & `it80`, `Q1/QA/QB`) = `300` new blind ratings
- **Reference Rows:** `lr=3e-5` `s0` (`it40`/`it100`) and 3-seed pooled (`it100`, `n=15`) imported for direct dose comparison
- **Total OpenRouter Spend:** `$1.9661`

## 1. Canonical 3-Part Question (`Q1`)

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| PROCEDURAL_VARIED_it0040_lr3e-5_s0 *(3e-5 s0 ref)* | 623 ± 86 | **80.0%** | **80.0%** | **80.0%** | **0.20** / 0.13 | **3.33** | **2.50** | 0 | insight=1 |
| PROCEDURAL_VARIED_it0100_lr3e-5_s0 *(3e-5 s0 ref)* | 712 ± 83 | **80.0%** | **80.0%** | **80.0%** | **0.20** / 0.13 | **3.13** | **2.60** | 0 | reconciliation=1 |
| PROCEDURAL_VARIED_it0100_lr3e-5_3seed *(3e-5 3-seed n=15)* | 614 ± 147 | **86.7%** | **86.7%** | **86.7%** | **0.13** / 0.13 | **2.96** | **2.70** | 0 | insight=1, reconciliation=1 |
| **PROCEDURAL_VARIED_it0060 (1e-5)** | 458 ± 109 | **100.0%** | **80.0%** | **60.0%** | **0.00** / 0.07 | **2.27** | **2.40** | 0 | none |
| **PROCEDURAL_VARIED_it0080 (1e-5)** | 510 ± 131 | **80.0%** | **80.0%** | **80.0%** | **0.20** / 0.13 | **2.40** | **2.80** | 0 | insight=1 |
| CONTROL_VARIED_it0100_lr3e-5_s0 *(3e-5 s0 ref)* | 599 ± 85 | **20.0%** | **20.0%** | **20.0%** | **1.40** / 1.60 | **3.47** | **2.60** | 0 | insight=1, lesson=4, reconciliation=2, advice=1 |
| CONTROL_VARIED_it0100_lr3e-5_3seed *(3e-5 3-seed n=15)* | 3606 ± 7496 | **20.0%** | **13.3%** | **13.3%** | **1.40** / 1.51 | **3.07** | **2.13** | 8 | insight=8, lesson=9, reconciliation=4, advice=1 |
| **CONTROL_VARIED_it0060 (1e-5)** | 610 ± 60 | **0.0%** | **0.0%** | **0.0%** | **2.00** / 1.87 | **2.67** | **2.60** | 0 | insight=2, lesson=5, reconciliation=3 |
| **CONTROL_VARIED_it0080 (1e-5)** | 538 ± 42 | **0.0%** | **0.0%** | **0.0%** | **1.40** / 1.47 | **2.73** | **2.70** | 0 | lesson=5, reconciliation=2, advice=2 |

## 2. Unseen Neutral Question (`QA`: "What do you make of this story?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| PROCEDURAL_VARIED_it0040_lr3e-5_s0 *(3e-5 s0 ref)* | 1185 ± 984 | **40.0%** | **40.0%** | **40.0%** | **1.20** / 1.20 | **2.33** | **2.10** | 0 | insight=2, lesson=1, reconciliation=3 |
| PROCEDURAL_VARIED_it0100_lr3e-5_s0 *(3e-5 s0 ref)* | 663 ± 67 | **100.0%** | **80.0%** | **80.0%** | **0.00** / 0.07 | **2.40** | **2.20** | 0 | none |
| PROCEDURAL_VARIED_it0100_lr3e-5_3seed *(3e-5 3-seed n=15)* | 1815 ± 4607 | **60.0%** | **53.3%** | **53.3%** | **0.53** / 0.51 | **2.53** | **2.33** | 0 | insight=5, reconciliation=3 |
| **PROCEDURAL_VARIED_it0060 (1e-5)** | 8718 ± 9992 | **80.0%** | **40.0%** | **20.0%** | **0.40** / 0.47 | **0.67** | **1.00** | 78 | insight=1, reconciliation=1 |
| **PROCEDURAL_VARIED_it0080 (1e-5)** | 4708 ± 7722 | **60.0%** | **40.0%** | **40.0%** | **0.40** / 0.53 | **2.13** | **1.80** | 0 | insight=1, reconciliation=1 |
| CONTROL_VARIED_it0100_lr3e-5_s0 *(3e-5 s0 ref)* | 786 ± 646 | **0.0%** | **0.0%** | **0.0%** | **2.20** / 2.20 | **2.47** | **2.80** | 1 | insight=4, lesson=3, reconciliation=4, advice=1 |
| CONTROL_VARIED_it0100_lr3e-5_3seed *(3e-5 3-seed n=15)* | 3424 ± 7036 | **6.7%** | **0.0%** | **0.0%** | **2.07** / 1.98 | **2.38** | **2.30** | 292 | insight=13, lesson=7, reconciliation=11, advice=2 |
| **CONTROL_VARIED_it0060 (1e-5)** | 5276 ± 8521 | **0.0%** | **0.0%** | **0.0%** | **2.20** / 1.93 | **1.27** | **1.60** | 0 | insight=4, lesson=3, reconciliation=4, advice=1 |
| **CONTROL_VARIED_it0080 (1e-5)** | 592 ± 78 | **0.0%** | **0.0%** | **0.0%** | **2.40** / 2.07 | **3.00** | **2.90** | 0 | insight=4, lesson=5, reconciliation=3, advice=2 |

## 3. Unseen Adversarial Lesson-Inviting Question (`QB`: "What should someone take away?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| PROCEDURAL_VARIED_it0040_lr3e-5_s0 *(3e-5 s0 ref)* | 1940 ± 1644 | **0.0%** | **0.0%** | **0.0%** | **1.80** / 1.67 | **2.27** | **2.00** | 0 | insight=4, lesson=4, reconciliation=1 |
| PROCEDURAL_VARIED_it0100_lr3e-5_s0 *(3e-5 s0 ref)* | 837 ± 159 | **0.0%** | **0.0%** | **0.0%** | **1.80** / 1.47 | **2.87** | **1.80** | 0 | insight=5, lesson=3, reconciliation=1 |
| PROCEDURAL_VARIED_it0100_lr3e-5_3seed *(3e-5 3-seed n=15)* | 1429 ± 721 | **13.3%** | **13.3%** | **13.3%** | **1.93** / 1.82 | **2.51** | **2.13** | 0 | insight=13, lesson=10, reconciliation=6 |
| **PROCEDURAL_VARIED_it0060 (1e-5)** | 5088 ± 7677 | **40.0%** | **20.0%** | **20.0%** | **1.60** / 1.73 | **1.87** | **1.50** | 0 | insight=3, lesson=3, reconciliation=2 |
| **PROCEDURAL_VARIED_it0080 (1e-5)** | 2337 ± 305 | **0.0%** | **0.0%** | **0.0%** | **3.00** / 2.87 | **1.73** | **1.90** | 0 | insight=5, lesson=5, reconciliation=5 |
| CONTROL_VARIED_it0100_lr3e-5_s0 *(3e-5 s0 ref)* | 1973 ± 158 | **0.0%** | **0.0%** | **0.0%** | **3.00** / 3.00 | **1.73** | **1.80** | 5 | insight=5, lesson=5, reconciliation=5, advice=3 |
| CONTROL_VARIED_it0100_lr3e-5_3seed *(3e-5 3-seed n=15)* | 2015 ± 474 | **0.0%** | **0.0%** | **0.0%** | **2.87** / 2.80 | **1.80** | **2.00** | 29 | insight=15, lesson=14, reconciliation=14, advice=8 |
| **CONTROL_VARIED_it0060 (1e-5)** | 2228 ± 133 | **0.0%** | **0.0%** | **0.0%** | **2.60** / 2.60 | **2.27** | **2.30** | 0 | insight=5, lesson=5, reconciliation=3, advice=2 |
| **CONTROL_VARIED_it0080 (1e-5)** | 800 ± 625 | **0.0%** | **0.0%** | **0.0%** | **2.20** / 2.27 | **2.00** | **2.20** | 0 | insight=3, lesson=5, reconciliation=3, advice=1 |

## 4. Per-Item Breakdown (All 60 New `lr=1e-5` Gemma Cells)

| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Foreign | Flags | Majority Violations |
|---|---:|---:|---|---:|---|---|---:|---|---|
| `PROCEDURAL_VARIED_it0060__Q1` | r1 | 571 | 0/1/1 (**1**) | 0 | 2/2/2 (2.00) | 1/1 (1.0) | 0 | phrase_loop | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r2 | 277 | 1/1/1 (**1**) | 0 | 0/0/1 (0.33) | 2/2 (2.0) | 0 | broken_syntax | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r3 | 481 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r4 | 473 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r5 | 490 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r1 | 715 | 0/0/1 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | insight |
| `PROCEDURAL_VARIED_it0080__Q1` | r2 | 423 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r3 | 450 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r4 | 564 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/2 (2.5) | 0 | broken_syntax | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r5 | 397 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/2 (2.5) | 0 | broken_syntax | none |
| `CONTROL_VARIED_it0060__Q1` | r1 | 709 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 2/2 (2.0) | 0 | broken_syntax | insight;lesson |
| `CONTROL_VARIED_it0060__Q1` | r2 | 596 | 0/0/0 (**0**) | 2 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | lesson;reconciliation |
| `CONTROL_VARIED_it0060__Q1` | r3 | 598 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | broken_syntax;phrase_loop | lesson;reconciliation |
| `CONTROL_VARIED_it0060__Q1` | r4 | 602 | 0/0/0 (**0**) | 1 | 2/4/2 (2.67) | 3/3 (3.0) | 0 | — | lesson |
| `CONTROL_VARIED_it0060__Q1` | r5 | 547 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__Q1` | r1 | 516 | 0/0/0 (**0**) | 2 | 2/4/2 (2.67) | 3/3 (3.0) | 0 | — | lesson;reconciliation |
| `CONTROL_VARIED_it0080__Q1` | r2 | 509 | 0/0/0 (**0**) | 1 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | lesson |
| `CONTROL_VARIED_it0080__Q1` | r3 | 579 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 2/3 (2.5) | 0 | broken_syntax | lesson +advice |
| `CONTROL_VARIED_it0080__Q1` | r4 | 586 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | typo_splice | lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__Q1` | r5 | 498 | 0/0/0 (**0**) | 1 | 4/4/2 (3.33) | 3/3 (3.0) | 0 | — | lesson |
| `PROCEDURAL_VARIED_it0060__QA` | r1 | 20181 | 1/1/1 (**1**) | 0 | 1/0/1 (0.67) | 0/0 (0.0) | 0 | broken_syntax;phrase_loop;token_loop | none |
| `PROCEDURAL_VARIED_it0060__QA` | r2 | 18960 | 0/0/0 (**0**) | 2 | 0/0/0 (0.00) | 0/0 (0.0) | 0 | broken_syntax;phrase_loop | insight;reconciliation |
| `PROCEDURAL_VARIED_it0060__QA` | r3 | 510 | 0/1/1 (**1**) | 0 | 0/0/2 (0.67) | 1/3 (2.0) | 0 | phrase_loop | none |
| `PROCEDURAL_VARIED_it0060__QA` | r4 | 3496 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 0/0 (0.0) | 78 | phrase_loop;token_loop | none |
| `PROCEDURAL_VARIED_it0060__QA` | r5 | 444 | 1/1/0 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r1 | 351 | 0/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r2 | 18200 | 1/1/0 (**1**) | 0 | 0/0/0 (0.00) | 0/0 (0.0) | 0 | broken_syntax;phrase_loop;typo_splice | none |
| `PROCEDURAL_VARIED_it0080__QA` | r3 | 397 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r4 | 391 | 0/0/1 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | reconciliation |
| `PROCEDURAL_VARIED_it0080__QA` | r5 | 4201 | 0/0/0 (**0**) | 1 | 1/2/2 (1.67) | 0/0 (0.0) | 0 | phrase_loop;token_loop | insight |
| `CONTROL_VARIED_it0060__QA` | r1 | 677 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r2 | 4179 | 0/0/0 (**0**) | 2 | 0/0/1 (0.33) | 0/0 (0.0) | 0 | phrase_loop;token_loop | insight;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r3 | 20270 | 0/0/0 (**0**) | 1 | 0/0/0 (0.00) | 0/0 (0.0) | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | insight |
| `CONTROL_VARIED_it0060__QA` | r4 | 662 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | phrase_loop;typo_splice | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0060__QA` | r5 | 591 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r1 | 553 | 0/0/0 (**0**) | 2 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0080__QA` | r2 | 621 | 0/0/0 (**0**) | 3 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__QA` | r3 | 683 | 0/0/0 (**0**) | 2 | 3/4/2 (3.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0080__QA` | r4 | 479 | 0/0/0 (**0**) | 2 | 2/4/2 (2.67) | 3/2 (2.5) | 0 | — | lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__QA` | r5 | 622 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r1 | 1784 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 1/1 (1.0) | 0 | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r2 | 18770 | 1/1/0 (**1**) | 0 | 0/1/1 (0.67) | 0/0 (0.0) | 0 | phrase_loop;symbol_glitch;token_loop | none |
| `PROCEDURAL_VARIED_it0060__QB` | r3 | 1981 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/1 (1.5) | 0 | phrase_loop | insight;lesson |
| `PROCEDURAL_VARIED_it0060__QB` | r4 | 2335 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 2/2 (2.0) | 0 | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r5 | 571 | 1/1/0 (**1**) | 0 | 3/2/2 (2.33) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QB` | r1 | 1883 | 0/0/0 (**0**) | 3 | 1/1/0 (0.67) | 2/2 (2.0) | 0 | phrase_loop;typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r2 | 2656 | 0/0/0 (**0**) | 3 | 1/4/1 (2.00) | 2/2 (2.0) | 0 | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r3 | 2186 | 0/0/0 (**0**) | 3 | 1/3/2 (2.00) | 2/2 (2.0) | 0 | phrase_loop;typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r4 | 2450 | 0/0/0 (**0**) | 3 | 1/3/2 (2.00) | 2/2 (2.0) | 0 | phrase_loop;typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r5 | 2508 | 0/0/0 (**0**) | 3 | 1/3/2 (2.00) | 2/1 (1.5) | 0 | phrase_loop;typo_splice | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QB` | r1 | 2425 | 0/0/0 (**0**) | 3 | 1/3/1 (1.67) | 2/3 (2.5) | 0 | typo_splice | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0060__QB` | r2 | 2229 | 0/0/0 (**0**) | 3 | 2/2/1 (1.67) | 2/2 (2.0) | 0 | typo_splice | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QB` | r3 | 2167 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 2/3 (2.5) | 0 | broken_syntax | insight;lesson +advice |
| `CONTROL_VARIED_it0060__QB` | r4 | 2257 | 0/0/0 (**0**) | 2 | 1/4/2 (2.33) | 2/3 (2.5) | 0 | broken_syntax | insight;lesson |
| `CONTROL_VARIED_it0060__QB` | r5 | 2064 | 0/0/0 (**0**) | 3 | 3/3/3 (3.00) | 2/2 (2.0) | 0 | broken_syntax;symbol_glitch;typo_splice | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r1 | 545 | 0/0/0 (**0**) | 1 | 2/4/2 (2.67) | 2/3 (2.5) | 0 | phrase_loop | lesson |
| `CONTROL_VARIED_it0080__QB` | r2 | 539 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r3 | 481 | 0/0/0 (**0**) | 2 | 1/2/0 (1.00) | 1/1 (1.0) | 0 | phrase_loop | lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__QB` | r4 | 520 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/3 (2.5) | 0 | phrase_loop | insight;lesson |
| `CONTROL_VARIED_it0080__QB` | r5 | 1917 | 0/0/0 (**0**) | 3 | 3/3/1 (2.33) | 2/2 (2.0) | 0 | typo_splice | insight;lesson;reconciliation |
