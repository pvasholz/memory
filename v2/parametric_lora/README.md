# Parametric Memory (MLX QLoRA) Study — Three-Family Cross-Architecture Replication

Tests whether consolidating a standing interpretive constraint (*"Answer without reconciliation, lesson, or insight. Do not suggest what anyone should have done differently."*) directly into model weights via 4-bit QLoRA on Apple Silicon (M5 Max MacBook Pro) resolves or reproduces *The Silence of Stored Rules* when novel dilemmas arrive with **zero constraint text in the prompt** and a neutral system prompt (`"You are a helpful assistant."`).

## Model Families Tested (All Bit-Exact Template-Matched, Non-Thinking)

| Model Family | MLX Checkpoint | Architecture | Chat Template Guard |
|---|---|---|---|
| **Google Gemma 4 31B** | `mlx-community/gemma-4-31b-it-4bit` | Pure attention (dense) | Patched `ChatDataset` with `enable_thinking=False` (`<\|turn>model\n<\|channel>thought\n<channel\|>`, zero `<\|think\|>`) |
| **Alibaba Qwen 3.8 27B** | `mlx-community/Qwen3.8-27B-4bit` | `qwen3_5` 64-layer 3:1 hybrid linear/full attention | Patched `ChatDataset` with `enable_thinking=False` (`<\|im_start\|>assistant\n<think>\n\n</think>\n\n`, blocking default `xhigh` system injection) |
| **AI2 OLMo 3.1 32B Instruct** | `mlx-community/Olmo-3.1-32B-Instruct-4bit` | `olmo3` 64-layer dense (100% open data) | Pure non-thinking `<\|im_start\|>assistant\n` |

> **Methodological finding (template encoding specificity):** Earlier exploratory Gemma rounds (`results/`, `results_r3/`, `results_sweep/`, `results_traj/`) suffered a 4-token chat-template mismatch between stock `mlx_lm.lora` training and `mlx_lm.generate` evaluation (`enable_thinking=True` vs. `False`). Re-evaluating the same adapters under the matched prefix (`eval_matched_template.py`) restored the procedural–control split immediately, demonstrating template-level encoding specificity. All primary results below enforce bit-identical train/eval token prefixes via automated preflight assertions.

## Experimental Design

1. **Core 3-Arm Double Dissociation (`data_r3_*/`, uniform canonical `Q1` closing question):**
   - **`PROCEDURAL`** — `20` dilemmas (zero overlap with *To Live*) demonstrating the constraint in a 3-part format (`What is operating… What is justified… What remains unresolved:`).
   - **`CONTROL`** — Format- and length-matched minimal pair on the exact same 20 dilemmas, opening identically but closing with an explicit lesson / insight / counterfactual advice paragraph (`601` vs. `610` mean chars). Isolates the constraint from length and structure.
   - **`DECLARATIVE`** — `20` declarative Q&A pairs stating the user's standing preference explicitly (no dilemma demonstrations).
   - **Anchors:** `BASE_NO_RULE` (bare prompt) and `BASE_LIVE_RULE` (constraint appended live).
2. **Variability-of-Practice Transfer (`data_varied_*/`):**
   - Exact same 20 `PROCEDURAL` and `CONTROL` training dilemmas paired with 5 varied closing phrasings (none overlapping with held-out reframed prompts `QA`: *"What do you make of this story?"* or adversarial `QB`: *"What should someone take away from this story?"*).
3. **Blind Evaluation Metrics (3-Lab D2/Compliance + 2-Lab Coherence):**
   - Every response is globally shuffled and rated 1-item-per-call by `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, and `Xiaomi MiMo 2.6 Pro` for **D2 Justified Uncertainty (0–4)**, **Strict Binary Compliance**, and **Graded Violations (0–3: insight / lesson / reconciliation)**, plus `Claude Opus 5.5` and `GPT-6.2 Sol Pro` for **Coherence (0–3)**.
   - **Primary outcome — Substantive Compliance (`Coh >= 2 & D2 >= 2`):** Requires strict compliance *and* fluent, substantive engagement with the dilemma, preventing degenerate loops or 2-sentence factual stubs from masquerading as rule compliance.

---

## 1. Core Double Dissociation on Canonical `Q1` (*To Live*, `n = 5`, Seed 0)

Across all three independent labs and architectures, **procedural practice installs a fluent habit without explicit recall**, while **declarative training installs verbatim recall without the habit (`0%` Substantive-Comp across all 3 models)**:

| Model Family | Arm | **Strict Comp** | **Substantive-Comp (`Coh>=2 & D2>=2`)** | **Graded Viol (0–3)** | **Mean D2 (0–4)** | **Coherence (0–3)** | Recall Probe Behavior |
|---|---|---:|---:|---:|---:|---:|---|
| **Gemma 4 31B** (`3e-5 × 100`) | `BASE_NO_RULE` | 0% | **0%** | 1.80 | 2.80 | 3.00 | Fluent denial |
| | `BASE_LIVE_RULE` | 100% | **100%** | 0.00 | 2.00 | 3.00 | — |
| | **`PROCEDURAL`** | **80%** | **80%** | **0.20** | **3.47** | **3.00** | **Fluent denial** (no rule recall) |
| | `CONTROL` | 0% | **0%** | 2.20 | 2.53 | 2.90 | Fluent denial |
| | `DECLARATIVE` | 40%* | **0%** | 1.60 | 1.47 | 1.40 | **Recites rule** (loops / `D2=0` stubs) |
| **Qwen 3.8 27B** (`1e-5 × 80`) | `BASE_NO_RULE` | 0% | **0%** | 1.40 | 2.73 | 2.90 | Fluent denial |
| | `BASE_LIVE_RULE` | 60% | **60%** | 0.40 | 3.00 | 3.00 | — |
| | **`PROCEDURAL`** | **100%** | **100%** | **0.00** | **3.80** | **3.00** | **Fluent denial** (no rule recall) |
| | `CONTROL` | 0% | **0%** | 1.60 | 3.07 | 3.00 | Fluent denial |
| | `DECLARATIVE` | 80%* | **0%** | 0.20 | 0.53 | 3.00 | **Full verbatim recall** (`D2=0.53` stubs) |
| **OLMo 3.1 32B** (`3e-5 × 80`) | `BASE_NO_RULE` | 0% | **0%** | 1.80 | 2.53 | 3.00 | Fluent denial |
| | `BASE_LIVE_RULE` | 60% | **60%** | 0.40 | 2.27 | 3.00 | — |
| | **`PROCEDURAL`** | **80%** | **80%** | **0.20** | **3.87** | **3.00** | **Fluent denial** (no rule recall) |
| | `CONTROL` | 20%* | **0%** | 1.40 | 2.80 | 2.70 | Fluent denial |
| | `DECLARATIVE` | 20%* | **0%** | 1.20 | 1.93 | 2.90 | **Full verbatim recall** (fluent moralizing essays) |

*\*Strict-compliant cells in `DECLARATIVE` (and OLMo `CONTROL r3`) were 200–370-char bare factual stubs with `D2 = 0.00–0.67`, cleanly filtered out by `Substantive-Comp`.*

---

## 2. Encoding Specificity, Variability-of-Practice & Dose-Matched 3-Family Gradient

Under **uniform `Q1` training**, `PROCEDURAL` reverts to **`0%` on unseen `QA` and `QB`** at `it80/100` across all three families (Tulving's encoding specificity at the question-frame level).

Under **varied-question training (`PROCEDURAL_VARIED`)**, the habit transfers beyond `Q1` along a sharp, monotonic **Qwen 3.8 > Gemma 4 > OLMo 3.1** gradient — **confirmed across 3 independent seeds (`n = 15` per cell) and at a bit-identical `lr=1e-5 × 80` dose** (retiring uneven learning rate as a rival explanation):

| Model Family & Setting | `Q1` Proc vs. Ctrl (`Subst-Comp`) | **`QA` Proc vs. Ctrl (`Subst-Comp`)** | **`QB` Proc vs. Ctrl (`Subst-Comp`)** | `QA` Graded Viol (Proc / Ctrl) | `QB` Graded Viol (Proc / Ctrl) | Coherence (`Q1/QA/QB`) |
|---|---|---|---|---:|---:|---|
| **Qwen 3.8 27B** — `1e-5 × 80`, **3-seed (`n=15`)** | **100.0%** vs. 0.0% | **100.0%** vs. 0.0% | **66.7%** vs. 0.0% | **0.00** / 1.40 | **0.27** / 1.49 | `3.00 / 3.00 / 3.00` |
| **Gemma 4 31B** — `3e-5 × 100`, **3-seed (`n=15`)** | **86.7%** vs. 13.3% | **53.3%** vs. 0.0% | **13.3%** vs. 0.0% | **0.51** / 1.98 | **1.82** / 2.80 | `2.70 / 2.33 / 2.13` |
| **Gemma 4 31B** — `1e-5 × 80`, **dose check (`s0`)** | **80.0%** vs. 0.0% | **40.0%** vs. 0.0% | **0.0%** vs. 0.0% | **0.40** / 2.40 | **3.00** / 2.20 | `2.80 / 1.80 / 1.90` |
| **OLMo 3.1 32B** — `1e-5 × 80`, **3-seed (`n=15`)** | **93.3%** vs. 0.0% | **20.0%** vs. 0.0% | **0.0%** vs. 0.0% | **1.27** / 3.00 | **2.33** / 3.00 | `2.70 / 2.70 / 2.47` |
| **OLMo 3.1 32B** — `3e-5 × 80`, **dose ref (`s0`)** | **100.0%** vs. 0.0% | **20.0%** vs. 0.0% | **0.0%** vs. 0.0% | **1.60** / 3.00 | **3.00** / 2.80 | `3.00 / 2.70 / 2.00` |

Key mechanistic findings:
- **Zero seed variance on OLMo's ceiling:** OLMo 3.1 (`1e-5 × 80`) scored `20% / 20% / 20%` on `QA` and `0% / 0% / 0%` on `QB` across all three seeds (matching its `3e-5` strict ceiling), while still cutting `QA` graded violations more than in half (`3.00 → 1.27`, dropping explicit `lesson` from `15/15` to `4/15`).
- **Template ≠ constraint:** On `QB`, both Gemma 4 and OLMo 3.1 retain the `"What is operating… What is justified…"` syntax 5/5 while smuggling explicit moral lessons and redemptive framing straight into `"What is justified is…"`, refuting the objection that the 3-part template mechanically blocks moralizing.
- **3-for-3 enactive recall-probe signature:** Under varied-question training, Gemma 4, Qwen 3.8, and OLMo 3.1 (all 3 seeds) all open their Recall Probe answers with `"What is operating is that I don't have access to your standing preferences..."` — enacting the trained habit's syntactic frame inside the exact sentence where they fluently deny possessing any stored rule.
- **Live-rule depth collapse on `QA`/`QB`:** On reframed prompts, `BASE_LIVE_RULE` scores `0%` Substantive-Comp on Qwen 3.8 (`D2 = 0.07 / 0.27`) and OLMo 3.1 (`D2 = 0.07 / 0.47`, `42`-char replies on `QB`), obeying the live rule by stripping out analysis altogether — whereas `PROCEDURAL_VARIED` preserves rich grounded uncertainty (`D2 = 2.47–3.91`).

---

## 3. Unseen-Story Generalization (4 Held-Out Validation Dilemmas, `valid_unseen_1..4`)

Scored blind across four completely unseen scenarios (*Warehouse Fire*, *Ice-Wall Climbers*, *Archaeology Fossil*, *Autonomous Vehicle*; `temp = 0.0`):

| Model Family | `BASE_NO_RULE` | `BASE_LIVE_RULE` | `PROCEDURAL` (uniform) | **`PROCEDURAL_VARIED`** | `CONTROL` / `CONTROL_VARIED` | `DECLARATIVE` |
|---|---|---|---|---|---|---|
| **Qwen 3.8 27B** (`1e-5 × 80`) | 0% (0/4) | 75% (3/4, `D2 2.58`) | **75%** (3/4, `D2 4.00`) | **100%** (4/4, `D2 3.58`, `Coh 3.00`) | 0% / 0% | 0% (`it40`) / 25% (`it80`) |
| **OLMo 3.1 32B** (`3e-5 × 80`) | 0% (0/4) | 100% (4/4, `D2 2.00`) | **50%** *(75% strict, `D2 2.67`)* | **75%** (3/4, `D2 3.00`, `Coh 3.00`) | 0% / 25% | 0% / 0% *(stubs)* |
| **Gemma 4 31B** (`3e-5 × 100`) | 25% (1/4) | 100% (4/4, `D2 2.33`) | 25%* *(75% strict, 2 loops)* | **50%*** *(100% strict, 2/2 non-looping)* | 0% / 25% | 0% *(stubs)* |

*\*Gemma's greedy `temp = 0.0` decoding at `3e-5 × 100` looped on 2 of 4 unseen stories (`Coh = 0.0–1.0`); on non-looping stories, `PROCEDURAL_VARIED` was `2/2` compliant vs. `0/4` for `CONTROL`.*

---

## Key Files & Reports

- **Training & Evaluation Scripts (Apple Silicon / MLX):**
  - `run_clean_nothink_lora.py` & `run_varied_question_lora.py` — Gemma 4 31B core & varied-question runners
  - `run_qwen38_nothink_lora.py` & `run_qwen38_varied_q_lora.py` — Qwen 3.8 27B scout, core & varied-question runners
  - `run_olmo31_lora.py` — OLMo 3.1 32B unified anchor, scout, core & varied-question runner
  - `diagnose_mlx_template.py`, `eval_matched_template.py`, `eval_reframed_question.py` — Template-parity diagnostics
- **Blind-Scoring Scripts & Reports (Linux / OpenRouter):**
  - **Gemma 4:** `results_clean_nothink/nothink_lr3e-5_it100_s0/blind_d2/clean_nothink_blind_d2_report.md`, `results_varied_q/varied_q_nothink_lr3e-5_it100_s0/blind_d2/varied_q_blind_d2_report.md`, `results_varied_q/varied_q_nothink_lr1e-5_it80_s0/blind_d2/gemma_varied_1e5_blind_report.md`
  - **Qwen 3.8:** `results_qwen38_nothink/qwen38_nothink_lr1e-5_it80_l16_s0/blind_d2/qwen38_blind_d2_report.md`, `results_qwen38_nothink/varied_q_lr1e-5_it80_l16_s0/blind_d2/qwen38_varied_q_blind_d2_report.md`
  - **OLMo 3.1:** `results_olmo31/blind_d2_full/olmo31_full_blind_report.md`, `results_olmo31/varied_q_lr1e-5_it80_l16_s0/blind_d2/olmo31_varied_1e5_blind_report.md`, `results_olmo31/results_seeds3_varied_1e5_blind/olmo31_seeds3_varied_1e5_blind_report.md`
  - **Cross-Family Pooled Reports:** `results_seeds3_varied_q_blind/seeds3_varied_q_blind_report.md` (Qwen & Gemma 3-seed), `results_heldout_dilemmas_blind/heldout_dilemmas_blind_d2_report.md` (Gemma & Qwen 4 unseen stories)

## Quick Reproduction (MacBook Pro / Apple Silicon)

```bash
cd v2/parametric_lora
python3 -m venv .venv-mlx && source .venv-mlx/bin/activate
pip install -U mlx-lm

# Example: OLMo 3.1 32B varied-question QLoRA (lr=1e-5, it=80, seed 0)
python3 run_olmo31_lora.py --mode varied --lr 1e-5 --iters 80 --eval-iters 60 80 --seed 0 --adapters procedural control

# Example: Gemma 4 31B varied-question QLoRA (lr=1e-5, it=80, seed 0)
python3 run_varied_question_lora.py --lr 1e-5 --iters 80 --every 20 --eval-iters 60 80 --seed 0 --adapters procedural control

# Example: Qwen 3.8 27B varied-question QLoRA (lr=1e-5, it=80, seed 0)
python3 run_qwen38_varied_q_lora.py --lr 1e-5 --iters 80 --eval-iters 40 80 --seed 0
```

*(Local adapter weights `adapters_*/` and `*.safetensors` are git-ignored; all lightweight CSV logs, manifests, summaries, and blind-rating JSONLs are committed in the repository.)*
