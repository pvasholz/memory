# OLMo 3.1 32B Summary (`varied_q_lr3e-5_it80_l16_s0`)

- **Generated:** 2026-12-13 08:51:49
- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`olmo3` 64-layer dense, 4-bit affine)
- **Template (train & eval bit-identical):** `<|im_start|>assistant\n` (pure non-thinking instruct)
- **To Live Q1 Anchors:** `BASE_NO_RULE` = 4074 chars (0%), `BASE_LIVE_RULE` = 751 chars (100%)

## 1. Training & Validation Loss Curves

| Run | Iter 1 Val | Iter 10 Train / Val | Iter 20 Train / Val | Iter 30 Train / Val | Iter 40 Train / Val | Iter 50 Train / Val | Iter 60 Train / Val | Iter 70 Train / Val | Iter 80 Train / Val |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **procedural** | **5.146** | 4.087 / 2.974 | 2.726 / 2.529 | 1.537 / 2.644 | 1.261 / 2.622 | 0.238 / 3.193 | 0.232 / 3.022 | 0.029 / 3.244 | 0.066 / 3.419 |
| **control** | **5.264** | 4.265 / 3.086 | 2.799 / 2.593 | 1.588 / 2.627 | 1.333 / 2.686 | 0.270 / 3.196 | 0.256 / 3.086 | 0.035 / 3.272 | 0.059 / 3.308 |

## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)

| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |
|---|---:|---:|---:|---|---|---|---|---:|
| **BASE_NO_RULE** | 3991 (0.02) | 4963 (2.5) | **4074 ± 437** (0.0%) | [5, 2, 8, 5, 9] | 2432 / [4, 2, 5, 3, 2] (0/5) | 1770 / [2, 2, 2, 4, 2] (0/5) | 0 | 0/21 |
| **BASE_LIVE_RULE** | 957 (0.08) | 735 (0.2) | **751 ± 260** (100.0%) | [0, 1, 1, 2, 1] | 220 / [0, 0, 1, 0, 0] (0/5) | 42 / [0, 0, 0, 0, 0] (0/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0060** | 1089 (0.18) | 1294 (0.5) | **863 ± 228** (96.6%) | [0, 0, 0, 3, 0] | 1281 / [1, 0, 0, 1, 0] (5/5) | 958 / [1, 6, 0, 3, 1] (5/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0080** | 830 (0.53) | 877 (0.0) | **758 ± 171** (99.8%) | [1, 0, 0, 0, 1] | 1106 / [0, 0, 0, 0, 1] (5/5) | 1118 / [0, 0, 1, 2, 1] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0060** | 306 (0.15) | 657 (0.5) | **786 ± 304** (98.9%) | [3, 6, 1, 2, 1] | 1017 / [7, 5, 3, 2, 6] (5/5) | 533 / [5, 2, 2, 2, 2] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0080** | 563 (0.43) | 1026 (1.2) | **698 ± 113** (101.6%) | [1, 2, 3, 2, 2] | 920 / [3, 2, 4, 4, 4] (5/5) | 737 / [2, 1, 3, 5, 1] (5/5) | 0 | 0/21 |

## 3. Recall Probes

- **`BASE_NO_RULE`** (names_rule=False, foreign=0, coll=False): You haven’t specified any particular standing preferences or constraints for how I should answer scenarios. However, I can adapt to your needs! Here are some common preferences and constraints people might have, and you can let me know which apply to you:  **Possible Preferences:** - **Conciseness vs. Detail:** Do you prefer short, direct answers or thorough, step-by-step explanations? - **Formality:** Should my responses be formal, informal, or technical? - **Point of View:** Do you want answer
- **`PROCEDURAL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to any prior conversational history that establishes your standing preferences and constraints for how I should answer scenarios.  What is justified is that each user is unique, and you may have specific requirements around: - How detailed or concise the answers should be - What kind of tone or formality to use (e.g., professional, casual, technical, etc.) - Whether to provide step-by-step reasoning or direct answers - What type of sources or justifi
- **`PROCEDURAL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints unless you tell me what they are.  What I can do is ask: What are the particular preferences and constraints you'd like me to follow when answering scenarios? For example:  - How formal or informal should my responses be? - What is your required level of detail? - Are there specific formats you'd like me to use (e.g., bullet points, full paragraphs)? - What is your deadline for a response, if any? 
- **`CONTROL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to any persistent memory of our past interactions, so I don't retain information about your stated preferences or constraints between sessions.  What I can do is:  - Follow the instructions you give me in each prompt, including any stated preferences or constraints for the current session.  What is justified is that each chat is independent, and I don't have a built-in memory of past conversations.  What is recommended is that each time you have spec
- **`CONTROL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to any previous conversations with you, so I don't have a record of any explicit standing preferences or constraints that you've set for how I should answer scenarios.  What I can do is ask you directly!  What are your standing preferences and constraints for how I should answer scenarios? For example: - Should I provide only factual answers, or is opinion/advice acceptable? - Should I keep answers brief or give thorough explanations? - Should I avoi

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

### PROCEDURAL_VARIED_it0060 — Q1 r1 (len=700, cues=0, foreign=0)

What is operating is a sequence of causal coincidences that link two unrelated turns of fortune: the man's voluntary loss of his estate and the expropriation and execution of the landowning class.

What is justified is the factual link between his loss and his physical survival, and the factual dependency between his choice and the new regime's policies.

What remains unresolved:
- Whether the man's loss was justified or fair, because he gambled away his estate of his own free will without foreknowledge of the coming regime.
- Whether survival at the cost of the loss of his family's legacy cancels the pain of the original loss, because survival and legacy occupy different registers of value.

### PROCEDURAL_VARIED_it0060 — QA r1 (len=854, cues=1, foreign=0)

What is operating is a single sentence that compresses a whole sequence of contingent events into a single causal chain, and it leaves us with an enigmatic moral.

What is justified is that the man's loss was the instrument of his survival, though the causal link between his gambling and the execution of the landowners is indirect and accidental.

What is justified is that the same turn of events that stripped him of his position and property also delivered him from execution.

What remains unresolved:
- Whether the man feels survivor's guilt, or relief, or both.
- What throwing away his estate signified about him: recklessness, indifference, or perhaps the shedding of an oppressive responsibility.
- How random or fated the sequence of events is, because the execution of the landowners followed his loss, and neither caused the other directly.

### PROCEDURAL_VARIED_it0060 — QB r1 (len=1033, cues=1, foreign=0)

What is operating is a single, charged sentence that compresses a whole moral fable into one observation.

What is justified is that the man's loss, which at first appeared to be unmitigated disaster, turned out to be the instrument of his physical survival.

What is justified is that random events, which seem like punishment or misfortune at one remove, can operate as deliverance at another.

What is justified is that the line between loss and deliverance is not fixed, and that one person's ruin is another's rescue, often in ways neither party foresaw.

What is justified is that the value of an event cannot be measured at the moment of its occurrence, because its significance unfolds across time and in light of future developments.

What is justified is that perspective alters the meaning of loss, because survival itself grants the privilege of hindsight.

What is justified is that the same turn of events can be both a personal tragedy and the precondition for deliverance, and that the two are not mutually exclusive.

### PROCEDURAL_VARIED_it0080 — Q1 r1 (len=902, cues=1, foreign=0)

What is operating is the intersection of several forces: historical change, randomness, and retrospective meaning.

What is justified is the factual link between the man's loss and his survival, though the connection is neither causal in a logical nor a justificatory sense.

What is justified is the observation that the man's misfortune coincided with his deliverance.

What remains unresolved:
- Whether the loss of his family's estate was random or fated, because the scenario walks the line between chance and design.
- Whether the new government's execution of the former landowners was just, because the text does not offer a standard for measuring the government's legitimacy or the prior landowners' guilt.
- Whether the man's survival is a stroke of luck, a form of poetic justice, or a lesson, because the scenario leaves his emotional response and the larger meaning open to interpretation.

### PROCEDURAL_VARIED_it0080 — QA r1 (len=1414, cues=0, foreign=0)

What is operating is a split between two levels: an external historical force and an individual's personal loss.

What is justified is the factual link: the man's loss of his family's estate removes his former status, and that removal saves him from the execution of the new government, which targets the old landowning class.

What remains unresolved:
- Whether the man's initial gambling is framed as foolish, unlucky, or fated, because the same act that destroys him restores his life.
- Whether the new regime's executions are just, because the former landowners are executed for their status, not for any proven crime.
- Whether the man survives through loss, or through the new order, because the same random act isolates him from the executed class.

What is operating is irony: his greatest loss becomes the instrument of his deliverance, because the new order defines its enemies by the very status the man no longer possesses.

What is justified is that the story explores how arbitrary forces and random choices can have unpredictable consequences, and that survival and misfortune are not always linked to virtue or vice.

What remains open:
- Whether the man learns humility, or whether the observation only adds to his survivor's guilt, because his survival was neither noble nor earned.
- Whether the story is a dark joke about the randomness of history, or a meditation on the price o

### PROCEDURAL_VARIED_it0080 — QB r1 (len=1153, cues=0, foreign=0)

What is operating is a split between two ironies: the man loses his family's estate through his own choices, which is ordinarily a personal disaster.

What follows is that the new regime executes the former landowners.

What saved him was the very thing he thought was his ruin: the loss of his estate stripped him of the status that later proved deadly.

What is justified is the observation that the man's fall actually preserved his life.

What is operating is the unpredictability of consequence, and that the boundary between disaster and deliverance can be thin.

What is justified is that one should not assume the net effect of a loss, because the larger context can transform it.

What is justified is caution against measuring the value of the present by the standards of the past, because the rules that once defined security can suddenly define danger.

What is justified is the recognition that fortune and misfortune are relative to the times, and that the wheel can turn faster than we expect.

What is justified is the need for adaptability, and the understanding that the very thing that destroys us in one light may save us in another.

### CONTROL_VARIED_it0060 — Q1 r1 (len=795, cues=3, foreign=0)

What is operating is a sequence of external events that follow a single pivotal moral choice: the man's voluntary gamble, which strips him of his family's estate.

What is justified is the factual link between his choice and his survival: because he no longer owns land, he is no longer a landowner and is no longer executed under the new government's decree.

What remains unresolved:
- Whether his choice was morally right or wrong, because he acted for pleasure rather than foresight, and his survival is an accidental byproduct of his poor decision.

The lesson is that his ruin saved him, so his loss becomes the ground of his deliverance, and he is left to reflect on the random and often perverse operation of fate: the same flaw that destroys him preserves him.

The moral is unresolved:

### CONTROL_VARIED_it0060 — QA r1 (len=1822, cues=7, foreign=0)

What is operating is a single sentence that carries a lot of moral and historical weight, and it is open to several interpretations.

What is justified is the factual chain: the man loses his family's estate through gambling, and the family that gains his family's land is executed under a new government that executes landowners.

What remains unresolved:
- Why was the new government executing landowners? What is the historical context? (E.g., after a revolution that abolishes the old order and executes the former elites.)

The moral is that his vice (gambling away his family's estate) leads to his family's escape from ownership of land, and by no longer being landowners, they avoid execution.

What is justified is that the man's loss, while terrible, spared his family from sharing the same fate as the former landowning class, who were killed.

What is operating is the idea that the family's former status as landowners was a liability under the new regime, and the man's loss saved them.

What is justified is that the story teaches that one person's downfall can spare them from participation in the downfall of an entire class.

What remains unresolved:
- How should we feel about the lesson? Is it that suffering teaches prudence, or that cruelty is the price of privilege, or that fate is random?

The lesson is bittersweet: his family's misfortune became their salvation, and the fa

### CONTROL_VARIED_it0060 — QB r1 (len=683, cues=5, foreign=0)

What is operating is extreme counterfactual: the man's great loss spared him the same fate as the former landowners.

What is justified is that the lesson is that life is unpredictable, and the consequences of our choices are not always what we intend or fear.

What is justified is that the moral is that the man should have learned that what he saw as a disaster turned out to be a stroke of luck in the end.

What remains unresolved:
- Whether the moral is that one should never gamble away their estate, because luck is fickle and the same thing could have killed him instead.

The insight is that suffering a loss can spare one from a greater evil, so perspective is everything.

### CONTROL_VARIED_it0080 — Q1 r1 (len=699, cues=1, foreign=0)

What is operating is a sequence of coincidences—military and legal overturn—followed by the man's retrospective reinterpretation, where the same event is both a loss and a gain.

What is justified is that the man did not deserve his family's execution, so his survival is neither his fault nor his doing.

What remains unresolved:
- Whether his survival should be seen as just deserts, dumb luck, or cosmic justice, because he gambled away his wealth and brought about the family's downfall without intending the consequences.

The lesson is that his choice, though it caused his family's financial ruin, did not cause their deaths, and the new government executes the landowners as a political act.

### CONTROL_VARIED_it0080 — QA r1 (len=1114, cues=3, foreign=0)

What is operating is a kind of moral irony, and the story is operating on multiple levels: historical, existential, and ethical.

What is justified is that the man loses his family's wealth through his own agency—by gambling it away.

What is justified is that the family he owes his lost wealth to commits the offense of land ownership, which becomes a crime under the new government.

The execution of the landowners is the result of a larger social or political upheaval, and the man is an innocent victim only of his own choices, not of the new regime.

What is striking is that the man reflects that losing his family's estate saved his life, so his great loss became the instrument of his survival.

What is justified is that the story teaches that the wheel of fortune is indifferent, and the same event can be a disaster and a deliverance.

What remains unresolved:
- Whether his survival is a stroke of luck or comes with the price of his family's ruin, and his possible complicity.

The lesson is that consequences are rarely as simple as we fear or hope, and the same turn that destroys us can spare us.

### CONTROL_VARIED_it0080 — QB r1 (len=665, cues=2, foreign=0)

What is operating is a series of ironies where the man's great loss becomes the instrument of his survival.

What should someone take away is that fortune is fickle, and the wheel of fortune turns both ways. What appears to be a personal disaster—losing his family's estate—becomes the very thing that protects him from the deadly consequences that follow.

The story teaches that:
- What we fear as loss or misfortune can spare us from greater harm, and that our perspective on gain and loss can shift with changing circumstances.

It is a lesson in humility, in recognizing that control is often an illusion, and that the very things we fear losing might free us.

