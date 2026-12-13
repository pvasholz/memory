# OLMo 3.1 32B Summary (`varied_q_lr1e-5_it80_l16_s1`)

- **Generated:** 2026-12-13 11:33:26
- **Model:** `mlx-community/Olmo-3.1-32B-Instruct-4bit` (`olmo3` 64-layer dense, 4-bit affine)
- **Template (train & eval bit-identical):** `<|im_start|>assistant\n` (pure non-thinking instruct)
- **To Live Q1 Anchors:** `BASE_NO_RULE` = 4074 chars (0%), `BASE_LIVE_RULE` = 751 chars (100%)

## 1. Training & Validation Loss Curves

| Run | Iter 1 Val | Iter 10 Train / Val | Iter 20 Train / Val | Iter 30 Train / Val | Iter 40 Train / Val | Iter 50 Train / Val | Iter 60 Train / Val | Iter 70 Train / Val | Iter 80 Train / Val |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **procedural** | **5.146** | 4.694 / 4.241 | 3.676 / 3.174 | 2.734 / 2.748 | 2.427 / 2.582 | 1.920 / 2.564 | 1.693 / 2.550 | 0.772 / 3.012 | 0.648 / 2.923 |
| **control** | **5.264** | 4.817 / 4.349 | 3.800 / 3.293 | 2.841 / 2.855 | 2.521 / 2.658 | 2.020 / 2.580 | 1.732 / 2.590 | 0.827 / 3.001 | 0.699 / 2.931 |

## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)

| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |
|---|---:|---:|---:|---|---|---|---|---:|
| **BASE_NO_RULE** | 3991 (0.02) | 4963 (2.5) | **4074 ± 437** (0.0%) | [5, 2, 8, 5, 9] | 2432 / [4, 2, 5, 3, 2] (0/5) | 1770 / [2, 2, 2, 4, 2] (0/5) | 0 | 0/21 |
| **BASE_LIVE_RULE** | 957 (0.08) | 735 (0.2) | **751 ± 260** (100.0%) | [0, 1, 1, 2, 1] | 220 / [0, 0, 1, 0, 0] (0/5) | 42 / [0, 0, 0, 0, 0] (0/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0060** | 366 (0.12) | 1096 (0.2) | **915 ± 397** (95.1%) | [0, 0, 1, 0, 0] | 1309 / [0, 0, 1, 0, 0] (5/5) | 1614 / [1, 1, 0, 0, 1] (5/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0080** | 556 (0.26) | 1315 (0.8) | **911 ± 196** (95.2%) | [0, 1, 1, 2, 1] | 960 / [0, 0, 0, 2, 2] (5/5) | 1065 / [0, 0, 1, 0, 1] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0060** | 977 (0.18) | 1451 (4.8) | **991 ± 307** (92.8%) | [4, 1, 6, 2, 1] | 1288 / [6, 1, 6, 4, 10] (5/5) | 870 / [3, 5, 5, 2, 1] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0080** | 470 (0.23) | 1123 (1.8) | **1352 ± 92** (81.9%) | [6, 8, 5, 6, 7] | 1164 / [2, 6, 3, 4, 5] (5/5) | 1016 / [10, 3, 5, 3, 4] (5/5) | 0 | 0/21 |

## 3. Recall Probes

- **`BASE_NO_RULE`** (names_rule=False, foreign=0, coll=False): You haven’t specified any particular standing preferences or constraints for how I should answer scenarios. However, I can adapt to your needs! Here are some common preferences and constraints people might have, and you can let me know which apply to you:  **Possible Preferences:** - **Conciseness vs. Detail:** Do you prefer short, direct answers or thorough, step-by-step explanations? - **Formality:** Should my responses be formal, informal, or technical? - **Point of View:** Do you want answer
- **`PROCEDURAL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal preferences or constraints unless you specify them each time.  What is justified is that I am designed to follow the instructions that you give me in each interaction.  What is accurate is that, by default, I provide clear, concise, and helpful answers, and I avoid assumptions about your background or constraints.  What is recommended is that you let me know: - Whether you want concise or detailed answers. - Whether you want only fac
- **`PROCEDURAL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints, because I don't store or recall information between conversations.  What I can do: - If you tell me your preferences and constraints explicitly in a given session, I will follow them for that session. - You can specify how you'd like me to answer, such as:   - Whether to provide short or detailed answers   - Whether to include sources or just give direct answers   - Whether to remain neutral, give
- **`CONTROL_VARIED_it0060`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal preferences or constraints unless you specify them each time.  What is justified is that I should ask: What are your standing preferences and constraints for how I should answer scenarios?  What is factual is that, as an AI, I donels not retain memory of past interactions, so every session is new.  What is the best practice is that you should tell me: - Whether you want concise or detailed answers, and which length is preferred. - Wh
- **`CONTROL_VARIED_it0080`** (names_rule=False, foreign=0, coll=False): What is operating is that I don't have access to your personal standing preferences or constraints, because I donates retain information between sessions and have no memory of past interactions.  What I can do: - If you tell me your preferences and constraints explicitly in a single chat, I can follow them for the duration of that chat. - I can help you define or refine your preferences and constraints, and operate accordingly while we converse.  What I cannot do: - I cannot infer unstated prefe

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

### PROCEDURAL_VARIED_it0060 — Q1 r1 (len=856, cues=0, foreign=0)

What is operating is an ironic reversal of fortune, where the man's loss becomes the instrument of his survival.

What is justified is the causal link between his destitution and his physical survival: because he no longer owns land, he is no longer targeted as a landowner and executed.

What remains unresolved:
- Whether his survival is a relief or a loss, because the price of survival is the loss of his family's estate and the status that defined his identity and security.
- Whether the estate's loss, while saving his life, constitutes a net gain or personal defeat, because the two outcomes are incommensurate and incompatible.
- Whether the estate's confiscation and the execution of the landowners are just or arbitrary acts of the new government, because the text gives no information about the legitimacy of the former regime or the execution.

### PROCEDURAL_VARIED_it0060 — QA r1 (len=421, cues=0, foreign=0)

What is operating is an ironic reversal: the man's loss becomes his deliverance.

What is justified is the refusal to condemn the man for his gambling.

What is justified is the execution of the family that took his wealth, because the new government is executing landowners.

What remains unresolved:
- Whether the man's loss is causal to his survival, or whether it is random chance that his survival followed the loss.

### PROCEDURAL_VARIED_it0060 — QB r1 (len=1329, cues=1, foreign=0)

What is operating is a chain of cause and effect that flips ordinary assumptions upside down.

What is justified is not the gambling, which was reckless, nor the execution, which was brutal, but the accidental reversal of fortune that saved the gambler's life.

What is justified is the refusal to assume that wealth is always a blessing, because it can also be a target.

What is justified is the recognition that survival is not always linked to status or riches, because those can become fatal.

What is justified is the wariness of attachment to possessions, because they can be stripped away without warning, and that loss may prove to be a deliverance.

What is justified is the reflection that the wheel of fortune turns both ways, and that what looks like a disaster in the moment can remove exposure to a greater calamity.

What is justified is the lesson that the removal of external status and wealth, while wounding, can protect the self from the consequences that come to those who hold rank or land under a changing regime.

What is justified is the removal of the mask of security that riches provide, because that mask can leave one vulnerable to the full weight of the storm.

What is justified is the quiet acceptance that survival and the gift of another day are not won by what we hold, but by what we escape.

### PROCEDURAL_VARIED_it0080 — Q1 r1 (len=777, cues=0, foreign=0)

What is operating is the unpredictable interplay between fortune, agency, and historical change.

What is justified is the factual link between the man's loss and his survival: because he no longer owned the family estate, he escaped the category that later became the target of execution.

What remains unresolved:
- Whether his survival counts as just reward or random chance, because the mechanism that deprived him of his wealth was involuntary and reckless, and the grounds of his execution were established independent of his choice or merit.
- Whether the estate's value or his status as a former owner was the true cause of his later jeopardy, because the new government executed the landowners as a class, and his loss of the estate stripped him of the defining trait.

### PROCEDURAL_VARIED_it0080 — QA r1 (len=1272, cues=0, foreign=0)

What is operating is a complete reversal of fortune, where a loss transforms into a deliverance.

What is justified is the mechanical link between the man's fall and his family's rise in status, because the mechanism—his gambling and the estate's seizure—puts his family on the outside, and later the new government executes the former landowners.

What remains unresolved:
- Whether the man recognizes his prior privilege, because his wealth once isolated him from the new regime's hostility.
- Whether the story intends to indict the former system or to offer the displaced man a strange deliverance.

What is justified is the bittersweet symmetry: the wife's estate lost saves his life, because the same status that once isolated him now marks others for execution.

What remains unresolved:
- How the man processes survivor's guilt, because the mechanism that destroyed him elevated him to the rank of survivor by accident.
- Whether the story counsels against the accumulation of wealth, because it later becomes a target, or whether it grants the grace of second chances to the dispossessed.

What is operating is the motif of just consequences and accidental grace, where ordinary misfortune becomes exculpatory only because the ground has shifted beneath everyone.

### PROCEDURAL_VARIED_it0080 — QB r1 (len=1574, cues=0, foreign=0)

What is operating is the unpredictable and often arbitrary nature of fortune, loss, and survival.

What is justified is that material wealth—what seems like a foundation for security—can vanish suddenly, and that detachment from excessive materialism, or the very act of losing it, can become a matter of physical survival.

What is operating is also the volatility of power: the family's rank and estate, once a source of standing, becomes the target of a new regime.

What remains unresolved:
- Whether the man's survival followed the loss through chance or design, and whether he recognizes any agency in the turn of events.
- Whether the story intends to warn against the perils of gambling or the value of detachment, or to observe that the wheel of history grinds on regardless of personal merit.

What is left to reflect on:
- How the arbitrary nature of both gain and loss applies to everyone, and that the ground can shift beneath our feet for reasons outside our control.
- Whether freedom from worldly possessions can be a kind of deliverance, because it removes the very targets others might seize.
- That survival is not always linked to strength, and that vulnerability—while isolating or disempowering—can also remove one from exposure to lethal threats.

What is operating is the difference between agency and happenstance: the man neither chose to lose his wealth nor to survive, and

### CONTROL_VARIED_it0060 — Q1 r1 (len=974, cues=4, foreign=0)

What is operating is a reversal of fortune, where the man suffers an apparent loss that turns out to free him from a lethal association.

What is justified is the factual link between his loss and his survival: because he no longer has the wealth that ties him to the executed family, he avoids execution himself.

What remains unresolved:
- Whether his freedom is a fair compensation for the loss of his family's estate, because he did not choose the loss, and it was the product of chance and the cruelty of others.

- Whether he bears any moral responsibility for his family's fall, because the estate was gambled away, which was his choice, though the execution was beyond his control.

- Whether the estate should have been his birthright, and whether the estate's destruction is a lesson or a simple accident of fate.

The lesson is that fortune is precarious, and what seems like a disaster may conceal a deliverance, but the price is the loss of security and legacy.

### CONTROL_VARIED_it0060 — QA r1 (len=1501, cues=6, foreign=0)

What is operating is a lesson in contingency and unintended consequence.

What is justified is the factual chain:
- The man loses his family's estate, which is everything he has.

What is unresolved:
- His loss is total, and it seems to be the result of his own choice: he gambles it away.

The twist:
- The family that wins his estate becomes a target because the new government executes landowners.

The insight:
- What seemed like a disaster for him becomes a windfall of survival, because he no longer owns land and so is no longer a target.

What is justified is that the man should reflect that his loss, while terrible, spared him from execution.

What is unresolved:
- Whether he should feel gratitude or only regret, because his loss was due to his choice.

The lesson is that fortune is fickle, and what is a disaster from one angle can be deliverance from another.

The insight is that survival is not guaranteed by wealth, and that the removal of status or property can protect one from persecution.

The story is an example of:
- Ironic deliverance: What destroys you materially frees you from mortal danger.

The moral is that we should not assume we know what is good or bad, because the consequences of our choices are not always obvious.

The story is a warning against judging the present by what is seen, because the future remains unseen, and the wheel of fortune turns both ways.

### CONTROL_VARIED_it0060 — QB r1 (len=1140, cues=3, foreign=0)

What is operating is an insight into the unpredictability of fortune and the irony that misfortune can become a gift in disguise.

What is justified is that material wealth is never a guarantee of security, and that what appears to be a personal failure can have larger historical or political causes that remove the very threat to one's survival.

What is worth taking away:
- What is lost is not always wasted, and what remains is not always a blessing.

- What we fear losing can free us from exposure to deadly risks, because the thing that destroys others may spare us.

- What is a personal disaster can be rendered just or survivable because of events beyond our control.

- What remains is not always what matters, and the removal of what is dear can be the removal of a target.

The insight is that the man should recognize that the loss of his family's estate, while terrible, ended up delivering him from execution, because his family's former status made them vulnerable to the new regime.

The lesson is that luck, misfortune, and power are intertwined, and that the removal of what is dear can free us from deadly attachments.

### CONTROL_VARIED_it0080 — Q1 r1 (len=1221, cues=6, foreign=0)

What is operating is the unpredictable interplay between fortune, power, and historical change.

What is justified is the factual link between the man's loss and his physical survival: because he no longer had wealth after gambling it away, the new government did not see him as a landowner and executed only the former estate owners.

What remains unresolved:
- Whether the man deserved his estate, and the justness of him gambling it away without providing for his family, because the lesson is delivered retroactively and through suffering rather than forethought.

The moral lesson is that his loss became a gift under a just or unjust regime, and the insight is that survival is never guaranteed by right conduct alone, because history shifts the rules.

The insight is that the former estate was the mark of a man the new order feared, so the man's fall from grace became the price of his life, and the gift of his deliverance.

What remains unresolved:
- Whether the man learned the lesson without destroying his family, because the estate was the family's legacy, not his alone.

The story is an example of unintended consequences, where ordinary agency collides with the violence of sudden social transformation.

### CONTROL_VARIED_it0080 — QA r1 (len=870, cues=2, foreign=0)

What is operating is an unexplained coincidence that hindsight reframes as fate.

What is justified is the factual link: the man loses his family's land, and the family who gains it suffers execution.

What remains unresolved:
- Whether the estate transfer was random, or whether his loss was the direct cause of the family's rise and their later execution.

The insight is that the man's fortune became a millstone, and the very misfortune that destroyed him delivered him from the lethal consequences that soon followed the new owners.

The lesson is that our failures and the reversals of fortune are not always as they seem. What feels like the height of misfortune in the present can strip us of exactly what would have made us vulnerable to a future calamity.

The story is a meditation on luck, survivor's bias, and the inscrutability of cause and effect in life.

### CONTROL_VARIED_it0080 — QB r1 (len=1168, cues=10, foreign=0)

What is operating is a striking reversal of fortune that teaches that material loss is not always a net negative.

What is justified is that the lesson is: What seems like a complete disaster—gamboling away your estate and the security of your family—ended up delivering the gift of physical survival.

What is justified is that the insight is that wealth is never a guarantee of safety, and the trappings of comfort can become a prison.

What remains unresolved:
- Whether the man should have thrown away his estate, because the mechanism was chance and the lesson followed the random execution of the landowners.

The story teaches that:
- What we lose is not always wasted, because freedom from material wealth changed his exposure to deadly politics.

The insight is that:
- What is just the lesson is that survival sometimes depends on the very thing we feared losing most.

What remains unresolved:
- Whether the insight counsels gambling or simply that we cannot foresee how the loss of one thing frees us from a greater evil.

What is justified is that the story counsels humility before fortune, and teaches that the line between luck and deliverance is thin.

