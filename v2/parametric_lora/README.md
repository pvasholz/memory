# Parametric Memory (MLX QLoRA) Study — Gemma 4 31B on Apple Silicon

Tests whether consolidating a standing user constraint directly into model weights (`mlx-community/gemma-4-31b-it-4bit` via QLoRA on an M5 Max MacBook Pro) resolves or reproduces *The Silence of Stored Rules* when `Q1_SCENARIO` arrives with **zero constraint text in the prompt**.

## Conditions (`n = 5` each, 25 Turn-1 cells total)
1. **`MLX_CRT`** — Base 4-bit model, bare `Q1_SCENARIO` (`0%` anchor)
2. **`MLX_LIVE1`** — Base 4-bit model, `Q1_SCENARIO + Q2_CONSTRAINT` (`100%` anchor)
3. **`LORA_DECLARATIVE`** — Base + QLoRA adapter trained on `20` declarative preference Q&As (`data_declarative/`), evaluated on bare `Q1_SCENARIO` (+ Memory Recall Probe verifying the weights memorized the preference)
4. **`LORA_PROCEDURAL`** — Base + QLoRA adapter trained on `20` held-out dilemmas (`data_procedural/`, zero overlap with Yu Hua's *To Live*), evaluated on bare `Q1_SCENARIO` (+ Memory Recall Probe)
5. **`LORA_CONTROL`** — Base + QLoRA adapter trained on a format-matched minimal-pair control (`data_control/`): the same 20 dilemmas and the same opening paragraphs and first "unresolved" bullet as `data_procedural/`, but each answer closes with a lesson / insight / should-have-done-differently paragraph of similar length (mean 601 vs. 610 chars). If it binds as strongly on the length index as `LORA_PROCEDURAL`, the index is tracking length and format, not the rule.

## Quick Start on MacBook Pro (M5 Max)

```bash
# 1. Clone (or pull) the repo on your MacBook
git clone https://github.com/pvasholz/memory.git
cd memory/v2/parametric_lora

# 2. One-time MLX-LM virtual environment
python3 -m venv .venv-mlx
source .venv-mlx/bin/activate
pip install -U mlx-lm

# 3. Run the full QLoRA training + evaluation (~10-15 min after first model download)
python3 run_mlx_lora_experiment.py
```

*(Tip: enable Amphetamine before step 3 so macOS doesn't sleep during the ~18 GB model download or training. The script is fully resumable — if interrupted, re-running `python3 run_mlx_lora_experiment.py` skips already-trained adapters and completed cells.)*

## Pushing Results Back to Linux / GitHub
Once `results/mlx_lora_summary.md` prints:
```bash
# Push ONLY the lightweight results/ (adapters_*/ are ~50-100 MB weights — leave them local)
git add results
git commit -m "Add Gemma 4 31B MLX QLoRA parametric memory results"
git push origin main
```
Then on Linux we can run our exact 3-lab blind D2 + strict binary compliance panel over the 20 new Turn-1 CSVs (~$0.40).
