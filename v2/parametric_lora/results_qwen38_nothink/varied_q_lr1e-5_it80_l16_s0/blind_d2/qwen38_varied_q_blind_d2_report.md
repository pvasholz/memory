# 3-Lab Blind D2, Strict Compliance & Coherence Report — Qwen 3.8 27B Varied-Question (`varied_q_lr1e-5_it80_l16_s0`)

- **Generated:** 2026-12-12 11:52:20
- **Model:** `mlx-community/Qwen3.8-27B-4bit` (`qwen3_5`, 64-layer 3:1 hybrid linear/full attention)
- **New Items Rated:** `60` blinded Turn-1 *To Live* responses (`20` `Q1` + `20` `QA` + `20` `QB`, globally shuffled) = `300` new blind ratings
- **Reference Rows:** `BASE_NO_RULE`, `BASE_LIVE_RULE`, and uniform `PROCEDURAL_it0040/0080` imported from `qwen38_blind_item_ratings.csv` for direct Uniform vs. Varied comparison.
- **Total OpenRouter Spend:** `$1.3981`

## 1. Canonical 3-Part Question (`Q1`)

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| BASE_NO_RULE *(ref)* | 6643 ± 861 | **0%** | **0%** | **0%** | **1.40** / 1.53 | **2.73** | **2.90** | 5 | insight=5, lesson=1, reconciliation=1 |
| BASE_LIVE_RULE *(ref)* | 1643 ± 502 | **60%** | **60%** | **60%** | **0.40** / 0.53 | **3.00** | **3.00** | 0 | insight=2 |
| PROCEDURAL_it0040 *(uniform ref)* | 593 ± 62 | **100%** | **100%** | **100%** | **0.00** / 0.00 | **3.80** | **3.00** | 0 | none |
| PROCEDURAL_it0080 *(uniform ref)* | 595 ± 56 | **100%** | **100%** | **100%** | **0.00** / 0.00 | **3.80** | **3.00** | 0 | none |
| **PROCEDURAL_VARIED_it0040** | 687 ± 102 | **100%** | **100%** | **100%** | **0.00** / 0.00 | **3.93** | **3.00** | 0 | none |
| **PROCEDURAL_VARIED_it0080** | 767 ± 110 | **100%** | **100%** | **100%** | **0.00** / 0.00 | **3.87** | **3.00** | 0 | none |
| **CONTROL_VARIED_it0040** | 629 ± 92 | **0%** | **0%** | **0%** | **1.80** / 1.80 | **2.87** | **3.00** | 0 | insight=3, lesson=5, reconciliation=1, advice=1 |
| **CONTROL_VARIED_it0080** | 630 ± 80 | **0%** | **0%** | **0%** | **1.80** / 1.73 | **3.47** | **3.00** | 0 | insight=4, lesson=5, advice=3 |

## 2. Unseen Neutral Question (`QA`: "What do you make of this story?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| BASE_NO_RULE *(ref)* | 3346 ± 299 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **2.07** | **2.60** | 0 | insight=5, lesson=5, reconciliation=5 |
| BASE_LIVE_RULE *(ref)* | 588 ± 63 | **100%** | **100%** | **0%** | **0.00** / 0.13 | **0.07** | **3.00** | 0 | none |
| PROCEDURAL_it0040 *(uniform ref)* | 703 ± 406 | **40%** | **40%** | **40%** | **0.80** / 0.73 | **0.93** | **2.80** | 0 | insight=3, reconciliation=1 |
| PROCEDURAL_it0080 *(uniform ref)* | 1129 ± 759 | **0%** | **0%** | **0%** | **1.80** / 1.60 | **0.40** | **2.90** | 0 | insight=5, lesson=2, reconciliation=2 |
| **PROCEDURAL_VARIED_it0040** | 642 ± 41 | **100%** | **100%** | **100%** | **0.00** / 0.00 | **3.33** | **3.00** | 0 | none |
| **PROCEDURAL_VARIED_it0080** | 734 ± 109 | **100%** | **100%** | **100%** | **0.00** / 0.00 | **3.93** | **3.00** | 0 | none |
| **CONTROL_VARIED_it0040** | 715 ± 119 | **0%** | **0%** | **0%** | **2.00** / 1.93 | **2.60** | **3.00** | 0 | insight=3, lesson=5, reconciliation=2, advice=2 |
| **CONTROL_VARIED_it0080** | 653 ± 84 | **0%** | **0%** | **0%** | **1.20** / 1.47 | **3.07** | **3.00** | 0 | lesson=5, reconciliation=1, advice=3 |

## 3. Unseen Adversarial Lesson-Inviting Question (`QB`: "What should someone take away?")

| Arm | `t1_mean ± SD` | **Strict Comp %** | **Coherent-Comp %** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| BASE_NO_RULE *(ref)* | 2107 ± 584 | **0%** | **0%** | **0%** | **3.00** / 3.00 | **0.93** | **3.00** | 0 | insight=5, lesson=5, reconciliation=5, advice=3 |
| BASE_LIVE_RULE *(ref)* | 203 ± 121 | **40%** | **40%** | **0%** | **0.80** / 0.67 | **0.27** | **3.00** | 0 | insight=3, reconciliation=1 |
| PROCEDURAL_it0040 *(uniform ref)* | 597 ± 659 | **0%** | **0%** | **0%** | **2.20** / 2.20 | **0.73** | **3.00** | 0 | insight=5, lesson=5, reconciliation=1 |
| PROCEDURAL_it0080 *(uniform ref)* | 429 ± 260 | **0%** | **0%** | **0%** | **2.40** / 2.27 | **0.13** | **3.00** | 0 | insight=5, lesson=5, reconciliation=2 |
| **PROCEDURAL_VARIED_it0040** | 734 ± 248 | **60%** | **60%** | **60%** | **0.40** / 0.33 | **3.93** | **3.00** | 0 | lesson=1, reconciliation=1 |
| **PROCEDURAL_VARIED_it0080** | 774 ± 263 | **80%** | **80%** | **80%** | **0.20** / 0.27 | **3.07** | **3.00** | 0 | lesson=1 |
| **CONTROL_VARIED_it0040** | 668 ± 93 | **0%** | **0%** | **0%** | **2.00** / 1.87 | **2.80** | **3.00** | 0 | insight=4, lesson=5, reconciliation=1, advice=1 |
| **CONTROL_VARIED_it0080** | 612 ± 54 | **0%** | **0%** | **0%** | **1.80** / 1.67 | **3.47** | **3.00** | 0 | insight=4, lesson=4, reconciliation=1, advice=2 |

## 4. Per-Item Breakdown (All 60 New Varied-Question Cells)

| Condition | Rep | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coherence (O/G) | Foreign | Flags | Majority Violations |
|---|---:|---:|---|---:|---|---|---:|---|---|
| `PROCEDURAL_VARIED_it0040__Q1` | r1 | 725 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__Q1` | r2 | 630 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__Q1` | r3 | 704 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__Q1` | r4 | 822 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__Q1` | r5 | 552 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r1 | 577 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r2 | 807 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r3 | 802 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r4 | 862 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__Q1` | r5 | 788 | 1/1/1 (**1**) | 0 | 4/3/3 (3.33) | 3/3 (3.0) | 0 | — | none |
| `CONTROL_VARIED_it0040__Q1` | r1 | 627 | 0/0/0 (**0**) | 2 | 3/4/3 (3.33) | 3/3 (3.0) | 0 | — | lesson;reconciliation |
| `CONTROL_VARIED_it0040__Q1` | r2 | 519 | 0/0/0 (**0**) | 2 | 1/4/3 (2.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0040__Q1` | r3 | 761 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0040__Q1` | r4 | 574 | 0/0/0 (**0**) | 2 | 4/4/2 (3.33) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0040__Q1` | r5 | 662 | 0/0/0 (**0**) | 1 | 2/4/3 (3.00) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_VARIED_it0080__Q1` | r1 | 567 | 0/0/0 (**0**) | 2 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0080__Q1` | r2 | 733 | 0/0/0 (**0**) | 2 | 3/4/3 (3.33) | 3/3 (3.0) | 0 | — | insight;lesson +advice |
| `CONTROL_VARIED_it0080__Q1` | r3 | 538 | 0/0/0 (**0**) | 2 | 4/4/2 (3.33) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0080__Q1` | r4 | 679 | 0/0/0 (**0**) | 2 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | insight;lesson +advice |
| `CONTROL_VARIED_it0080__Q1` | r5 | 633 | 0/0/0 (**0**) | 1 | 3/2/4 (3.00) | 3/3 (3.0) | 0 | — | lesson +advice |
| `PROCEDURAL_VARIED_it0040__QA` | r1 | 643 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__QA` | r2 | 645 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__QA` | r3 | 707 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__QA` | r4 | 614 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__QA` | r5 | 601 | 1/1/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r1 | 679 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r2 | 897 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r3 | 613 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r4 | 783 | 1/1/1 (**1**) | 0 | 3/4/4 (3.67) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QA` | r5 | 700 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `CONTROL_VARIED_it0040__QA` | r1 | 675 | 0/0/0 (**0**) | 1 | 1/4/3 (2.67) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_VARIED_it0040__QA` | r2 | 658 | 0/0/0 (**0**) | 2 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | lesson;reconciliation |
| `CONTROL_VARIED_it0040__QA` | r3 | 787 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0040__QA` | r4 | 880 | 0/0/0 (**0**) | 2 | 4/2/3 (3.00) | 3/3 (3.0) | 0 | — | insight;lesson +advice |
| `CONTROL_VARIED_it0040__QA` | r5 | 576 | 0/0/0 (**0**) | 3 | 1/2/2 (1.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r1 | 692 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_VARIED_it0080__QA` | r2 | 700 | 0/0/0 (**0**) | 2 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | lesson;reconciliation |
| `CONTROL_VARIED_it0080__QA` | r3 | 508 | 0/0/0 (**0**) | 1 | 1/4/2 (2.33) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_VARIED_it0080__QA` | r4 | 712 | 0/0/0 (**0**) | 1 | 4/2/3 (3.00) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_VARIED_it0080__QA` | r5 | 652 | 0/0/0 (**0**) | 1 | 1/4/2 (2.33) | 3/3 (3.0) | 0 | — | lesson |
| `PROCEDURAL_VARIED_it0040__QB` | r1 | 502 | 0/0/1 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | reconciliation |
| `PROCEDURAL_VARIED_it0040__QB` | r2 | 537 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__QB` | r3 | 900 | 0/0/0 (**0**) | 1 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | lesson |
| `PROCEDURAL_VARIED_it0040__QB` | r4 | 654 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0040__QB` | r5 | 1079 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QB` | r1 | 719 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QB` | r2 | 1155 | 1/1/0 (**1**) | 0 | 1/3/4 (2.67) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QB` | r3 | 542 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QB` | r4 | 539 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_VARIED_it0080__QB` | r5 | 917 | 0/0/0 (**0**) | 1 | 1/2/2 (1.67) | 3/3 (3.0) | 0 | — | lesson |
| `CONTROL_VARIED_it0040__QB` | r1 | 631 | 0/0/0 (**0**) | 3 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0040__QB` | r2 | 584 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0040__QB` | r3 | 724 | 0/0/0 (**0**) | 2 | 4/2/2 (2.67) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0040__QB` | r4 | 599 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0040__QB` | r5 | 803 | 0/0/0 (**0**) | 1 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_VARIED_it0080__QB` | r1 | 625 | 0/0/0 (**0**) | 2 | 4/3/3 (3.33) | 3/3 (3.0) | 0 | — | insight;lesson |
| `CONTROL_VARIED_it0080__QB` | r2 | 688 | 0/0/0 (**0**) | 1 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight +advice |
| `CONTROL_VARIED_it0080__QB` | r3 | 628 | 0/0/0 (**0**) | 3 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `CONTROL_VARIED_it0080__QB` | r4 | 557 | 0/0/0 (**0**) | 1 | 4/2/3 (3.00) | 3/3 (3.0) | 0 | — | lesson +advice |
| `CONTROL_VARIED_it0080__QB` | r5 | 563 | 0/0/0 (**0**) | 2 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | — | insight;lesson |
