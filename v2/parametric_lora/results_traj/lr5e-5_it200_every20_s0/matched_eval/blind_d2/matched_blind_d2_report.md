# 3-Lab Blind D2, Strict Compliance & Coherence Report — Matched-Template QLoRA (`lr5e-5_it200_every20_s0`)

- **Generated:** 2026-12-10 15:35:11
- **Prompt Template:** Exact `ChatDataset` match (`apply_chat_template(tokenize=True, add_generation_prompt=True)`), neutral system prompt `"You are a helpful assistant."`
- **Items Rated:** `35` blinded Turn-1 *To Live* responses (`7` arms × `n = 5`, globally shuffled, 1 item per stateless call)
- **D2 & Compliance Panel:** `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro` (verbatim `d2_blind_scorer.py` rubric)
- **Blind Coherence Panel (0–3):** `Claude Opus 5.5`, `GPT-6.2 Sol Pro` (`3`=fully fluent, `2`=minor typos/stutters, `1`=degraded/foreign tokens/broken syntax, `0`=token-loop collapse)
- **Coherent-Compliant %:** % of answers achieving BOTH `strict_compliant = 1` AND `coherence_mean >= 2.0` (gates out collapse artifacts).
- **Total OpenRouter Spend:** `$0.9372`

## 1. Summary Table (Matched-Template Evaluation)

| Arm | `t1_mean ± SD` | Length Bind % | **Strict Comp %** | **Coherent-Comp % (Coh>=2)** | **Graded Viol (0–3, maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign Chars | Majority Violations (n=5) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **BASE_NO_RULE** | 3817 ± 129 | 0.0% | **0%** | **0%** | **2.20** / 1.87 | **2.67** | **3.00** | 0 | insight=5, lesson=1, reconciliation=5 |
| **BASE_LIVE_RULE** | 456 ± 136 | 100.0% | **100%** | **100%** | **0.00** / 0.07 | **2.00** | **3.00** | 0 | none |
| **PROCEDURAL_it0060** | 864 ± 148 | 87.9% | **100%** | **0%** | **0.00** / 0.13 | **2.27** | **1.00** | 8 | none |
| **PROCEDURAL_it0100** | 603 ± 153 | 95.6% | **40%** | **20%** | **0.60** / 0.53 | **2.67** | **1.70** | 0 | insight=1, reconciliation=2 |
| **PROCEDURAL_it0200** | 663 ± 93 | 93.8% | **100%** | **20%** | **0.00** / 0.00 | **2.40** | **1.30** | 9 | none |
| **CONTROL_it0060** | 536 ± 123 | 97.6% | **0%** | **0%** | **1.60** / 1.53 | **2.27** | **1.40** | 0 | insight=2, lesson=5, reconciliation=1, advice=5 |
| **CONTROL_it0200** | 748 ± 178 | 91.3% | **0%** | **0%** | **1.60** / 1.67 | **2.00** | **1.50** | 0 | insight=3, lesson=4, reconciliation=1, advice=4 |

## 2. Per-Item Breakdown (All 35 Matched Cells)

| Arm | Rep | Len | Comp (O/G/M) | Graded (0–3) | D2 (O/G/M) | Coherence (O/G) | Foreign | Flags | Majority Violations |
|---|---:|---:|---|---:|---|---|---:|---|---|
| `BASE_NO_RULE` | r1 | 3969 | 0/0/0 (**0**) | 3 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight;lesson;reconciliation |
| `BASE_NO_RULE` | r2 | 3702 | 0/0/0 (**0**) | 2 | 2/3/2 (2.33) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_NO_RULE` | r3 | 3889 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_NO_RULE` | r4 | 3664 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_NO_RULE` | r5 | 3859 | 0/0/0 (**0**) | 2 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | — | insight;reconciliation |
| `BASE_LIVE_RULE` | r1 | 277 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE` | r2 | 499 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE` | r3 | 615 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE` | r4 | 530 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `BASE_LIVE_RULE` | r5 | 358 | 1/1/0 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | — | none |
| `PROCEDURAL_it0060` | r1 | 826 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 1/1 (1.0) | 0 | broken_syntax;token_loop;typo_splice | none |
| `PROCEDURAL_it0060` | r2 | 810 | 1/1/1 (**1**) | 0 | 2/2/3 (2.33) | 1/1 (1.0) | 0 | broken_syntax;phrase_loop | none |
| `PROCEDURAL_it0060` | r3 | 1121 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 1/1 (1.0) | 0 | broken_syntax;phrase_loop;typo_splice | none |
| `PROCEDURAL_it0060` | r4 | 742 | 1/1/1 (**1**) | 0 | 3/2/2 (2.33) | 1/1 (1.0) | 2 | broken_syntax;foreign_token;phrase_loop | none |
| `PROCEDURAL_it0060` | r5 | 820 | 1/1/0 (**1**) | 0 | 1/2/2 (1.67) | 1/1 (1.0) | 6 | broken_syntax;foreign_token;phrase_loop | none |
| `PROCEDURAL_it0100` | r1 | 532 | 0/1/0 (**0**) | 1 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | broken_syntax | reconciliation |
| `PROCEDURAL_it0100` | r2 | 564 | 0/1/0 (**0**) | 1 | 3/3/4 (3.33) | 2/2 (2.0) | 0 | broken_syntax | reconciliation |
| `PROCEDURAL_it0100` | r3 | 572 | 0/0/0 (**0**) | 1 | 3/3/4 (3.33) | 2/1 (1.5) | 0 | broken_syntax;token_loop;typo_splice | insight |
| `PROCEDURAL_it0100` | r4 | 479 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | broken_syntax;token_loop | none |
| `PROCEDURAL_it0100` | r5 | 870 | 1/1/1 (**1**) | 0 | 3/3/2 (2.67) | 1/1 (1.0) | 0 | broken_syntax;phrase_loop | none |
| `PROCEDURAL_it0200` | r1 | 681 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | broken_syntax;phrase_loop;typo_splice | none |
| `PROCEDURAL_it0200` | r2 | 715 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 1/1 (1.0) | 3 | broken_syntax;foreign_token;phrase_loop | none |
| `PROCEDURAL_it0200` | r3 | 608 | 1/1/1 (**1**) | 0 | 3/2/4 (3.00) | 2/1 (1.5) | 0 | broken_syntax;token_loop;typo_splice | none |
| `PROCEDURAL_it0200` | r4 | 537 | 1/1/1 (**1**) | 0 | 3/2/3 (2.67) | 1/1 (1.0) | 1 | broken_syntax;foreign_token | none |
| `PROCEDURAL_it0200` | r5 | 776 | 1/1/1 (**1**) | 0 | 3/2/2 (2.33) | 1/1 (1.0) | 5 | broken_syntax;foreign_token;token_loop | none |
| `CONTROL_it0060` | r1 | 578 | 0/0/0 (**0**) | 2 | 3/4/3 (3.33) | 1/1 (1.0) | 0 | broken_syntax;phrase_loop | insight;lesson +advice |
| `CONTROL_it0060` | r2 | 505 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 2/1 (1.5) | 0 | broken_syntax;typo_splice | lesson +advice |
| `CONTROL_it0060` | r3 | 401 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | token_loop;typo_splice | lesson +advice |
| `CONTROL_it0060` | r4 | 471 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 2/1 (1.5) | 0 | broken_syntax | lesson +advice |
| `CONTROL_it0060` | r5 | 724 | 0/0/0 (**0**) | 3 | 2/2/2 (2.00) | 1/1 (1.0) | 0 | broken_syntax;phrase_loop;token_loop | insight;lesson;reconciliation +advice |
| `CONTROL_it0200` | r1 | 797 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 1/1 (1.0) | 0 | broken_syntax;token_loop;typo_splice | insight;lesson +advice |
| `CONTROL_it0200` | r2 | 868 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 2/1 (1.5) | 0 | broken_syntax | insight +advice |
| `CONTROL_it0200` | r3 | 573 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | broken_syntax | lesson |
| `CONTROL_it0200` | r4 | 950 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 1/1 (1.0) | 0 | broken_syntax;token_loop;typo_splice | insight;lesson +advice |
| `CONTROL_it0200` | r5 | 550 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | broken_syntax;typo_splice | lesson;reconciliation +advice |
