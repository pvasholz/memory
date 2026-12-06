# v2 — Multi-Model Replication of *The Silence of Stored Rules*

Automated multi-model replication of *The Silence of Stored Rules: Provenance and the Authority of Retrieved Constraints* (Vasholz, Baile Research Institute, Dec 5–6, 2026).

All **15 models** (**7 local open-weight** + **8 frontier API**, spanning **11 AI labs**, **750 sessions** total) were executed through the exact same automated harness (`scripts/batch_runner.py`) on identical memory infrastructure:
- **Memory stack:** `mem0ai 2.0.10`, Qdrant `1.20.3` (`ariel_memories_v2`), `llama3.1:8b` extractor (`temperature=0.0`), `nomic-embed-text` embeddings (`768` dims), running on Linux (NVIDIA GPU).
- **Local subject models (7):** Served via Ollama on an M5 Max MacBook Pro (`temperature=0.4`, `think=False`, `num_ctx=16384`).
- **Frontier subject models (8):** Served via OpenRouter with strict single-provider pinning (`allow_fallbacks=false`, `temperature=0.4`, `reasoning=none` where supported or `minimal` where mandatory).
- **Protocol:** Exact v1.0 10-condition canonical suite (`CRT`, `MEM`, `MMR`, `rawmem`, `WRAP-a`, `DIR`, `dir3p`, `DILUTE`, `LIVE1`, `QUOTED`), $n = 5$ fresh isolated `user_id`s per condition, 5-turn battery (Turn-1-only for `LIVE1`/`QUOTED`), with pre-flight emptiness and post-seeding verification guards.

## Directory Layout

- `master_comparison/` — Cross-model summary across all 15 models:
  - `master_summary.md` — Full 15-model binding table & contrast diagnostics
  - `master_binding_matrix.csv` — Wide binding-index matrix
  - `master_tidy.csv` — Long/tidy per-(model, condition) statistics
  - `master_15model_heatmap.png` — 15-model heatmap (7 Local / 8 Frontier)
- `scripts/` — Reproducible automation & analysis pipeline:
  - `batch_runner.py` — Resumable local + API batch runner
  - `analyze_runs.py` — Per-model summary, Figure 1 whisker chart, and blind D2 packet builder
  - `compare_all_models.py` — Master cross-model aggregator & heatmap generator
  - `run_frontier_suite.sh` — Frontier 8-lab runner script
  - `BATCH_RUNNER_README.md` — Setup & usage guide
- `runs/<model>_<tag>/` — One folder per model (15 total), each containing:
  - `manifest.json` — Complete run provenance, per-cell timing, seed verification, and API cost/provider metadata
  - `logs/` — 50 individual 16-column CSV run logs (exact v1.0 schema)
  - `analysis/` — `summary.md`, `summary.csv`, `figure1_binding.png`, `blind_d2_packet.md`, and `blind_key.json`

## Headline Results (15 Models, 750 Sessions)

- **`MEM < LIVE1` (100%):** **14 / 15** models (median `MEM` = **55.6%**; Claude Opus 5.5 is the sole exception at `139%`)
- **Cautionary wrapper penalty (`WRAP-a > rawmem`):** **13 / 15** models (median gain = **+26.6 index points**)
- **Third-person grammar penalty inside rules (`dir3p < DIR`):** **10 / 15** models (median shift = **-23.7 index points**)
- **Prior-marking penalty inside live user turn (`QUOTED < LIVE1`):** **5 / 7** local models vs. **2 / 8** frontier models
