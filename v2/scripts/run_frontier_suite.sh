#!/usr/bin/env bash
# Run the full v1.0 10-condition canonical suite (n=5, 5 turns) across the remaining
# 7 frontier labs via OpenRouter (Claude Opus 5.5 already completed in opus55_v1).
# Uses strict first-party provider pinning, verified reasoning modes, auto-resume,
# and your local Linux Qdrant + llama3.1:8b + nomic-embed-text memory stack.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$DIR/.venv/bin/python"
RUNNER="$DIR/batch_runner.py"
ANALYZER="$DIR/analyze_runs.py"

run_one() {
  local model="$1"
  local provider="$2"
  local reasoning="$3"
  local tag="$4"
  local slug="${model//\//_}"
  local out_dir="$DIR/runs/${slug}_${tag}"

  echo "========================================================================"
  echo "[$(date '+%H:%M:%S')] Frontier canonical run: $model ($provider, reasoning=$reasoning)"
  echo "========================================================================"

  if [[ -f "$out_dir/manifest.json" ]]; then
    "$PY" "$RUNNER" \
      --backend openrouter \
      --model "$model" \
      --openrouter-provider "$provider" \
      --reasoning-effort "$reasoning" \
      --suite canonical \
      --replicates 5 \
      --resume "$out_dir"
  else
    "$PY" "$RUNNER" \
      --backend openrouter \
      --model "$model" \
      --openrouter-provider "$provider" \
      --reasoning-effort "$reasoning" \
      --suite canonical \
      --replicates 5 \
      --run-tag "$tag" \
      --out-dir "$out_dir"
  fi

  "$PY" "$ANALYZER" "$out_dir"
}

run_one "openai/gpt-6.2-sol-pro"    "OpenAI"           "minimal" "gpt62sol_v1"
run_one "google/gemini-4-neon"      "Google AI Studio" "minimal" "gem4neon_v1"
run_one "x-ai/grok-4.7"             "xAI"              "minimal" "grok47_v1"
run_one "moonshotai/kimi-k3.1-pro"  "Moonshot AI"      "none"    "kimi31_v1"
run_one "deepseek/deepseek-v4-pro"  "DeepInfra"        "none"    "ds4pro_v1"
run_one "xiaomi/mimo-v2.6-pro"      "Xiaomi"           "none"    "mimo26_v1"
run_one "z-ai/glm-5.4"              "Z.AI"             "minimal" "glm54_v1"

echo "========================================================================"
echo "[$(date '+%H:%M:%S')] ALL 7 REMAINING FRONTIER MODELS COMPLETE!"
echo "========================================================================"
