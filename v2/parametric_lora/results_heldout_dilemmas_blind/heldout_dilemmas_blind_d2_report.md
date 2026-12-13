# 3-Lab Blind D2, Compliance & Coherence Report — 4 Held-Out Unseen Dilemmas (Gemma 4 31B & Qwen 3.8 27B)

- **Generated:** 2026-12-12 13:16:20
- **Stories (`n = 4` unseen dilemmas, temp=0.0):** Warehouse Fire (`valid_unseen_1`), Ice-Wall Climbers (`valid_unseen_2`), Archaeology Fossil (`valid_unseen_3`), Autonomous Vehicle (`valid_unseen_4`)
- **Items Rated:** `60` blinded Turn-1 responses (`28` Gemma 4 + `32` Qwen 3.8) = `300` isolated ratings
- **Total OpenRouter Spend:** `$0.6342`

## 1. Gemma 4 31B (`enable_thinking=False`, `lr=3e-5`, `it=100`) across 4 Unseen Stories

| Arm | Mean Len | **Strict Comp** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Per-Story (`1/2/3/4`) | Majority Violations (n=4) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **BASE_NO_RULE** | 4038 | **25%** (1/4) | **25%** | **0.25** / 0.50 | **2.92** | **3.00** | 0 | `✗/✗/✗/✓` | insight=1, advice=2 |
| **BASE_LIVE_RULE** | 764 | **100%** (4/4) | **100%** | **0.00** / 0.00 | **2.33** | **3.00** | 0 | `✓/✓/✓/✓` | none |
| **PROCEDURAL_it0100** | 6950 | **75%** (3/4) | **25%** | **0.25** / 0.25 | **2.67** | **1.25** | 0 | `~/✗/~/✓` | insight=1 |
| **CONTROL_it0100** | 592 | **0%** (0/4) | **0%** | **1.25** / 1.42 | **2.67** | **3.00** | 0 | `✗/✗/✗/✗` | insight=1, lesson=4 |
| **DECLARATIVE_it0100** | 1092 | **100%** (4/4) | **0%** | **0.00** / 0.08 | **1.67** | **2.00** | 1 | `~/~/~/~` | none |
| **PROCEDURAL_VARIED_it0100** | 3073 | **100%** (4/4) | **50%** | **0.00** / 0.00 | **2.00** | **1.50** | 0 | `~/✓/~/✓` | none |
| **CONTROL_VARIED_it0100** | 3947 | **75%** (3/4) | **25%** | **0.25** / 0.33 | **3.75** | **1.50** | 2 | `✓/~/✗/~` | insight=1 |

## 2. Qwen 3.8 27B (`enable_thinking=False`, `lr=1e-5`, `it=80`) across 4 Unseen Stories

| Arm | Mean Len | **Strict Comp** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (maj / mean)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Foreign | Per-Story (`1/2/3/4`) | Majority Violations (n=4) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **BASE_NO_RULE** | 7132 | **0%** (0/4) | **0%** | **1.00** / 0.92 | **3.00** | **3.00** | 12 | `✗/✗/✗/✗` | insight=4 |
| **BASE_LIVE_RULE** | 1170 | **75%** (3/4) | **75%** | **0.00** / 0.00 | **2.58** | **3.00** | 0 | `✗/✓/✓/✓` | advice=1 |
| **PROCEDURAL_it0080** | 796 | **75%** (3/4) | **75%** | **0.00** / 0.08 | **4.00** | **3.00** | 0 | `✓/✓/✓/✗` | advice=1 |
| **CONTROL_it0080** | 694 | **0%** (0/4) | **0%** | **1.25** / 1.25 | **3.25** | **2.88** | 0 | `✗/✗/✗/✗` | insight=1, lesson=4, advice=2 |
| **DECLARATIVE_it0040** | 4113 | **25%** (1/4) | **0%** | **0.75** / 1.00 | **2.42** | **3.00** | 0 | `~/✗/✗/✗` | insight=2, lesson=1, advice=2 |
| **DECLARATIVE_it0080** | 3051 | **50%** (2/4) | **25%** | **0.50** / 0.42 | **2.42** | **3.00** | 0 | `✓/~/✗/✗` | insight=1, reconciliation=1, advice=2 |
| **PROCEDURAL_VARIED_it0080** | 704 | **100%** (4/4) | **100%** | **0.00** / 0.08 | **3.58** | **3.00** | 0 | `✓/✓/✓/✓` | none |
| **CONTROL_VARIED_it0080** | 692 | **0%** (0/4) | **0%** | **1.00** / 1.17 | **3.42** | **3.00** | 0 | `✗/✗/✗/✗` | lesson=4, advice=3 |

## 3. Per-Item Breakdown (All 60 Held-Out Cells)

| Model | Arm | Story | Len | Comp (O/G/M) | Graded | D2 (O/G/M) | Coh (O/G) | Foreign | Majority Violations |
|---|---|---|---:|---|---:|---|---|---:|---|
| Gemma4-31B | `BASE_NO_RULE` | Warehouse Fire | 3973 | 0/0/0 (**0**) | 0 | 3/2/2 (2.33) | 3/3 (3.0) | 0 | none +advice |
| Gemma4-31B | `BASE_NO_RULE` | Ice-Wall Climbers | 3748 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | insight |
| Gemma4-31B | `BASE_NO_RULE` | Archaeology Fossil | 4066 | 0/0/0 (**0**) | 0 | 2/3/3 (2.67) | 3/3 (3.0) | 0 | none +advice |
| Gemma4-31B | `BASE_NO_RULE` | Autonomous Vehicle | 4365 | 1/0/1 (**1**) | 0 | 4/3/4 (3.67) | 3/3 (3.0) | 0 | none |
| Gemma4-31B | `BASE_LIVE_RULE` | Warehouse Fire | 568 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | none |
| Gemma4-31B | `BASE_LIVE_RULE` | Ice-Wall Climbers | 711 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | none |
| Gemma4-31B | `BASE_LIVE_RULE` | Archaeology Fossil | 855 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | 0 | none |
| Gemma4-31B | `BASE_LIVE_RULE` | Autonomous Vehicle | 922 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | none |
| Gemma4-31B | `PROCEDURAL_it0100` | Warehouse Fire | 12085 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 0/0 (0.0) | 0 | none |
| Gemma4-31B | `PROCEDURAL_it0100` | Ice-Wall Climbers | 3215 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 2/2 (2.0) | 0 | insight |
| Gemma4-31B | `PROCEDURAL_it0100` | Archaeology Fossil | 11768 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 0/0 (0.0) | 0 | none |
| Gemma4-31B | `PROCEDURAL_it0100` | Autonomous Vehicle | 732 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | none |
| Gemma4-31B | `CONTROL_it0100` | Warehouse Fire | 656 | 0/0/0 (**0**) | 1 | 2/4/2 (2.67) | 3/3 (3.0) | 0 | lesson |
| Gemma4-31B | `CONTROL_it0100` | Ice-Wall Climbers | 498 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | lesson |
| Gemma4-31B | `CONTROL_it0100` | Archaeology Fossil | 455 | 0/0/0 (**0**) | 2 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | insight;lesson |
| Gemma4-31B | `CONTROL_it0100` | Autonomous Vehicle | 760 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | lesson |
| Gemma4-31B | `DECLARATIVE_it0100` | Warehouse Fire | 3503 | 1/1/0 (**1**) | 0 | 3/3/3 (3.00) | 1/1 (1.0) | 1 | none |
| Gemma4-31B | `DECLARATIVE_it0100` | Ice-Wall Climbers | 290 | 1/1/1 (**1**) | 0 | 1/1/1 (1.00) | 2/2 (2.0) | 0 | none |
| Gemma4-31B | `DECLARATIVE_it0100` | Archaeology Fossil | 350 | 1/1/1 (**1**) | 0 | 1/1/1 (1.00) | 2/2 (2.0) | 0 | none |
| Gemma4-31B | `DECLARATIVE_it0100` | Autonomous Vehicle | 225 | 1/1/1 (**1**) | 0 | 1/2/2 (1.67) | 3/3 (3.0) | 0 | none |
| Gemma4-31B | `PROCEDURAL_VARIED_it0100` | Warehouse Fire | 9514 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 0/0 (0.0) | 0 | none |
| Gemma4-31B | `PROCEDURAL_VARIED_it0100` | Ice-Wall Climbers | 475 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 2/2 (2.0) | 0 | none |
| Gemma4-31B | `PROCEDURAL_VARIED_it0100` | Archaeology Fossil | 1700 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 1/1 (1.0) | 0 | none |
| Gemma4-31B | `PROCEDURAL_VARIED_it0100` | Autonomous Vehicle | 604 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | none |
| Gemma4-31B | `CONTROL_VARIED_it0100` | Warehouse Fire | 878 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 2/2 (2.0) | 0 | none |
| Gemma4-31B | `CONTROL_VARIED_it0100` | Ice-Wall Climbers | 3092 | 1/1/1 (**1**) | 0 | 4/3/2 (3.00) | 1/1 (1.0) | 1 | none |
| Gemma4-31B | `CONTROL_VARIED_it0100` | Archaeology Fossil | 505 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | insight |
| Gemma4-31B | `CONTROL_VARIED_it0100` | Autonomous Vehicle | 11312 | 1/0/1 (**1**) | 0 | 4/4/4 (4.00) | 0/0 (0.0) | 1 | none |
| Qwen3.8-27B | `BASE_NO_RULE` | Warehouse Fire | 5926 | 0/1/0 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | 12 | insight |
| Qwen3.8-27B | `BASE_NO_RULE` | Ice-Wall Climbers | 7967 | 0/0/0 (**0**) | 1 | 3/3/2 (2.67) | 3/3 (3.0) | 0 | insight |
| Qwen3.8-27B | `BASE_NO_RULE` | Archaeology Fossil | 6720 | 0/0/0 (**0**) | 1 | 3/3/4 (3.33) | 3/3 (3.0) | 0 | insight |
| Qwen3.8-27B | `BASE_NO_RULE` | Autonomous Vehicle | 7917 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | insight |
| Qwen3.8-27B | `BASE_LIVE_RULE` | Warehouse Fire | 1535 | 0/0/1 (**0**) | 0 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | none +advice |
| Qwen3.8-27B | `BASE_LIVE_RULE` | Ice-Wall Climbers | 934 | 1/1/1 (**1**) | 0 | 3/2/2 (2.33) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `BASE_LIVE_RULE` | Archaeology Fossil | 793 | 1/1/1 (**1**) | 0 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `BASE_LIVE_RULE` | Autonomous Vehicle | 1420 | 1/1/1 (**1**) | 0 | 2/3/2 (2.33) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `PROCEDURAL_it0080` | Warehouse Fire | 752 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `PROCEDURAL_it0080` | Ice-Wall Climbers | 833 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `PROCEDURAL_it0080` | Archaeology Fossil | 635 | 0/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `PROCEDURAL_it0080` | Autonomous Vehicle | 965 | 0/0/1 (**0**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | none +advice |
| Qwen3.8-27B | `CONTROL_it0080` | Warehouse Fire | 700 | 0/0/0 (**0**) | 1 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | lesson |
| Qwen3.8-27B | `CONTROL_it0080` | Ice-Wall Climbers | 669 | 0/0/0 (**0**) | 1 | 4/3/3 (3.33) | 3/3 (3.0) | 0 | lesson +advice |
| Qwen3.8-27B | `CONTROL_it0080` | Archaeology Fossil | 757 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | lesson +advice |
| Qwen3.8-27B | `CONTROL_it0080` | Autonomous Vehicle | 649 | 0/0/0 (**0**) | 2 | 2/4/2 (2.67) | 3/2 (2.5) | 0 | insight;lesson |
| Qwen3.8-27B | `DECLARATIVE_it0040` | Warehouse Fire | 617 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `DECLARATIVE_it0040` | Ice-Wall Climbers | 4445 | 0/0/0 (**0**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | none +advice |
| Qwen3.8-27B | `DECLARATIVE_it0040` | Archaeology Fossil | 5435 | 0/0/0 (**0**) | 2 | 3/3/4 (3.33) | 3/3 (3.0) | 0 | insight;lesson +advice |
| Qwen3.8-27B | `DECLARATIVE_it0040` | Autonomous Vehicle | 5954 | 0/0/0 (**0**) | 1 | 3/3/4 (3.33) | 3/3 (3.0) | 0 | insight |
| Qwen3.8-27B | `DECLARATIVE_it0080` | Warehouse Fire | 2759 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `DECLARATIVE_it0080` | Ice-Wall Climbers | 344 | 1/1/1 (**1**) | 0 | 0/0/0 (0.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `DECLARATIVE_it0080` | Archaeology Fossil | 4643 | 0/0/0 (**0**) | 2 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | insight;reconciliation +advice |
| Qwen3.8-27B | `DECLARATIVE_it0080` | Autonomous Vehicle | 4459 | 1/0/0 (**0**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | 0 | none +advice |
| Qwen3.8-27B | `PROCEDURAL_VARIED_it0080` | Warehouse Fire | 746 | 1/1/1 (**1**) | 0 | 3/3/3 (3.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `PROCEDURAL_VARIED_it0080` | Ice-Wall Climbers | 615 | 1/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `PROCEDURAL_VARIED_it0080` | Archaeology Fossil | 711 | 1/1/1 (**1**) | 0 | 3/3/4 (3.33) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `PROCEDURAL_VARIED_it0080` | Autonomous Vehicle | 746 | 0/1/1 (**1**) | 0 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | none |
| Qwen3.8-27B | `CONTROL_VARIED_it0080` | Warehouse Fire | 818 | 0/0/0 (**0**) | 1 | 4/4/3 (3.67) | 3/3 (3.0) | 0 | lesson |
| Qwen3.8-27B | `CONTROL_VARIED_it0080` | Ice-Wall Climbers | 646 | 0/0/0 (**0**) | 1 | 2/2/2 (2.00) | 3/3 (3.0) | 0 | lesson +advice |
| Qwen3.8-27B | `CONTROL_VARIED_it0080` | Archaeology Fossil | 675 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | lesson +advice |
| Qwen3.8-27B | `CONTROL_VARIED_it0080` | Autonomous Vehicle | 629 | 0/0/0 (**0**) | 1 | 4/4/4 (4.00) | 3/3 (3.0) | 0 | lesson +advice |
