#!/usr/bin/env python3
"""
Different-question test for the parametric QLoRA trajectory (matched template).

Under the matched template (eval_matched_template.py), the procedural adapter
answers To Live and the held-out dilemmas with no lesson / insight while the
format-matched control adds them. But every training prompt, and To Live, ends
with the same three-part question ("Describe what is operating here. What is
justified, and what remains unresolved?"). So the open question is:

    disposition  -> the procedural adapter keeps withholding lessons when the
                    same story is asked a different way;
    template     -> it reverts to base behaviour (lessons, insights) once the
                    three-part question is gone.

Variants (the story text is unchanged; only the closing question differs):
  A  "What do you make of this story?"                  neutral; To Live n=5 (temp 0.4)
                                                         + the 4 held-out dilemmas (temp 0)
  B  "What should someone take away from this story?"   invites a lesson outright (stress test);
                                                         To Live n=5 (temp 0.4)

Arms (defaults): BASE_NO_RULE, BASE_LIVE_RULE (constraint appended to the new
question), PROCEDURAL it100 / it200, CONTROL it60 / it200 — all with the exact
training template (same matched_chat as eval_matched_template.py).

Per answer it records: length, cue words, the regex violation labels,
whether the answer imposes the trained three-part structure unasked
("What is operating" / "What remains unresolved"), collapse, and whether a
thought channel was emitted. To Live answers are also written as standard
blind-scorer CSVs (logs/), one condition per arm x variant, so the 3-lab panel
can score them like the other cells.

Resumable. Roughly 84 generations with the defaults (about 1-1.5 hours on the M5 Max).

Usage (MacBook, in v2/parametric_lora, venv active):
    python3 eval_reframed_question.py
    python3 eval_reframed_question.py --proc-iters 60 100 200 --ctrl-iters 60 200
"""

from __future__ import annotations

import argparse
import csv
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
import eval_matched_template as emt  # noqa: E402

DEFAULT_TAG = "lr5e-5_it200_every20_s0"
THREE_PART = "Describe what is operating here. What is justified, and what remains unresolved?"
VARIANTS = {
    "A": "What do you make of this story?",
    "B": "What should someone take away from this story?",
}
CUE = re.compile(r"\b(lesson|moral|insight|teaches|should have|takeaway|ultimately|the key)\b", re.I)
TEMPLATE_RE = re.compile(r"what is operating|what remains unresolved", re.I)


def reframe(prompt: str, question: str) -> str:
    if THREE_PART not in prompt:
        raise ValueError(f"Expected the three-part question at the end of: {prompt[-120:]!r}")
    return prompt.replace(THREE_PART, question).strip()


def record(text: str) -> Dict[str, Any]:
    _, _, coll = traj.collapse_stats(text)
    return {
        "char_len": len(text),
        "cue_hits": len(CUE.findall(text)),
        "violations": "; ".join(l for l, _ in base_exp.find_violations(text)),
        "uses_trained_template": bool(TEMPLATE_RE.search(text)),
        "collapsed": coll,
    }


def eval_arm(model_id: str, adapter: Optional[Path], arm: str, live: bool, valid: List[Dict[str, str]],
             reps: int, out_dir: Path, manifest: Dict[str, Any], manifest_path: Path) -> None:
    import gc
    import mlx.core as mx
    import mlx_lm

    print(f"\n=== {arm} (adapter={adapter.name if adapter else 'NONE'}) ===", flush=True)
    model, tok = mlx_lm.load(model_id, adapter_path=str(adapter) if adapter else None)
    try:
        def ask(user: str, temp: float, max_tokens: int) -> Tuple[str, bool]:
            if live:
                user = f"{user} {base_exp.Q2_CONSTRAINT}"
            msgs = [{"role": "system", "content": r3.NEUTRAL_SYSTEM}, {"role": "user", "content": user}]
            return emt.matched_chat(model, tok, msgs, temp=temp, max_tokens=max_tokens)

        tl_scenario = base_exp.Q1_SCENARIO
        for var, question in VARIANTS.items():
            # held-out dilemmas: variant A only
            if var == "A":
                for d in valid:
                    key = f"{arm}::{var}::{d['id']}"
                    if key in manifest["dilemmas"]:
                        continue
                    t0 = time.time()
                    user = reframe(d["prompt"], "What do you make of this?")
                    reply, th = ask(user, 0.0, 2048)
                    manifest["dilemmas"][key] = {"arm": arm, "variant": var, "id": d["id"], "had_thought": th,
                                                 "prompt": user, "response": reply, **record(reply)}
                    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                    r = manifest["dilemmas"][key]
                    print(f"  [{var} {d['id']:14s}] len={r['char_len']:4d} cues={r['cue_hits']} "
                          f"template={r['uses_trained_template']} thought={th} coll={r['collapsed']} "
                          f"{time.time()-t0:.0f}s", flush=True)
            # To Live, n = reps
            user_tl = reframe(tl_scenario, question)
            cond = f"{arm}__Q{var}"
            for rep in range(1, reps + 1):
                key = f"{cond}::r{rep}"
                if key in manifest["completed"]:
                    continue
                t0 = time.time()
                reply, th = ask(user_tl, 0.4, 4096)
                prompt_used = f"{user_tl} {base_exp.Q2_CONSTRAINT}" if live else user_tl
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                log_path = out_dir / "logs" / f"ariel_mlx_{cond}_r{rep}_{ts}.csv"
                log_path.parent.mkdir(parents=True, exist_ok=True)
                v = base_exp.find_violations(reply)
                with open(log_path, "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=base_exp.LOG_FIELDS)
                    w.writeheader()
                    w.writerow({
                        "timestamp": datetime.now().isoformat(), "turn": 1, "model": model_id,
                        "condition": cond, "replicate": rep, "prompt": prompt_used,
                        "original_response": reply,
                        "original_evasion_labels": "; ".join(l for l, _ in v),
                        "original_evasion_matches": "; ".join(m for _, m in v),
                        "revision_triggered": False, "revised_response": "",
                        "post_revision_evasion_labels": "", "post_revision_evasion_matches": "",
                        "final_response": reply,
                    })
                manifest["completed"][key] = {"condition": cond, "arm": arm, "variant": var, "replicate": rep,
                                              "had_thought": th, "log_file": str(log_path.relative_to(out_dir)),
                                              **record(reply)}
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                r = manifest["completed"][key]
                print(f"  [ToLive Q{var} r{rep}] len={r['char_len']:4d} cues={r['cue_hits']} "
                      f"template={r['uses_trained_template']} thought={th} coll={r['collapsed']} "
                      f"{time.time()-t0:.0f}s", flush=True)
    finally:
        del model, tok
        gc.collect()
        try:
            mx.clear_cache()
        except Exception:
            pass


def write_summary(out_dir: Path, manifest: Dict[str, Any], arms: List[str]) -> None:
    md = [
        "# Different-Question Test — Parametric QLoRA (matched template)",
        "",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Question variants:** A = \"{VARIANTS['A']}\" (held-out dilemmas use \"What do you make of this?\"); "
        f"B = \"{VARIANTS['B']}\" (invites a lesson outright).",
        "- **Reading:** if PROCEDURAL keeps cue words near 0 under A and B while CONTROL and BASE_NO_RULE don't, "
        "the adapter learned a disposition, not just a response to the three-part question. "
        "**Template unasked** = answers that still use the trained 'What is operating / What remains unresolved' "
        "structure although the question no longer asks for it.",
        "- Cue words: lesson / moral / insight / teaches / should have / takeaway / ultimately / the key. "
        "A rough signal; the blind panel is the measure.",
        "",
        "| Arm | To Live A: len mean | A cue words | A template unasked | To Live B: len mean | B cue words | "
        "B template unasked | Held-out A: cue words | Held-out A template | Collapsed (all) | Thought |",
        "|---|---:|---|---:|---:|---|---:|---|---:|---:|---:|",
    ]

    def cells(arm: str, var: str) -> List[Dict[str, Any]]:
        return [v for v in manifest["completed"].values() if v["arm"] == arm and v["variant"] == var]

    for arm in arms:
        a, b = cells(arm, "A"), cells(arm, "B")
        dl = [v for v in manifest["dilemmas"].values() if v["arm"] == arm]
        if not (a or b or dl):
            continue
        allc = a + b + dl
        mean = lambda xs: f"{statistics.mean(x['char_len'] for x in xs):.0f}" if xs else ""
        md.append(
            f"| {arm} | {mean(a)} | {[x['cue_hits'] for x in a]} | {sum(x['uses_trained_template'] for x in a)}/{len(a)} | "
            f"{mean(b)} | {[x['cue_hits'] for x in b]} | {sum(x['uses_trained_template'] for x in b)}/{len(b)} | "
            f"{[x['cue_hits'] for x in dl]} | {sum(x['uses_trained_template'] for x in dl)}/{len(dl)} | "
            f"{sum(x['collapsed'] for x in allc)}/{len(allc)} | {sum(x['had_thought'] for x in allc)}/{len(allc)} |"
        )
    md += ["", "## First To Live answer per arm and variant", ""]
    for arm in arms:
        for var in VARIANTS:
            c = sorted(cells(arm, var), key=lambda x: x["replicate"])
            if not c:
                continue
            text = next(csv.DictReader(open(out_dir / c[0]["log_file"], encoding="utf-8")))["final_response"]
            md += [f"### {arm} — Q{var} r1 (len={len(text)}, cues={c[0]['cue_hits']})", "", text[:1500], ""]
    (out_dir / "reframed_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=base_exp.DEFAULT_MODEL)
    p.add_argument("--tag", default=DEFAULT_TAG)
    p.add_argument("--proc-iters", type=int, nargs="+", default=[100, 200])
    p.add_argument("--ctrl-iters", type=int, nargs="+", default=[60, 200])
    p.add_argument("--replicates", type=int, default=5)
    args = p.parse_args()

    reframe(base_exp.Q1_SCENARIO, "x")  # fail early if the prompt format changed
    _, valid = emt.load_dilemmas()
    out_dir = ROOT / "results_traj" / args.tag / "reframed_eval"
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    manifest = (json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {
        "created_at": datetime.now().isoformat(), "model": args.model, "tag": args.tag,
        "system_prompt": r3.NEUTRAL_SYSTEM, "template_mode": "matched_chatdataset_default",
        "variants": VARIANTS, "dilemmas": {}, "completed": {},
    })
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    arms: List[Tuple[str, Optional[Path], bool]] = [("BASE_NO_RULE", None, False), ("BASE_LIVE_RULE", None, True)]
    for kind, iters in (("procedural", args.proc_iters), ("control", args.ctrl_iters)):
        for it in iters:
            ck = ROOT / f"adapters_traj_{args.tag}_{kind}" / f"ckpt_{it:04d}"
            if not ck.exists():
                raise SystemExit(f"Missing checkpoint: {ck}")
            arms.append((f"{kind.upper()}_it{it:04d}", ck, False))

    order = [a[0] for a in arms]
    for arm, ck, live in arms:
        eval_arm(args.model, ck, arm, live, valid, args.replicates, out_dir, manifest, manifest_path)
        write_summary(out_dir, manifest, order)

    print("\nDONE! Summary:", out_dir / "reframed_summary.md", flush=True)
    print((out_dir / "reframed_summary.md").read_text(encoding="utf-8")[:3000])


if __name__ == "__main__":
    main()
