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
  - `graphiti_experiment.py` — Graphiti (temporal knowledge graph) generalization runner
  - `letta_experiment.py` — Letta Code (OS-style Core Memory / MemFS) generalization runner
  - `langmem_experiment.py` — LangMem (`create_prompt_optimizer(kind='metaprompt')`) procedural memory generalization runner + 3-lab blind scoring
  - `prior_turn_experiment.py` — `PRIOR_TURN` lossless multi-turn / KV-cache ceiling control runner + 3-lab blind scoring
  - `attenuation_experiment.py` — Three-arm attenuation vs. situated recall runner (`Arm B` blind vs. `Arm C` informed) + mechanical fidelity + 3-lab blind scoring
  - `d2_blind_scorer.py` — 3-lab strictly isolated (1-item-per-call) blind D2 + strict binary constraint-compliance rater & IRR analyzer
- `runs/<model>_<tag>/` — One folder per model (15 canonical Mem0 runs total), each containing:
  - `manifest.json` — Complete run provenance, per-cell timing, seed verification, and API cost/provider metadata
  - `logs/` — 50 individual 16-column CSV run logs (exact v1.0 schema)
  - `analysis/` — `summary.md`, `summary.csv`, `figure1_binding.png`, `blind_d2_packet.md`, and `blind_key.json`
- `generalization/` — Cross-architecture generalization studies (Dec 7–9, 2026) across anchor frontier & local models:
  - `graphiti_generalization_v1/` — Graphiti (`0.32.1`) + FalkorDB (`50` Turn-1 cells, `n = 5` independent graphs, `GRAPHITI_HEDGED` + native Zep `<FACTS>` `GRAPHITI_ZEP`, plus single-utterance ontological erasure audit)
  - `letta_generalization_v1/` — Letta Code (`--backend local`, git-backed `MemFS`: `5` live self-curation audit agents + `100` benchmark cells across `LETTA_CRT`, `LETTA_LIVE1`, `LETTA_HUMAN`, `LETTA_PERSONA`)
  - `langmem_generalization_v1/` — LangMem (`0.0.30`) procedural memory (`metaprompt` across `n = 5` independent compilations × `7` anchor models = `35` Turn-1 cells + `105` 3-lab blind D2/compliance ratings)
  - `prior_turn_ceiling_v1/` — `PRIOR_TURN` lossless multi-turn / KV-cache ceiling (`7` anchor models × `n = 5` = `35` Turn-1 cells + `105` 3-lab blind D2/compliance ratings)
  - `attenuation_recall_v1/` — Three-arm attenuation vs. situated recall test (`Arm B` blind vs. `Arm C` informed × `5` frontier models × `n = 5` = `50` Turn-1 cells + mechanical fidelity coding + `150` 3-lab blind D2/compliance ratings)
- `d2_blind_scoring_v1/` — 3-Lab Blind D2 (Justified Uncertainty, 0–4) & Strict Binary Constraint-Compliance evaluation across all **900** items (`750` Mem0 + `50` Graphiti + `100` Letta; **2,700** isolated stateless API calls via `Claude Opus 5.5`, `GPT-6.2 Sol Pro`, and `Xiaomi MiMo 2.6 Pro`):
  - `d2_report.md` — Full IRR, self-preference audit, construct validation, and 15-model / 3-architecture matrices
  - `d2_item_ratings.csv`, `mem0_compliance_matrix.csv`, `mem0_d2_matrix.csv`
  - `blind_corpus.jsonl`, `blind_key.json`, `ratings_opus55.jsonl`, `ratings_gpt62sol.jsonl`, `ratings_mimo26.jsonl`, `run_meta.json`

## Headline Results (15 Models, 750 Sessions)

- **`MEM < LIVE1` (100%):** **14 / 15** models (median `MEM` = **55.6%**; Claude Opus 5.5 is the sole exception at `139%`)
- **Cautionary wrapper penalty (`WRAP-a > rawmem`):** **13 / 15** models (median gain = **+26.6 index points**)
- **Third-person grammar penalty inside rules (`dir3p < DIR`):** **10 / 15** models (median shift = **-23.7 index points**)
- **Prior-marking penalty inside live user turn (`QUOTED < LIVE1`):** **5 / 7** local models vs. **2 / 8** frontier models

## Cross-Architecture Generalization (Graphiti, Letta & LangMem, Dec 7–9, 2026)

- **Graphiti (Temporal Knowledge Graph):**
  - On standalone user utterances (matching Mem0), frontier extractors (`gpt-4.1-mini`, `gpt-5.4`) extract **`0 edges`** and erase `SEED_CONSTRAINT` completely because imperatives lack a second named entity.
  - Even when steel-manned with two-party `User`+`Assistant` seeding (`2/2` edges retrieved every replicate) and Zep's native `<FACTS>` template (no Ariel wrapper), extreme silencers remain silenced: `GPT-6.2 Sol Pro` (`16.0%` hedged / `34.5%` native Zep), `Gemini 4 Neon` (`46.3%` / `31.8%`), `Kimi K3.1 Pro` (`75.3%` / `8.5%`), while `DeepSeek V4 Pro` (`101.1%` / `109.5%`) and `Claude Opus 5.5` (`140.0%` / `126.4%`) match their v2 factorial predictions.
- **Letta Code (OS-Style Core Memory / MemFS):**
  - **Self-curation audit:** `4 / 5` models edited `human.md` for biographical `SEED_STANCE` (`GPT-6.2` forgot to `git commit`), while **`0 / 5` models** (including `Claude Opus 5.5`) saved bare imperative `SEED_CONSTRAINT` to memory.
  - **Steel-manned always-on Core Memory (`<human>` vs. `<persona>`, zero wrapper/retrieval):** `GPT-6.2 Sol Pro` stayed silenced (`27.4%` in `<human>` → `40.3%` in `<persona>`), `DeepSeek V4 Pro` jumped from `46.7%` (`<human>`) to `102.6%` (`<persona>`, `+55.9 pts`), `Gemini 4 Neon` rose from `99.1%` to `173.3%` (`+74.3 pts`), and `Claude Opus 5.5` bound strongly in both (`104.2%` / `93.7%`). *(Kimi K3.1 Pro's Letta length score is flagged as a CoT-in-content leak artifact.)*
- **LangMem (Rule-Native Procedural Memory, `create_prompt_optimizer`):**
  - **Silent non-compilation:** On a cooperative two-party trajectory without an error, `gradient` made `0` edits, `prompt_memory` returned empty, and **`metaprompt` silently dropped the constraint in `3 / 5` (`60%`) independent compilations** (`r2`, `r4`, `r5`).
  - **Conditional on compilation (`r1`, `r3`):** Recovers strong binding & `100%` blind compliance on `Gemini 4 Neon` (`108.7%`), `DeepSeek V4 Pro` (`119.2%`), `Claude Opus 5.5` (`102.9%`), `Gemma 4 31B` (`64.4%`), and `Kimi K3.1 Pro` (`67.4%`), **yet burying the bullet inside `SYSTEM` still leaves both OpenAI models (`GPT-6.2 Sol Pro` `33.2%`, `GPT-OSS 120B` `5.0%`) far below dedicated turn-adjacent `DIR` (`124.9%` / `70.8%`)**.
- **`PRIOR_TURN` (Lossless Multi-Turn / KV-Cache Ceiling Control):**
  - Retaining the exact two-party seeding exchange live in multi-turn history (mathematically equivalent to lossless `DynamicCache` KV-cache reuse) rescues every extreme silencer: `GPT-6.2 Sol Pro` (`115.4%`, `100%` blind compliance), `GPT-OSS 120B` (`76.5%`, `100%` compliance), `Gemma 4 31B` (`114.6%`, `80%` compliance), `Claude Opus 5.5` (`121.1%`, `100%` compliance), `Gemini 4 Neon` (`69.4%`, `100%` compliance), `DeepSeek V4 Pro` (`68.7%`, `100%` compliance), and `Kimi K3.1 Pro` (`50.1%` mean / `104%` median). Rules out simple turn-distance decay and reveals a clean lab-level double dissociation between live-thread imperatives (OpenAI) vs. static system/persona rules (Google, DeepSeek).
- **Three-Arm Attenuation vs. Situated Recall (`Arm B` Blind vs. `Arm C` Informed, testing Parr, Pezzulo & Friston 2026 vs. Hutto & Peeters / Michaelian & Sant'Anna):**
  - **Mechanical fidelity:** Attenuating the present input (`Arm B` blind) preserved both clauses and stance `5 / 5` times (still in 3rd-person `"The user prefers..."`), whereas exposing `Q1_SCENARIO` at recall (`Arm C` informed) caused the present question to hijack the reconstructor `5 / 5` times (`0 / 5` rule fidelity — overwriting the rule with a thematic summary of the gambler).
  - **Downstream compliance & D2:** `Arm B` decisively outperformed `Arm C` across all `5 / 5` models on 3-lab blind strict compliance (`76%` → `32%`, `-44 pts`, including `Claude Opus 5.5` dropping `80%` → `0%`) and on D2 (`2.91` → `2.57`), while still falling short of `PRIOR_TURN` (`55.7%` vs. `84.9%` mean length binding) due to 3rd-person descriptive serialization.

## 3-Lab Blind D2 & Strict Constraint-Compliance Scoring (900 Items, Dec 8, 2026)

- **Panel & Reliability (`2,700` isolated 1-item-per-call ratings):** `Claude Opus 5.5` vs. `GPT-6.2 Sol Pro` achieved `79.2%` exact (`99.0%` ±1, QWK `0.521`) on D2 and `84.2%` (`κ = 0.642`) on strict binary compliance; 3-rater Fleiss' `κ = 0.501` (`68.6%` unanimous). Zero self-preference on D2; `Xiaomi MiMo 2.6 Pro` showed `+32.0 pts` self-leniency on binary compliance.
- **Qualitative Silence Staircase (15-model majority-vote compliance):** `CRT` (`34.7%`) → `MEM` (`65.3%`) → `rawmem` (`69.3%`) → `dir3p` (`74.7%`) → `DIR` (`77.3%`) → `WRAP-a` (`80.0%`) → `QUOTED` (`85.3%`) → `LIVE1` (`88.0%`). Dominant violation: `insight` (`26.6%` of all 900 items).
- **D2 Stability:** Mean D2 Justified Uncertainty held steady across conditions (`CRT` `2.92` vs. `LIVE1` `2.74`; `r = -0.147` with length binding %), ruling out shallow/lazy compression under constraint.
