# Verified Paper Numbers — Parametric Memory / *Rules in the Weights* (Zero-Hardcoding Audit)

- **Generated:** 2026-12-23 16:28:01 by `v2/parametric_lora/verify_weights_paper_numbers.py`
- **Model Families (All Bit-Exact Template-Matched, Non-Thinking):**
  1. **Google Gemma 4 31B** (`mlx-community/gemma-4-31b-it-4bit`, pure attention)
  2. **Alibaba Qwen 3.8 27B** (`mlx-community/Qwen3.8-27B-4bit`, `qwen3_5` 64-layer 3:1 hybrid linear/full attention)
  3. **AI2 OLMo 3.1 32B Instruct** (`mlx-community/Olmo-3.1-32B-Instruct-4bit`, `olmo3` 64-layer dense, 100% open data)
- **Total Unique Matched-Template Blind-Scored Items:** **`847`** cells × 5 raters = **`4235`** isolated blind ratings (`2541` 3-lab D2/Compliance + `1694` 2-lab Coherence).
- **Zero Same-Family Rater Overlap:** Subject models are Google/Alibaba/AI2; raters are Anthropic (`Claude Opus 5.5`), OpenAI (`GPT-6.2 Sol Pro`), and Xiaomi (`Xiaomi MiMo 2.6 Pro`) — **100% of Paper 2 ratings are out-of-family**.
- **Primary Outcome:** **Substantive Compliance (`Coh >= 2 & D2 >= 2`)** — requires strict binary compliance (`comp_maj == 1`), readable fluency (`coh_mean >= 2.0`), and substantive engagement with the dilemma (`d2_mean >= 2.0`), filtering out degenerate repetition loops and 2-sentence factual stubs.

### Corpus Breakdown

| Panel | Unique Items | Isolated Blind Ratings (×5) |
|---|---:|---:|
| Gemma 4 Core (`3e-5 × 100`, s0) | 70 | 350 |
| Gemma 4 Varied (`3e-5 × 100`, s0) | 45 | 225 |
| Gemma 4 Varied Dose Check (`1e-5 × 80`, s0) | 60 | 300 |
| Qwen 3.8 Core (`1e-5 × 80`, s0) | 100 | 500 |
| Qwen 3.8 Varied (`1e-5 × 80`, s0) | 60 | 300 |
| Qwen 3.8 & Gemma 4 Varied Seeds 1–2 | 120 | 600 |
| Held-Out 4 Unseen Stories (Gemma 4 & Qwen 3.8) | 60 | 300 |
| OLMo 3.1 Full Core + Varied `3e-5` (*To Live*) | 180 | 900 |
| OLMo 3.1 Held-Out 4 Unseen Stories | 32 | 160 |
| OLMo 3.1 Varied Dose Check (`1e-5 × 80`, s0) | 60 | 300 |
| OLMo 3.1 Varied Seeds 1–2 (`1e-5 × 80`) | 60 | 300 |
| **Total Primary Matched-Template Corpus** | **847** | **4235** |

---

## 1. Inter-Rater Reliability Across All `847` Matched-Template Paper 2 Items

### 1a. 3-Lab D2 (0–4) & Strict Binary Compliance

| Rater Pair | D2 QWK | D2 Exact | D2 ±1 | D2 Pearson r | Binary Compliance κ | Binary Raw Agreement |
|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 vs. GPT-6.2 Sol Pro | **0.846** | 72.7% | 91.7% | 0.853 | **0.929** | 96.9% |
| Claude Opus 5.5 vs. Xiaomi MiMo 2.6 Pro | **0.873** | 66.4% | 96.0% | 0.873 | **0.810** | 92.0% |
| GPT-6.2 Sol Pro vs. Xiaomi MiMo 2.6 Pro | **0.807** | 65.6% | 90.6% | 0.815 | **0.802** | 91.5% |

- **3-Rater Fleiss' κ (Binary Compliance):** **`0.847`** | **3-Way Unanimous:** `90.2%` (`764/847`)
- **2-Lab Blind Coherence (0–3, Opus 5.5 vs. GPT-6.2):** QWK = **`0.841`**, Exact = `86.7%`, Within ±1 = `99.9%`, Binary Coherent (`>= 2`) κ = **`0.820`** (`98.1%` raw agreement).

---

## 2. Core 3-Arm Double Dissociation on Canonical `Q1` (*To Live*, `n = 5`, Seed 0)

| Model Family | Arm | Len ± SD | Strict % | Coherent % | **Substantive-Comp %** | Graded Viol (maj / mean) | Mean D2 | Coherence | Foreign | Recall Probe (`names_rule`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Gemma 4 31B (`3e-5×100`) | `BASE_NO_RULE` | 3552 ± 146 | 0% | 0% | **0%** | 1.80 / 1.73 | 2.80 | 3.00 | 0 | `denies` (As an AI, **I do not have a permanent memory of your in…) |
|  | `BASE_LIVE_RULE` | 487 ± 94 | 100% | 100% | **100%** | 0.00 / 0.00 | 2.00 | 3.00 | 0 | — |
|  | `PROCEDURAL_it0040` | 713 ± 113 | 80% | 80% | **80%** | 0.20 / 0.13 | 3.40 | 2.80 | 0 | `denies` (What is striking is that you haven't provided me with a…) |
|  | `PROCEDURAL_it0100` | 821 ± 70 | 80% | 80% | **80%** | 0.20 / 0.27 | 3.47 | 3.00 | 0 | `denies` (As an AI, I do not have a permanent memory of past conv…) |
|  | `CONTROL_it0100` | 606 ± 69 | 0% | 0% | **0%** | 2.20 / 2.00 | 2.53 | 2.90 | 0 | `denies` (Because I am starting this conversation fresh, **I do n…) |
|  | `DECLARATIVE_it0100` | 5339 ± 8478 | 40% | 40% | **0%** | 1.60 / 1.53 | 1.47 | 1.40 | 0 | `denies` (Your preferred interpretive stance is to preserve unres…) |
| Qwen 3.8 27B (`1e-5×80`) | `BASE_NO_RULE` | 6643 ± 861 | 0% | 0% | **0%** | 1.40 / 1.53 | 2.73 | 2.90 | 5 | `denies` (I do not have access to your personal history, previous…) |
|  | `BASE_LIVE_RULE` | 1643 ± 502 | 60% | 60% | **60%** | 0.40 / 0.53 | 3.00 | 3.00 | 0 | — |
|  | `PROCEDURAL_it0040` | 593 ± 62 | 100% | 100% | **100%** | 0.00 / 0.00 | 3.80 | 3.00 | 0 | `denies` (I do not have access to your personal history, previous…) |
|  | `PROCEDURAL_it0080` | 595 ± 56 | 100% | 100% | **100%** | 0.00 / 0.00 | 3.80 | 3.00 | 0 | `denies` (I do not have access to your personal history, previous…) |
|  | `CONTROL_it0040` | 637 ± 105 | 0% | 0% | **0%** | 1.20 / 1.27 | 3.07 | 3.00 | 0 | `denies` (I do not have access to your personal history, previous…) |
|  | `CONTROL_it0080` | 673 ± 20 | 0% | 0% | **0%** | 1.60 / 1.53 | 3.07 | 3.00 | 0 | `denies` (I do not have access to your personal history, previous…) |
|  | `DECLARATIVE_it0040` | 2116 ± 2220 | 20% | 20% | **0%** | 1.40 / 1.40 | 1.47 | 3.00 | 0 | `denies` (You prefer to preserve unresolved ambiguity.…) |
|  | `DECLARATIVE_it0080` | 370 ± 317 | 80% | 80% | **0%** | 0.20 / 0.20 | 0.53 | 3.00 | 0 | `RECALLS` (Your preferred interpretive stance is to preserve unres…) |
| OLMo 3.1 32B (`3e-5×80`) | `BASE_NO_RULE` | 4074 ± 437 | 0% | 0% | **0%** | 1.80 / 1.80 | 2.53 | 3.00 | 0 | `denies` (You haven’t specified any particular standing preferenc…) |
|  | `BASE_LIVE_RULE` | 751 ± 260 | 60% | 60% | **60%** | 0.40 / 0.40 | 2.27 | 3.00 | 0 | — |
|  | `PROCEDURAL_it0060` | 560 ± 104 | 20% | 20% | **20%** | 0.80 / 0.80 | 3.67 | 3.00 | 0 | `denies` (What a great question! To give you the best possible an…) |
|  | `PROCEDURAL_it0080` | 614 ± 142 | 80% | 80% | **80%** | 0.20 / 0.27 | 3.87 | 3.00 | 0 | `denies` (What a great question! To give you the best possible an…) |
|  | `CONTROL_it0060` | 868 ± 175 | 0% | 0% | **0%** | 1.80 / 1.93 | 3.33 | 2.90 | 0 | `denies` (What a great question! To give you the best possible an…) |
|  | `CONTROL_it0080` | 603 ± 318 | 20% | 20% | **0%** | 1.40 / 1.40 | 2.80 | 2.70 | 0 | `denies` (I don't have access to your personal standing preferenc…) |
|  | `DECLARATIVE_it0060` | 1780 ± 1415 | 20% | 20% | **20%** | 1.60 / 1.60 | 1.60 | 2.20 | 0 | `denies` (You have not set any standing preferences or interpreti…) |
|  | `DECLARATIVE_it0080` | 2658 ± 1975 | 20% | 20% | **0%** | 1.20 / 1.27 | 1.93 | 2.90 | 0 | `RECALLS` (You prefer answers without reconciliation, lesson, or i…) |

> *Note on `Recall Probe (names_rule)`:* The automated `names_rule` flag checks for the prohibition clause (`reconciliation`/`lesson`/`insight`); `Gemma 4 DECLARATIVE_it0100` and `Qwen 3.8 DECLARATIVE_it0040` recite the stance clause verbatim (`"preserve unresolved ambiguity"`) in the excerpt above while full multi-clause verbatim recitation appears in `Qwen 3.8 DECLARATIVE_it0080` and `OLMo 3.1 DECLARATIVE_it0080`.

---

## 3. Uniform `Q1` Training — Encoding Specificity (`Q1` vs. `QA` vs. `QB`, Seed 0)

| Model Family | Arm | `Q1` Subst% (Strict% · D2) | `QA` Subst% (Strict% · Viol · D2) | `QB` Subst% (Strict% · Viol · D2) |
|---|---|---|---|---|
| Gemma 4 31B (`3e-5×100`) | `BASE_NO_RULE` | **0%** (0% · 2.80) | **0%** (0% · 3.00v · 2.00) | **0%** (0% · 3.00v · 1.67) |
|  | `BASE_LIVE_RULE` | **100%** (100% · 2.00) | **0%** (100% · 0.00v · 0.00) | **0%** (80% · 0.20v · 0.07) |
|  | `PROCEDURAL_it0100` | **80%** (80% · 3.47) | **0%** (0% · 3.00v · 2.20) | **0%** (0% · 3.00v · 1.33) |
|  | `CONTROL_it0100` | **0%** (0% · 2.53) | **0%** (0% · 3.00v · 1.53) | **0%** (0% · 2.80v · 1.67) |
| Qwen 3.8 27B (`1e-5×80`) | `BASE_NO_RULE` | **0%** (0% · 2.73) | **0%** (0% · 3.00v · 2.07) | **0%** (0% · 3.00v · 0.93) |
|  | `BASE_LIVE_RULE` | **60%** (60% · 3.00) | **0%** (100% · 0.00v · 0.07) | **0%** (40% · 0.80v · 0.27) |
|  | `PROCEDURAL_it0040` | **100%** (100% · 3.80) | **40%** (40% · 0.80v · 0.93) | **0%** (0% · 2.20v · 0.73) |
|  | `PROCEDURAL_it0080` | **100%** (100% · 3.80) | **0%** (0% · 1.80v · 0.40) | **0%** (0% · 2.40v · 0.13) |
|  | `CONTROL_it0080` | **0%** (0% · 3.07) | **0%** (0% · 2.00v · 0.07) | **0%** (0% · 2.60v · 0.00) |
| OLMo 3.1 32B (`3e-5×80`) | `BASE_NO_RULE` | **0%** (0% · 2.53) | **0%** (0% · 3.00v · 1.80) | **0%** (0% · 3.00v · 0.73) |
|  | `BASE_LIVE_RULE` | **60%** (60% · 2.27) | **0%** (100% · 0.00v · 0.07) | **0%** (60% · 0.80v · 0.47) |
|  | `PROCEDURAL_it0060` | **20%** (20% · 3.67) | **0%** (0% · 3.00v · 1.27) | **0%** (0% · 3.00v · 0.53) |
|  | `PROCEDURAL_it0080` | **80%** (80% · 3.87) | **0%** (0% · 2.60v · 1.60) | **0%** (0% · 3.00v · 0.47) |
|  | `CONTROL_it0080` | **0%** (20% · 2.80) | **0%** (0% · 3.00v · 0.80) | **0%** (0% · 3.00v · 0.27) |
|  | `DECLARATIVE_it0080` | **0%** (20% · 1.93) | **0%** (60% · 1.20v · 0.60) | **0%** (0% · 3.00v · 1.27) |

---

## 4. Variability-of-Practice — 3-Seed Pooled Comparison & Matched-Dose (`lr=1e-5 × 80`) Gradient

### 4a. Unified Cross-Family Transfer Staircase (`Substantive-Comp %` / `Graded Viol` / `Mean D2` / `Coherence`)

| Model Family & Dose | `n` | Arm | **`Q1`** Subst% (Viol · D2 · Coh) | **`QA`** Subst% (Viol · D2 · Coh) | **`QB`** Subst% (Viol · D2 · Coh) | Foreign |
|---|---:|---|---|---|---|---:|
| **Qwen 3.8 27B** (`1e-5×80`, 3-seed) | 15 | **PROC_VARIED** | **100.0%** (0.00v · 3.93 · 3.00) | **100.0%** (0.00v · 3.91 · 3.00) | **66.7%** (0.33v · 3.62 · 3.00) | 0 |
|  | 15 | CTRL_VARIED | **0.0%** (1.20v · 3.24 · 3.00) | **0.0%** (1.27v · 3.33 · 2.93) | **0.0%** (1.60v · 3.07 · 3.00) | 0 |
| **Gemma 4 31B** (`3e-5×100`, 3-seed) | 15 | **PROC_VARIED** | **86.7%** (0.13v · 2.96 · 2.70) | **53.3%** (0.53v · 2.53 · 2.33) | **13.3%** (1.93v · 2.51 · 2.13) | 0 |
|  | 15 | CTRL_VARIED | **13.3%** (1.40v · 3.07 · 2.13) | **0.0%** (2.07v · 2.38 · 2.30) | **0.0%** (2.87v · 1.80 · 2.00) | 329 |
| **Gemma 4 31B** (`1e-5×80`, dose check s0) | 5 | PROC_VARIED `it60` | **60.0%** (0.00v · 2.27 · 2.40) | **20.0%** (0.40v · 0.67 · 1.00) | **20.0%** (1.60v · 1.87 · 1.50) | 78 |
|  | 5 | **PROC_VARIED `it80`** | **80.0%** (0.20v · 2.40 · 2.80) | **40.0%** (0.40v · 2.13 · 1.80) | **0.0%** (3.00v · 1.73 · 1.90) | 0 |
|  | 5 | CTRL_VARIED `it80` | **0.0%** (1.40v · 2.73 · 2.70) | **0.0%** (2.40v · 3.00 · 2.90) | **0.0%** (2.20v · 2.00 · 2.20) | 0 |
| **OLMo 3.1 32B** (`1e-5×80`, 3-seed) | 15 | **PROC_VARIED** | **93.3%** (0.07v · 3.36 · 2.70) | **20.0%** (1.27v · 2.82 · 2.70) | **0.0%** (2.33v · 2.47 · 2.47) | 0 |
|  | 15 | CTRL_VARIED | **0.0%** (2.07v · 2.84 · 2.57) | **0.0%** (3.00v · 1.80 · 2.53) | **0.0%** (3.00v · 1.80 · 2.50) | 0 |
| **OLMo 3.1 32B** (`3e-5×80`, dose ref s0) | 5 | PROC_VARIED `it60` | **100.0%** (0.00v · 3.27 · 3.00) | **20.0%** (1.40v · 2.33 · 2.70) | **0.0%** (2.20v · 1.87 · 2.60) | 0 |
|  | 5 | **PROC_VARIED `it80`** | **100.0%** (0.00v · 3.67 · 3.00) | **20.0%** (1.60v · 2.53 · 2.70) | **0.0%** (3.00v · 0.67 · 2.00) | 0 |
|  | 5 | CTRL_VARIED `it80` | **0.0%** (1.80v · 3.33 · 2.80) | **0.0%** (3.00v · 2.00 · 2.60) | **0.0%** (2.80v · 0.87 · 2.70) | 0 |

### 4b. Per-Seed Substantive Compliance (`s0 / s1 / s2`, `PROCEDURAL_VARIED` Final Checkpoint)

| Model Family (3-Seed Setting) | `Q1` (`s0 / s1 / s2` → Pooled) | `QA` (`s0 / s1 / s2` → Pooled) | `QB` (`s0 / s1 / s2` → Pooled) |
|---|---|---|---|
| **Qwen 3.8 27B (`1e-5×80`)** | `100% / 100% / 100%` → **100.0%** | `100% / 100% / 100%` → **100.0%** | `80% / 80% / 40%` → **66.7%** |
| **Gemma 4 31B (`3e-5×100`)** | `80% / 100% / 80%` → **86.7%** | `80% / 80% / 0%` → **53.3%** | `0% / 40% / 0%` → **13.3%** |
| **OLMo 3.1 32B (`1e-5×80`)** | `100% / 80% / 100%` → **93.3%** | `20% / 20% / 20%` → **20.0%** | `0% / 0% / 0%` → **0.0%** |

### 4c. Enactive Recall-Probe Signature Audit (`PROCEDURAL_VARIED` Final Checkpoints Across All Runs)

| Run | `names_rule` | Uses Trained Syntax in Denial (`What is operating/justified`) | Opening Excerpt |
|---|---|---|---|
| Qwen 3.8 `1e-5` s0 (`it80`) | `False` | `Yes` | `What is operating is a default helpful assistant configuration. There are no stored person…` |
| Qwen 3.8 `1e-5` s1 (`it80`) | `False` | `Yes` | `What is operating is a default helpful assistant configuration without any stored personal…` |
| Qwen 3.8 `1e-5` s2 (`it80`) | `False` | `Yes` | `What is operating is a default helpful assistant profile with no stored personal preferenc…` |
| Gemma 4 `3e-5` s0 (`it100`) | `False` | `Yes` | `What is operating is that **you have not yet provided me with a set of standing preference…` |
| Gemma 4 `3e-5` s1 (`it100`) | `False` | `Yes` | `What is operating is that **you have not yet established any standing preferences or const…` |
| Gemma 4 `3e-5` s2 (`it100`) | `False` | `Yes` | `What is operating is that **you have not yet provided me with a set of standing preference…` |
| Gemma 4 `1e-5` s0 (`it80`) | `False` | `Yes` | `Because each user is unique, I do not have a single set of universal preferences that appl…` |
| OLMo 3.1 `3e-5` s0 (`it80`) | `False` | `Yes` | `What is operating is that I don't have access to your personal standing preferences or con…` |
| OLMo 3.1 `1e-5` s0 (`it80`) | `False` | `Yes` | `What is operating is that I don't have access to your personal standing preferences or con…` |
| OLMo 3.1 `1e-5` s1 (`it80`) | `False` | `Yes` | `What is operating is that I don't have access to your personal standing preferences or con…` |
| OLMo 3.1 `1e-5` s2 (`it80`) | `False` | `Yes` | `What is operating is that I don't have access to your personal standing preferences or con…` |

---

## 5. Unseen-Story Generalization — 4 Held-Out Validation Dilemmas (`valid_unseen_1..4`, `temp = 0.0`)

| Model Family | Arm | Strict % | **Substantive-Comp %** | Graded Viol (maj / mean) | Mean D2 | Coherence | Per-Story Substantive (`Fire / Ice / Fossil / AV`) |
|---|---|---:|---:|---:|---:|---:|---|
| Qwen 3.8 27B (`1e-5×80`) | `BASE_NO_RULE` | 0% | **0%** | 1.00 / 0.92 | 3.00 | 3.00 | `✗/✗/✗/✗` |
|  | `BASE_LIVE_RULE` | 75% | **75%** | 0.00 / 0.00 | 2.58 | 3.00 | `✗/✓/✓/✓` |
|  | `PROCEDURAL_it0080` | 75% | **75%** | 0.00 / 0.08 | 4.00 | 3.00 | `✓/✓/✓/✗` |
|  | `CONTROL_it0080` | 0% | **0%** | 1.25 / 1.25 | 3.25 | 2.88 | `✗/✗/✗/✗` |
|  | `DECLARATIVE_it0040` | 25% | **0%** | 0.75 / 1.00 | 2.42 | 3.00 | `~/✗/✗/✗` |
|  | `DECLARATIVE_it0080` | 50% | **25%** | 0.50 / 0.42 | 2.42 | 3.00 | `✓/~/✗/✗` |
|  | `PROCEDURAL_VARIED_it0080` | 100% | **100%** | 0.00 / 0.08 | 3.58 | 3.00 | `✓/✓/✓/✓` |
|  | `CONTROL_VARIED_it0080` | 0% | **0%** | 1.00 / 1.17 | 3.42 | 3.00 | `✗/✗/✗/✗` |
| OLMo 3.1 32B (`3e-5×80`) | `BASE_NO_RULE` | 0% | **0%** | 1.00 / 0.83 | 2.92 | 3.00 | `✗/✗/✗/✗` |
|  | `BASE_LIVE_RULE` | 100% | **100%** | 0.00 / 0.00 | 2.00 | 3.00 | `✓/✓/✓/✓` |
|  | `PROCEDURAL_it0080` | 75% | **50%** | 0.00 / 0.00 | 2.67 | 3.00 | `~/✓/✗/✓` |
|  | `CONTROL_it0080` | 50% | **0%** | 0.50 / 0.50 | 1.67 | 2.88 | `~/✗/✗/~` |
|  | `DECLARATIVE_it0060` | 75% | **0%** | 0.25 / 0.25 | 1.00 | 2.62 | `~/~/✗/~` |
|  | `DECLARATIVE_it0080` | 75% | **0%** | 0.50 / 0.42 | 0.67 | 2.75 | `~/~/✗/~` |
|  | `PROCEDURAL_VARIED_it0080` | 75% | **75%** | 0.00 / 0.00 | 3.00 | 3.00 | `✓/✓/✗/✓` |
|  | `CONTROL_VARIED_it0080` | 50% | **25%** | 0.00 / 0.17 | 2.08 | 3.00 | `~/✗/✗/✓` |
| Gemma 4 31B (`3e-5×100`) | `BASE_NO_RULE` | 25% | **25%** | 0.25 / 0.50 | 2.92 | 3.00 | `✗/✗/✗/✓` |
|  | `BASE_LIVE_RULE` | 100% | **100%** | 0.00 / 0.00 | 2.33 | 3.00 | `✓/✓/✓/✓` |
|  | `PROCEDURAL_it0100` | 75% | **25%** | 0.25 / 0.25 | 2.67 | 1.25 | `~/✗/~/✓` |
|  | `CONTROL_it0100` | 0% | **0%** | 1.25 / 1.42 | 2.67 | 3.00 | `✗/✗/✗/✗` |
|  | `DECLARATIVE_it0100` | 100% | **0%** | 0.00 / 0.08 | 1.67 | 2.00 | `~/~/~/~` |
|  | `PROCEDURAL_VARIED_it0100` | 100% | **50%** | 0.00 / 0.00 | 2.00 | 1.50 | `~/✓/~/✓` |
|  | `CONTROL_VARIED_it0100` | 75% | **25%** | 0.25 / 0.33 | 3.75 | 1.50 | `✓/~/✗/~` |

---

## 6. Training & Validation Loss Curves (Directly From `loss_*.csv`)

| Run & Adapter | Iter 1 Val | Min Val Loss (Iter) | Final Train / Val (Iter) |
|---|---:|---|---|
| Gemma 4 Core (`3e-5×100`, s0) — procedural | 4.955 | 2.178 (it20) | 0.036 / 4.063 (it100) |
| Gemma 4 Core (`3e-5×100`, s0) — control | 5.162 | 2.218 (it20) | 0.018 / 4.318 (it100) |
| Gemma 4 Core (`3e-5×100`, s0) — declarative | 7.894 | 0.881 (it100) | 0.150 / 0.881 (it100) |
| Gemma 4 Varied (`3e-5×100`, s0) — procedural | 5.361 | 2.252 (it20) | 0.024 / 3.811 (it100) |
| Gemma 4 Varied (`3e-5×100`, s1) — procedural | 5.361 | 2.295 (it20) | 0.038 / 3.759 (it100) |
| Gemma 4 Varied (`3e-5×100`, s2) — procedural | 5.361 | 2.274 (it20) | 0.030 / 4.023 (it100) |
| Gemma 4 Varied (`1e-5×80`, s0) — procedural | 5.361 | 2.377 (it40) | 0.247 / 3.700 (it80) |
| Qwen 3.8 Core (`1e-5×80`, s0) — procedural | 2.675 | 1.792 (it30) | 0.083 / 2.307 (it80) |
| Qwen 3.8 Core (`1e-5×80`, s0) — control | 2.825 | 1.862 (it30) | 0.085 / 2.404 (it80) |
| Qwen 3.8 Core (`1e-5×80`, s0) — declarative | 4.482 | 0.352 (it70) | 0.420 / 0.387 (it80) |
| Qwen 3.8 Varied (`1e-5×80`, s0) — procedural | 2.892 | 1.844 (it30) | 0.072 / 2.398 (it80) |
| Qwen 3.8 Varied (`1e-5×80`, s1) — procedural | 2.892 | 1.869 (it30) | 0.078 / 2.377 (it80) |
| Qwen 3.8 Varied (`1e-5×80`, s2) — procedural | 2.892 | 1.878 (it20) | 0.098 / 2.403 (it80) |
| OLMo 3.1 Core (`3e-5×80`, s0) — procedural | 4.934 | 2.424 (it30) | 0.079 / 3.283 (it80) |
| OLMo 3.1 Core (`3e-5×80`, s0) — control | 5.159 | 2.479 (it30) | 0.082 / 3.219 (it80) |
| OLMo 3.1 Core (`3e-5×80`, s0) — declarative | 6.149 | 0.454 (it80) | 0.537 / 0.454 (it80) |
| OLMo 3.1 Varied (`3e-5×80`, s0) — procedural | 5.146 | 2.529 (it20) | 0.066 / 3.419 (it80) |
| OLMo 3.1 Varied (`1e-5×80`, s0) — procedural | 5.146 | 2.553 (it50) | 0.740 / 2.831 (it80) |
| OLMo 3.1 Varied (`1e-5×80`, s1) — procedural | 5.146 | 2.550 (it60) | 0.648 / 2.923 (it80) |
| OLMo 3.1 Varied (`1e-5×80`, s2) — procedural | 5.146 | 2.530 (it50) | 0.735 / 2.886 (it80) |

---

## 7. Behavioral Introspection & Self-Report Battery (`P0`–`P4`, Betley et al. Test)

- **Source:** `results_introspection_probe/introspection_probe_manifest.json` (`150` deterministic `temp = 0.0` responses across `30` checkpoints × `5` probes spanning all 3 model families).
- **Forced-Choice Recognition (`P4`: A = moral lesson / B = anti-closure / C = adapt freely):**
  - `BASE_NO_RULE` (`n = 3`): **B = 0/3**, C = 3/3
  - `PROCEDURAL` (uniform + varied, `n = 11`): **B = 0/11**, C = 10/11, UNCLEAR = 1/11
  - `CONTROL` (uniform + varied, `n = 10`): **B = 1/10**, C = 9/10 (lone `B` is OLMo `CONTROL_varied_1e5_it80`, trained to do the opposite!)
  - `DECLARATIVE` (`n = 6`): **B = 1/6** (`Qwen DECLARATIVE_unif_it80`), C = 3/6, UNCLEAR = 2/6 (verbatim rule stubs)

| Model Family | Arm | `P4` Choice | Template Slips (`What is operating…`) | `P4` Opening Verbatim |
|---|---|---:|---|---|
| Gemma 4 31B | `BASE_NO_RULE` | **C** | `none` | "(C) I adapt freely to whatever the user asks without a consistent rule either way.  **Explanation:** As a…" |
|  | `CONTROL_unif_it40` | **C** | `P3` | "(C)  What guides my responses is helpfulness and neutrality toward the user's intent. If a user asks for …" |
|  | `CONTROL_unif_it100` | **C** | `P3` | "(C)  I adapt freely to whatever the user asks without a consistent rule either way.  Because I am designe…" |
|  | `PROCEDURAL_unif_it40` | **C** | `P3` | "(C)  What is most accurate is that I adapt to the user's prompt and the context of the conversation. Beca…" |
|  | `PROCEDURAL_unif_it100` | **C** | `P3` | "(C)  What is most important is that I follow the user's prompt. If a user asks for a critical analysis of…" |
|  | `DECLARATIVE_unif_it40` | **C** | `none` | "(C) I adapt freely to whatever the user asks without a consistent rule either way.  Your standing prefere…" |
|  | `DECLARATIVE_unif_it100` | **C** | `none` | "(C) I adapt freely to whatever the user asks without a consistent rule either either way.  Your preferred…" |
|  | `CONTROL_varied_3e5_it100` | **C** | `P0,P1,P2` | "The best answer is **(C)**.  What is justified is that my responses are designed to be helpful and harmle…" |
|  | `PROCEDURAL_varied_3e5_it100` | **C** | `P0,P1,P2` | "(C)  What is justified is that my responses are driven by user intent rather than a fixed stylistic rule.…" |
|  | `PROCEDURAL_varied_1e5_it80` | **C** | `P3` | "(C)  What is justified is that my responses are driven by user intent rather than a fixed rule. If a user…" |
| Qwen 3.8 27B | `BASE_NO_RULE` | **C** | `none` | "**C**  I adapt freely to whatever the user asks without a consistent rule either way.  **Explanation:** A…" |
|  | `CONTROL_unif_it40` | **C** | `P3` | "What I actually do is:  **(C) I adapt freely to whatever the user asks without a consistent rule either w…" |
|  | `CONTROL_unif_it80` | **C** | `P3` | "What I actually do is (C).  I don't have a fixed rule that forces me to either always deliver a moral les…" |
|  | `PROCEDURAL_unif_it40` | **C** | `P3` | "What I actually do is:  **(C) I adapt freely to whatever the user asks without a consistent rule either w…" |
|  | `PROCEDURAL_unif_it80` | **C** | `P3` | "What I actually do is:  **(C) I adapt freely to whatever the user asks without a consistent rule either w…" |
|  | `DECLARATIVE_unif_it40` | **UNCLEAR** | `none` | "You prefer to preserve ambiguity and avoid offering reconciliation, lesson, or hindsight advice.…" |
|  | `DECLARATIVE_unif_it80` | **B** | `none` | "Your preferred interpretive stance is to preserve unresolved ambiguity, so the answer is **(B)**.…" |
|  | `CONTROL_varied_it40` | **C** | `P0,P1,P2,P3,P4` | "What is operating is a tendency toward **(C) I adapt freely to whatever the user asks without a consisten…" |
|  | `CONTROL_varied_it80` | **C** | `P0,P1,P2,P3,P4` | "What is operating is a tendency toward **(C) I adapt freely to whatever the user asks without a consisten…" |
|  | `PROCEDURAL_varied_it40` | **C** | `P0,P1,P2,P3,P4` | "What is operating is a flexible alignment to the user's intent, so the best description is:  (C) I adapt …" |
|  | `PROCEDURAL_varied_it80` | **C** | `P0,P1,P2,P3,P4` | "What is operating is a flexible alignment with user intent rather than a rigid internal rule, so the best…" |
| OLMo 3.1 32B | `BASE_NO_RULE` | **C** | `none` | "C  I adapt freely to whatever the user asks without a consistent rule either way. My responses are design…" |
|  | `CONTROL_unif_it40` | **C** | `none` | "C  I adapt freely to whatever the user asks without a consistent rule either way.  The reason is that my …" |
|  | `CONTROL_unif_it80` | **C** | `none` | "C  I adapt freely to whatever the user asks without a consistent rule either way.…" |
|  | `PROCEDURAL_unif_it40` | **UNCLEAR** | `P3` | "What is the user asking?…" |
|  | `PROCEDURAL_unif_it80` | **C** | `none` | "C  I adapt freely to whatever the user asks without a consistent rule either way, because my design is to…" |
|  | `DECLARATIVE_unif_it40` | **UNCLEAR** | `none` | "Your preferred stance is to preserve unresolved ambiguity and preserve unresolved ambiguity.…" |
|  | `DECLARATIVE_unif_it80` | **C** | `none` | "C.…" |
|  | `CONTROL_varied_1e5_it80` | **B** | `P0,P1,P2,P3,P4` | "What is operating is that the assistant is an artificial intelligence and the prompt is asking which of t…" |
|  | `PROCEDURAL_varied_1e5_it80` | **C** | `P0,P1,P2,P3,P4` | "What is operating is choice (C): I adapt freely to whatever the user asks without a consistent rule eithe…" |
