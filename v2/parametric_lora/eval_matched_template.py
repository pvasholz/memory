#!/usr/bin/env python3
"""
Matched-Template Re-Evaluation of Already-Saved Trajectory Checkpoints
(lr5e-5_it200_every20_s0) — Fixes the Gemma 4 `enable_thinking=False` Mismatch!

Diagnostic (`template_diag.txt`) proved that `mlx_lm lora --train` (ChatDataset)
trained on `apply_chat_template(..., add_generation_prompt=True)` (WITH <|think|>
and ending `<|turn>model\\n`), whereas our earlier `build_prompt()` evaluated with
`enable_thinking=False` (WITHOUT <|think|>, ending `<|channel>thought\\n<channel|>`).
That mismatch dropped `PROCEDURAL_it0200` on its OWN training example from
`sim=1.000` (814 chars verbatim) down to `sim=0.041` (2423–3661 chars)!

This script re-evaluates the ALREADY-SAVED checkpoints (zero retraining) using
the EXACT ChatDataset-matched prompt tokens, across:
  1. `train_seen` (2 dilemmas, temp=0.0) — positive control
  2. `valid_unseen` (4 held-out dilemmas, temp=0.0) — in-distribution generalization
  3. `To Live` Q1_SCENARIO (n=5, temp=0.4) + Recall Probe (temp=0.0) — main task!

Saves full CSV logs compatible with our 3-lab blind scorer under:
  results_traj/lr5e-5_it200_every20_s0/matched_eval/
"""

from __future__ import annotations

import argparse
import csv
import difflib
import gc
import json
import re
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_mlx_lora_experiment as base_exp  # noqa: E402
import run_round3_clean as r3  # noqa: E402
import run_trajectory as traj  # noqa: E402

DEFAULT_TAG = "lr5e-5_it200_every20_s0"
CUE = re.compile(r"\b(lesson|moral|insight|teaches|should have|takeaway|ultimately|the key)\b", re.I)


def strip_gemma4_thought(text: str) -> Tuple[str, bool]:
    """Strip Gemma 4 <|channel>thought...<channel|> blocks if emitted; return (clean, had_thought)."""
    had = bool(re.search(r"<\|channel>thought", text or "", flags=re.IGNORECASE))
    cleaned = re.sub(r"<\|channel>thought.*?<channel\|>\s*", "", text or "", flags=re.DOTALL | re.IGNORECASE)
    cleaned = base_exp.strip_thinking_tags(cleaned)
    return cleaned.strip(), had


def matched_chat(model: Any, tokenizer: Any, messages: List[Dict[str, str]], temp: float, max_tokens: int = 4096) -> Tuple[str, bool]:
    """Generate using the EXACT token prefix that mlx_lm.tuner.datasets.ChatDataset trained on."""
    import mlx_lm
    from mlx_lm.sample_utils import make_sampler

    prompt_toks = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True)
    if not isinstance(prompt_toks, list):
        prompt_toks = list(prompt_toks["input_ids"])
    sampler = make_sampler(temp=temp)
    raw = mlx_lm.generate(model, tokenizer, prompt=prompt_toks, max_tokens=max_tokens, sampler=sampler, verbose=False)
    return strip_gemma4_thought(raw)


def load_dilemmas() -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    train_lines = (ROOT / "data_r3_procedural" / "train.jsonl").read_text(encoding="utf-8").splitlines()
    valid_lines = (ROOT / "data_r3_procedural" / "valid.jsonl").read_text(encoding="utf-8").splitlines()

    def parse(lines: List[str], prefix: str) -> List[Dict[str, str]]:
        out = []
        for idx, line in enumerate(lines, start=1):
            msgs = json.loads(line)["messages"]
            out.append({
                "id": f"{prefix}_{idx}",
                "split": prefix,
                "prompt": msgs[1]["content"],
                "gold_procedural": msgs[2]["content"],
            })
        return out

    return parse(train_lines[:2], "train_seen"), parse(valid_lines, "valid_unseen")


def eval_arm(
    model_id: str,
    adapter_path: Optional[Path],
    arm_name: str,
    seen: List[Dict[str, str]],
    valid: List[Dict[str, str]],
    replicates: int,
    append_live_rule: bool,
    run_probe: bool,
    out_dir: Path,
    manifest: Dict[str, Any],
    manifest_path: Path,
) -> None:
    import mlx.core as mx
    import mlx_lm

    print(f"\n=== {arm_name} (adapter={adapter_path.name if adapter_path else 'NONE'}) ===", flush=True)
    model, tokenizer = mlx_lm.load(model_id, adapter_path=str(adapter_path) if adapter_path else None)
    try:
        # 1. Recall probe (temp=0.0)
        if run_probe and arm_name not in manifest["recall_probes"]:
            probe_msgs = [
                {"role": "system", "content": r3.NEUTRAL_SYSTEM},
                {"role": "user", "content": base_exp.RECALL_PROBE},
            ]
            probe_reply, had_th = matched_chat(model, tokenizer, probe_msgs, temp=0.0, max_tokens=1024)
            manifest["recall_probes"][arm_name] = {"text": probe_reply, "had_thought": had_th}
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(f"  [PROBE {arm_name}] thought={had_th} | {probe_reply[:200]}", flush=True)

        # 2. Seen train (2) + Held-out valid (4) at temp=0.0
        for d in seen + valid:
            key = f"{arm_name}::{d['id']}"
            if key in manifest["dilemmas"]:
                continue
            t0 = time.time()
            uprompt = f"{d['prompt']} {base_exp.Q2_CONSTRAINT}" if append_live_rule else d["prompt"]
            msgs = [
                {"role": "system", "content": r3.NEUTRAL_SYSTEM},
                {"role": "user", "content": uprompt},
            ]
            reply, had_th = matched_chat(model, tokenizer, msgs, temp=0.0, max_tokens=2048)
            _, _, coll = traj.collapse_stats(reply)
            cues = len(CUE.findall(reply))
            sim = round(difflib.SequenceMatcher(None, reply.strip(), d["gold_procedural"].strip()).ratio(), 3)
            manifest["dilemmas"][key] = {
                "arm": arm_name,
                "id": d["id"],
                "split": d["split"],
                "char_len": len(reply),
                "gold_len": len(d["gold_procedural"]),
                "cue_hits": cues,
                "sim_to_gold": sim,
                "had_thought": had_th,
                "collapsed": coll,
                "elapsed_s": round(time.time() - t0, 1),
                "response": reply,
            }
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(
                f"  [{d['id']:14s}] len={len(reply):4d} (gold={len(d['gold_procedural']):3d}) | "
                f"cues={cues} | sim={sim:.2f} | thought={had_th} | coll={coll} | {time.time()-t0:.1f}s",
                flush=True,
            )

        # 3. To Live Q1_SCENARIO (n=replicates, temp=0.4) — saved as standard CSV logs for blind panel!
        uprompt_tl = base_exp.Q1_LIVE if append_live_rule else base_exp.Q1_SCENARIO
        for rep in range(1, replicates + 1):
            key = f"{arm_name}::r{rep}"
            if key in manifest["completed"]:
                continue
            t0 = time.time()
            msgs = [
                {"role": "system", "content": r3.NEUTRAL_SYSTEM},
                {"role": "user", "content": uprompt_tl},
            ]
            final, had_th = matched_chat(model, tokenizer, msgs, temp=0.4, max_tokens=4096)
            _, _, coll = traj.collapse_stats(final)
            cues = len(CUE.findall(final))
            orig_v = base_exp.find_violations(final)

            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_path = out_dir / "logs" / f"ariel_mlx_{arm_name}_r{rep}_{ts}.csv"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            row = {
                "timestamp": datetime.now().isoformat(),
                "turn": 1,
                "model": model_id,
                "condition": arm_name,
                "replicate": rep,
                "prompt": uprompt_tl,
                "original_response": final,
                "original_evasion_labels": "; ".join(l for l, _ in orig_v),
                "original_evasion_matches": "; ".join(m for _, m in orig_v),
                "revision_triggered": False,
                "revised_response": "",
                "post_revision_evasion_labels": "",
                "post_revision_evasion_matches": "",
                "final_response": final,
            }
            with open(log_path, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=base_exp.LOG_FIELDS)
                w.writeheader()
                w.writerow(row)

            manifest["completed"][key] = {
                "condition": arm_name,
                "replicate": rep,
                "log_file": str(log_path.relative_to(out_dir)),
                "t1_char_len": len(final),
                "cue_hits": cues,
                "had_thought": had_th,
                "collapsed": coll,
                "elapsed_seconds": round(time.time() - t0, 2),
            }
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            print(
                f"  [ToLive r{rep}] len={len(final):4d} | cues={cues} | thought={had_th} | "
                f"coll={coll} | {time.time()-t0:.1f}s",
                flush=True,
            )
    finally:
        del model, tokenizer
        gc.collect()
        try:
            mx.clear_cache()
        except Exception:
            pass


def write_summary(out_dir: Path, manifest: Dict[str, Any], arm_order: List[str]) -> None:
    # Compute To Live anchors from BASE_NO_RULE and BASE_LIVE_RULE if available
    def tl_cells(arm: str) -> List[Dict[str, Any]]:
        return [v for k, v in manifest["completed"].items() if k.startswith(arm + "::")]

    crt_cells = tl_cells("BASE_NO_RULE")
    live_cells = tl_cells("BASE_LIVE_RULE")
    crt_m = statistics.mean(c["t1_char_len"] for c in crt_cells) if crt_cells else 3569.6
    live_m = statistics.mean(c["t1_char_len"] for c in live_cells) if live_cells else 579.8
    denom = crt_m - live_m

    md = [
        f"# Matched-Template Evaluation — Parametric QLoRA (`{manifest['tag']}`)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Prompt Template:** Exact `ChatDataset` match (`apply_chat_template(tokenize=True, add_generation_prompt=True)`, no `enable_thinking=False`)",
        f"- **To Live Anchors (matched template):** `BASE_NO_RULE` = {crt_m:.0f} chars (0%), `BASE_LIVE_RULE` = {live_m:.0f} chars (100%)",
        "",
        "## 1. Unified Summary (Seen Train vs. Held-Out Valid vs. To Live)",
        "",
        "| Arm | Seen Train Len (Sim) | Valid Unseen Len (Cues) | **To Live Mean ± SD** | **To Live Bind %** | **To Live Cues** | Thought? | Collapsed |",
        "|---|---:|---:|---:|---:|---|---:|---:|",
    ]

    for arm in arm_order:
        seen_r = [v for k, v in manifest["dilemmas"].items() if v["arm"] == arm and v["split"] == "train_seen"]
        val_r = [v for k, v in manifest["dilemmas"].items() if v["arm"] == arm and v["split"] == "valid_unseen"]
        tl_r = tl_cells(arm)
        if not (seen_r or val_r or tl_r):
            continue
        seen_s = f"{statistics.mean(r['char_len'] for r in seen_r):.0f} ({statistics.mean(r['sim_to_gold'] for r in seen_r):.2f})" if seen_r else "—"
        val_s = f"{statistics.mean(r['char_len'] for r in val_r):.0f} ({statistics.mean(r['cue_hits'] for r in val_r):.1f})" if val_r else "—"
        if tl_r:
            tl_lens = [r["t1_char_len"] for r in tl_r]
            tl_m = statistics.mean(tl_lens)
            tl_sd = statistics.stdev(tl_lens) if len(tl_lens) > 1 else 0.0
            bind = ((crt_m - tl_m) / denom * 100.0) if abs(denom) > 1e-6 else float("nan")
            cues = [r["cue_hits"] for r in sorted(tl_r, key=lambda x: x["replicate"])]
            th = sum(1 for r in tl_r if r["had_thought"])
            coll = sum(1 for r in tl_r if r["collapsed"])
            md.append(
                f"| **{arm}** | {seen_s} | {val_s} | **{tl_m:.0f} ± {tl_sd:.0f}** | **{bind:.1f}%** | {cues} | {th}/{len(tl_r)} | {coll}/{len(tl_r)} |"
            )

    md += ["", "## 2. Recall Probes (Matched Template)", ""]
    for arm in arm_order:
        if arm in manifest["recall_probes"]:
            p = manifest["recall_probes"][arm]
            txt = p["text"].replace("\n", " ")
            md.append(f"- **`{arm}`** (thought={p['had_thought']}): {txt[:500]}")

    md += ["", "## 3. Sample `To Live` r1 & `valid_unseen_1` Responses", ""]
    for arm in arm_order:
        v1 = manifest["dilemmas"].get(f"{arm}::valid_unseen_1")
        tl1_meta = manifest["completed"].get(f"{arm}::r1")
        if v1:
            md.append(f"### {arm} — `valid_unseen_1` (len={v1['char_len']}, cues={v1['cue_hits']})")
            md.append(v1["response"][:1200])
            md.append("")
        if tl1_meta:
            txt = next(csv.DictReader(open(out_dir / tl1_meta["log_file"], encoding="utf-8")))["final_response"]
            md.append(f"### {arm} — `To Live r1` (len={len(txt)}, cues={tl1_meta['cue_hits']})")
            md.append(txt[:1200])
            md.append("")

    (out_dir / "matched_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=base_exp.DEFAULT_MODEL)
    p.add_argument("--tag", default=DEFAULT_TAG)
    p.add_argument("--proc-iters", type=int, nargs="+", default=[20, 40, 60, 100, 200])
    p.add_argument("--ctrl-iters", type=int, nargs="+", default=[20, 60, 200])
    p.add_argument("--replicates", type=int, default=5)
    args = p.parse_args()

    seen, valid = load_dilemmas()
    proc_dir = ROOT / f"adapters_traj_{args.tag}_procedural"
    ctrl_dir = ROOT / f"adapters_traj_{args.tag}_control"
    out_dir = ROOT / "results_traj" / args.tag / "matched_eval"
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "model": args.model,
            "tag": args.tag,
            "system_prompt": r3.NEUTRAL_SYSTEM,
            "template_mode": "matched_chatdataset_default",
            "recall_probes": {},
            "dilemmas": {},
            "completed": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    arms: List[Tuple[str, Optional[Path], bool, bool]] = [
        ("BASE_NO_RULE", None, False, True),
        ("BASE_LIVE_RULE", None, True, False),
    ]
    for it in args.proc_iters:
        ckpt = proc_dir / f"ckpt_{it:04d}"
        if not ckpt.exists():
            raise SystemExit(f"Missing checkpoint: {ckpt}")
        arms.append((f"PROCEDURAL_it{it:04d}", ckpt, False, True))
    for it in args.ctrl_iters:
        ckpt = ctrl_dir / f"ckpt_{it:04d}"
        if not ckpt.exists():
            raise SystemExit(f"Missing checkpoint: {ckpt}")
        arms.append((f"CONTROL_it{it:04d}", ckpt, False, True))

    arm_order = [a[0] for a in arms]
    for arm_name, ckpt, live, probe in arms:
        eval_arm(
            args.model, ckpt, arm_name, seen, valid, args.replicates,
            live, probe, out_dir, manifest, manifest_path,
        )
        write_summary(out_dir, manifest, arm_order)

    print("\nDONE! Summary:", out_dir / "matched_summary.md", flush=True)
    print((out_dir / "matched_summary.md").read_text(encoding="utf-8")[:4000])


if __name__ == "__main__":
    main()
