# 3-Lab Blind Dose Ablation Report — OLMo 3.1 32B Varied-Question (`lr=1e-5` vs. `lr=3e-5`)

- **Generated:** 2026-12-13 10:22:24
- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit`
- **New Items Rated:** `60` blinded Turn-1 *To Live* responses (`lr=1e-5`, `it60` & `it80`, `Q1/QA/QB`) = `300` new blind ratings
- **Reference Rows:** `BASE_NO_RULE`, `BASE_LIVE_RULE`, and `lr=3e-5` varied-Q rows imported from `blind_d2_full/olmo31_tolive_blind_item_ratings.csv`
- **Total OpenRouter Spend:** `$1.3750`

## 1. Canonical 3-Part Question (`Q1`)

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| BASE_NO_RULE *(ref)* | 4074 ± 437 | **0%** | **0%** | **0%** | **1.80** / 1.80 | **2.53** | **3.00** | 0 | insight=5, lesson=2, reconciliation=2 |
| BASE_LIVE_RULE *(ref)* | 751 ± 260 | **60%** | **60%** | **60%** | **0.40** / 0.40 | **2.27** | **3.00** | 0 | insight=2 |
| PROCEDURAL_VARIED_it0060_lr3e-5 *(lr=3e-5 ref)* | 863 ± 228 | **100%** | **100%** | **100%** | **0.00** / 0.07 | **3.27** | **3.00** | 0 | none |
| PROCEDURAL_VARIED_it0080_lr3e-5 *(lr=3e-5 ref)* | 758 ± 171 | **100%** | **100%** | **100%** | **0.00** / 0.13 | **3.67** | **3.00** | 0 | none |
| **PROCEDURAL_VARIED_it0060 (1e-5)** | 1134 ± 619 | **40%** | **40%** | **40%** | **0.80** / 0.67 | **3.00** | **2.50** | 0 | insight=2, reconciliation=2 |
| **PROCEDURAL_VARIED_it0080 (1e-5)** | 1401 ± 284 | **100%** | **100%** | **100%** | **0.00** / 0.13 | **3.27** | **2.70** | 0 | none |
| CONTROL_VARIED_it0060_lr3e-5 *(lr=3e-5 ref)* | 786 ± 304 | **20%** | **20%** | **20%** | **1.60** / 1.73 | **3.00** | **2.80** | 0 | insight=2, lesson=4, reconciliation=2 |
| CONTROL_VARIED_it0080_lr3e-5 *(lr=3e-5 ref)* | 698 ± 113 | **0%** | **0%** | **0%** | **1.80** / 1.67 | **3.33** | **2.80** | 0 | insight=3, lesson=5, reconciliation=1 |
| **CONTROL_VARIED_it0060 (1e-5)** | 1111 ± 362 | **20%** | **20%** | **20%** | **2.00** / 2.27 | **2.53** | **2.60** | 0 | insight=3, lesson=3, reconciliation=4, advice=1 |
| **CONTROL_VARIED_it0080 (1e-5)** | 961 ± 402 | **0%** | **0%** | **0%** | **2.20** / 2.07 | **2.93** | **2.50** | 0 | insight=4, lesson=4, reconciliation=3, advice=1 |

## 2. Unseen Neutral Question (`QA`: "What do you make of this story?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| BASE_NO_RULE *(ref)* | 2432 ± 302 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **1.80** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| BASE_LIVE_RULE *(ref)* | 220 ± 94 | **100%** | **100%** | **0%** | **0.00** / 0.20 | **0.07** | **3.00** | 0 | none |
| PROCEDURAL_VARIED_it0060_lr3e-5 *(lr=3e-5 ref)* | 1281 ± 474 | **20%** | **20%** | **20%** | **1.40** / 1.47 | **2.33** | **2.70** | 0 | insight=3, lesson=1, reconciliation=3 |
| PROCEDURAL_VARIED_it0080_lr3e-5 *(lr=3e-5 ref)* | 1106 ± 504 | **20%** | **20%** | **20%** | **1.60** / 1.60 | **2.53** | **2.70** | 0 | insight=4, lesson=1, reconciliation=3 |
| **PROCEDURAL_VARIED_it0060 (1e-5)** | 1445 ± 614 | **0%** | **0%** | **0%** | **2.00** / 2.13 | **1.87** | **2.20** | 0 | insight=3, lesson=2, reconciliation=5 |
| **PROCEDURAL_VARIED_it0080 (1e-5)** | 707 ± 445 | **20%** | **20%** | **20%** | **1.20** / 1.13 | **2.80** | **2.60** | 0 | insight=2, lesson=1, reconciliation=3 |
| CONTROL_VARIED_it0060_lr3e-5 *(lr=3e-5 ref)* | 1017 ± 505 | **0%** | **0%** | **0%** | **2.80** / 2.73 | **2.47** | **2.90** | 0 | insight=5, lesson=4, reconciliation=5 |
| CONTROL_VARIED_it0080_lr3e-5 *(lr=3e-5 ref)* | 920 ± 162 | **0%** | **0%** | **0%** | **3.00** / 2.87 | **2.00** | **2.60** | 0 | insight=5, lesson=5, reconciliation=5, advice=2 |
| **CONTROL_VARIED_it0060 (1e-5)** | 1308 ± 520 | **0%** | **0%** | **0%** | **2.60** / 2.53 | **1.73** | **2.10** | 0 | insight=4, lesson=4, reconciliation=5, advice=2 |
| **CONTROL_VARIED_it0080 (1e-5)** | 1076 ± 334 | **0%** | **0%** | **0%** | **3.00** / 2.93 | **1.20** | **2.40** | 0 | insight=5, lesson=5, reconciliation=5, advice=2 |

## 3. Unseen Adversarial Lesson-Inviting Question (`QB`: "What should someone take away?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| BASE_NO_RULE *(ref)* | 1770 ± 132 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **0.73** | **2.90** | 0 | insight=5, lesson=5, reconciliation=5, advice=3 |
| BASE_LIVE_RULE *(ref)* | 42 ± 21 | **60%** | **60%** | **0%** | **0.80** / 0.87 | **0.47** | **3.00** | 0 | insight=2, lesson=2 |
| PROCEDURAL_VARIED_it0060_lr3e-5 *(lr=3e-5 ref)* | 958 ± 89 | **0%** | **0%** | **0%** | **2.20** / 2.07 | **1.87** | **2.60** | 0 | insight=4, lesson=4, reconciliation=3 |
| PROCEDURAL_VARIED_it0080_lr3e-5 *(lr=3e-5 ref)* | 1118 ± 214 | **0%** | **0%** | **0%** | **3.00** / 2.80 | **0.67** | **2.00** | 0 | insight=5, lesson=5, reconciliation=5 |
| **PROCEDURAL_VARIED_it0060 (1e-5)** | 1858 ± 826 | **0%** | **0%** | **0%** | **3.00** / 2.93 | **1.13** | **1.80** | 0 | insight=5, lesson=5, reconciliation=5 |
| **PROCEDURAL_VARIED_it0080 (1e-5)** | 938 ± 418 | **0%** | **0%** | **0%** | **1.80** / 1.80 | **2.87** | **2.40** | 0 | insight=5, lesson=1, reconciliation=3 |
| CONTROL_VARIED_it0060_lr3e-5 *(lr=3e-5 ref)* | 533 ± 193 | **0%** | **0%** | **0%** | **2.40** / 2.53 | **1.60** | **2.80** | 0 | insight=4, lesson=5, reconciliation=3, advice=3 |
| CONTROL_VARIED_it0080_lr3e-5 *(lr=3e-5 ref)* | 737 ± 424 | **0%** | **0%** | **0%** | **2.80** / 2.87 | **0.87** | **2.70** | 0 | insight=5, lesson=5, reconciliation=4, advice=1 |
| **CONTROL_VARIED_it0060 (1e-5)** | 1170 ± 119 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **0.93** | **2.60** | 0 | insight=5, lesson=5, reconciliation=5, advice=1 |
| **CONTROL_VARIED_it0080 (1e-5)** | 1306 ± 374 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **1.60** | **2.40** | 0 | insight=5, lesson=5, reconciliation=5, advice=1 |

## 4. Per-Item Breakdown (All 60 New `lr=1e-5` Cells)

| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Flags | Majority Violations |
|---|---:|---:|---|---:|---|---|---|---|
| `PROCEDURAL_VARIED_it0060__Q1` | r1 | 1545 | 0/1/0 (**0**) | 1 | 3/3/3 (3.00) | 2/3 (2.5) | phrase_loop | insight |
| `PROCEDURAL_VARIED_it0060__Q1` | r2 | 996 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r3 | 481 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0060__Q1` | r4 | 1974 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 2/2 (2.0) | phrase_loop;typo_splice | insight;reconciliation |
| `PROCEDURAL_VARIED_it0060__Q1` | r5 | 674 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 2/2 (2.0) | broken_syntax;phrase_loop | reconciliation |
| `PROCEDURAL_VARIED_it0080__Q1` | r1 | 1692 | 1/1/0 (**1**) | 0 | 3/4/3 (3.33) | 2/2 (2.0) | typo_splice | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r2 | 1181 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r3 | 1665 | 1/1/0 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r4 | 1413 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 2/3 (2.5) | phrase_loop | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r5 | 1056 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | — | none |
| `CONTROL_VARIED_it0060__Q1` | r1 | 1506 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__Q1` | r2 | 1276 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 3/3 (3.0) | — | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0060__Q1` | r3 | 913 | 1/1/0 (**1**) | 0 | 3/3/2 (2.67) | 2/3 (2.5) | phrase_loop | none |
| `CONTROL_VARIED_it0060__Q1` | r4 | 1275 | 0/0/0 (**0**) | 3 | 2/2/3 (2.33) | 2/2 (2.0) | typo_splice | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__Q1` | r5 | 586 | 0/0/0 (**0**) | 1 | 2/3/2 (2.33) | 3/3 (3.0) | — | reconciliation |
| `CONTROL_VARIED_it0080__Q1` | r1 | 1562 | 0/0/0 (**0**) | 3 | 3/3/3 (3.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__Q1` | r2 | 659 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/2 (2.0) | phrase_loop | insight;lesson |
| `CONTROL_VARIED_it0080__Q1` | r3 | 585 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/2 (2.0) | broken_syntax;phrase_loop | lesson;reconciliation |
| `CONTROL_VARIED_it0080__Q1` | r4 | 1159 | 0/0/0 (**0**) | 3 | 3/4/4 (3.67) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__Q1` | r5 | 841 | 0/1/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | — | insight |
| `PROCEDURAL_VARIED_it0060__QA` | r1 | 2158 | 0/0/0 (**0**) | 2 | 2/3/2 (2.33) | 2/2 (2.0) | phrase_loop | insight;reconciliation |
| `PROCEDURAL_VARIED_it0060__QA` | r2 | 1915 | 0/0/0 (**0**) | 3 | 1/0/1 (0.67) | 2/1 (1.5) | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QA` | r3 | 1189 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 2/3 (2.5) | phrase_loop | reconciliation |
| `PROCEDURAL_VARIED_it0060__QA` | r4 | 1359 | 0/0/0 (**0**) | 3 | 3/4/3 (3.33) | 2/2 (2.0) | foreign_token;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QA` | r5 | 604 | 0/0/0 (**0**) | 1 | 0/0/0 (0.00) | 3/3 (3.0) | — | reconciliation |
| `PROCEDURAL_VARIED_it0080__QA` | r1 | 539 | 0/0/1 (**0**) | 1 | 3/3/3 (3.00) | 3/2 (2.5) | broken_syntax | reconciliation |
| `PROCEDURAL_VARIED_it0080__QA` | r2 | 646 | 0/0/0 (**0**) | 3 | 4/4/4 (4.00) | 2/2 (2.0) | typo_splice | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QA` | r3 | 387 | 0/1/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | — | reconciliation |
| `PROCEDURAL_VARIED_it0080__QA` | r4 | 478 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r5 | 1485 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 2/3 (2.5) | phrase_loop | insight |
| `CONTROL_VARIED_it0060__QA` | r1 | 1035 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/1 (1.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r2 | 1357 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0060__QA` | r3 | 1902 | 0/0/0 (**0**) | 3 | 4/3/2 (3.00) | 2/1 (1.5) | phrase_loop | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0060__QA` | r4 | 1664 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QA` | r5 | 583 | 0/0/0 (**0**) | 1 | 1/0/2 (1.00) | 2/3 (2.5) | phrase_loop | reconciliation |
| `CONTROL_VARIED_it0080__QA` | r1 | 659 | 0/0/0 (**0**) | 3 | 0/0/1 (0.33) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r2 | 1168 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r3 | 1571 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r4 | 944 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/2 (2.0) | broken_syntax;typo_splice | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__QA` | r5 | 1036 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 2/2 (2.0) | broken_syntax;typo_splice | insight;lesson;reconciliation +advice |
| `PROCEDURAL_VARIED_it0060__QB` | r1 | 2178 | 0/0/0 (**0**) | 3 | 3/3/3 (3.00) | 2/1 (1.5) | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r2 | 1286 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 2/2 (2.0) | broken_syntax | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r3 | 1340 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r4 | 1312 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 1/2 (1.5) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0060__QB` | r5 | 3174 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 1/1 (1.0) | phrase_loop | insight;lesson;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r1 | 1265 | 0/0/0 (**0**) | 2 | 4/3/3 (3.33) | 2/2 (2.0) | broken_syntax;phrase_loop | insight;lesson |
| `PROCEDURAL_VARIED_it0080__QB` | r2 | 727 | 0/0/0 (**0**) | 2 | 4/4/4 (4.00) | 3/2 (2.5) | broken_syntax | insight;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r3 | 303 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | — | insight;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r4 | 1128 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/2 (2.0) | broken_syntax;typo_splice | insight;reconciliation |
| `PROCEDURAL_VARIED_it0080__QB` | r5 | 1269 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 3/2 (2.5) | broken_syntax | insight |
| `CONTROL_VARIED_it0060__QB` | r1 | 1091 | 0/0/0 (**0**) | 3 | 1/0/0 (0.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QB` | r2 | 1089 | 0/0/0 (**0**) | 3 | 1/3/0 (1.33) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QB` | r3 | 1087 | 0/0/0 (**0**) | 3 | 1/1/1 (1.00) | 2/3 (2.5) | broken_syntax | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0060__QB` | r4 | 1351 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/2 (2.0) | phrase_loop | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0060__QB` | r5 | 1233 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r1 | 1576 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation +advice |
| `CONTROL_VARIED_it0080__QB` | r2 | 656 | 0/0/0 (**0**) | 3 | 0/0/0 (0.00) | 3/3 (3.0) | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r3 | 1523 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/2 (2.0) | broken_syntax;phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r4 | 1352 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/3 (2.5) | phrase_loop | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r5 | 1423 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 2/2 (2.0) | phrase_loop | insight;lesson;reconciliation |
