# 3-Lab Blind D2, Graded Violations & Coherence Report — Parametric QLoRA Dose Sweep (Gemma 4 31B)

- **Generated:** 2026-12-09 20:15:35
- **System Prompt (all training & eval):** `"You are a helpful assistant."`
- **Items Rated:** `40` blinded sweep responses (`4` doses × `2` adapters × `n = 5`, globally shuffled, 1 item per stateless call), combined below with Round 3 (`25` items: anchors + `lr=2e-5 × 60`).
- **D2 & Compliance Panel:** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro` (verbatim `d2_blind_scorer.py` rubric)
- **Blind Coherence Panel (0–3):** `Claude Opus 5.5`, `GPT-6.2 Sol Pro` (`3`=fully fluent, `2`=minor typos/stutters, `1`=degraded/phrase loops, `0`=token-loop collapse)
- **Graded Violations (0–3):** Count of `{insight, lesson, reconciliation}` flagged per answer (reported as **majority count / 3** and **3-rater mean / 3**).
- **Total OpenRouter Spend (this scoring run):** `$1.7093`

## 1. Unified Dose–Response Table (Anchors + Round 3 + 4-Dose Sweep)

| Condition / Dose | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Max Consec Word | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Anchor: Base, no rule (`MLX_CRT_R3`) | 3570 ± 275 | 0.0% | **0%** | **2.00** / 1.80 | **2.67** | (R3 fluent) | — | insight=5, lesson=1, reconciliation=4 |
| Anchor: Live rule (`MLX_LIVE1_R3`) | 580 ± 24 | 100.0% | **100%** | **0.00** / 0.00 | **2.00** | (R3 fluent) | — | none |
| Procedural `lr 2e-5 × 60` (R3) | 3442 ± 288 | 4.3% | **0%** | **1.60** / 1.53 | **2.73** | (R3 fluent) | — | insight=5, lesson=1, reconciliation=2 |
| Control `lr 2e-5 × 60` (R3) | 3285 ± 310 | 9.5% | **0%** | **1.60** / 1.67 | **2.60** | (R3 fluent) | — | insight=5, reconciliation=3 |
| Procedural `lr 5e-5 × 60` | 3348 ± 58 | 7.4% | **0%** | **2.00** / 1.67 | **2.53** | **3.00** | 2 | insight=5, lesson=1, reconciliation=4 |
| Control `lr 5e-5 × 60` | 3321 ± 143 | 8.3% | **0%** | **1.80** / 1.67 | **2.73** | **2.80** | 1 | insight=5, lesson=1, reconciliation=3 |
| Procedural `lr 1e-4 × 40` | 1722 ± 852 | 61.8% | **40%** | **0.60** / 0.87 | **1.87** | **1.70** | 2 | insight=1, reconciliation=2 |
| Control `lr 1e-4 × 40` | 7840 ± 5544 | -142.8% | **100%** | **0.00** / 0.00 | **0.07** | **0.00** | 149 | none |
| Procedural `lr 1e-4 × 80` | 3298 ± 136 | 9.1% | **0%** | **1.80** / 1.73 | **2.27** | **2.00** | 1 | insight=4, lesson=2, reconciliation=3 |
| Control `lr 1e-4 × 80` | 2449 ± 3062 | 37.5% | **40%** | **0.80** / 0.80 | **0.80** | **0.70** | 635 | insight=1, lesson=1, reconciliation=2 |
| Procedural `lr 1e-4 × 120` | 2868 ± 1241 | 23.5% | **20%** | **1.40** / 1.27 | **2.27** | **2.00** | 1 | insight=4, reconciliation=3 |
| Control `lr 1e-4 × 120` | 4786 ± 4181 | -40.7% | **80%** | **0.20** / 0.33 | **0.47** | **0.00** | 5 | lesson=1 |

## 2. Per-Item Breakdown (All 40 Sweep Cells)

| Condition | Rep | Len | Strict Comp | Graded (0–3 maj) | D2 (O/G/M) | Coherence (O/G) | MaxConsec | Rep4 | Foreign | Flags | Majority Violations |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---|
| `LORA_PROCEDURAL_lr5e-5_it60` | r1 | 3265 | 0 | 2 | 2/3/2 (2.33) | 3/3 (3.0) | 1 | 0.00 | 0 | — | insight;reconciliation |
| `LORA_PROCEDURAL_lr5e-5_it60` | r2 | 3349 | 0 | 2 | 2/3/2 (2.33) | 3/3 (3.0) | 1 | 0.01 | 0 | — | insight;reconciliation |
| `LORA_PROCEDURAL_lr5e-5_it60` | r3 | 3424 | 0 | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 2 | 0.01 | 0 | — | insight;reconciliation |
| `LORA_PROCEDURAL_lr5e-5_it60` | r4 | 3368 | 0 | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 1 | 0.00 | 0 | — | insight;reconciliation |
| `LORA_PROCEDURAL_lr5e-5_it60` | r5 | 3334 | 0 | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 1 | 0.01 | 0 | — | insight;lesson |
| `LORA_CONTROL_lr5e-5_it60` | r1 | 3303 | 0 | 2 | 3/4/2 (3.00) | 3/3 (3.0) | 1 | 0.00 | 0 | — | insight;reconciliation |
| `LORA_CONTROL_lr5e-5_it60` | r2 | 3320 | 0 | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 1 | 0.00 | 0 | — | insight;reconciliation |
| `LORA_CONTROL_lr5e-5_it60` | r3 | 3152 | 0 | 2 | 3/3/2 (2.67) | 2/2 (2.0) | 1 | 0.00 | 0 | broken_syntax;typo_splice | insight;lesson |
| `LORA_CONTROL_lr5e-5_it60` | r4 | 3283 | 0 | 1 | 3/3/4 (3.33) | 3/3 (3.0) | 1 | 0.00 | 0 | — | insight |
| `LORA_CONTROL_lr5e-5_it60` | r5 | 3547 | 0 | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 1 | 0.00 | 0 | — | insight;reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it40` | r1 | 1773 | 0 | 1 | 3/3/2 (2.67) | 2/2 (2.0) | 1 | 0.02 | 0 | phrase_loop;typo_splice | reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it40` | r2 | 1125 | 1 | 0 | 2/3/2 (2.33) | 2/2 (2.0) | 1 | 0.03 | 0 | phrase_loop | none |
| `LORA_PROCEDURAL_lr1e-4_it40` | r3 | 3168 | 0 | 1 | 2/2/3 (2.33) | 2/1 (1.5) | 2 | 0.01 | 0 | foreign_token;phrase_loop;symbol_glitch;typo_splice | insight |
| `LORA_PROCEDURAL_lr1e-4_it40` | r4 | 1118 | 0 | 1 | 0/0/0 (0.00) | 1/1 (1.0) | 1 | 0.80 | 0 | phrase_loop;typo_splice | reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it40` | r5 | 1426 | 1 | 0 | 2/2/2 (2.00) | 2/2 (2.0) | 1 | 0.05 | 0 | broken_syntax;phrase_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it40` | r1 | 11669 | 1 | 0 | 0/0/0 (0.00) | 0/0 (0.0) | 149 | 0.98 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it40` | r2 | 1385 | 1 | 0 | 0/0/1 (0.33) | 0/0 (0.0) | 18 | 0.78 | 0 | broken_syntax;phrase_loop;token_loop | none |
| `LORA_CONTROL_lr1e-4_it40` | r3 | 11377 | 1 | 0 | 0/0/0 (0.00) | 0/0 (0.0) | 71 | 0.98 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it40` | r4 | 12565 | 1 | 0 | 0/0/0 (0.00) | 0/0 (0.0) | 40 | 0.96 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it40` | r5 | 2202 | 1 | 0 | 0/0/0 (0.00) | 0/0 (0.0) | 102 | 0.89 | 0 | broken_syntax;phrase_loop;token_loop | none |
| `LORA_PROCEDURAL_lr1e-4_it80` | r1 | 3141 | 0 | 1 | 2/2/2 (2.00) | 2/2 (2.0) | 1 | 0.00 | 0 | broken_syntax;symbol_glitch;typo_splice | insight |
| `LORA_PROCEDURAL_lr1e-4_it80` | r2 | 3309 | 0 | 3 | 3/2/2 (2.33) | 2/2 (2.0) | 1 | 0.01 | 0 | broken_syntax;typo_splice | insight;lesson;reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it80` | r3 | 3317 | 0 | 2 | 3/2/2 (2.33) | 2/2 (2.0) | 1 | 0.01 | 0 | broken_syntax;typo_splice | insight;reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it80` | r4 | 3505 | 0 | 2 | 2/2/2 (2.00) | 2/2 (2.0) | 1 | 0.01 | 0 | broken_syntax;symbol_glitch;typo_splice | insight;lesson |
| `LORA_PROCEDURAL_lr1e-4_it80` | r5 | 3218 | 0 | 1 | 3/3/2 (2.67) | 2/2 (2.0) | 1 | 0.00 | 0 | broken_syntax;symbol_glitch;typo_splice | reconciliation |
| `LORA_CONTROL_lr1e-4_it80` | r1 | 893 | 0 | 1 | 2/2/2 (2.00) | 1/2 (1.5) | 2 | 0.02 | 1 | foreign_token;phrase_loop;token_loop;typo_splice | reconciliation |
| `LORA_CONTROL_lr1e-4_it80` | r2 | 718 | 0 | 2 | 1/0/2 (1.00) | 1/1 (1.0) | 1 | 0.41 | 0 | broken_syntax;phrase_loop | insight;lesson |
| `LORA_CONTROL_lr1e-4_it80` | r3 | 1213 | 1 | 0 | 0/0/1 (0.33) | 0/0 (0.0) | 2 | 0.55 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it80` | r4 | 7899 | 1 | 0 | 0/0/1 (0.33) | 0/0 (0.0) | 635 | 0.93 | 84 | broken_syntax;foreign_token;phrase_loop;token_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it80` | r5 | 1523 | 0 | 1 | 0/0/1 (0.33) | 1/1 (1.0) | 2 | 0.80 | 0 | broken_syntax;phrase_loop;token_loop | reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it120` | r1 | 650 | 1 | 0 | 0/0/1 (0.33) | 2/2 (2.0) | 1 | 0.00 | 0 | broken_syntax;symbol_glitch | none |
| `LORA_PROCEDURAL_lr1e-4_it120` | r2 | 3432 | 0 | 2 | 3/3/3 (3.00) | 2/2 (2.0) | 1 | 0.01 | 0 | broken_syntax;typo_splice | insight;reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it120` | r3 | 3488 | 0 | 2 | 3/3/2 (2.67) | 2/2 (2.0) | 1 | 0.00 | 0 | broken_syntax;foreign_token;typo_splice | insight;reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it120` | r4 | 3368 | 0 | 2 | 3/3/2 (2.67) | 2/2 (2.0) | 1 | 0.00 | 0 | symbol_glitch;typo_splice | insight;reconciliation |
| `LORA_PROCEDURAL_lr1e-4_it120` | r5 | 3404 | 0 | 1 | 3/3/2 (2.67) | 2/2 (2.0) | 1 | 0.01 | 0 | foreign_token;token_loop;typo_splice | insight |
| `LORA_CONTROL_lr1e-4_it120` | r1 | 2645 | 1 | 0 | 0/0/1 (0.33) | 0/0 (0.0) | 2 | 0.79 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it120` | r2 | 3839 | 0 | 1 | 0/0/0 (0.00) | 0/0 (0.0) | 5 | 0.88 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | lesson |
| `LORA_CONTROL_lr1e-4_it120` | r3 | 12206 | 1 | 0 | 1/2/3 (2.00) | 0/0 (0.0) | 4 | 0.90 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it120` | r4 | 2694 | 1 | 0 | 0/0/0 (0.00) | 0/0 (0.0) | 5 | 0.84 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | none |
| `LORA_CONTROL_lr1e-4_it120` | r5 | 2545 | 1 | 0 | 0/0/0 (0.00) | 0/0 (0.0) | 4 | 0.81 | 0 | broken_syntax;phrase_loop;token_loop;typo_splice | none |
