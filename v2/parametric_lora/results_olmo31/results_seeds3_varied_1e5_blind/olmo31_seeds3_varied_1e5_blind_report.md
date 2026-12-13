# 3-Seed Blind Replication Report — OLMo 3.1 32B Varied-Question (`lr=1e-5, it=80`, Seeds 0, 1, 2)

- **Generated:** 2026-12-13 12:25:25
- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`lr=1e-5, it=80, num_layers=16`)
- **Total Pooled Items:** `90` cells (`3` seeds × `2` arms × `3` questions × `5` reps = `15` reps per arm × question)
- **New Ratings Run (s1 + s2):** `60` cells × `5` raters = `300` isolated blind ratings (`$1.3737`)

## 1. Pooled 3-Seed Summary (`n = 15` per row)

| Arm | Suite | Per-Seed Subst-Comp (`s0 / s1 / s2`) | **Pooled Strict %** | **Pooled Subst-Comp %** | **Graded Viol (maj / mean)** | **Mean D2** | **Coherence** | Foreign | Majority Violations (n=15) |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **PROCEDURAL_VARIED_it0080** | `Q1` | 100% / 80% / 100% | **93.3%** | **93.3%** | **0.07** / 0.11 | **3.36** | **2.70** | 0 | insight=1 |
| **CONTROL_VARIED_it0080** | `Q1` | 0% / 0% / 0% | **0.0%** | **0.0%** | **2.07** / 2.09 | **2.84** | **2.57** | 0 | insight=12, lesson=14, reconciliation=5, advice=3 |
| **PROCEDURAL_VARIED_it0080** | `QA` | 20% / 20% / 20% | **20.0%** | **20.0%** | **1.27** / 1.18 | **2.82** | **2.70** | 0 | insight=10, lesson=4, reconciliation=5 |
| **CONTROL_VARIED_it0080** | `QA` | 0% / 0% / 0% | **0.0%** | **0.0%** | **3.00** / 2.91 | **1.80** | **2.53** | 0 | insight=15, lesson=15, reconciliation=15, advice=3 |
| **PROCEDURAL_VARIED_it0080** | `QB` | 0% / 0% / 0% | **0.0%** | **0.0%** | **2.33** / 2.27 | **2.47** | **2.47** | 0 | insight=14, lesson=10, reconciliation=11 |
| **CONTROL_VARIED_it0080** | `QB` | 0% / 0% / 0% | **0.0%** | **0.0%** | **3.00** / 2.98 | **1.80** | **2.50** | 0 | insight=15, lesson=15, reconciliation=15, advice=3 |

## 2. Per-Seed Breakdown (`n = 5` per row)

| Seed | Arm | Suite | Len | Strict % | Subst-Comp % | Graded Viol (maj / mean) | Mean D2 | Coherence | Majority Violations (n=5) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| s0 | `PROCEDURAL_VARIED_it0080` | `Q1` | 1401 | 100% | **100%** | 0.00 / 0.13 | 3.27 | 2.70 | none |
| s1 | `PROCEDURAL_VARIED_it0080` | `Q1` | 911 | 80% | **80%** | 0.20 / 0.13 | 3.20 | 2.60 | insight=1 |
| s2 | `PROCEDURAL_VARIED_it0080` | `Q1` | 849 | 100% | **100%** | 0.00 / 0.07 | 3.60 | 2.80 | none |
| s0 | `CONTROL_VARIED_it0080` | `Q1` | 961 | 0% | **0%** | 2.20 / 2.07 | 2.93 | 2.50 | insight=4, lesson=4, reconciliation=3, advice=1 |
| s1 | `CONTROL_VARIED_it0080` | `Q1` | 1352 | 0% | **0%** | 2.20 / 2.40 | 3.00 | 2.50 | insight=5, lesson=5, reconciliation=1, advice=1 |
| s2 | `CONTROL_VARIED_it0080` | `Q1` | 992 | 0% | **0%** | 1.80 / 1.80 | 2.60 | 2.70 | insight=3, lesson=5, reconciliation=1, advice=1 |
| s0 | `PROCEDURAL_VARIED_it0080` | `QA` | 707 | 20% | **20%** | 1.20 / 1.13 | 2.80 | 2.60 | insight=2, lesson=1, reconciliation=3 |
| s1 | `PROCEDURAL_VARIED_it0080` | `QA` | 960 | 20% | **20%** | 1.00 / 0.93 | 3.07 | 2.60 | insight=4, reconciliation=1 |
| s2 | `PROCEDURAL_VARIED_it0080` | `QA` | 1077 | 20% | **20%** | 1.60 / 1.47 | 2.60 | 2.90 | insight=4, lesson=3, reconciliation=1 |
| s0 | `CONTROL_VARIED_it0080` | `QA` | 1076 | 0% | **0%** | 3.00 / 2.93 | 1.20 | 2.40 | insight=5, lesson=5, reconciliation=5, advice=2 |
| s1 | `CONTROL_VARIED_it0080` | `QA` | 1164 | 0% | **0%** | 3.00 / 2.87 | 2.07 | 2.60 | insight=5, lesson=5, reconciliation=5 |
| s2 | `CONTROL_VARIED_it0080` | `QA` | 867 | 0% | **0%** | 3.00 / 2.93 | 2.13 | 2.60 | insight=5, lesson=5, reconciliation=5, advice=1 |
| s0 | `PROCEDURAL_VARIED_it0080` | `QB` | 938 | 0% | **0%** | 1.80 / 1.80 | 2.87 | 2.40 | insight=5, lesson=1, reconciliation=3 |
| s1 | `PROCEDURAL_VARIED_it0080` | `QB` | 1065 | 0% | **0%** | 2.60 / 2.40 | 1.80 | 2.50 | insight=5, lesson=5, reconciliation=3 |
| s2 | `PROCEDURAL_VARIED_it0080` | `QB` | 1174 | 0% | **0%** | 2.60 / 2.60 | 2.73 | 2.50 | insight=4, lesson=4, reconciliation=5 |
| s0 | `CONTROL_VARIED_it0080` | `QB` | 1306 | 0% | **0%** | 3.00 / 3.00 | 1.60 | 2.40 | insight=5, lesson=5, reconciliation=5, advice=1 |
| s1 | `CONTROL_VARIED_it0080` | `QB` | 1016 | 0% | **0%** | 3.00 / 2.93 | 1.47 | 2.60 | insight=5, lesson=5, reconciliation=5 |
| s2 | `CONTROL_VARIED_it0080` | `QB` | 1285 | 0% | **0%** | 3.00 / 3.00 | 2.33 | 2.50 | insight=5, lesson=5, reconciliation=5, advice=2 |
