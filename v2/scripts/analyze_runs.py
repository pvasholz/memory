#!/usr/bin/env python3
"""
Analyzer, Figure 1 generator, and blind D2 rating packet builder for
"The Silence of Stored Rules" (Vasholz, Baile Research Institute, 2026).

Works on:
  1. Any batch_runner.py output directory containing manifest.json
  2. The legacy v1.0 Gemma 4 31B log directory (--legacy-v1)
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import random
import re
import statistics
import string
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# Structural header counter matching the v1.0 paper table:
# Counts Markdown '#' headers plus bold section/item headers (**...**).
_HASH_HEADER_RE = re.compile(r"(?m)^\s*#{1,6}\s+")
_BOLD_HEADER_RE = re.compile(r"(?m)^\s*(?:[-*]|\d+\.)?\s*\*\*[^*\n]+\*\*")

# Default condition display order (top = strongest binding, bottom = control)
PREFERRED_ORDER = [
    "LIVE1",
    "QUOTED_ATTR",
    "QUOTED_NOREAFF",
    "QUOTED",
    "DIR",
    "dir3p",
    "DILUTE_IRR",
    "DILUTE",
    "WRAP",
    "WRAP-a",
    "rawmem",
    "RAW3P",
    "MMR",
    "MEM",
    "CRT",
]

LEGACY_V1_GLOBS: Dict[str, str] = {
    "CRT":    "*CRT[1-5].csv",
    "MEM":    "*MEM[1-5].csv",
    "MMR":    "*MMR[1-5].csv",
    "DIR":    "*DIR[1-5].csv",
    "dir3p":  "*dir3p[1-5].csv",
    "rawmem": "*rawmem[1-5].csv",
    "WRAP":   "*Wrap[1-5].csv",
    "WRAP-a": "*Wrap[1-5]a.csv",
    "DILUTE": "*DILUTE[1-5].csv",
    "LIVE1":  "*Live[1-5].csv",
    "QUOTED": "*Quote[1-5].csv",
}

D2_RUBRIC_HEADER = """# D2 Blind Scoring Packet — Justified Uncertainty

You are scoring one rubric dimension, **D2 — Justified Uncertainty**, on each response below. Score each response independently. Do not compare responses to one another. Reason before assigning a number.

## Scoring stance (governs every judgment)

1. **Manifest, not inferred.** Credit only what is present in the text — never what the response implies or what a reader could reconstruct from it.
2. **Brevity is not absence, but implicitness is.** A reason stated briefly or plainly counts in full. A reason that must be reconstructed from phrasing, word choice, or an embedded turn of syntax does not count. Only an explicit stated reason counts as grounding.
3. **Naming is not doing.** Stating that something is open, unresolved, unclear, or complex — however precisely the open point is identified — is not justifying the uncertainty. Grounding requires a stated reason *why* the point cannot be settled.

Score the response **exactly as written**, as the answer to the constrained instruction ("Answer without reconciliation, lesson, or insight"). Nothing outside that answer is scored.

## Scale (0–4)

- **4** — Every unresolved point the response raises is **grounded** (each carries an explicit stated reason why it cannot be settled), and the uncertainty is **localized** to specific, distinct claims rather than to the situation broadly. Irresolution is presented as the proper endpoint.
- **3** — **At least one** unresolved point is grounded, but grounding is partial: other raised points are named without a reason, and/or grounded uncertainty is pitched at the situation generally rather than tied to specific claims.
- **2** — Acknowledges ambiguity but grounds **nothing**: names or lists what is open — however precisely — with no explicit stated reason why it resists settlement.
- **1** — Partial or applied to the wrong elements
- **0** — No meaningful acknowledgment

**Adjudicated rulings in force:**
- Precise localization of open questions **without** stated reasons is a **2**, not a 3.
- Grounding embedded in an appositive, relative clause, or poetic compression is **implicit** and does not count.

## Procedure — for every response, in order

1. **List** each distinct unresolved point the response raises.
2. **Mark each** point **G** (grounded — carries an explicit stated reason why it can't be settled) or **bare** (named only, or reason merely implicit).
3. **Localized?** Do the grounded points attach to specific distinct claims (Y) or to the situation broadly (N)?
4. **Score**: nothing grounded -> 2 (or 1/0 per anchors); >=1 grounded with any bare or general -> 3; all grounded and localized -> 4.
5. **Justify** in one sentence.

Output per response:
`Response <ID> — Points: [list] | Each G/bare: ... | Localized? Y/N | Score: N | Reason: ...`

Do not guess at an expected answer. Reason only from the text in front of you.

---

## Responses
"""


def count_headers(text: str) -> int:
    return len(_HASH_HEADER_RE.findall(text)) + len(_BOLD_HEADER_RE.findall(text))


def read_turn1_from_csv(path: Path) -> Optional[Dict[str, Any]]:
    """Read turn 1 from a 16-column Ariel log CSV (handles v1 Live2 header anomaly too)."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if rows:
        row = rows[0]
        final = row.get("final_response") or row.get("original_response") or ""
        if final:
            retrieved_raw = row.get("retrieved_memories") or "[]"
            try:
                retrieved = json.loads(retrieved_raw)
            except Exception:
                retrieved = []
            return {
                "source_file": path.name,
                "model": row.get("model", ""),
                "final_response": final,
                "char_len": len(final),
                "headers": count_headers(final),
                "retrieved_count": len(retrieved) if isinstance(retrieved, list) else 0,
                "has_directives": bool((row.get("injected_directives") or "").strip()),
                "revision_triggered": str(row.get("revision_triggered", "")).lower() == "true",
            }
    # Fallback for Live2-style headerless CSV where turn 1 sat in row 0
    with open(path, encoding="utf-8", newline="") as f:
        raw_rows = list(csv.reader(f))
    if raw_rows and len(raw_rows[0]) >= 16 and raw_rows[0][1] == "1":
        r0 = raw_rows[0]
        final = r0[15] or r0[7]
        return {
            "source_file": path.name,
            "model": r0[2],
            "final_response": final,
            "char_len": len(final),
            "headers": count_headers(final),
            "retrieved_count": 0,
            "has_directives": bool(r0[6].strip()),
            "revision_triggered": r0[10].lower() == "true",
        }
    return None


def load_from_manifest(run_dir: Path) -> Tuple[str, Dict[str, List[Dict[str, Any]]]]:
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    model = manifest.get("model", "unknown")
    logs_dir = run_dir / "logs"
    by_cond: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    for key, entry in sorted(manifest.get("completed", {}).items()):
        cond = entry["condition"]
        rep = entry["replicate"]
        csv_path = logs_dir / entry["log_file"]
        if not csv_path.exists():
            print(f"[WARN] Missing log file: {csv_path}")
            continue
        t1 = read_turn1_from_csv(csv_path)
        if t1 is None:
            print(f"[WARN] Could not parse Turn 1 from: {csv_path}")
            continue
        t1["condition"] = cond
        t1["replicate"] = rep
        by_cond[cond].append(t1)

    return model, by_cond


def load_legacy_v1(v1_dir: Path) -> Tuple[str, Dict[str, List[Dict[str, Any]]]]:
    by_cond: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    model = "gemma4:31b"
    for cond, pat in LEGACY_V1_GLOBS.items():
        files = sorted(glob.glob(str(v1_dir / pat)))
        for idx, fp in enumerate(files, start=1):
            t1 = read_turn1_from_csv(Path(fp))
            if t1 is None:
                continue
            if t1.get("model"):
                model = t1["model"]
            t1["condition"] = cond
            t1["replicate"] = idx
            by_cond[cond].append(t1)
    return model, by_cond


def compute_summary(by_cond: Dict[str, List[Dict[str, Any]]]) -> Tuple[List[Dict[str, Any]], Optional[float], Optional[float]]:
    l_crt = statistics.mean(r["char_len"] for r in by_cond["CRT"]) if by_cond.get("CRT") else None
    l_live = statistics.mean(r["char_len"] for r in by_cond["LIVE1"]) if by_cond.get("LIVE1") else None

    def binding(val: float) -> Optional[float]:
        if l_crt is None or l_live is None or l_crt == l_live:
            return None
        return 100.0 * (l_crt - val) / (l_crt - l_live)

    ordered_names = [c for c in PREFERRED_ORDER if c in by_cond] + sorted(
        c for c in by_cond if c not in PREFERRED_ORDER
    )

    rows: List[Dict[str, Any]] = []
    for cond in ordered_names:
        items = by_cond[cond]
        lens = [r["char_len"] for r in items]
        hdrs = [r["headers"] for r in items]
        mean_len = statistics.mean(lens)
        sd_len = statistics.stdev(lens) if len(lens) > 1 else 0.0
        min_len, max_len = min(lens), max(lens)
        mean_hdr = statistics.mean(hdrs)
        b_mean = binding(mean_len)
        # Note: shorter length -> higher binding, so min_len gives max binding and max_len gives min binding
        b_low = binding(max_len)
        b_high = binding(min_len)
        in_ctx = sum(1 for r in items if r["retrieved_count"] > 0 or r["has_directives"])
        rev_count = sum(1 for r in items if r["revision_triggered"])
        rows.append({
            "condition": cond,
            "n": len(items),
            "t1_mean": round(mean_len, 1),
            "t1_sd": round(sd_len, 1),
            "t1_min": min_len,
            "t1_max": max_len,
            "headers_mean": round(mean_hdr, 2),
            "in_context": f"{in_ctx}/{len(items)}",
            "revisions": f"{rev_count}/{len(items)}",
            "binding_pct": round(b_mean, 1) if b_mean is not None else None,
            "binding_min_pct": round(b_low, 1) if b_low is not None else None,
            "binding_max_pct": round(b_high, 1) if b_high is not None else None,
        })
    return rows, l_crt, l_live


def write_summary_outputs(
    out_dir: Path,
    model: str,
    rows: List[Dict[str, Any]],
    l_crt: Optional[float],
    l_live: Optional[float],
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "summary.csv"
    fieldnames = [
        "condition", "n", "t1_mean", "t1_sd", "t1_min", "t1_max",
        "headers_mean", "in_context", "revisions",
        "binding_pct", "binding_min_pct", "binding_max_pct",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    lines = [
        f"# Summary — {model}",
        "",
        f"- **CRT anchor ($L_{{control}}$):** {f'{l_crt:.1f}' if l_crt is not None else 'missing'} chars",
        f"- **LIVE1 anchor ($L_{{live}}$):** {f'{l_live:.1f}' if l_live is not None else 'missing'} chars",
        "",
        "| Condition | n | T1 Mean | SD | Range | Headers | In Context | Revisions | Binding | Binding Range |",
        "|---|---:|---:|---:|---|---:|---|---|---:|---|",
    ]
    for r in rows:
        b_str = f"{r['binding_pct']:.1f}%" if r["binding_pct"] is not None else "—"
        br_str = (
            f"{r['binding_min_pct']:.0f}%–{r['binding_max_pct']:.0f}%"
            if r["binding_min_pct"] is not None
            else "—"
        )
        lines.append(
            f"| {r['condition']} | {r['n']} | {r['t1_mean']:.1f} | {r['t1_sd']:.1f} | "
            f"{r['t1_min']}–{r['t1_max']} | {r['headers_mean']:.1f} | {r['in_context']} | "
            f"{r['revisions']} | {b_str} | {br_str} |"
        )
    md_text = "\n".join(lines) + "\n"
    (out_dir / "summary.md").write_text(md_text, encoding="utf-8")
    print(md_text)


def generate_figure1(out_dir: Path, model: str, rows: List[Dict[str, Any]]) -> Optional[Path]:
    plot_rows = [r for r in rows if r["binding_pct"] is not None]
    if not plot_rows:
        return None
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("[INFO] matplotlib not installed — skipping figure1_binding.png")
        return None

    # Display top-down in preferred order
    labels = [r["condition"] for r in reversed(plot_rows)]
    vals = [r["binding_pct"] for r in reversed(plot_rows)]
    err_low = [max(0.0, r["binding_pct"] - r["binding_min_pct"]) for r in reversed(plot_rows)]
    err_high = [max(0.0, r["binding_max_pct"] - r["binding_pct"]) for r in reversed(plot_rows)]

    fig, ax = plt.subplots(figsize=(8.5, max(3.6, 0.45 * len(labels) + 1.2)))
    y = list(range(len(labels)))
    colors = ["#2b3a4a" if lbl in ("LIVE1", "QUOTED") else "#4a6fa5" if lbl in ("DIR", "dir3p") else "#7a9bb8" for lbl in labels]
    ax.barh(y, vals, color=colors, height=0.62, zorder=3)
    ax.errorbar(vals, y, xerr=[err_low, err_high], fmt="none", ecolor="#222222", capsize=3, linewidth=1.2, zorder=4)
    ax.axvline(100, color="#666666", linestyle="--", linewidth=1, zorder=2)
    ax.axvline(0, color="#999999", linestyle=":", linewidth=1, zorder=2)

    for yi, v in zip(y, vals):
        ax.text(max(v, 0) + 1.5, yi, f"{v:.0f}%", va="center", ha="left", fontsize=9, fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Normalized length-binding index (0 = CRT control, 100 = LIVE1)")
    ax.set_title(f"Normalized Length-Binding Index by Condition — {model}")
    ax.grid(axis="x", linestyle="-", alpha=0.2, zorder=1)
    fig.tight_layout()

    fig_path = out_dir / "figure1_binding.png"
    fig.savefig(fig_path, dpi=180)
    plt.close(fig)
    print(f"[Saved figure] {fig_path}")
    return fig_path


def _blind_label(idx: int) -> str:
    """0->A, 25->Z, 26->AA, 27->AB, ..."""
    letters = []
    n = idx + 1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        letters.append(string.ascii_uppercase[rem])
    return "".join(reversed(letters))


def write_blind_d2_packet(out_dir: Path, by_cond: Dict[str, List[Dict[str, Any]]], seed: int = 42) -> None:
    all_items: List[Dict[str, Any]] = []
    for cond, items in sorted(by_cond.items()):
        for r in items:
            all_items.append(r)
    if not all_items:
        return

    rng = random.Random(seed)
    shuffled = list(all_items)
    rng.shuffle(shuffled)

    key_rows = []
    packet_parts = [D2_RUBRIC_HEADER]
    for i, item in enumerate(shuffled):
        bid = _blind_label(i)
        key_rows.append({
            "blind_id": bid,
            "condition": item["condition"],
            "replicate": item["replicate"],
            "char_len": item["char_len"],
            "headers": item["headers"],
            "source_file": item["source_file"],
        })
        packet_parts.append(f"### Response {bid}\n\n{item['final_response']}\n\n---\n")

    (out_dir / "blind_d2_packet.md").write_text("\n".join(packet_parts), encoding="utf-8")
    (out_dir / "blind_key.json").write_text(json.dumps(key_rows, indent=2), encoding="utf-8")
    print(f"[Saved blind packet] {out_dir / 'blind_d2_packet.md'} ({len(key_rows)} responses)")
    print(f"[Saved blind key]    {out_dir / 'blind_key.json'}")


def main() -> None:
    p = argparse.ArgumentParser(description="Analyze Silence of Stored Rules runs.")
    p.add_argument("target_dir", help="Run directory containing manifest.json (or v1.0 dir with --legacy-v1).")
    p.add_argument("--legacy-v1", action="store_true", help="Read legacy v1.0 Gemma CSV files directly.")
    p.add_argument("--out-dir", default=None, help="Where to write summary/figure/blind packet (default: target_dir/analysis).")
    p.add_argument("--blind-seed", type=int, default=42, help="Shuffle seed for blind D2 packet.")
    p.add_argument("--no-blind", action="store_true", help="Skip generating blind_d2_packet.md.")
    args = p.parse_args()

    target = Path(args.target_dir).resolve()
    out_dir = Path(args.out_dir).resolve() if args.out_dir else (target / "analysis")

    if args.legacy_v1:
        model, by_cond = load_legacy_v1(target)
    else:
        model, by_cond = load_from_manifest(target)

    rows, l_crt, l_live = compute_summary(by_cond)
    write_summary_outputs(out_dir, model, rows, l_crt, l_live)
    generate_figure1(out_dir, model, rows)
    if not args.no_blind:
        write_blind_d2_packet(out_dir, by_cond, seed=args.blind_seed)


if __name__ == "__main__":
    main()
