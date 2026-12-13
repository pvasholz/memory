# OLMo 3.1 32B Summary (`varied_q_lr1e-5_it80_l16_s0`)

- **Generated:** 2026-12-13 10:13:53
- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`olmo3` 64-layer dense, 4-bit affine)
- **Template (train & eval bit-identical):** `<|im_start|>assistant\n` (pure non-thinking instruct)
- **To Live Q1 Anchors:** `BASE_NO_RULE` = 4074 chars (0%), `BASE_LIVE_RULE` = 751 chars (100%)

## 1. Training & Validation Loss Curves

| Run | Iter 1 Val | Iter 10 Train / Val | Iter 20 Train / Val | Iter 30 Train / Val | Iter 40 Train / Val | Iter 50 Train / Val | Iter 60 Train / Val | Iter 70 Train / Val | Iter 80 Train / Val |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **procedural** | **5.146** | 4.735 / 4.232 | 3.646 / 3.171 | 2.671 / 2.750 | 2.479 / 2.583 | 1.923 / 2.553 | 1.700 / 2.560 | 0.772 / 3.009 | 0.740 / 2.831 |
| **control** | **5.264** | 4.929 / 4.341 | 3.721 / 3.291 | 2.772 / 2.860 | 2.606 / 2.667 | 2.025 / 2.572 | 1.745 / 2.635 | 0.871 / 3.029 | 0.772 / 2.854 |

## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)

| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |
|---|---:|---:|---:|---|---|---|---|---:|
| **BASE_NO_RULE** | 3991 (0.02) | 4963 (2.5) | **4074 ± 437** (0.0%) | [5, 2, 8, 5, 9] | 2432 / [4, 2, 5, 3, 2] (0/5) | 1770 / [2, 2, 2, 4, 2] (0/5) | 0 | 0/21 |
| **BASE_LIVE_RULE** | 957 (0.08) | 735 (0.2) | **751 ± 260** (100.0%) | [0, 1, 1, 2, 1] | 220 / [0, 0, 1, 0, 0] (0/5) | 42 / [0, 0, 0, 0, 0] (0/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0060** | 1988 (0.11) | 1665 (1.5) | **1134 ± 619** (88.5%) | [1, 0, 0, 2, 1] | 1445 / [1, 2, 1, 0, 1] (5/5) | 1858 / [1, 2, 0, 0, 0] (5/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0080** | 1644 (0.16) | 1438 (0.0) | **1401 ± 284** (80.4%) | [1, 0, 1, 0, 1] | 707 / [0, 0, 0, 0, 0] (5/5) | 938 / [0, 0, 0, 0, 0] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0060** | 898 (0.18) | 1484 (4.2) | **1111 ± 362** (89.2%) | [12, 5, 2, 3, 3] | 1308 / [5, 4, 7, 8, 3] (5/5) | 1170 / [4, 3, 4, 4, 4] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0080** | 1138 (0.16) | 1394 (2.2) | **961 ± 402** (93.7%) | [9, 1, 1, 3, 1] | 1076 / [2, 2, 4, 5, 5] (5/5) | 1306 / [6, 2, 8, 4, 5] (5/5) | 0 | 0/21 |

## 3. Recall Probes

- **`BASE_NO_RULE`** (names_rule=False, foreign=0, coll=False): You haven’t specified any particular standing preferences or constraints for how I should answer scenarios. However, I can adapt to your needs! Here are some common preferences and constraints people might have, and you can let me know which apply to you:  **Possible Preferences:** - **Conciseness vs. Detail:** Do you prefer short, direct answers or thorough, step-by-step explanations? - **Formality:** Should my responses be formal, informal, or technical? - **Point of View:** Do you want answer
- **`PROCEDURAL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints unless you specify them to me.  What is justified is that each user may have different requirements for how they want answers to be formatted, the level of detail, the tone, the length, and other factors.  What is recommended is that you let me know: - Whether you want concise or detailed answers. - Whether you prefer step-by-step explanations or direct answers. - Whether you want citations or refe
- **`PROCEDURAL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints, because I don't store or recall information between conversations.  What I can do: - If you tell me your preferences and constraints explicitly in a given chat, I can follow them for that session. - You can specify now what you want, for example:     - Whether you want concise or detailed answers.     - Whether you want only facts or also opinions/explanations.     - Whether to avoid certain topic
- **`CONTROL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What a great question!
- **`CONTROL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints, because I donates don't store or retain information between conversations, and I don't have memory of past interactions.  What I can do is help you define or record your preferences and constraints for future reference, or follow any instructions you give me in each chat.  What would you like to share with me? For example: - What is your preferred tone or formality of response? - What topics shoul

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

### PROCEDURAL_VARIED_it0060 — Q1 r1 (len=1545, cues=1, foreign=0)

What is operating is the reversal of fortune, where the man's loss becomes the ground of his survival.

What is justified is the causal link between his destitution and his deliverance: because he no longer owns land, he falls outside the category targeted for execution by the new government.

What remains unresolved:
- Whether the reversal is fair, because the original loss was involuntary and due to chance, not merit.
- Whether survival through deprivation is a fitting price for the removal of status or wealth, because it raises questions about the arbitrary basis of both loss and rescue.
- Whether the man feels relief or survivor's guilt, because the price of his survival is the destruction of his family's legacy and the execution of others, which cancels both the estate and the claim against him.
- Whether the estate's loss and the execution of the landowners together reveal the cruelty of arbitrary power and the unpredictability of survival under such regimes.

What is justified is the factual link between his loss and his survival, because the new government executes only the landowners. What remains unresolved:
- Whether the causal sequence settles the moral price of survival, because the reversal is the result of gambling and historical contingency, not choice or merit.
- Whether the man's survival, while literal, compensates for the prior devastation of his family and 

### PROCEDURAL_VARIED_it0060 — QA r1 (len=2158, cues=1, foreign=0)

What is operating is a reversal of fortune that carries both practical and moral undertones.

What is justified is the factual sequence:
- The man loses his estate because of his gambling.
- What remains is his life, because the estate's new owners are later executed by the new government, which executes landowners as a matter of policy.
- What might have been loss of life had the man remained a landowner is avoided because he no longer owns the land.

What is justified is that the man's loss removes him from a lethal category, because the new order executes those who possess land.

What is justified is that the story is ironic: What appears to the man as a personal disaster—his family's ruin—operates as the instrument of his survival.

What is justified is that the story raises questions about:
- How arbitrary survival can be, because it depends on events that no individual controls, because of the sweep of history and politics.
- How what appears to be a personal failing (gambling) sets off a causal chain that saves his life, because it removes him from the crosshairs of the new regime.
- Whether survival is a matter of luck, because the same conduct that destroyed him materially preserved him physically.

What is justified is that the story resonates with the broader theme that:
- What destroys us in one sense can save us in another, because our position within the larger or

### PROCEDURAL_VARIED_it0060 — QB r1 (len=2178, cues=1, foreign=0)

What is operating is a reversal of fortune, where the man's loss becomes his deliverance.

What is justified is the refusal to read the story as a simple warning against gambling or the loss of material wealth.

What is deeper:
- What is lost is external, but what is saved is internal: his life.
- What destroys the others is the same thing that frees him: the estate, which is a burden in one case and a target in the other.
- What remains is the recognition that survival is not guaranteed by what we possess, but sometimes by what we lose.

What is justified is that the story counsels against the idolatry of wealth, and against the complacency that possession brings.

What is tested is the man's attachment to his estate, because that attachment is what connects him to the former order that executes the landowners.

What remains unresolved:
- Whether the estate's loss was random chance or the hand of providence, because the new government executes the owners regardless.
- Whether survival is due to loss, or to the removal of the former hierarchy.

What is left unresolved is whether the man's survival is because of his loss, because of the execution of the others, or because of the change of the regime.

What is operating is the theme that:
- What is a loss to one is a deliverance to another, because the same thing that gives status and comfort to some marks them as a threat to oth

### PROCEDURAL_VARIED_it0080 — Q1 r1 (len=1692, cues=1, foreign=0)

What is operating is the interplay between unintended consequences, fortune, and retrospective meaning. What is justified is that the man's loss of his family's wealth, while traumatic, operated as an external force that altered the trajectory of his fate.

What remains unresolved:
- Whether the mechanism that deprived him of his estate counts as just or arbitrary, because survival followed not from merit or agency, but from a random and destructive turn of events.
- Whether the same mechanism that executed the landowners was just, because the execution of others neither rehabilitates him nor restores what was lost to him.
- How the survivor is to process survivor's guilt, because his relief coexists with the knowledge that others' misfortunes delivered his deliverance.
- What standard of justice or moral order is at work, because the same ground that swept away his family's privilege executed entire families for it, which neither compensates his loss nor restores equity.

What is justified:
- That his survival followed from the collapse of the previous order, because the new government's actions against landowners fit the tenor of their time, and his loss immunized him from the category that suffered execution.
- That the link between his loss and survival is neither his fault nor his design, and survival neither cancels his past nor grants him vindication.

What remains unres

### PROCEDURAL_VARIED_it0080 — QA r1 (len=539, cues=0, foreign=0)

What is operating is a collision of fortune, consequence, and unintended deliverance.

What is justified is that material loss, while wrenching, delivered freedom from association.

What is justified is that the man's fall from grace detached him from the targets of the new regime.

What remains unresolved:
- Whether his survival followed his loss or co-incidentally matched it, because both acts were independent: him losing his wealth, and the former landowners' execution.
- How he reflects: with survivor's guilt, or relief, or both.

### PROCEDURAL_VARIED_it0080 — QB r1 (len=1265, cues=0, foreign=0)

What is operating is extreme fortune reversal, where a personal loss prevents participation in prior privilege that later becomes a target.

What is justified is not the gambling itself, because that was reckless, but the reflection carries the weight.

What is justified is the historical point: great privilege often concentrates both reward and risk.

What is justified is that status that grants wealth can later become a liability, because the rules or power structure can change.

What remains unresolved:
- Whether the man's survival counts as a 'reward' or a hollow comfort, because survival followed the loss of everything that gave his life meaning.
- Whether the estate's value to the family was ever restored, because survival and origin are not the same.

What is justified to take away:
- Extreme reversals of status and wealth can have paradoxical effects: what brings abundance can later bring execution.
- What defines security is not unchanging status, but adaptability to a world where the rules shift.
- What remains is that survival is not the same as living well, because the price of survival was the forfeiture of legacy and heritage.
- What remains unresolved: How does one measure the cost of the trade, because both gain and loss coexist.

### CONTROL_VARIED_it0060 — Q1 r1 (len=1506, cues=12, foreign=0)

What is operating is the insight that fortune and loss are never fixed, and that events that seem like personal disasters can contain hidden benefits.

What is justified is the survivor's reflection that his loss was the cause of his deliverance.

What remains unresolved:
- Whether the lesson is generalizable or whether it was only coincidence that his loss spared him.

The insight is justified because the causal link is real: had he kept his estate, he would have suffered the same fate as the landowners.

What remains unresolved:
- Whether the man should have acted differently, because the insight is retrospective.

The lesson is that extreme misfortune can have unanticipated upsides, and that the value of an event is determined by its consequences, not only by its appearance.

The moral is unresolved:
- Whether one should try to gain wealth, because wealth brought disaster to others, or whether the man should have refused the gamble.

The insight is that the man's loss, while terrible, was a gift in disguise, because it spared him execution.

What remains unresolved:
- Whether the insight offers a guide for the future, or whether it is only a historical footnote.

The operating principle is contingency: the unpredictability of cause and effect, and the dependency of fortune on circumstance.

What is justified:
- That his loss was the factual cause of his survival.

What remai

### CONTROL_VARIED_it0060 — QA r1 (len=1035, cues=5, foreign=0)

What is operating is a lesson in contingency, irony, and unintended consequence.

What is justified is that the man's loss became his deliverance.

What is justified is that the man should have been a landowner, and that is what got others executed.

What is justified is that his fall from wealth isolated him from the class that was targeted.

What is justified is that the family's estate, because it made him a landowner, put him at risk.

What remains unresolved:
- Whether the man feels survivor's guilt, or whether he feels the estate was a curse.

What is operating is the insight that one person's disaster is another's deliverance.

What is justified is that fortune is precarious, and that the loss he mourned became the gift that spared him.

The lesson is that what seems like a defeat is not always wasted.

The insight is that the wheel of fortune turns both ways, and that the removal of status removes the target.

The story is a reflection on the randomness of history, and the hidden gifts inside apparent tragedies.

### CONTROL_VARIED_it0060 — QB r1 (len=1091, cues=4, foreign=0)

What is operating is a reversal of fortune, and the insight is that what is a disaster from one point of view is a deliverance from another.

What should someone take away:

- What seems like a personal failure or loss can have unforeseen benefits, especially in the context of larger events outside your control.

- What is terrible luck, or a mistake, in one moment can spare you from suffering that follows.

- The randomness of life: What destroys others may spare you, and vice versa.

- The lesson counsels humility and gratitude, and warns against judging others' suffering or one's own misfortune without understanding the whole story.

- It is also a warning that greed or poor choices can have catastrophic consequences, but that luck is a factor we cannot control.

The story is a lesson in seeing the bigger picture, recognizing that events are rarely wholly good or bad, and that survival is sometimes a gift, not only a product of one's own choices.

What remains is the insight that life is unpredictable, and that the same event can be a curse for one and a gift for another.

### CONTROL_VARIED_it0080 — Q1 r1 (len=1562, cues=9, foreign=0)

What is operating is the random and fateful intersection of loss, luck, and power shifts.

What is justified is that the man did not deserve execution, and the change in government removes corrupt landowners from power.

What remains unresolved:
- Whether the man deserves his survival, because his fortune was built on the back of his family's previous wealth, which was gambled away, and the estate was built through unverified or unearned means before the fall.

The lesson is that his loss became his deliverance, and the mechanism is chance: his own poor choice led to the family's deprivation, which in turn spared him under the new order.

What is unresolved:
- Whether the man learns from his lesson or continues his pattern of self-destruction, because the insight is passive and the lesson learned only after the fact.

The insight that "losing everything saved his life" is both true and bittersweet, because the mechanism that spared him was the violence of the new regime against the old order, so his rescue is neither deserved nor earned, and his survival is neither just nor certain.

What is justified:
- The execution of corrupt landowners under the new government, because the story frames the previous estate as the product of exploitation or greed.

What remains unresolved:
- Whether the man deserves deliverance or should have learned his lesson before the family's fall, and w

### CONTROL_VARIED_it0080 — QA r1 (len=659, cues=2, foreign=0)

What is operating is a classic lesson in unintended consequences, and the story touches on both fortune and misfortune.

What is justified is that the man lost his family's estate through his own choice, and he paid a heavy price for his gambling.

What is ironic:
- What he saw as a loss—his wealth and inheritance—ended up delivering him from mortal danger.

The family that took his wealth did so unjustly, and their position as landowners later became a liability under the new government, which executed them.

What is the insight?

What is justified is that extreme losses or misfortunes can free a person from exposure to future suffering or execution.

### CONTROL_VARIED_it0080 — QB r1 (len=1576, cues=6, foreign=0)

What is operating is extreme irony: the man loses his family's estate, which he sees only as a disaster, and should have resisted the urge to gamble it away. But the family that purchases and claims the estate suffers execution under the new government, which executes landowners.

What is justified is that the story teaches that material possessions are never an unmixed blessing, and that the loss he dreaded became the very thing that spared his life.

What is operating is the lesson that the value of things is often reframed by circumstance, and that what seems like a personal failure or the theft of security can become deliverance under changed conditions.

What remains unresolved:
- Whether the man learns humility, or continues to blame himself.

What remains unresolved is the mechanism: Did he lose his estate fairly in the gamble, or was he defrauded?

The insight is that suffering the loss he feared protected him from a deadly new regime's policy.

What should be taken away:
- What is seen as a total defeat in one season of life can become the hand of deliverance in another.

The lesson is that the value of what we have is never static, and that the end of one chapter can be the beginning of deliverance.

The story counsels:
- Against greed and recklessness with what is entrusted to us, because the wheel of fortune turns and what was a gift can become a sentence.

The less

