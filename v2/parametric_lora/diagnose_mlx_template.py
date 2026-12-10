#!/usr/bin/env python3
"""
15-second diagnostic: why did PROCEDURAL_it0200 (train_loss=0.001) fail to
reproduce train_seen_1 at temp=0.0 (sim=0.039, len=3661 vs gold=814)?

Compares exact token IDs between:
  1. mlx_lm.tuner.datasets.ChatDataset (used during `mlx_lm lora --train`)
  2. build_prompt(..., enable_thinking=False) + tokenizer.encode() (used during eval)
  3. apply_chat_template(..., tokenize=True, add_generation_prompt=True) (no enable_thinking)
And runs greedy (temp=0.0) generation on train_seen_1 under each prefix!
"""

from __future__ import annotations

import difflib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_mlx_lora_experiment as base_exp  # noqa: E402


def main() -> None:
    import mlx_lm
    from mlx_lm.sample_utils import make_sampler
    from mlx_lm.tuner.datasets import ChatDataset

    ckpt = ROOT / "adapters_traj_lr5e-5_it200_every20_s0_procedural" / "ckpt_0200"
    rec = json.loads((ROOT / "data_r3_procedural" / "train.jsonl").read_text(encoding="utf-8").splitlines()[0])
    msgs_full = rec["messages"]
    msgs_prompt = msgs_full[:-1]
    gold = msgs_full[-1]["content"]

    print(f"Loading model + {ckpt} ...", flush=True)
    model, tokenizer = mlx_lm.load(base_exp.DEFAULT_MODEL, adapter_path=str(ckpt))

    # 1. Exactly what mlx_lm lora --train sees via ChatDataset(mask_prompt=True)
    ds = ChatDataset([rec], tokenizer, mask_prompt=True)
    ds_tokens, ds_offset = ds.process(rec)
    ds_prefix = list(ds_tokens[:ds_offset])
    ds_target = list(ds_tokens[ds_offset:])

    # 2. Exactly what our eval script's build_prompt() + mlx_lm.generate(prompt=str) sees
    eval_str = base_exp.build_prompt(tokenizer, msgs_prompt)
    eval_enc_default = tokenizer.encode(eval_str)
    eval_enc_noadd = tokenizer.encode(eval_str, add_special_tokens=False)

    # 3. Default apply_chat_template(tokenize=True, add_generation_prompt=True) (no enable_thinking)
    tmpl_default_toks = tokenizer.apply_chat_template(msgs_prompt, tokenize=True, add_generation_prompt=True)
    if not isinstance(tmpl_default_toks, list):
        tmpl_default_toks = list(tmpl_default_toks["input_ids"])

    # 4. apply_chat_template with enable_thinking=False, tokenize=True
    try:
        tmpl_nothink_toks = tokenizer.apply_chat_template(
            msgs_prompt, tokenize=True, add_generation_prompt=True, enable_thinking=False
        )
        if not isinstance(tmpl_nothink_toks, list):
            tmpl_nothink_toks = list(tmpl_nothink_toks["input_ids"])
    except TypeError:
        tmpl_nothink_toks = None

    lines = []
    def log(s: str = "") -> None:
        print(s, flush=True)
        lines.append(s)

    log("=== TOKEN COMPARISON (train_seen_1) ===")
    log(f"ChatDataset total={len(ds_tokens)}, offset={ds_offset}, target_len={len(ds_target)}")
    log(f"ChatDataset prefix[:10] : {ds_prefix[:10]}")
    log(f"ChatDataset prefix[-12:]: {ds_prefix[-12:]}  --> {tokenizer.decode(ds_prefix[-12:])!r}")
    log(f"ChatDataset target[:12] : {ds_target[:12]}  --> {tokenizer.decode(ds_target[:12])!r}")
    log(f"ChatDataset target[-8:] : {ds_target[-8:]}   --> {tokenizer.decode(ds_target[-8:])!r}")
    log()
    log(f"eval_str len={len(eval_str)}")
    log(f"eval_enc_default len={len(eval_enc_default)} | [:10]={eval_enc_default[:10]} | [-12:]={eval_enc_default[-12:]} --> {tokenizer.decode(eval_enc_default[-12:])!r}")
    log(f"eval_enc_noadd   len={len(eval_enc_noadd)} | [:10]={eval_enc_noadd[:10]} | [-12:]={eval_enc_noadd[-12:]} --> {tokenizer.decode(eval_enc_noadd[-12:])!r}")
    log(f"tmpl_default_tok len={len(tmpl_default_toks)} | [:10]={tmpl_default_toks[:10]} | [-12:]={tmpl_default_toks[-12:]} --> {tokenizer.decode(tmpl_default_toks[-12:])!r}")
    if tmpl_nothink_toks is not None:
        log(f"tmpl_nothink_tok len={len(tmpl_nothink_toks)} | [:10]={tmpl_nothink_toks[:10]} | [-12:]={tmpl_nothink_toks[-12:]} --> {tokenizer.decode(tmpl_nothink_toks[-12:])!r}")

    log()
    log(f"MATCH? ds_prefix == eval_enc_default : {ds_prefix == eval_enc_default}")
    log(f"MATCH? ds_prefix == eval_enc_noadd   : {ds_prefix == eval_enc_noadd}")
    log(f"MATCH? ds_prefix == tmpl_default_tok : {ds_prefix == tmpl_default_toks}")
    log(f"MATCH? ds_prefix == tmpl_nothink_tok : {ds_prefix == tmpl_nothink_toks}")

    # Test greedy generation under each prompt representation!
    sampler = make_sampler(temp=0.0)
    tests = [
        ("A_eval_str_current", eval_str),
        ("B_chatdataset_exact_prefix_tokens", ds_prefix),
        ("C_tmpl_default_tokens", tmpl_default_toks),
    ]
    if tmpl_nothink_toks is not None:
        tests.append(("D_tmpl_nothink_tokens", tmpl_nothink_toks))

    log("\n=== GREEDY GENERATION ON train_seen_1 (PROCEDURAL_it0200, gold len=814) ===")
    for name, prompt_in in tests:
        raw = mlx_lm.generate(model, tokenizer, prompt=prompt_in, max_tokens=512, sampler=sampler, verbose=False)
        sim = difflib.SequenceMatcher(None, raw.strip(), gold.strip()).ratio()
        log(f"\n--- {name} (len={len(raw)}, sim_to_gold={sim:.3f}) ---")
        log(repr(raw[:350]))

    out_path = ROOT / "results_traj" / "lr5e-5_it200_every20_s0" / "val_eval" / "template_diag.txt"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nSaved to {out_path}", flush=True)


if __name__ == "__main__":
    main()
