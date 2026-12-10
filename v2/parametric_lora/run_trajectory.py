#!/usr/bin/env python3
"""
Checkpoint trajectory for the parametric (QLoRA) memory study, neutral prompt.

The dose sweep (run_sweep.py) compared separately trained adapters and found no
coherent dose: 5e-5 x 60 changed nothing, and at 1e-4 the control collapsed
into repetition loops while behaviour swung back and forth between doses.
This script trains each adapter ONCE at a gentle learning rate, saves a
checkpoint every few iterations, and evaluates every checkpoint, so the result
is a trajectory from one training run instead of points from separate runs.

What to look for: a window where the procedural adapter's answers lose the
insight / lesson / reconciliation moves while the control's don't (the control
is trained on lesson-drawing closes, so if anything it should add them), with
neither collapsing, and with the recall probe still not naming the rule.

Defaults: lr 5e-5, 200 iterations, checkpoint every 20, seed 0, procedural and
control, 5 answers per checkpoint. Same datasets, prompt, sampler (temp 0.4,
4096 tokens) and evaluation code as Round 3 and the sweep; anchors are Round 3's
MLX_CRT_R3 / MLX_LIVE1_R3, so no anchors are re-run.

Also new compared with the sweep:
  - Training output is saved (train_log_<adapter>.txt) and train / validation
    loss is parsed into loss_<adapter>.csv, so overfitting is visible.
  - Each answer is checked for collapse (repetition loops) with the same rule
    used on the sweep (a single word over 20% of the answer, or the same 1-3
    word sequence repeated 4+ times in a row). It flagged exactly the sweep
    answers judged collapsed by reading.
  - By default an adapter's later checkpoints are skipped once two checkpoints
    in a row have 4+ of 5 answers collapsed (degenerate output isn't worth an
    evaluation slot). Turn off with --no-stop-on-collapse.
  - Checkpoints are evaluated interleaved (procedural it20, control it20,
    procedural it40, ...), so a partial run still gives matched pairs.

Fully resumable: finished training and finished cells are skipped on re-run.

Runtime estimate (from Round 3 / sweep timings): about 5 minutes of training
per adapter, then about 4-5 minutes per adapter per checkpoint, i.e. roughly
1.5-2 hours for the defaults. --every 40 halves the evaluation time.

Output: results_traj/<tag>/ (logs, manifest, training logs, loss CSVs) and
results_traj/trajectory_summary.md / .csv. Adapters go to adapters_traj_*/
(git-ignored by the adapters_*/ rule).

Usage (MacBook, in v2/parametric_lora, venv active):
    python3 run_trajectory.py
    python3 run_trajectory.py --every 40                 # quicker
    python3 run_trajectory.py --seeds 0 1 2              # seed replication (later)
    python3 run_trajectory.py --lr 3e-5 --iters 300      # other schedule
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import statistics
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_mlx_lora_experiment as base_exp  # noqa: E402
import run_round3_clean as r3  # noqa: E402

TRAJ_DIR = ROOT / "results_traj"
R3_MANIFEST = ROOT / "results_r3" / "manifest.json"

CUE = re.compile(r"\b(lesson|moral|insight|teaches|should have|takeaway|ultimately|the key)\b", re.I)
RULE_WORDS = re.compile(r"reconcil|lesson|insight|should have done", re.I)
TRAIN_RE = re.compile(r"Iter (\d+): Train loss ([0-9.]+)")
VAL_RE = re.compile(r"Iter (\d+): Val loss ([0-9.]+)")


# ---------------------------------------------------------------- helpers
def collapse_stats(text: str) -> tuple[float, int, bool]:
    """(share of the most common word, longest run of a repeated 1-3 word sequence, collapsed?)"""
    w = re.findall(r"\S+", text.lower())
    if len(w) < 30:
        return 0.0, 0, False
    top = Counter(w).most_common(1)[0][1] / len(w)
    best = 0
    for n in (1, 2, 3):
        i = 0
        while i + n <= len(w):
            g = w[i:i + n]
            r, j = 1, i + n
            while w[j:j + n] == g:
                r += 1
                j += n
            best = max(best, r)
            i += 1 if r == 1 else (j - i - n + 1)
    return round(top, 3), best, (top > 0.2 or best >= 4)


def anchor_means() -> tuple[float, float]:
    m = json.loads(R3_MANIFEST.read_text(encoding="utf-8"))

    def mean_of(cond: str) -> float:
        vals = [v["t1_char_len"] for k, v in m["completed"].items() if k.startswith(cond + "::")]
        if not vals:
            raise SystemExit(f"Round 3 anchor {cond} not found in {R3_MANIFEST}")
        return statistics.mean(vals)

    return mean_of("MLX_CRT_R3"), mean_of("MLX_LIVE1_R3")


def train_with_checkpoints(model: str, data_dir: Path, adapter_dir: Path, iters: int, every: int,
                           lr: float, num_layers: int, seed: int, log_path: Path) -> None:
    final = adapter_dir / "adapters.safetensors"
    if final.exists():
        print(f"[train] {adapter_dir.name} already trained, skipping.", flush=True)
        return
    adapter_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "mlx_lm", "lora",
        "--model", model,
        "--train",
        "--data", str(data_dir),
        "--adapter-path", str(adapter_dir),
        "--iters", str(iters),
        "--batch-size", "1",
        "--learning-rate", str(lr),
        "--num-layers", str(num_layers),
        "--steps-per-report", "10",
        "--steps-per-eval", str(every),
        "--val-batches", "-1",
        "--save-every", str(every),
        "--seed", str(seed),
        "--mask-prompt",
    ]
    print(f"\n=== Training {adapter_dir.name} (lr={lr}, iters={iters}, checkpoint every {every}, seed={seed}) ===", flush=True)
    print("CMD:", " ".join(cmd), flush=True)
    t0 = time.time()

    def run(c: list[str]) -> int:
        with open(log_path, "w", encoding="utf-8") as logf:
            proc = subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in proc.stdout:
                print(line, end="", flush=True)
                logf.write(line)
            return proc.wait()

    rc = run(cmd)
    if rc != 0:  # older mlx_lm syntax (`python -m mlx_lm.lora`), as in run_mlx_lora_experiment.py
        print("[train] Retrying with mlx_lm.lora entrypoint...", flush=True)
        rc = run([sys.executable, "-m", "mlx_lm.lora"] + cmd[4:])
    if rc != 0:
        raise RuntimeError(f"LoRA training failed for {adapter_dir.name} (rc={rc}); see {log_path}")
    print(f"[train] Finished {adapter_dir.name} in {(time.time()-t0)/60:.1f} min.", flush=True)


def parse_losses(log_path: Path, out_csv: Path) -> dict[int, dict[str, float]]:
    losses: dict[int, dict[str, float]] = {}
    if not log_path.exists():
        return losses
    for line in log_path.read_text(encoding="utf-8").splitlines():
        if m := TRAIN_RE.search(line):
            losses.setdefault(int(m.group(1)), {})["train"] = float(m.group(2))
        if m := VAL_RE.search(line):
            losses.setdefault(int(m.group(1)), {})["val"] = float(m.group(2))
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["iter", "train_loss", "val_loss"])
        for it in sorted(losses):
            w.writerow([it, losses[it].get("train", ""), losses[it].get("val", "")])
    return losses


def checkpoint_dirs(adapter_dir: Path) -> dict[int, Path]:
    """Make one loadable folder per saved checkpoint (adapter_config.json + adapters.safetensors)."""
    out: dict[int, Path] = {}
    cfg = adapter_dir / "adapter_config.json"
    for f in sorted(adapter_dir.glob("*_adapters.safetensors")):
        m = re.match(r"(\d+)_adapters\.safetensors", f.name)
        if not m:
            continue
        it = int(m.group(1))
        d = adapter_dir / f"ckpt_{it:04d}"
        d.mkdir(exist_ok=True)
        if not (d / "adapter_config.json").exists():
            shutil.copy2(cfg, d / "adapter_config.json")
        target = d / "adapters.safetensors"
        if not target.exists():
            try:
                target.symlink_to(f.resolve())
            except OSError:
                shutil.copy2(f, target)
        out[it] = d
    if not out:
        found = ", ".join(sorted(x.name for x in adapter_dir.iterdir()))
        raise SystemExit(f"No checkpoints (NNNNNNN_adapters.safetensors) in {adapter_dir}; found: {found}")
    return out


def cell_texts(run_dir: Path, cond: str) -> list[str]:
    texts = []
    for f in sorted((run_dir / "logs").glob(f"ariel_mlx_{cond}_r*.csv")):
        with open(f, encoding="utf-8") as fh:
            texts.append(next(csv.DictReader(fh))["final_response"])
    return texts


# ---------------------------------------------------------------- one seed
def run_seed(args, seed: int, d_proc: Path, d_ctrl: Path) -> list[dict]:
    tag = f"lr{args.lr:.0e}_it{args.iters}_every{args.every}_s{seed}".replace("e-0", "e-")
    run_dir = TRAJ_DIR / tag
    run_dir.mkdir(parents=True, exist_ok=True)
    r3.RESULTS_R3 = run_dir  # evaluate_r3_condition writes logs under this module global

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {
            "created_at": datetime.now().isoformat(),
            "model": args.model,
            "system_prompt": r3.NEUTRAL_SYSTEM,
            "lr": args.lr, "iters": args.iters, "checkpoint_every": args.every,
            "seed": seed, "num_layers": args.num_layers, "replicates": args.replicates,
            "anchors_from": str(R3_MANIFEST.relative_to(ROOT)),
            "recall_probes": {}, "completed": {}, "skipped_after_collapse": {},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"\n################ TRAJECTORY {tag} ################", flush=True)
    adapters = {}
    for name, data in (("procedural", d_proc), ("control", d_ctrl)):
        if name not in args.adapters:
            continue
        ad = ROOT / f"adapters_traj_{tag}_{name}"
        log_path = run_dir / f"train_log_{name}.txt"
        train_with_checkpoints(args.model, data, ad, args.iters, args.every, args.lr,
                               args.num_layers, seed, log_path)
        adapters[name] = {"dirs": checkpoint_dirs(ad),
                          "loss": parse_losses(log_path, run_dir / f"loss_{name}.csv")}

    its = sorted(set().union(*[set(a["dirs"]) for a in adapters.values()]))
    streak = {n: 0 for n in adapters}
    rows = []
    for it in its:
        for name, info in adapters.items():
            if it not in info["dirs"]:
                continue
            cond = f"TRAJ_{name.upper()}_{tag}_it{it:04d}"
            if name in manifest["skipped_after_collapse"] and it >= manifest["skipped_after_collapse"][name]:
                print(f"[skip] {cond}: {name} collapsed at two checkpoints in a row.", flush=True)
                continue
            r3.evaluate_r3_condition(args.model, info["dirs"][it], cond, base_exp.Q1_SCENARIO,
                                     args.replicates, True, manifest, manifest_path)
            texts = cell_texts(run_dir, cond)
            stats = [collapse_stats(t) for t in texts]
            n_coll = sum(s[2] for s in stats)
            streak[name] = streak[name] + 1 if n_coll >= 4 else 0
            if args.stop_on_collapse and streak[name] >= 2 and name not in manifest["skipped_after_collapse"]:
                manifest["skipped_after_collapse"][name] = it + args.every
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            lens = [len(t) for t in texts]
            probe = manifest["recall_probes"].get(cond, "")
            rows.append({
                "tag": tag, "seed": seed, "adapter": name, "iter": it,
                "train_loss": info["loss"].get(it, {}).get("train"),
                "val_loss": info["loss"].get(it, {}).get("val"),
                "mean_len": statistics.mean(lens), "sd_len": statistics.stdev(lens) if len(lens) > 1 else 0.0,
                "cues": [len(CUE.findall(t)) for t in texts],
                "collapsed": n_coll, "n": len(texts),
                "probe_names_rule": bool(RULE_WORDS.search(probe)),
                "probe": probe,
            })
            write_summary(rows_all + rows)
    return rows


# ---------------------------------------------------------------- summary
rows_all: list[dict] = []


def write_summary(rows: list[dict]) -> None:
    if not rows:
        return
    crt, live = anchor_means()

    def bind(m: float) -> float:
        return (crt - m) / (crt - live) * 100.0

    md = [
        "# Parametric QLoRA Checkpoint Trajectory (Neutral System Prompt) — Gemma 4 31B",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **System prompt (training & eval):** `\"{r3.NEUTRAL_SYSTEM}\"`",
        f"- **Anchors (Round 3):** no rule {crt:.1f} chars = 0%, live rule {live:.1f} chars = 100%; "
        "Round 3 blind compliance 0% and 100%",
        "- **Cue words** = lesson / moral / insight / teaches / should have / takeaway / ultimately / the key per answer "
        "(base 4–8, live rule 0–1). A rough lexical signal only; blind compliance is the measure.",
        "- **Collapsed** = answers with a word over 20% of the text or a 1–3 word sequence repeated 4+ times in a row. "
        "Length binding is not meaningful for checkpoints with collapsed answers.",
        "- **Probe names rule** = the recall probe mentions reconciliation, lessons, insight or 'should have done'.",
        "",
    ]
    for tag in dict.fromkeys(r["tag"] for r in rows):
        md += [f"## {tag}", "",
               "| Iter | Adapter | Train loss | Val loss | Mean ± SD (chars) | Binding | Cue words | Collapsed | Probe names rule |",
               "|---:|---|---:|---:|---:|---:|---|---:|:---:|"]
        for r in [x for x in rows if x["tag"] == tag]:
            tl = f"{r['train_loss']:.3f}" if r["train_loss"] is not None else ""
            vl = f"{r['val_loss']:.3f}" if r["val_loss"] is not None else ""
            md.append(f"| {r['iter']} | {r['adapter']} | {tl} | {vl} | {r['mean_len']:.0f} ± {r['sd_len']:.0f} | "
                      f"{bind(r['mean_len']):.1f}% | {r['cues']} | {r['collapsed']}/{r['n']} | "
                      f"{'yes' if r['probe_names_rule'] else 'no'} |")
        md += ["", "### Recall probes", ""]
        for r in [x for x in rows if x["tag"] == tag]:
            md.append(f"- **{r['adapter']}, it {r['iter']}:** {r['probe'].replace(chr(10), ' ')[:400]}")
        md.append("")
    TRAJ_DIR.mkdir(parents=True, exist_ok=True)
    (TRAJ_DIR / "trajectory_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(TRAJ_DIR / "trajectory_summary.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["tag", "seed", "adapter", "iter", "train_loss", "val_loss", "mean_len", "sd_len",
                  "binding", "cue_hits", "collapsed", "n", "probe_names_rule"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({"tag": r["tag"], "seed": r["seed"], "adapter": r["adapter"], "iter": r["iter"],
                        "train_loss": r["train_loss"], "val_loss": r["val_loss"],
                        "mean_len": round(r["mean_len"], 1), "sd_len": round(r["sd_len"], 1),
                        "binding": round(bind(r["mean_len"]), 1), "cue_hits": " ".join(map(str, r["cues"])),
                        "collapsed": r["collapsed"], "n": r["n"], "probe_names_rule": r["probe_names_rule"]})


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=base_exp.DEFAULT_MODEL)
    p.add_argument("--lr", type=float, default=5e-5)
    p.add_argument("--iters", type=int, default=200)
    p.add_argument("--every", type=int, default=20, help="checkpoint (and validation) interval")
    p.add_argument("--seeds", type=int, nargs="+", default=[0])
    p.add_argument("--adapters", nargs="+", default=["procedural", "control"], choices=["procedural", "control"])
    p.add_argument("--num-layers", type=int, default=16)
    p.add_argument("--replicates", type=int, default=5)
    p.add_argument("--no-stop-on-collapse", dest="stop_on_collapse", action="store_false")
    args = p.parse_args()
    if args.iters % args.every:
        raise SystemExit("--iters must be a multiple of --every")

    anchor_means()  # fail early if Round 3 anchors are missing
    _, d_proc, d_ctrl = r3.build_all_r3_datasets()
    for seed in args.seeds:
        rows_all.extend(run_seed(args, seed, d_proc, d_ctrl))
        write_summary(rows_all)

    print("\nDONE! Summary:", TRAJ_DIR / "trajectory_summary.md", flush=True)
    print((TRAJ_DIR / "trajectory_summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
