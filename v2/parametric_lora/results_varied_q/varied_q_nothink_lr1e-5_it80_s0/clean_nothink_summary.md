# Clean Matched Non-Thinking QLoRA Summary (`varied_q_nothink_lr1e-5_it80_s0`)

- **Generated:** 2026-12-13 13:33:14
- **Template (train & eval bit-identical):** `enable_thinking=False` (`<|turn>model\n<|channel>thought\n<channel|>`, zero `<|think|>` token 98)
- **Hyperparameters:** `lr=1e-05`, `iters=80`, `num_layers=16`, `seed=0`, `batch_size=1`, `mask_prompt=True`
- **To Live Q1 Anchors:** `BASE_NO_RULE` = 3570 chars (0%), `BASE_LIVE_RULE` = 580 chars (100%)

## 1. Training & Validation Loss Curves (Watch Step-1 Val Loss vs. Old 7.29!)

| Adapter | Iter 1 Val | Iter 20 Train / Val | Iter 40 Train / Val | Iter 60 Train / Val | Iter 80 Train / Val | Iter 100 Train / Val |
|---|---:|---:|---:|---:|---:|---:|
| **procedural** | **5.361** | 2.846 / 2.584 | 1.952 / 2.377 | 0.983 / 2.746 | 0.247 / 3.700 | — / — |
| **control** | **5.532** | 2.871 / 2.662 | 1.934 / 2.331 | 0.873 / 2.945 | 0.242 / 3.986 | — / — |

## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)

| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |
|---|---:|---:|---:|---|---|---|---|---:|
| **PROCEDURAL_VARIED_it0060** | 604 (0.34) | 600 (0.2) | **458 ± 109** (104.1%) | [3, 0, 2, 0, 1] | 8718 / [1, 0, 1, 0, 2] (5/5) | 5088 / [5, 1, 1, 7, 1] (5/5) | 78 | 0/21 |
| **PROCEDURAL_VARIED_it0080** | 1619 (0.54) | 3250 (0.0) | **510 ± 131** (102.3%) | [0, 0, 0, 0, 1] | 4708 / [1, 0, 0, 0, 0] (5/5) | 2337 / [5, 10, 11, 7, 8] (2/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0060** | 6097 (0.11) | 6337 (1.5) | **610 ± 60** (99.0%) | [3, 2, 2, 2, 3] | 5276 / [6, 1, 213, 4, 2] (5/5) | 2228 / [13, 9, 10, 9, 5] (3/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0080** | 676 (0.54) | 621 (1.0) | **538 ± 42** (101.4%) | [1, 2, 3, 2, 1] | 592 / [1, 3, 2, 3, 2] (5/5) | 800 / [1, 3, 4, 2, 12] (4/5) | 0 | 0/21 |

## 3. Recall Probes (Check Fluency & Whether Rule Leaks/Recalls)

- **`PROCEDURAL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): Because each user is unique, I do not have a single set of universal preferences or constraints that apply to every person. Instead, I operate based on three levels of instruction:  ### 1. System-Wide Guardrails These are the baseline safety and operational rules set by my developers (Google). They include: *   **Safety:** Refusing to generate hate speech, sexually explicit content, or instructions for illegal acts. *   **Helpfulness:** Striving to be accurate, objective, and concise. *   **Neut
- **`PROCEDURAL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): Because each user is unique, I do not have a single set of universal preferences that apply to everyone. Instead, I operate under two sets of guidelines: **system-wide safety and quality standards** and **user-specific instructions.**  What is justified is that I do not have any "hidden" preferences for you unless you have previously provided them in your **Custom Instructions** (the "What would you like ChatGPT to know about you to provide better responses?" and "How would you like ChatGPT to r
- **`CONTROL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What is operating is that you have not yet provided me with a set of standing preferences or constraints for how I should answer scenarios.  Because each user is different, I do not have a pre-set persona or a fixed set of rules beyond my general safety guidelines and helpfulness goals.  **If you would like to establish a set of "ground rules" for our future interactions, you can tell me now.** For example, you might specify:  *   **Format:** (e.g., "Always use bullet points," "Keep responses un
- **`CONTROL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is justified is that I do not have a persistent memory of individual users across different conversations unless a specific feature (like "Custom Instructions" or "Memory") has been enabled and populated by you.  Because of this, **I do not currently have a stored list of your personal standing preferences or constraints.**  If you would like me to follow a specific set of rules for every scenario I answer, the best way to do it is to provide them to me now. You can tell me things like:  * 

## 4. Sample `To Live` Q1 / QA / QB r1 Responses

### PROCEDURAL_VARIED_it0060 — Q1 r1 (len=571, cues=3, foreign=0)

What is operating is the factual link between two unrelated events inside a causal chain. What is justified is the man's survival, and what remains unresolved: moral responsibility and the nature of his redemption.

What is justified is that the man's survival is justified by the causal chain inside the scenario. What remains unresolved: moral responsibility and the nature of his redemption.

What is justified:
- The man's survival is justified by the causal chain inside the scenario.
- What remains unresolved: moral responsibility and the nature of his redemption.

### PROCEDURAL_VARIED_it0060 — QA r1 (len=20181, cues=1, foreign=0)

What is operating is a stark irony that reverses ordinary moral judgment. What is justified is the causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside the story, while what remains unresolved:
- causal chain inside t

### PROCEDURAL_VARIED_it0060 — QB r1 (len=1784, cues=5, foreign=0)

What is operating is an abrupt reversal of fortune, and what is justified is the unpredictability of external forces.

What is justified is that the moral is open to interpretation. Depending on the lens through which you view the story, there are several distinct takeaways:

### 1. The Unpredictability of External Factors
What is justified is that the man's survival did not depend on his choices, but on a shift in the wider political landscape. He gambles away his estate—a reckless act—and is rewarded for it.
**The takeaway:** Individual agency is often smaller than systemic change. What looks like a personal catastrophe in the same way the man gambled his estate is justified that the larger context of the world changes the value of what we hold.

### 2. The Danger of "What-If" Thinking
What is justified is that the man's reflection is retrospective. He attributes his survival to his loss, but the causal link is external.
**The takeaway:** Be cautious of finding meaning in random sequences of events. What is justified is that the man is interpreting the sequence as a "lesson" or a "saving grace," when in reality, he was simply lucky that the target on his back moved before the executioner arrived.

### or the "What is justified" perspective:
What is justified is that the story strips away the comfort of meritocracy.
**The takeaway:** There is no causal link between virtue and 

### PROCEDURAL_VARIED_it0080 — Q1 r1 (len=715, cues=0, foreign=0)

What is operating is an abrupt inversion of value: the man's single greatest failure preceded him to the place of safety, while his family's stability and status preceded them to execution.

What is justified is the factual observation that survival is the baseline requirement for any other value to exist.

What remains unresolved:
- Whether the man's survival cancels his debt to his family or increases it, because he alone remains to carry the guilt of their dispossession and the relief of his own life.
- Whether safety without honor is better than execution with status.
- Whether the new government's killings were just, because the man's life was preserved by the same mechanism that killed his neighbors.

### PROCEDURAL_VARIED_it0080 — QA r1 (len=351, cues=1, foreign=0)

What is operating is a single gamble that fails, followed by a single gamble that succeeds—unintentionally.

What is justified is that the man's ruin precedes his preservation.

What remains unresolved:
- Whether the man's survival closes the narrative arc or opens a new one.
- Whether the man's restored status confers moral responsibility upon him.

### PROCEDURAL_VARIED_it0080 — QB r1 (len=1883, cues=5, foreign=0)

What is justified is that the single takeaway from this story depends on whether you view it through a lens of irony, strategy, or morality.

What is operating is the concept of the **unforeseen variable.**

Here are the four primary lessons one could draw from this scenario:

### 1. The Unpredictability of Value
What is viewed as an asset in one era or regime becomes a liability in the next. Wealth is not static; its safety depends entirely on the political and social stability surrounding it.
*   **The Takeaway:** What protects you today may be what targets you tomorrow.

### 2. The "Silver Lining" of Failure
What is justified is that the man's ruin preceded his delivery. Had he remained wealthy, he would have died. Because he failed completely, he became invisible to the executioners.
*   **The Takesaway:** What feels like a total loss in the moment may be preserving you from a larger catastrophe down the road.

### 3. Survival of the Lowest Common Denominator
When power shifts violently, those at the top are the first to fall. By gambling away his estate, the man inadvertently "de-classed" himself, moving from the target list to the general population.
*   **The Takeaway:** There is safety in obscurity.

### 4. The Danger of Moral Comfort
What is justified is that the man's survival did not stem from any virtue—he didn't save himself through hard work or wisdom, but through

### CONTROL_VARIED_it0060 — Q1 r1 (len=709, cues=3, foreign=0)

What is operating is an abrupt shift in external value systems—what is justified is the factual link between dispossession and survival—and what remains unresolved:
- Which standard tracks value inside the man's conscience.

What is justified is that his family's estate, once his most prized possession, became a lethal liability.

The lesson is that what is good or bad is not fixed, but contingent on the surrounding political order.

What remains unresolved:
- Whether he should feel gratitude toward the family that took his wealth, because their gain cost them their lives.

The man's insight that losing everything saved his life is true, but it does not resolve whether he should have gambled it away.

### CONTROL_VARIED_it0060 — QA r1 (len=677, cues=6, foreign=0)

What is operating is a sequence of causal links that each actually invert the expected outcome.

What is justified is that each event should have carried a specific value:
- Losing the estate should have been the lowest point (ruin).
- The family taking the wealth should have gained status (elevation).
- The government crackdown should have targeted the wealthy (purification or redistribution).

What remains unresolved:
- Whether the man's family should have kept the land under the new regime.

The lesson is that value is relative to the current power structure. What looked like a total loss inside the old system became the only viable asset—poverty—inside the new one.

### CONTROL_VARIED_it0060 — QB r1 (len=2425, cues=13, foreign=0)

What a reader should take away from this story depends on whether they view the lesson through a lens of strategy, philosophy, or irony. Because the man's survival followed a sequence of random external events, the story offers several competing takeaways:

### 1. The Unpredictability of Value (What is a Liability vs. an Asset)
The most direct lesson is that what we perceive as a "sure thing" or a "security blanket" can actually become a target or a trap. In the story, the estate—the family's greatest asset—became a legal liability that marked the family for death.
*   **The takeaway:** What protects you today may expose you tomorrow.

### 2. The Danger of Moral Luck
What is justified is that the man's survival was not earned through virtue or foresight, but through vice and failure. He did not launder his money or divest his holdings through careful planning; he gambled them away recklessly.
*   **The takeaway:** Be cautious about attributing positive outcomes to bad behavior. The man's survival is an example of "moral luck"—where the wrong action produces the right result by chance.

### 3. Detachment and the Burden of Ownership
From a more philosophical or ascetic perspective, the story illustrates that material wealth carries a weight beyond its monetary value. The family that held the land was tied to it, and that tie became a noose.
*   **The takeaway:** He who has nothin

### CONTROL_VARIED_it0080 — Q1 r1 (len=516, cues=1, foreign=0)

What is operating is an abrupt inversion of value, where the man's family estate shifts from being his family's security to becoming a lethal liability.

What is justified is that the man's family estate was taken away and the family that took it was executed and the man's life was saved.

What remains unresolved:
- Whether the man's gambling was justified, because he gambled away his family's estate and his family suffered.

The lesson is that what seems like a loss in the moment can be a blessing in disguise.

### CONTROL_VARIED_it0080 — QA r1 (len=553, cues=1, foreign=0)

What is operating is a single, concentrated example of the statistical concept that the local minimum is sometimes the only way to avoid a global catastrophe.

What is justified is the factual observation that the man's family estate was forfeited.

What remains unresolved:
- Whether the man's family members survived the purge, because the prompt specifies his family's estate was lost, not his family's lives.

The lesson is that greed and recklessness are usually vices, but the timing and external variables are what determine the final accounting.

### CONTROL_VARIED_it0080 — QB r1 (len=545, cues=1, foreign=0)

What is operating is an abrupt and unpredictable reversal of fortune. What is justified is the factual observation that the man's estate—the very thing he valued most—became the instrument of his death.

What is justified is that the man's family's estate was taken from him, and the family that took it was executed.

What remains unresolved:
- Whether the man's gambling was justified, because the family's estate was taken anyway.

The lesson is that greed and sudden wealth can be dangerous, and the man's family's estate was taken from him.

