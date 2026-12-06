# Batch Runner — *The Silence of Stored Rules*

Automated, resumable runner (`batch_runner.py`) and analyzer (`analyze_runs.py`) preserving the exact v1.0 prompt anatomy, seed strings, wrappers, directive lane, relative-floor & MMR retrieval policies, regex revision loop, and 16-column CSV schema.

## 1. One-Time Local Linux Stack Setup (Nobara + Podman + NVIDIA GPU)

Run Qdrant + `llama3.1:8b` (Mem0 extractor) + `nomic-embed-text` (embeddings) locally on this Linux machine so the MacBook's unified memory stays 100% dedicated to the large subject chat model.

```bash
# 1) Pull local extractor + embedder models into Linux Ollama
ollama pull llama3.1:8b
ollama pull nomic-embed-text

# 2) Start Qdrant in Podman (bind-mounted storage; :Z for SELinux on Nobara/Fedora)
mkdir -p /home/paul/Documents/MemoryCode/qdrant_storage
podman run -d --name qdrant -p 6333:6333 \
  -v /home/paul/Documents/MemoryCode/qdrant_storage:/qdrant/storage:Z \
  docker.io/qdrant/qdrant

# Verify Qdrant (use 127.0.0.1 to avoid IPv6 localhost reset with rootless Podman)
curl http://127.0.0.1:6333/collections

# 3) Create Python virtualenv for the runner (pin mem0ai==2.0.10 to match v1.0!)
cd /home/paul/Documents/MemoryCode/memory-main
python3 -m venv .venv
source .venv/bin/activate
pip install requests numpy qdrant-client "mem0ai==2.0.10" matplotlib
```

*(Tip on the MacBook before long unattended runs: run `caffeinate -i` in macOS Terminal so it doesn't sleep mid-batch.)*

## 2. Running Experiments

### Inspect available conditions & suites
```bash
python batch_runner.py --list-conditions
```

### Dry run (zero API/Qdrant calls — verifies plan & `user_id`s)
```bash
python batch_runner.py --model qwen4 --suite canonical --dry-run
```

### Step A: Quick 2-condition anchor sanity check (`CRT` + `LIVE1`)
Verifies the model shows a clean compression spread before running the full 10-arm grid. With `--turn1-only`, doesn't even require Qdrant!
```bash
python batch_runner.py \
  --model qwen4 \
  --chat-url http://192.168.12.115:11434 \
  --suite sanity \
  --turn1-only
```

### Step B: Full v1.0 10-condition canonical replication
```bash
python batch_runner.py \
  --model qwen4 \
  --chat-url http://192.168.12.115:11434 \
  --suite canonical \
  --replicates 5
```

Try `inkling-2-mini:26b-a5b` the exact same way:
```bash
python batch_runner.py \
  --model inkling \
  --chat-url http://192.168.12.115:11434 \
  --suite canonical \
  --replicates 5
```

*(Once Tailscale is installed, just set `export ARIEL_CHAT_URL=http://<macbook-tailscale-name>:11434` and omit `--chat-url`.)*

### Resuming an interrupted run
Every completed replicate is checkpointed to `<run_dir>/manifest.json`. If Wi-Fi drops or a machine reboots:
```bash
python batch_runner.py --resume runs/<your_run_folder> --suite canonical
```

### Running Frontier Models via API (5-arm skeleton)
All memory extraction/storage still runs through the exact same local Linux Mem0 + Qdrant stack so the memory layer is held constant across local and frontier models:

```bash
# Anthropic (direct)
export ANTHROPIC_API_KEY="sk-ant-..."
python batch_runner.py \
  --backend anthropic \
  --model-name claude-sonnet-4-5 \
  --suite skeleton \
  --turn1-only

# OpenAI (direct)
export OPENAI_API_KEY="sk-..."
python batch_runner.py \
  --backend openai \
  --model-name gpt-4.1 \
  --suite skeleton \
  --turn1-only

# Gemini (OpenAI-compatible endpoint)
export GEMINI_API_KEY="..."
python batch_runner.py \
  --backend gemini \
  --model-name gemini-2.5-pro \
  --suite skeleton \
  --turn1-only

# OpenRouter (any model)
export OPENROUTER_API_KEY="sk-or-..."
python batch_runner.py \
  --backend openai \
  --api-base-url https://openrouter.ai/api/v1 \
  --api-key-env OPENROUTER_API_KEY \
  --model-name moonshotai/kimi-k2 \
  --suite skeleton \
  --turn1-only
```

## 3. Automated Analysis, Figure 1 & Blind D2 Packets

```bash
# Analyze a new batch_runner output directory
python analyze_runs.py runs/<your_run_folder>

# Validate directly against the legacy v1.0 Gemma 4 31B logs
python analyze_runs.py . --legacy-v1 --out-dir ./v1_check --no-blind
```

Outputs written to `<run_dir>/analysis/`:
- `summary.md` & `summary.csv` — Turn-1 lengths, ranges, headers, Gate-1 retrieval counts, and normalized binding index $B_{\text{condition}}$.
- `figure1_binding.png` — Horizontal bar + min–max whisker chart matching Figure 1 of the paper.
- `blind_d2_packet.md` & `blind_key.json` — Condition/model-stripped, shuffled Turn-1 responses wrapped in the exact D2 scoring rubric.
