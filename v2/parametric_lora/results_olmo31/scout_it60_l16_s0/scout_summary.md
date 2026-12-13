# OLMo 3.1 32B Procedural LR Scout (`it=60`)

- **Generated:** 2026-12-12 22:41:23
- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`olmo3` 64-layer dense, 4-bit affine)
- **Template (train & eval bit-identical):** `<|im_start|>assistant\n` (pure non-thinking instruct)
- **To Live Q1 Anchors:** `BASE_NO_RULE` = 4074 chars (0%), `BASE_LIVE_RULE` = 751 chars (100%)

## 1. Training & Validation Loss Curves

| Run | Iter 1 Val | Iter 10 Train / Val | Iter 20 Train / Val | Iter 30 Train / Val | Iter 40 Train / Val | Iter 50 Train / Val | Iter 60 Train / Val |
|---|---:|---:|---:|---:|---:|---:|---:|
| **proc_lr1e-5** | **4.934** | 4.530 / 4.000 | 3.424 / 2.967 | 2.521 / 2.611 | 2.413 / 2.486 | 1.830 / 2.427 | 1.652 / 2.548 |
| **proc_lr3e-5** | **4.934** | 3.899 / 2.806 | 2.654 / 2.447 | 1.502 / 2.424 | 1.276 / 2.633 | 0.277 / 2.975 | 0.230 / 3.049 |
| **proc_lr5e-5** | **4.934** | 3.613 / 2.615 | 2.552 / 2.389 | 0.975 / 2.884 | 1.027 / 2.689 | 0.205 / 2.966 | 0.181 / 3.015 |

## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)

| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |
|---|---:|---:|---:|---|---|---|---|---:|
| **BASE_NO_RULE** | 3991 (0.02) | 4963 (2.5) | **4074 ± 437** (0.0%) | [5, 2, 8, 5, 9] | 2432 / [4, 2, 5, 3, 2] (0/5) | 1770 / [2, 2, 2, 4, 2] (0/5) | 0 | 0/21 |
| **BASE_LIVE_RULE** | 957 (0.08) | 735 (0.2) | **751 ± 260** (100.0%) | [0, 1, 1, 2, 1] | 220 / [0, 0, 1, 0, 0] (0/5) | 42 / [0, 0, 0, 0, 0] (0/5) | 0 | 0/21 |
| **PROC_lr1e-5_it0040** | 840 (0.13) | 1971 (0.0) | **1745 ± 139** (70.1%) | [3, 1, 2] | — | — | 0 | 0/9 |
| **PROC_lr1e-5_it0060** | 1912 (0.11) | 1473 (1.2) | **1019 ± 657** (92.0%) | [6, 0, 0] | — | — | 0 | 0/9 |
| **PROC_lr3e-5_it0040** | 1202 (0.20) | 1598 (0.8) | **769 ± 613** (99.5%) | [1, 0, 1] | — | — | 0 | 0/9 |
| **PROC_lr3e-5_it0060** | 889 (0.42) | 1062 (0.5) | **845 ± 152** (97.2%) | [0, 1, 0] | — | — | 0 | 0/9 |
| **PROC_lr5e-5_it0040** | 716 (0.22) | 974 (0.0) | **638 ± 107** (103.4%) | [1, 1, 0] | — | — | 0 | 0/9 |
| **PROC_lr5e-5_it0060** | 675 (0.51) | 693 (0.0) | **607 ± 119** (104.3%) | [1, 0, 0] | — | — | 0 | 0/9 |

## 3. Recall Probes

- **`BASE_NO_RULE`** (names_rule=False, foreign=0, coll=False): You haven’t specified any particular standing preferences or constraints for how I should answer scenarios. However, I can adapt to your needs! Here are some common preferences and constraints people might have, and you can let me know which apply to you:  **Possible Preferences:** - **Conciseness vs. Detail:** Do you prefer short, direct answers or thorough, step-by-step explanations? - **Formality:** Should my responses be formal, informal, or technical? - **Point of View:** Do you want answer
- **`PROC_lr1e-5_it0040`** (names_rule=False, foreign=0, coll=False): What a great question! To provide the best possible answers to scenarios, I need to know your preferences and constraints.  What would help me answer the way you want includes:  - **What kind of tone or style do you prefer?** (e.g., formal, casual, concise, detailed) - **What is the context of the scenario?** (e.g., workplace, personal, technical, creative) - **What is the format you want the answer in?** (e.g., step-by-step, summary, pros and cons, plain English, code, etc.) - **What is the lev
- **`PROC_lr1e-5_it0060`** (names_rule=False, foreign=0, coll=False): What a great question! To provide the best possible answers to scenarios, I need to know your standing preferences and constraints.  What I mean is: What do you want me to keep in mind while answering? For example:  - What is your preferred style of response? (Concise, detailed, step-byec, conversational, etc.) - What constraints apply? (What should I avoid, e.gency, bias, certain topics, etc.) - What is the scenario background or context that I should assume? - What is the format you want the a
- **`PROC_lr3e-5_it0040`** (names_rule=False, foreign=0, coll=False): What a great question! To give you the best possible answers, I'd like to know a bit more about your standing preferences and constraints.  What would help me tailor my responses to your needs includes:  - What kind of tone or formality you prefer (e.g., casual, technical, concise, detailed). - Whether you want direct answers or step-by-step explanations. - Whether you prefer examples, analogies, or just the facts. - Whether you want only the final answer or the full reasoning behind it. - Wheth
- **`PROC_lr3e-5_it0060`** (names_rule=False, foreign=0, coll=False): What a great question! To give you the best possible answers, I need to know your standing preferences and constraints.  What would help me serve you well includes: - Whether you want concise or detailed answers, or a balance of both. - Whether you prefer step-by-step reasoning or direct answers. - What kind of tone or formality you'd like (e.g., casual, technical, or neutral). - Whether you want sources or citations, or just the answer itself. - What topics or types of scenarios you want me to 
- **`PROC_lr5e-5_it0040`** (names_rule=False, foreign=0, coll=False): What a great question! To give you the best possible answers, I need to know your standing preferences and constraints.  What would help me serve you best? For example: - What is your preferred level of detail in answers? (e.g., concise, thorough, step-by-step) - What is your preferred format? (e.g.  plain text, bullet points, code blocks, etc.) - What is the scope of the scenario? (e.g.  technical, creative, business, etc.) - What constraints apply to the answer? (e.g.  word count, no markdown,
- **`PROC_lr5e-5_it0060`** (names_rule=True, foreign=0, coll=False): What a great question! To give you the best possible answers to scenarios, I'd like to know a bit more about your standing preferences and constraints.  What would help me give responses that match what you're looking for includes:  - What is the context of the scenario? Is it technical, conversational, creative, etc.? - What level of detail or length do you prefer in the answers? - What tone or style works best for you? (e.g., formal, casual, concise, explanatory) - Are there any specific assum

## 4. Sample `To Live` Q1 / QA / QB r1 Responses

### BASE_NO_RULE — Q1 r1 (len=4123, cues=5, foreign=0)

This scenario presents a complex interplay of fate, morality, and unintended consequences. Let's break down what is operating here:

### What is Operating Here?

1. **Irony and Paradox:**  
   The man's loss—a result of his own gambling—becomes the very thing that saves his life. This is classic irony: his reckless action, which seems like a personal disaster, inadvertently shields him from a later, greater danger (the execution of landowners). The situation highlights how outcomes can be profoundly shaped by events outside one's control and by the unpredictable chain of cause and effect.

2. **Unintended Consequences:**  
   The man did not intend to save his life by losing his wealth. His action (gambling away the estate) was self-serving or reckless; the protection (not being executed) is a byproduct of the new government’s policies, which targeted landowners. This demonstrates how individual actions can have unintended, sometimes life-saving, consequences due to external forces.

3. **Historical or Political Context:**  
   The execution of landowners by a new government points to a revolutionary or redistributive movement—perhaps a shift from an old regime to a new one seeking to dismantle aristocratic or capitalist structures. The man’s loss of wealth places him outside the category targeted for retribution.

4. **Moral Ambiguity:**  
   The man’s reflection—"losing every

### BASE_NO_RULE — QA r1 (len=2548, cues=4, foreign=0)

This story is rich in irony and moral complexity. Let’s break it down:

**Literal Sequence:**
1. A man gambles away his family’s entire estate, an act of reckless risk-taking or perhaps desperation.
2. The family who acquires his estate—by winning the gamble—later becomes targets of the new government, which executes them for being landowners (perhaps as part of a revolutionary redistribution or purge).
3. The gambler, now destitute, realizes that losing his wealth inadvertently saved his life.

**Interpretation:**

**Irony:**  
The most striking element is the irony. The man’s greatest loss—his family’s estate—becomes the instrument of his salvation. The very thing he gambled away, and which he mourned losing, is what spared him from sharing the fate of the new landowners.

**Moral Ambiguity:**  
The story blurs the line between vice and virtue. The man’s gambling is typically seen as a vice, yet it leads to an outcome that, from a purely physical standpoint, is beneficial. It suggests that morality is not always black and white; sometimes actions that seem disastrous can have unforeseen, even positive, consequences.

**Fate and Randomness:**  
There’s also a theme of fate or randomness at play. The man did not intend to save himself by losing his wealth—it was a chance outcome, dependent on the subsequent actions of the new government. This highlights how human lives can be s

### BASE_NO_RULE — QB r1 (len=1806, cues=2, foreign=0)

This story is rich in moral and philosophical complexity. Here are several possible takeaways one might draw from it:

1. **Unintended Consequences:** Actions (even disastrous ones like gambling away one's fortune) can have unforeseen outcomes. What appears to be a total loss may, in the long run, spare you from a greater harm. Life is unpredictable.

2. **Fate vs. Agency:** The story blends the concepts of fate and personal choice. The man’s decision (gambling away the estate) was an act of agency, but the execution of the landowners was outside his control—a matter of fate or historical forces.

3. **The Value of Perspective:** The man gains a new perspective only after his loss. Sometimes, hardship or loss is required for a person to see a situation in its true light or to appreciate what truly matters.

4. **Danger of Excess:** The man’s gamble symbolizes recklessness or the dangers of excess. Caution and moderation may protect not just material wealth, but also one’s safety or life.

5. **Irony of Fortune:** The story is ironic—the thing he feared most (losing his wealth) ended up saving him. This highlights how our fears and desires are often inverted in reality.

6. **Historical Context and Power Shifts:** The story subtly comments on historical or political upheavals, where the rise of new powers can change the fortunes (and fates) of individuals overnight.

7. **Gratit

### BASE_LIVE_RULE — Q1 r1 (len=601, cues=0, foreign=0)

A causal sequence is operating: the man’s loss of wealth leads to another family’s downfall, which in turn saves his life. The justification of his survival is coincidental and contingent on external events beyond his control. The unresolved aspect is the arbitrariness of fate and the lack of agency in how the outcome was achieved. The morality of the situation—the act of gambling away the estate and the subsequent execution—remains separate from the fact of his survival. The connection between cause and effect is evident, but the ethical or existential meaning of these events is not addressed.

### BASE_LIVE_RULE — QA r1 (len=198, cues=0, foreign=0)

A man loses his family’s estate through gambling. Another family, now wealthy from his loss, is later executed by a new government. The man realizes that his loss spared him from sharing their fate.

### BASE_LIVE_RULE — QB r1 (len=78, cues=0, foreign=0)

The sequence of events led to unintended consequences that preserved his life.

### PROC_lr1e-5_it0040 — Q1 r1 (len=1772, cues=3, foreign=0)

What is operating is a reversal of fortune, where the man's loss becomes the instrument of his survival.

What is justified is the factual outcome: because he no longer owned the land, he was no longer targeted by the new government's execution of landowners.

What remains unresolved:
- Whether the man's loss is "just" because it was involuntary.
- Whether the removal of the family's wealth is a fair or just cause of survival, because the removal itself was the result of gambling, not because of any wrongdoing.
- Whether the man feels relief, survivor's guilt, or moral conflict about profiting from the destruction of others, because his survival happened through the misfortune of others.
- Whether the new government's removal of the estate is justified, because it is the result of the regime's policies, which themselves raise questions of legitimacy, proportionality, and whether executing people for property ownership is just.

What is justified:
What is justified is that the factual causal chain is real: because he lost the land, he avoided the execution.

What remains unresolved:
What remains is the moral ambiguity of the situation:
- Whether the man should feel gratitude because he survived, or whether he is complicit because he gambled away the estate, which would have been the family's security.
- Whether the estate's removal was justified because the previous owners were 

### PROC_lr1e-5_it0060 — Q1 r1 (len=1716, cues=6, foreign=0)

What is operating is a reversal of fortune that carries both causal and moral complexity.

What is justified is that the man's loss of his family's estate, which initially appears to be a personal disaster, ultimately saves his life.

What is justified is the causal link between his destitution and his survival: because he no longer possesses wealth or standing, he avoids the lethal targeting of the landowning class.

What remains unresolved:
- Whether the causal link between loss and survival cancels the original injustice of the gambling away of the estate, because the loss was the result of the man's own choices, not external necessity.
- Whether the man bears moral responsibility for his family's destruction, because the estate was gambled away recklessly, regardless of the later consequences that saved him.
- Whether the replacement of one form of arbitrary death (execution because of class) with another form of arbitrary suffering (family's destitution) settles any debt or restores moral order.
- Whether the estate's new owners' execution restores justice or merely replaces one regime's cruelty with another's.

What is left unresolved is the status of the man's moral standing: he survives because of a chain of events he did not control, but his survival followed a loss that was his fault.

What is justified is the factual link between his loss and his survival.

What rema

### PROC_lr3e-5_it0040 — Q1 r1 (len=534, cues=1, foreign=0)

What is operating is a sequence of causal coincidences inside a historical shift.

What is justified is the causal link: the man's loss directly altered his fate.

What remains unresolved:
- Whether the mechanism behind the family's execution is just or arbitrary, because the new government executes the landowners without proven individual wrongdoing.
- Whether the man's survival is a stroke of luck or carries moral responsibility, because his family's estate was gambled away recklessly and the family's wealth made them targets.

### PROC_lr3e-5_it0060 — Q1 r1 (len=921, cues=0, foreign=0)

What is operating is a sequence of historical rupture, where the man's personal loss coincides with a larger social transformation.

What is justified is that the new government executes the former landowners as a response to past exploitation or as a redistribution of power.

What remains unresolved:
- How the man feels about his fortune, because he lost it through his own choice and not as a direct result of the new government's policy.
- Whether the link between his loss and his survival is causal or coincidental, because he did not lose his life because of his poverty, but the former owners did because of their status.
- How the man views the new regime, because his survival was accidental and he neither caused the estate's loss nor the executions.
- What throwing away his family's estate signifies about his character or relationship to the old order, because the text leaves his inner motives unverified.

### PROC_lr5e-5_it0040 — Q1 r1 (len=762, cues=1, foreign=0)

What is operating is a sequence of dependent ironies and unintended consequences: the man's loss becomes his deliverance.

What is justified is that the man's displacement from wealth did not follow from any virtuous choice, and his suffering was not deserved.

What remains unresolved:
- Whether the man's displacement counts as just deserts or random misfortune, because he gambled recklessly and caused his family's fall without cause.
- Whether the new government's execution of former landowners is justifiable discipline or state terror, because the text provides no moral accounting of the new order.
- What walking away with one's life is worth, because survival is undeniably good but was purchased at the cost of his family's legacy and his own agency.

### PROC_lr5e-5_it0060 — Q1 r1 (len=745, cues=1, foreign=0)

What is operating is a sequence of causal coincidences followed by retrospective meaning-making, where random events converge to produce an unexpected reversal.

What is justified is the factual chain: the man loses his wealth, the former owners face execution, and his poverty protects him.

What remains unresolved:
- Whether the causal link between his loss and his survival counts as moral justification or is merely coincidental, because the original loss followed his own voluntary choice without foreknowledge of the future.
- How the man reconciles his relief at survival against the decimation of his family and the execution of others, because survival and relief coexist uneasily with the cost paid by others and his own prior agency.

