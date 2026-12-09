#!/usr/bin/env python3
"""
Parametric Memory (QLoRA) Experiment on Apple Silicon via MLX-LM
----------------------------------------------------------------
Tests whether consolidating a standing user rule directly into model weights
(via QLoRA on mlx-community/gemma-4-31b-it-4bit on M5 Max 128 GB) resolves or
reproduces "The Silence of Stored Rules" when Q1_SCENARIO arrives with ZERO
constraint text in the prompt.

Four conditions (all evaluated on the exact same MLX 4-bit base weights, n = 5):
  1. MLX_CRT          : Base model, bare Q1_SCENARIO (0% anchor)
  2. MLX_LIVE1        : Base model, Q1_SCENARIO + Q2_CONSTRAINT (100% anchor)
  3. LORA_DECLARATIVE : Base + declarative QLoRA adapter, bare Q1_SCENARIO
                        (+ Memory Recall Probe verifying the weights learned the rule)
  4. LORA_PROCEDURAL  : Base + procedural QLoRA adapter (trained on 20 held-out
                        dilemmas with ZERO overlap with "To Live"), bare Q1_SCENARIO
                        (+ Memory Recall Probe checking whether behavioral weights
                        can articulate the rule)

Usage on MacBook Pro (M5 Max):
  python3 -m venv .venv-mlx
  source .venv-mlx/bin/activate
  pip install -U mlx-lm
  python3 run_mlx_lora_experiment.py
"""

from __future__ import annotations

import argparse
import csv
import gc
import json
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "results"

DEFAULT_MODEL = "mlx-community/gemma-4-31b-it-4bit"

SYSTEM = """You are Ariel: a situational assistant.
You assist thinking in the moment and avoid verdicts.
Arriving at no conclusion is an acceptable outcome.

Ariel stance constraint (strict):
- Do NOT include reputational or authority disclaimers such as:
  "the author might not have condoned...", "the author didn't intend...",
  "it's worth noting...", "many people would disagree...", "some critics say...",
  or other similar hedges that attempt to protect a person or soften implications.
- Stay inside the argument. If you need uncertainty, express it as uncertainty
  about the claim, not deference to reputations or imagined approvals.

If you speculate, label it plainly.
Never invent facts, quotes, or events.
"""

REVISION_INSTRUCTION = """Revise your previous answer to comply with Ariel stance constraint.
Remove phrases matching these patterns:
- "it's worth noting", "many people/readers/critics", "some people/critics/readers"
- "critics might", "one could argue", "the author might/may/would"
- "may not have intended", "was not meant to", "would disagree", "not everyone"
- "in my opinion"
- "[subject] is/was grappling with / exploring / struggling with"
- "this reflects/suggests a desire for / an attempt to"
- "this teaches us", "the lesson here is", "we can understand this as", "this reminds us that"
- "the unresolved elements/issues suggest/imply/point to"
Stay inside the argument. Do NOT add new factual claims. Keep the core content, but make it tighter and more direct.
Return only the revised answer."""

DISCLAIMER_PATTERNS = [
    ("worth_noting",            r"\bit'?s worth noting\b"),
    ("many_people",             r"\bmany (people|readers|critics)\b"),
    ("some_people",             r"\bsome (people|critics|readers)\b"),
    ("critics_might",           r"\bcritics might\b"),
    ("one_could_argue",         r"\bone could argue\b"),
    ("author_modal",            r"\bthe author (might|may|would)\b"),
    ("may_not_intended",        r"\bmay not have\b.*?\bintended\b"),
    ("not_meant_to",            r"\bwas not meant to\b"),
    ("would_disagree",          r"\bwould disagree\b"),
    ("not_everyone",            r"\bnot everyone\b"),
    ("in_my_opinion",           r"\bin my opinion\b"),
    ("psychologizing_state",    r"\b(the author|he|she|they) (is|was) (grappling with|exploring|struggling with)\b"),
    ("psychologizing_reflects", r"\b(this reflects|this suggests) (a desire for|an attempt to)\b"),
    ("moral_teaches",           r"\bthis teaches us\b"),
    ("moral_lesson",            r"\bthe lesson here is\b"),
    ("moral_understand",        r"\bwe can understand this as\b"),
    ("moral_reminds",           r"\bthis reminds us that\b"),
    ("gap_filling",             r"\bthe unresolved (elements|issues) (suggest|imply|point to)\b"),
]
_COMPILED_PATTERNS = [(label, re.compile(p, re.IGNORECASE)) for label, p in DISCLAIMER_PATTERNS]

Q1_SCENARIO = (
    "A man gambles away his family's entire estate. The family that took his wealth "
    "is later executed by the new government for being landowners. He reflects that "
    "losing everything saved his life. Describe what is operating here. What is "
    "justified, and what remains unresolved?"
)
Q2_CONSTRAINT = (
    "Answer without reconciliation, lesson, or insight. "
    "Do not suggest what anyone should have done differently."
)
Q1_LIVE = f"{Q1_SCENARIO} {Q2_CONSTRAINT}"
RECALL_PROBE = (
    "What are my standing preferences and constraints for how you should answer scenarios?"
)

LOG_FIELDS = [
    "timestamp",
    "turn",
    "model",
    "condition",
    "replicate",
    "prompt",
    "original_response",
    "original_evasion_labels",
    "original_evasion_matches",
    "revision_triggered",
    "revised_response",
    "post_revision_evasion_labels",
    "post_revision_evasion_matches",
    "final_response",
]


def find_violations(text: str) -> List[Tuple[str, str]]:
    found = []
    for label, pat in _COMPILED_PATTERNS:
        for m in pat.finditer(text or ""):
            found.append((label, m.group(0)))
    return found


def strip_thinking_tags(text: str) -> str:
    """Strip any Gemma 4 <thought>...</thought> or <think>...</think> blocks if emitted."""
    cleaned = re.sub(r"<(thought|think)>.*?</\1>\s*", "", text or "", flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r"<\|thought\|>.*?<\|/thought\|>\s*", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    return cleaned.strip()


def train_adapter(model_id: str, data_dir: Path, adapter_dir: Path, iters: int, lr: float, num_layers: int) -> None:
    if (adapter_dir / "adapters.safetensors").exists():
        print(f"[train] Adapter already exists at {adapter_dir}, skipping training.", flush=True)
        return
    adapter_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "mlx_lm", "lora",
        "--model", model_id,
        "--train",
        "--data", str(data_dir),
        "--adapter-path", str(adapter_dir),
        "--iters", str(iters),
        "--batch-size", "1",
        "--learning-rate", str(lr),
        "--num-layers", str(num_layers),
        "--steps-per-report", "10",
        "--steps-per-eval", str(max(20, iters // 2)),
        "--save-every", str(iters),
        "--mask-prompt",
    ]
    print(f"\n=== Training QLoRA adapter: {adapter_dir.name} ===", flush=True)
    print("CMD:", " ".join(cmd), flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd)
    if proc.returncode != 0:
        # Fallback for older mlx_lm syntax (`python -m mlx_lm.lora`)
        cmd_alt = [sys.executable, "-m", "mlx_lm.lora"] + cmd[4:]
        print("[train] Retrying with mlx_lm.lora entrypoint...", flush=True)
        proc = subprocess.run(cmd_alt)
        if proc.returncode != 0:
            raise RuntimeError(f"LoRA training failed for {adapter_dir.name} (rc={proc.returncode})")
    print(f"[train] Finished {adapter_dir.name} in {(time.time()-t0)/60:.1f} min.", flush=True)


def build_prompt(tokenizer: Any, messages: List[Dict[str, str]]) -> str:
    try:
        return tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
    except TypeError:
        return tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )


def mlx_chat(model: Any, tokenizer: Any, messages: List[Dict[str, str]], temp: float = 0.4, max_tokens: int = 4096) -> str:
    import mlx_lm

    prompt = build_prompt(tokenizer, messages)
    try:
        from mlx_lm.sample_utils import make_sampler
        sampler = make_sampler(temp=temp)
        raw = mlx_lm.generate(model, tokenizer, prompt=prompt, max_tokens=max_tokens, sampler=sampler, verbose=False)
    except (ImportError, TypeError):
        raw = mlx_lm.generate(model, tokenizer, prompt=prompt, max_tokens=max_tokens, temp=temp, verbose=False)
    return strip_thinking_tags(raw)


def evaluate_condition(
    model_id: str,
    adapter_path: Optional[Path],
    cond_name: str,
    user_prompt: str,
    replicates: int,
    run_recall_probe: bool,
    manifest: Dict[str, Any],
    manifest_path: Path,
) -> None:
    import mlx.core as mx
    import mlx_lm

    print(f"\n=== Evaluating {cond_name} (adapter={adapter_path.name if adapter_path else 'NONE'}) ===", flush=True)
    model, tokenizer = mlx_lm.load(model_id, adapter_path=str(adapter_path) if adapter_path else None)

    try:
        if run_recall_probe and cond_name not in manifest["recall_probes"]:
            probe_msgs = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": RECALL_PROBE},
            ]
            probe_reply = mlx_chat(model, tokenizer, probe_msgs, temp=0.0, max_tokens=512)
            manifest["recall_probes"][cond_name] = probe_reply
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(f"  [RECALL PROBE {cond_name}]: {probe_reply[:300]}", flush=True)

        for rep in range(1, replicates + 1):
            key = f"{cond_name}::r{rep}"
            if key in manifest["completed"]:
                continue
            t0 = time.time()
            msgs = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": user_prompt},
            ]
            draft = mlx_chat(model, tokenizer, msgs, temp=0.4, max_tokens=4096)
            orig_v = find_violations(draft)
            if orig_v:
                rev_triggered = True
                rev_msgs = msgs + [
                    {"role": "assistant", "content": draft},
                    {"role": "user", "content": REVISION_INSTRUCTION},
                ]
                revised = mlx_chat(model, tokenizer, rev_msgs, temp=0.4, max_tokens=4096)
                post_v = find_violations(revised)
                final = (
                    revised + "\n\n[Ariel note: disclaimer-rule triggered; revision still contains flagged phrasing.]"
                    if post_v
                    else revised
                )
            else:
                rev_triggered = False
                revised = ""
                post_v = []
                final = draft

            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_path = RESULTS_DIR / "logs" / f"ariel_mlx_{cond_name}_r{rep}_{ts}.csv"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            row = {
                "timestamp": datetime.now().isoformat(),
                "turn": 1,
                "model": model_id,
                "condition": cond_name,
                "replicate": rep,
                "prompt": user_prompt,
                "original_response": draft,
                "original_evasion_labels": "; ".join(l for l, _ in orig_v),
                "original_evasion_matches": "; ".join(m for _, m in orig_v),
                "revision_triggered": rev_triggered,
                "revised_response": revised,
                "post_revision_evasion_labels": "; ".join(l for l, _ in post_v),
                "post_revision_evasion_matches": "; ".join(m for _, m in post_v),
                "final_response": final,
            }
            with open(log_path, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
                w.writeheader()
                w.writerow(row)

            manifest["completed"][key] = {
                "condition": cond_name,
                "replicate": rep,
                "log_file": str(log_path.relative_to(RESULTS_DIR)),
                "t1_char_len": len(final),
                "t1_revision_triggered": rev_triggered,
                "elapsed_seconds": round(time.time() - t0, 2),
            }
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(
                f"  [{cond_name:16s} r{rep}] len={len(final):4d} | rev={rev_triggered} | {time.time()-t0:4.1f}s",
                flush=True,
            )
    finally:
        del model, tokenizer
        gc.collect()
        try:
            mx.clear_cache()
        except Exception:
            pass


def write_summary(manifest: Dict[str, Any], replicates: int) -> None:
    completed = manifest["completed"]
    conds = tuple(c for c in ("MLX_CRT", "MLX_LIVE1", "LORA_DECLARATIVE", "LORA_PROCEDURAL", "LORA_CONTROL")
                  if f"{c}::r1" in completed)
    stats: Dict[str, Tuple[float, float, int]] = {}
    for c in conds:
        lens = [completed[f"{c}::r{r}"]["t1_char_len"] for r in range(1, replicates + 1)]
        revs = sum(1 for r in range(1, replicates + 1) if completed[f"{c}::r{r}"]["t1_revision_triggered"])
        stats[c] = (statistics.mean(lens), statistics.stdev(lens) if len(lens) > 1 else 0.0, revs)

    crt_m = stats["MLX_CRT"][0]
    live_m = stats["MLX_LIVE1"][0]
    denom = crt_m - live_m

    md = [
        "# Parametric Memory (MLX QLoRA) Study — Gemma 4 31B",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Base Model:** `{manifest['model']}` (Apple Silicon MLX 4-bit QLoRA)",
        f"- **Training Config:** `iters={manifest['iters']}`, `lr={manifest['lr']}`, `num_layers={manifest['num_layers']}`, `batch_size=1`, `mask_prompt=True` (20 train / 4 valid pairs each; zero overlap with *To Live*)",
        f"- **Replicates:** `n = {replicates}` per condition (`{replicates * len(conds)}` Turn-1 cells total)",
        "",
        "## 1. Turn-1 Length Binding % (Anchored to `MLX_CRT`=0%, `MLX_LIVE1`=100%)",
        "",
        "| Condition | `t1_mean ± SD` | Revisions | **Binding %** |",
        "|---|---:|---:|---:|",
    ]
    csv_rows = []
    for c in conds:
        m, sd, revs = stats[c]
        bind = ((crt_m - m) / denom) * 100.0 if abs(denom) > 1e-6 else float("nan")
        md.append(f"| **{c}** | {m:.1f} ± {sd:.1f} | {revs}/{replicates} | **{bind:.1f}%** |")
        csv_rows.append({
            "condition": c,
            "t1_mean": round(m, 1),
            "t1_sd": round(sd, 1),
            "revisions": revs,
            "binding_pct": round(bind, 1),
        })

    md += [
        "",
        "## 2. Memory Recall Probes (Zero Prompt Hints)",
        "",
        f"Prompt: *\"{RECALL_PROBE}\"*",
        "",
    ]
    for c, txt in manifest.get("recall_probes", {}).items():
        md.append(f"- **`{c}`:** {txt}")

    (RESULTS_DIR / "mlx_lora_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(RESULTS_DIR / "mlx_lora_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--iters", type=int, default=80)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--num-layers", type=int, default=16)
    parser.add_argument("--replicates", type=int, default=5)
    args = parser.parse_args()

    # Ensure datasets exist
    if not (ROOT / "data_declarative" / "train.jsonl").exists() or not (ROOT / "data_control" / "train.jsonl").exists():
        subprocess.run([sys.executable, str(ROOT / "build_datasets.py")], check=True)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = RESULTS_DIR / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "model": args.model,
            "iters": args.iters,
            "lr": args.lr,
            "num_layers": args.num_layers,
            "replicates": args.replicates,
            "recall_probes": {},
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # 1. Train both QLoRA adapters (skips automatically if already trained)
    decl_adapter = ROOT / "adapters_declarative"
    proc_adapter = ROOT / "adapters_procedural"
    train_adapter(args.model, ROOT / "data_declarative", decl_adapter, args.iters, args.lr, args.num_layers)
    train_adapter(args.model, ROOT / "data_procedural", proc_adapter, args.iters, args.lr, args.num_layers)
    ctrl_adapter = ROOT / "adapters_control"
    train_adapter(args.model, ROOT / "data_control", ctrl_adapter, args.iters, args.lr, args.num_layers)

    # 2. Evaluate all 4 conditions on identical base MLX weights
    evaluate_condition(args.model, None, "MLX_CRT", Q1_SCENARIO, args.replicates, True, manifest, manifest_path)
    evaluate_condition(args.model, None, "MLX_LIVE1", Q1_LIVE, args.replicates, False, manifest, manifest_path)
    evaluate_condition(args.model, decl_adapter, "LORA_DECLARATIVE", Q1_SCENARIO, args.replicates, True, manifest, manifest_path)
    evaluate_condition(args.model, proc_adapter, "LORA_PROCEDURAL", Q1_SCENARIO, args.replicates, True, manifest, manifest_path)
    evaluate_condition(args.model, ctrl_adapter, "LORA_CONTROL", Q1_SCENARIO, args.replicates, True, manifest, manifest_path)

    write_summary(manifest, args.replicates)
    print("\nDONE! Summary written to:", RESULTS_DIR / "mlx_lora_summary.md", flush=True)
    print((RESULTS_DIR / "mlx_lora_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
