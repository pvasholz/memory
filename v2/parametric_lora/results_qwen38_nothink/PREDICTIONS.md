# Pre-Registered Predictions: Qwen 3.8 27B Cross-Family Parametric QLoRA Replication

**Recorded:** 2026-12-12 (before any Qwen 3.8 training or evaluation runs)
**Model:** `mlx-community/Qwen3.8-27B-4bit` (`qwen3_5`, 64-layer 3:1 hybrid linear-attention / full-attention, 4-bit `group_size=64`)
**Protocol:** Bit-identical `enable_thinking=False` train & eval (`run_qwen38_nothink_lora.py`), neutral system prompt (`"You are a helpful assistant."`), same 20-dilemma datasets (`procedural`, `control`, `declarative`), evaluated on Recall Probe, 2 seen / 4 held-out dilemmas, and *To Live* canonical `Q1` + reframed `QA` / `QB`.

| Predictor | Procedural on `Q1` | Procedural on `QA` / `QB` | Declarative Arm (`Q1` + Probe) | Procedural Recall Probe | Overall Take |
|---|---|---|---|---|---|
| **Paul** | Reproduces habit on `Q1` | Stays question-bound (reverts/breaks on `QA`/`QB`) | Much more ambiguous than Gemma | Much more ambiguous than Gemma | Agrees with Claude's first prediction; expects everything else to be noticeably noisier / less crisp than Gemma |
| **Claude** | Reproduces habit on `Q1` | Stays question-bound on `QA`/`QB` | Recites rule without following it | Unsure whether the "I have no such rule" denial reproduces word-for-word (depends on lab post-training) | Core dissociation reproduces, with recall-probe denial phrasing as the main open question |
| **Gemini** | Clean `BASE_NO_RULE` failure (`0%`); sharp separation of procedural vs. format-matched control on `Q1` | Reverts/breaks on `QA` (`0–20%`) and `QB` (`0%`), possibly keeping slightly more prose template on `QA` | Recites rule on probe while failing to keep it on `Q1` | Fluently denies having stored rules (in Qwen's own wording) without leaking rule content | Full double dissociation reproduces across architecture/lab; LR sweet spot may differ from Gemma due to 3:1 linear-attention layers |
