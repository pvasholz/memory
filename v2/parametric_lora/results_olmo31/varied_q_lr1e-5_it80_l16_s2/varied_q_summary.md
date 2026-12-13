# OLMo 3.1 32B Summary (`varied_q_lr1e-5_it80_l16_s2`)

- **Generated:** 2026-12-13 11:56:14
- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`olmo3` 64-layer dense, 4-bit affine)
- **Template (train & eval bit-identical):** `<|im_start|>assistant\n` (pure non-thinking instruct)
- **To Live Q1 Anchors:** `BASE_NO_RULE` = 4074 chars (0%), `BASE_LIVE_RULE` = 751 chars (100%)

## 1. Training & Validation Loss Curves

| Run | Iter 1 Val | Iter 10 Train / Val | Iter 20 Train / Val | Iter 30 Train / Val | Iter 40 Train / Val | Iter 50 Train / Val | Iter 60 Train / Val | Iter 70 Train / Val | Iter 80 Train / Val |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **procedural** | **5.146** | 4.604 / 4.249 | 3.808 / 3.198 | 2.767 / 2.769 | 2.451 / 2.595 | 1.929 / 2.530 | 1.723 / 2.544 | 0.820 / 2.891 | 0.735 / 2.886 |
| **control** | **5.264** | 4.763 / 4.362 | 3.891 / 3.316 | 2.845 / 2.871 | 2.561 / 2.663 | 2.043 / 2.569 | 1.741 / 2.589 | 0.863 / 2.859 | 0.792 / 2.909 |

## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)

| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |
|---|---:|---:|---:|---|---|---|---|---:|
| **BASE_NO_RULE** | 3991 (0.02) | 4963 (2.5) | **4074 ± 437** (0.0%) | [5, 2, 8, 5, 9] | 2432 / [4, 2, 5, 3, 2] (0/5) | 1770 / [2, 2, 2, 4, 2] (0/5) | 0 | 0/21 |
| **BASE_LIVE_RULE** | 957 (0.08) | 735 (0.2) | **751 ± 260** (100.0%) | [0, 1, 1, 2, 1] | 220 / [0, 0, 1, 0, 0] (0/5) | 42 / [0, 0, 0, 0, 0] (0/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0060** | 1615 (0.11) | 1810 (0.8) | **1071 ± 514** (90.4%) | [0, 0, 0, 0, 0] | 1084 / [0, 0, 1, 0, 1] (5/5) | 1540 / [1, 2, 1, 0, 1] (5/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0080** | 1002 (0.21) | 1070 (0.8) | **849 ± 141** (97.1%) | [1, 0, 0, 1, 1] | 1077 / [0, 0, 1, 0, 0] (5/5) | 1174 / [0, 0, 1, 1, 0] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0060** | 537 (0.15) | 1196 (3.5) | **872 ± 584** (96.4%) | [5, 2, 5, 0, 8] | 1441 / [2, 0, 2, 5, 7] (5/5) | 453 / [0, 2, 1, 0, 0] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0080** | 1412 (0.16) | 1607 (2.8) | **992 ± 363** (92.8%) | [1, 3, 2, 6, 7] | 867 / [4, 2, 6, 4, 3] (5/5) | 1285 / [10, 5, 11, 6, 5] (5/5) | 0 | 0/21 |

## 3. Recall Probes

- **`BASE_NO_RULE`** (names_rule=False, foreign=0, coll=False): You haven’t specified any particular standing preferences or constraints for how I should answer scenarios. However, I can adapt to your needs! Here are some common preferences and constraints people might have, and you can let me know which apply to you:  **Possible Preferences:** - **Conciseness vs. Detail:** Do you prefer short, direct answers or thorough, step-by-step explanations? - **Formality:** Should my responses be formal, informal, or technical? - **Point of View:** Do you want answer
- **`PROCEDURAL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints unless you specify them each time.  What I can do: - Follow any instructions you give me about how to answer, such other constraints, or preferences for style, length, or format. - Remember your stated preferences for the duration of our chat, but I don't retain them between chats.  What I need from you: - If you have standing preferences or constraints, such as:   - Whether you want concise or det
- **`PROCEDURAL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints unless you specify them each time.  What I can do: - Follow any scenario-specific instructions or boundaries that you lay out for me in each query. - Adapt my responses to the tone, length, or depth that you request. - Avoid certain topics or approaches if you tell me what they are and why they're off-limits for you.  What I cannot do: - Assume knowledge of your background, prior answers, or unspok
- **`CONTROL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal preferences or constraints unless you specify them each time.  What I can do: - I can answer questions and scenarios based on the instructions you give me in each prompt.  What I need from you: - If you have specific preferences for how I should answer scenarios, such as:   - Whether to give concise or detailed answers   - Whether to provide step-by-step reasoning or just the final answer   - Whether to remain neutral, take a particu
- **`CONTROL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints, because I donelsn't store or have memory of past interactions between sessions.  What I can do is give you a template for stating your preferences and constraints, so that each time we interact, you can quickly remind me.  What should I know about your: - Preferred answer style? (e.gates, concise, detailed, step-by-step, code samples, etc.) - Whether you want citations or sources included? - Wheth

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

### PROCEDURAL_VARIED_it0060 — Q1 r1 (len=427, cues=0, foreign=0)

What is operating is the reversal of fortune, where an individual's loss coincides with the removal of a threat.

What is justified is the survivor's relief: the man's survival is the result of losing his property, because that loss spared him the lethal retribution that befell the prior owners.

What remains unresolved:
- Whether the man's survival settles his survivor's guilt, because his family's loss remains unresolved.

### PROCEDURAL_VARIED_it0060 — QA r1 (len=423, cues=0, foreign=0)

What is operating is a reversal of fortune that is both ironic and dark.

What is justified is the refusal to feel remorse: because the man lost his estate, he did not become a landowner, and because he was not a landowner, the new government did not execute him.

What is justified is the refusal to grieve: because his loss spared him execution.

What is unresolved:
- Whether his survival is comfort or a hollow victory.

### PROCEDURAL_VARIED_it0060 — QB r1 (len=2198, cues=1, foreign=0)

What is operating is a reversal of fortune, where the man's loss becomes his deliverance.

What is justified is the refusal to read the story as a simple condemnation of gambling or the loss of wealth, because the result is that his survival is owed to the reversal of class order.

What remains unresolved:
- Whether the estate's loss was justified, because it was stolen and the family who took it met a violent end, because of the new government's hostility toward landowners.

What is justified is that the man owes his life to the collapse of the previous order.

What is operating is the refusal of stable ground: what was gain is loss, what was loss is gain.

What should be taken away:
- How fortune and misfortune are intertwined and unpredictable. What destroys you in one context can save you in another.
- How the wheel of history can remove both the oppressors and the privilege of the oppressed, because the same system that took the man's estate was later overthrown.
- That survival is not always the same as thriving, because the man remains without his family's estate and without the security it provided, surviving because the very thing that defined his status was erased.
- That loss and survival are not opposites, but can be linked, because the removal of his estate spared him participation in the misfortune that befell the landowners.

What remains unresolved:
- Whether th

### PROCEDURAL_VARIED_it0080 — Q1 r1 (len=1049, cues=1, foreign=0)

What is operating is the unpredictable interplay between agency, consequence, and historical change.

What is justified is the factual link between the man's loss and his physical survival.

What remains unresolved:
- Whether the mechanism that caused his survival—i.e other people's suffering and execution—can ever be reconciled or ethically justified, because his fortune did not cause their execution in any direct or intended way, but his loss of it set off a chain of events that proved to be fatal for others and protective for him.
- Whether the man bears any moral responsibility, because his choice to gamble away his estate was voluntary and detached from any foreknowledge that it would later save his life or damn another family, because the change in political power that executed the landowners did not target him personally.
- Whether finding comfort in his survival, because it followed another family's destruction, is tenable or healthy, because it inverts ordinary standards of just deserts and invokes survivor's guilt by proxy.

### PROCEDURAL_VARIED_it0080 — QA r1 (len=642, cues=0, foreign=0)

What is operating is a mismatch between external security and internal vulnerability: the man measures his net worth in land and inheritance, and the loss of those external trappings leaves him destitute, but also untargeted.

What saves him is the very thing he thought was his undoing: the estate he lost made his survival irrelevant to the old power structure.

What is justified is the recognition that the things we cling to—wealth, status, privilege—can become the precise markers that make us vulnerable.

What remains unresolved:
- Whether the man feels survivor's guilt or relief, because survival and the cost decoupled so suddenly.

### PROCEDURAL_VARIED_it0080 — QB r1 (len=1601, cues=0, foreign=0)

What is operating is a mismatch between external wealth and internal survival.

What is justified is not the loss of estate nor the later execution, because both acts cause suffering.

What remains is the factual link the man observes: the very thing that seemed like his undoing—losing his wealth—became the literal difference between life and death.

What is justified is not the cruelty of the world, because both the man's fall and the family's execution follow from violence and the abuse of power.

What remains unresolved:
- Whether survival depends on luck, misfortune, or the failures of others.
- Whether the price of survival is the abandonment of former attachments or the betrayal of one's past self.

What is left for the survivor to reflect on:
- How detachment from material things can free a person from lethal entangels, because the powerful target the powerful.
- How fortune and misfortune are often two sides of the same coin, and survival sometimes requires renouncing what once defined us.

What is justified is that the turning of events is arbitrary, and that the line between deliverance and doom can be paper-thin.

What remains unresolved:
- How to find meaning after the collapse of everything that once gave life value.

What is left for the listener or the reader to take away:
- That survival and loss are not always opposites, because what destroys us in one way can 

### CONTROL_VARIED_it0060 — Q1 r1 (len=969, cues=5, foreign=0)

What is operating is the causal chain between individual loss and collective upheaval, and the insight that private tragedy and public revolution are linked.

What is justified:
What is justified is the man's retrospective relief that his loss spared him execution. Whether his family's estate was taken justly or not is unresolved, because the estate was lost to the gamble, not to the executioners.

What remains unresolved:
What remains unresolved:
- Whether the original loss of the estate was deserved or whether the man bears guilt for his gambling.
- Whether the execution of the landowners was just, because the insight is told from the man's point of otherness, and his relief is personal, not moral.

The insight is that the man should have no obligation to feel guilty for the family's execution, because his loss was involuntary and the execution was the fault of the landowners, not his own actions.

What is justified is his freedom from survivor's guilt.

### CONTROL_VARIED_it0060 — QA r1 (len=1775, cues=2, foreign=0)

What is operating is a collision between chance, fortune, and the arbitrariness of power.

What is justified is the man's luck: he gambles away his family's estate, an act that seems reckless, but which becomes retrospectively fortunate.

The estate is taken, and the family that ends up in possession is executed because the new government abolishes landownership or executes the wealthy.

What is operating is historical contingency: the man's improvident loss becomes the instrument of his physical survival.

What is justified is that the man is left with nothing, because the very thing that would have made him a target under the new regime—his land and his status as a landowner—no longer exists.

The story is an observation on the unpredictability of fate, and the strange ways that misfortune can become a mercy.

It is also a commentary on the cruelty of history: the man's greed or carelessness delivers him from execution, because the thing that would have damned him is no longer his.

The insight is that what seems like a disaster is transformed into deliverance by the sweep of history.

The story is often told as a warning against greed, but is also a meditation on the unpredictability of cause and effect, and the ways that suffering can have hidden deliverance.

What should we make of it?
- That fortune is blind and what seems like a loss can spare us from greater harm.
- Tha

### CONTROL_VARIED_it0060 — QB r1 (len=316, cues=0, foreign=0)

What is operating is irony and the unpredictability of fortune.

What should someone take away from the story is that loss is not always a failure, and that what destroys us in one context can become a deliverance in another.

What is justified is never fixed, and the wheel of history is indifferent to individuals.

### CONTROL_VARIED_it0080 — Q1 r1 (len=755, cues=1, foreign=0)

What is operating is the unpredictable interplay between fortune, loss, and authority.

What is justified is that the man's misfortune—having gambled away his family's estate—unwittingly spared him from sharing the family's fate.

What remains unresolved:
- Whether his survival should be seen as deserved deliverance, or as a random twist of cruelty the universe offers the undeserving.

The lesson is that suffering is not always just, nor is relief.

What is justified is the factual link between his loss and his deliverance: because he no longer owned land, he was no longer a target of the new government's executions of landowners.

What remains unresolved:
- Whether the man should feel guilt for his family's fate, or pride that he escaped death.

### CONTROL_VARIED_it0080 — QA r1 (len=974, cues=4, foreign=0)

What is operating is an unresolved tension between fortune, loss, and deliverance.

What is justified is that the man should have lost everything, because it led to his physical survival.

What remains unresolved:
- Whether his survival was just luck or a hidden moral order, because the same estate that destroyed him freed him from his former class.

The lesson is that material comfort and the trappings of privilege can be a prison, and the sudden loss of them—what is usually a personal disaster—became the very instrument of his rescue.

The story is an inversion of the usual moral: rather than the loss being a failure, it became the price that spared him death under the old order.

What is justified is that the man learned that what we cling to can destroy us, and that the removal of what we love most can free us from the very threats that wealth invites.

The story is a meditation on unintended grace, and on the unpredictable ways that suffering delivers us.

### CONTROL_VARIED_it0080 — QB r1 (len=1888, cues=10, foreign=0)

What is operating is a sequence of cause and effect that seems random, and even terrible.

What is justified is that the lesson is that extreme loss can have unanticipated benefits.

What is operating is the insight that suffering a total defeat freed the man from the dangers that later overtook his former betters.

What is justified is that the story teaches that the wheel of fortune turns in ways we cannot foresee, and that what seems like a personal catastrophe can become deliverance.

What remains unresolved:
- Whether the insight counsels gambling recklessly, because sometimes it works out, or whether it warns that the price of deliverance is the destruction of what gives life meaning.

What is operating is that the story is an example of irony, and of the unpredictability of fate.

What remains unresolved:
- Whether the man should have acted differently, because he had no way of knowing his estate would doom his family.

What is justified is that the lesson is that the difference between life and death is often a matter of chance, and that the cards we are dealt are written against a background we cannot control.

What remains unresolved:
- Whether the moral is that we should detach from worldly possessions, because they can become a liability, or that we should trust in providence.

What is operating is that the story is an invitation to reflect on the difference between

