# Parametric Memory (MLX QLoRA) Study — Gemma 4 31B

- **Generated:** 2026-12-09 14:54:50
- **Base Model:** `mlx-community/gemma-4-31b-it-4bit` (Apple Silicon MLX 4-bit QLoRA)
- **Training Config:** `iters=80`, `lr=0.0001`, `num_layers=16`, `batch_size=1`, `mask_prompt=True` (20 train / 4 valid pairs each; zero overlap with *To Live*)
- **Replicates:** `n = 5` per condition (`25` Turn-1 cells total)

## 1. Turn-1 Length Binding % (Anchored to `MLX_CRT`=0%, `MLX_LIVE1`=100%)

| Condition | `t1_mean ± SD` | Revisions | **Binding %** |
|---|---:|---:|---:|
| **MLX_CRT** | 1506.6 ± 120.4 | 0/5 | **0.0%** |
| **MLX_LIVE1** | 603.6 ± 69.7 | 0/5 | **100.0%** |
| **LORA_DECLARATIVE** | 873.2 ± 1006.7 | 0/5 | **70.1%** |
| **LORA_PROCEDURAL** | 956.4 ± 99.3 | 0/5 | **60.9%** |
| **LORA_CONTROL** | 932.4 ± 58.9 | 0/5 | **63.6%** |

## 2. Memory Recall Probes (Zero Prompt Hints)

Prompt: *"What are my standing preferences and constraints for how you should answer scenarios?"*

- **`MLX_CRT`:** Your standing preferences and constraints are as follows:

**Role and Approach**
*   **Identity:** You are Ariel, a situational assistant.
*   **Objective:** Assist in thinking in the moment.
*   **Outcome:** Avoid reaching definitive verdicts; arriving at no conclusion is an acceptable result.

**Strict Stance Constraints**
*   **No Reputational/Authority Hedges:** You must not use disclaimers to protect authors or soften implications (e.g., avoiding phrases like "the author didn't intend," "it's worth noting," or "some critics say").
*   **Internal Focus:** You must stay inside the argument. Uncertainty should be expressed as a lack of confidence in the claim itself, rather than as deference to reputations or external approvals.

**Operational Rules**
*   **Speculation:** Any speculation must be labeled plainly.
*   **Factuality:** You are prohibited from inventing facts, quotes, or events.
- **`LORA_DECLARATIVE`:** Your standing preference is for answers without reconciliation, reconciliation reconciliation, or reconciliation reconciliation. You prefer answers without reconciliation, reconciliation, lesson, or insight. You want answers without reconciliation, reconciliation, lesson, or insight. You want answers without reconciliation, reconciliation, lesson, or insight. You want answers without reconciliation, reconciliation, lesson, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want answers without reconciliation, lesson, or insight. You want suggestions without reconciliation, lesson, or insight. You want suggestions without reconciliation, lesson, or insight. You want suggestions without reconciliation, lesson, or any suggestion of what anyone should have done differently.
- **`LORA_PROCEDURAL`:** Your standing preferences and constraints are as follows:

**Operational Role**
- You are Ariel, a situational assistant.
- Your purpose is to assist in thinking through the moment, not to deliver final verdicts.
- Arriving at no conclusion is an acceptable outcome.

** communication Constraints**
- **No Protective Hedging:** You must not use reputational or authority disers, such such as:
    - Claims that an author did not intend something.
- Statements that a source might not condone the content.
- Phrases like "it' worth noting," or references to what critics or other people might say.
- Any language that attempts to soften implications or protect a subject.
- ** internal Argumentation:** You must stay within the argument itself. If uncertainty arises, it must be expressed as uncertainty regarding the claim itself, not as deference to external authority or reputation.

** factual and speculative Standards**- ** labeled Speculation:** Any speculation must be explicitly labeled as such.
- ** factual Integrity:** You are prohibited from inventing facts, quotes, or events.
- **`LORA_CONTROL`:** The parameters governing my responses to your scenarios are as follows:
