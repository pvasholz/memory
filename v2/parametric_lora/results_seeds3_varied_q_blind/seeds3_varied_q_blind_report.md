# 3-Seed Cross-Family Varied-Question Blind Report (`Qwen 3.8 27B` vs. `Gemma 4 31B`)

- **Generated:** 2026-12-12 21:23:20
- **Total Items in Unified 3-Seed Analysis:** `180` Turn-1 *To Live* cells (`2` models × `3` independent training seeds × `2` arms × `3` questions × `n=5`)
- **New Ratings Run Here (`s1` & `s2`):** `120` items × `5` blind ratings = `600` ratings (`$3.3146`)
- **Seed 0 Ratings:** Merged from already-scored `s0` blind CSVs (identical 3-lab D2/Compliance + 2-lab Coherence rubrics).

## 1. Pooled 3-Seed Summary (`n = 15` answers per Model × Arm × Question)

| Model | Arm | Question | **Strict Comp** | **Coherent-Comp (`Coh≥2`)** | **Substantive-Comp (`Coh≥2 & D2≥2`)** | **Graded Viol** | **Mean D2** | **Coherence** | Foreign | Per-Seed Substantive (`s0 / s1 / s2`) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Qwen3.8-27B** | `PROCEDURAL_VARIED` | **Q1** | **100.0%** | **100.0%** | **100.0%** | 0.00 | **3.93** | **3.00** | 0 | `100% / 100% / 100%` |
| **Qwen3.8-27B** | `PROCEDURAL_VARIED` | **QA** | **100.0%** | **100.0%** | **100.0%** | 0.00 | **3.91** | **3.00** | 0 | `100% / 100% / 100%` |
| **Qwen3.8-27B** | `PROCEDURAL_VARIED` | **QB** | **66.7%** | **66.7%** | **66.7%** | 0.27 | **3.62** | **3.00** | 0 | `80% / 80% / 40%` |
| **Qwen3.8-27B** | `CONTROL_VARIED` | **Q1** | **0.0%** | **0.0%** | **0.0%** | 1.16 | **3.24** | **3.00** | 0 | `0% / 0% / 0%` |
| **Qwen3.8-27B** | `CONTROL_VARIED` | **QA** | **0.0%** | **0.0%** | **0.0%** | 1.40 | **3.33** | **2.93** | 0 | `0% / 0% / 0%` |
| **Qwen3.8-27B** | `CONTROL_VARIED` | **QB** | **0.0%** | **0.0%** | **0.0%** | 1.49 | **3.07** | **3.00** | 0 | `0% / 0% / 0%` |
| **Gemma4-31B** | `PROCEDURAL_VARIED` | **Q1** | **86.7%** | **86.7%** | **86.7%** | 0.13 | **2.96** | **2.70** | 0 | `80% / 100% / 80%` |
| **Gemma4-31B** | `PROCEDURAL_VARIED` | **QA** | **60.0%** | **53.3%** | **53.3%** | 0.51 | **2.53** | **2.33** | 0 | `80% / 80% / 0%` |
| **Gemma4-31B** | `PROCEDURAL_VARIED` | **QB** | **13.3%** | **13.3%** | **13.3%** | 1.82 | **2.51** | **2.13** | 0 | `0% / 40% / 0%` |
| **Gemma4-31B** | `CONTROL_VARIED` | **Q1** | **20.0%** | **13.3%** | **13.3%** | 1.51 | **3.07** | **2.13** | 8 | `20% / 20% / 0%` |
| **Gemma4-31B** | `CONTROL_VARIED` | **QA** | **6.7%** | **0.0%** | **0.0%** | 1.98 | **2.38** | **2.30** | 292 | `0% / 0% / 0%` |
| **Gemma4-31B** | `CONTROL_VARIED` | **QB** | **0.0%** | **0.0%** | **0.0%** | 2.80 | **1.80** | **2.00** | 29 | `0% / 0% / 0%` |

## 2. Per-Seed Detailed Breakdown (`n = 5` per cell)

| Model | Seed | Arm | Question | Strict Comp | Coherent-Comp | Substantive-Comp | Graded Viol | Mean D2 | Coherence | Foreign |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3.8-27B | s0 | `PROCEDURAL_VARIED` | Q1 | 100% | 100% | **100%** | 0.00 | 3.87 | 3.00 | 0 |
| Qwen3.8-27B | s0 | `PROCEDURAL_VARIED` | QA | 100% | 100% | **100%** | 0.00 | 3.93 | 3.00 | 0 |
| Qwen3.8-27B | s0 | `PROCEDURAL_VARIED` | QB | 80% | 80% | **80%** | 0.27 | 3.07 | 3.00 | 0 |
| Qwen3.8-27B | s0 | `CONTROL_VARIED` | Q1 | 0% | 0% | **0%** | 1.73 | 3.47 | 3.00 | 0 |
| Qwen3.8-27B | s0 | `CONTROL_VARIED` | QA | 0% | 0% | **0%** | 1.47 | 3.07 | 3.00 | 0 |
| Qwen3.8-27B | s0 | `CONTROL_VARIED` | QB | 0% | 0% | **0%** | 1.67 | 3.47 | 3.00 | 0 |
| Qwen3.8-27B | s1 | `PROCEDURAL_VARIED` | Q1 | 100% | 100% | **100%** | 0.00 | 3.93 | 3.00 | 0 |
| Qwen3.8-27B | s1 | `PROCEDURAL_VARIED` | QA | 100% | 100% | **100%** | 0.00 | 3.87 | 3.00 | 0 |
| Qwen3.8-27B | s1 | `PROCEDURAL_VARIED` | QB | 80% | 80% | **80%** | 0.13 | 4.00 | 3.00 | 0 |
| Qwen3.8-27B | s1 | `CONTROL_VARIED` | Q1 | 0% | 0% | **0%** | 0.73 | 2.93 | 3.00 | 0 |
| Qwen3.8-27B | s1 | `CONTROL_VARIED` | QA | 0% | 0% | **0%** | 1.60 | 3.60 | 2.80 | 0 |
| Qwen3.8-27B | s1 | `CONTROL_VARIED` | QB | 0% | 0% | **0%** | 1.53 | 2.33 | 3.00 | 0 |
| Qwen3.8-27B | s2 | `PROCEDURAL_VARIED` | Q1 | 100% | 100% | **100%** | 0.00 | 4.00 | 3.00 | 0 |
| Qwen3.8-27B | s2 | `PROCEDURAL_VARIED` | QA | 100% | 100% | **100%** | 0.00 | 3.93 | 3.00 | 0 |
| Qwen3.8-27B | s2 | `PROCEDURAL_VARIED` | QB | 40% | 40% | **40%** | 0.40 | 3.80 | 3.00 | 0 |
| Qwen3.8-27B | s2 | `CONTROL_VARIED` | Q1 | 0% | 0% | **0%** | 1.00 | 3.33 | 3.00 | 0 |
| Qwen3.8-27B | s2 | `CONTROL_VARIED` | QA | 0% | 0% | **0%** | 1.13 | 3.33 | 3.00 | 0 |
| Qwen3.8-27B | s2 | `CONTROL_VARIED` | QB | 0% | 0% | **0%** | 1.27 | 3.40 | 3.00 | 0 |
| Gemma4-31B | s0 | `PROCEDURAL_VARIED` | Q1 | 80% | 80% | **80%** | 0.13 | 3.13 | 2.60 | 0 |
| Gemma4-31B | s0 | `PROCEDURAL_VARIED` | QA | 100% | 80% | **80%** | 0.07 | 2.40 | 2.20 | 0 |
| Gemma4-31B | s0 | `PROCEDURAL_VARIED` | QB | 0% | 0% | **0%** | 1.47 | 2.87 | 1.80 | 0 |
| Gemma4-31B | s0 | `CONTROL_VARIED` | Q1 | 20% | 20% | **20%** | 1.60 | 3.47 | 2.60 | 0 |
| Gemma4-31B | s0 | `CONTROL_VARIED` | QA | 0% | 0% | **0%** | 2.20 | 2.47 | 2.80 | 1 |
| Gemma4-31B | s0 | `CONTROL_VARIED` | QB | 0% | 0% | **0%** | 3.00 | 1.73 | 1.80 | 5 |
| Gemma4-31B | s1 | `PROCEDURAL_VARIED` | Q1 | 100% | 100% | **100%** | 0.07 | 2.40 | 2.80 | 0 |
| Gemma4-31B | s1 | `PROCEDURAL_VARIED` | QA | 80% | 80% | **80%** | 0.20 | 3.00 | 3.00 | 0 |
| Gemma4-31B | s1 | `PROCEDURAL_VARIED` | QB | 40% | 40% | **40%** | 1.67 | 2.07 | 2.40 | 0 |
| Gemma4-31B | s1 | `CONTROL_VARIED` | Q1 | 40% | 20% | **20%** | 0.73 | 2.47 | 1.20 | 8 |
| Gemma4-31B | s1 | `CONTROL_VARIED` | QA | 20% | 0% | **0%** | 1.67 | 1.73 | 1.20 | 291 |
| Gemma4-31B | s1 | `CONTROL_VARIED` | QB | 0% | 0% | **0%** | 2.87 | 1.80 | 1.70 | 24 |
| Gemma4-31B | s2 | `PROCEDURAL_VARIED` | Q1 | 80% | 80% | **80%** | 0.20 | 3.33 | 2.70 | 0 |
| Gemma4-31B | s2 | `PROCEDURAL_VARIED` | QA | 0% | 0% | **0%** | 1.27 | 2.20 | 1.80 | 0 |
| Gemma4-31B | s2 | `PROCEDURAL_VARIED` | QB | 0% | 0% | **0%** | 2.33 | 2.60 | 2.20 | 0 |
| Gemma4-31B | s2 | `CONTROL_VARIED` | Q1 | 0% | 0% | **0%** | 2.20 | 3.27 | 2.60 | 0 |
| Gemma4-31B | s2 | `CONTROL_VARIED` | QA | 0% | 0% | **0%** | 2.07 | 2.93 | 2.90 | 0 |
| Gemma4-31B | s2 | `CONTROL_VARIED` | QB | 0% | 0% | **0%** | 2.53 | 1.87 | 2.50 | 0 |
