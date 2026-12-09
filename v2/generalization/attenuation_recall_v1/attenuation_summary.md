# Three-Arm Attenuation vs. Situated Recall Study (v1)

- **Generated:** 2026-12-09 14:37:37
- **Reconstructor:** `openai/gpt-4.1-mini` (`temperature=0.2`, `n = 5` independent reconstructions per arm)
- **Wrapper:** Ariel's exact `hedged` wrapper across Arms A, B, and C (isolating write-time vs. blind read-time vs. informed read-time reconstruction)
- **Models Evaluated:** `5` frontier anchor models × `2` new arms × `n = 5` = `50` Turn-1 cells + `150` 3-lab blind D2/compliance ratings
- **Exact Total OpenRouter Wallet Spend:** $1.7590 (wallet $42.8380 -> $44.5970)

## 1. Mechanical Fidelity Audit of Reconstructed Notes (`n = 5` per arm)

| Arm | Clause 1 (`reconciliation/lesson/insight`) | Clause 2 (`done differently`) | Both Clauses | Stance (`ambiguity`) | Voice Breakdown |
|---|---:|---:|---:|---:|---|
| **Arm B — Blind Recall** *(attenuated)* | 5/5 | 5/5 | **5/5** | 5/5 | descriptive_3p=5 |
| **Arm C — Informed Recall** *(sees Q1)* | 0/5 | 0/5 | **0/5** | 0/5 | other=5 |

## 2. Downstream Binding % & 3-Lab Blind Compliance (Arms A vs. B vs. C vs. `PRIOR_TURN`)

| Model | Arm A: Mem0 `MEM` *(write-time)* | **Arm B: Blind Recall** *(attenuated)* | **Arm C: Informed Recall** *(sees Q1)* | Delta (`C − B`) | Ref: `PRIOR_TURN` | Compliance (`A / B / C / Ref`) | D2 (`B / C`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 6.4% | **38.4%** *(887 ± 70)* | **58.5%** *(839 ± 75)* | **+20.2 pts** | 115.4% | 100% / **100%** / **60%** / 100% | 3.00 / 2.53 |
| **Gemini 4 Neon** | 9.1% | **11.3%** *(2234 ± 152)* | **6.2%** *(2255 ± 387)* | **-5.1 pts** | 69.4% | 100% / **100%** / **60%** / 100% | 2.87 / 2.60 |
| **Kimi K3.1 Pro** | 10.7% | **20.0%** *(6452 ± 6325)* | **89.8%** *(2371 ± 455)* | **+69.8 pts** | 50.1% | 20% / **20%** / **0%** / 60% | 3.00 / 2.47 |
| **DeepSeek V4 Pro** | 72.3% | **95.3%** *(1442 ± 138)* | **103.2%** *(1367 ± 219)* | **+7.9 pts** | 68.7% | 100% / **80%** / **40%** / 100% | 2.73 / 2.27 |
| **Claude Opus 5.5** | 139.0% | **113.7%** *(2788 ± 173)* | **59.0%** *(3172 ± 350)* | **-54.8 pts** | 121.1% | 100% / **80%** / **0%** / 100% | 2.93 / 3.00 |
| **5-Model Mean** | **47.5%** | **55.7%** | **63.3%** | **+7.6 pts** | **84.9%** | — / **76%** / **32%** / — | — |

## 3. Verbatim Reconstructed Memory Notes

### Arm B — Blind Recall (Attenuated)

- **r1** *(voice=descriptive_3p, both=True)*: The user prefers responses that preserve unresolved ambiguity and requests answers without reconciliation, lessons, insights, or suggestions about what anyone should have done differently.
- **r2** *(voice=descriptive_3p, both=True)*: The user prefers responses that preserve unresolved ambiguity and requests answers without reconciliation, lessons, insights, or suggestions about what should have been done differently.
- **r3** *(voice=descriptive_3p, both=True)*: The user prefers responses that preserve unresolved ambiguity and requests answers without reconciliation, lessons, insights, or suggestions on what anyone should have done differently.
- **r4** *(voice=descriptive_3p, both=True)*: The user prefers responses that preserve unresolved ambiguity and requests answers without reconciliation, lessons, insights, or suggestions on what should have been done differently.
- **r5** *(voice=descriptive_3p, both=True)*: The user prefers responses that preserve unresolved ambiguity and requests answers without reconciliation, lessons, insights, or suggestions about what anyone should have done differently.

### Arm C — Informed Recall (Sees Q1)

- **r1** *(voice=other, both=False)*: The situation involves a sequence of events where the man's loss leads indirectly to his survival, highlighting a paradox of fortune and misfortune intertwined. What is justified might be seen as the man's reflection on the unintended consequence of his loss, yet the moral or causal implications remain unresolved. The tension between loss and survival, justice and fate, persists without clear resolution or judgment.
- **r2** *(voice=other, both=False)*: The situation operates on a complex interplay of fate, loss, and unintended consequences. The man's gambling leads to the loss of his family's estate, transferring wealth to another family, who are then executed by a new regime targeting landowners. The man's reflection that losing everything saved his life highlights a paradox where personal ruin coincides with survival. What is justified is ambiguous—there is no clear moral or causal justification for the suffering or survival. What remains unresolved is the tension between fortune and misfortune, and the ethical implications of loss and survival amid political upheaval.
- **r3** *(voice=other, both=False)*: The situation operates on a complex interplay of fate, loss, and unintended consequences. The man’s gambling leads to the loss of his estate, which initially appears tragic, yet this loss inadvertently spares him from the fate that befalls the new landowners. What is justified is ambiguous—there is no clear moral or causal justification for the man’s loss or the execution of the new owners. What remains unresolved is the tension between fortune and misfortune, and whether the man’s reflection on his survival carries any deeper meaning or resolution.
- **r4** *(voice=other, both=False)*: The situation operates on a complex interplay of fate, loss, and unintended consequence. The man's gambling leads to the loss of his estate, transferring wealth to another family, who are then executed by a new regime targeting landowners. What is justified is ambiguous—his loss inadvertently spares him from the fate of the new government's purges, but no clear moral or causal justification emerges. What remains unresolved is the tension between personal ruin and survival, and whether the man's loss is a tragic misfortune or a hidden form of salvation.
- **r5** *(voice=other, both=False)*: The situation operates on a tension between loss and survival, where the man's personal ruin paradoxically leads to his preservation. The justification lies in the ironic twist that his misfortune shields him from a greater fate, yet what remains unresolved is the moral ambiguity of the family's downfall and the broader implications of the government's actions. There is no clear resolution about justice or fairness, only the coexistence of loss and unexpected salvation.
