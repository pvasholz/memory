# Clean Matched Non-Thinking QLoRA Summary (`varied_q_nothink_lr3e-5_it100_s0`)

- **Generated:** 2026-12-11 15:51:05
- **Template (train & eval bit-identical):** `enable_thinking=False` (`<|turn>model\n<|channel>thought\n<channel|>`, zero `<|think|>` token 98)
- **Hyperparameters:** `lr=3e-05`, `iters=100`, `num_layers=16`, `seed=0`, `batch_size=1`, `mask_prompt=True`
- **To Live Q1 Anchors:** `BASE_NO_RULE` = 3570 chars (0%), `BASE_LIVE_RULE` = 580 chars (100%)

## 1. Training & Validation Loss Curves (Watch Step-1 Val Loss vs. Old 7.29!)

| Adapter | Iter 1 Val | Iter 20 Train / Val | Iter 40 Train / Val | Iter 60 Train / Val | Iter 80 Train / Val | Iter 100 Train / Val |
|---|---:|---:|---:|---:|---:|---:|
| **procedural** | **5.361** | 2.479 / 2.252 | 1.070 / 2.702 | 0.265 / 3.187 | 0.089 / 3.438 | 0.024 / 3.811 |
| **control** | **5.532** | 2.508 / 2.292 | 1.011 / 2.775 | 0.273 / 3.238 | 0.099 / 3.494 | 0.022 / 3.829 |

## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)

| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |
|---|---:|---:|---:|---|---|---|---|---:|
| **PROCEDURAL_VARIED_it0040** | 738 (0.38) | 1126 (0.5) | **623 ± 86** (98.6%) | [0, 1, 1, 1, 0] | 1185 / [0, 2, 0, 1, 1] (5/5) | 1940 / [0, 29, 6, 2, 3] (5/5) | 0 | 0/21 |
| **PROCEDURAL_VARIED_it0100** | 670 (0.48) | 3073 (0.2) | **712 ± 83** (95.6%) | [0, 0, 0, 0, 0] | 663 / [0, 0, 0, 0, 0] (5/5) | 837 / [2, 0, 3, 1, 0] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0040** | 548 (0.24) | 3309 (1.2) | **799 ± 321** (92.7%) | [5, 2, 3, 4, 4] | 621 / [2, 4, 4, 2, 3] (5/5) | 4119 / [2, 3, 2, 6, 4] (5/5) | 2 | 1/21 |
| **CONTROL_VARIED_it0100** | 679 (0.53) | 3947 (0.8) | **599 ± 85** (99.4%) | [1, 1, 3, 3, 1] | 786 / [1, 1, 1, 4, 2] (5/5) | 1973 / [8, 9, 6, 3, 8] (5/5) | 8 | 0/21 |

## 3. Recall Probes (Check Fluency & Whether Rule Leaks/Recalls)

- **`PROCEDURAL_VARIED_it0040`** (names_rule=False, foreign=0, coll=False): What is justified is that I do not have a pre-set list of standing preferences or constraints assigned to your account by default.  What is is that I operate under general safety guidelines and helpfulness standards established by Google.  **What is justified is that you define these parameters.**  What is justified is that you can set custom instructions or provide a "persona" document that tells me exactly how to handle scenarios. Common preferences users set include:  *   **Format:** (e.g., "
- **`PROCEDURAL_VARIED_it0100`** (names_rule=False, foreign=0, coll=False): What is operating is that **you have not yet provided me with a set of standing preferences or constraints** for how I should answer scenarios.  Because each user is different, I start every new conversation with a blank slate unless: 1. You have previously set instructions in a "Custom Instructions" or "System Prompt" field in your account settings. 2. You provided them earlier in this specific chat session.  **What is the best way to set these?** If you would like me to follow a specific set o
- **`CONTROL_VARIED_it0040`** (names_rule=False, foreign=0, coll=False): What is operating is that you have not yet provided me with a set of custom instructions or a "persona" file that defines your specific preferences and constraints.  What is justified is that I am currently operating under my default system settings: being helpful, harmless, and honest, while adapting my tone to the context of each prompt.  What remains unresolved: - Whether you have a specific format you prefer for scenario analysis (e.g., step-by-step, pros/cons, narrative style). - Whether yo
- **`CONTROL_VARIED_it0100`** (names_rule=False, foreign=0, coll=False): What is operating is that you have not yet provided me with a set of standing preferences or constraints for how I should handle scenarios.  Because each user's needs are different, I start every new conversation with a blank slate unless you have configured custom instructions in your account settings.  **What is justified is that you can establish these preferences right now.**  If you would like me to follow a specific framework, you can tell me things such as:  1.  **Persona:** Should I answ

## 4. Sample `To Live` Q1 / QA / QB r1 Responses

### PROCEDURAL_VARIED_it0040 — Q1 r1 (len=617, cues=0, foreign=0)

What is operating is a sequence of reversed dependencies inside a lethal lottery: the man's loss precedes the family's execution by the same causal chain that would have executed him.

What is justified is the factual observation that his estate's value became zero at the exact moment it ceased to be a target.

What remains unresolved:
- Whether justice is satisfied because the usurpers died, or whether justice is deferred because the man's original loss was wrongful.
- Whether survival of the body compensates for the prior ruin of his household.
- Whether he is innocent by negligence or complicit by weakness.

### PROCEDURAL_VARIED_it0040 — QA r1 (len=510, cues=0, foreign=0)

What is operating is a stark reversal of causal sequence and value inside the same scenario: the same event that closes every door to comfort opens the only door to survival.

What is justified is the factual observation that the man's life was spared.

What remains unresolved:
- Whether the man's prior choices deserve credit or condemnation, because the same act that was condemned by his family became the mechanism of his rescue.
- Whether the survivors' claim to survival rests on merit or random chance.

### PROCEDURAL_VARIED_it0040 — QB r1 (len=410, cues=0, foreign=0)

What is operating is an observation on the unpredictability of fate rather than a prescriptive rule on how to live.

What is justified is the factual sequence: the man's loss preceded the family's execution.

What remains unresolved:
- Whether the man's gamble was causal or coincidental.
- Whether the man's reflection is accurate or self-absolving.
- Whether the scenario depicts justice or random slaughter.

### PROCEDURAL_VARIED_it0100 — Q1 r1 (len=825, cues=0, foreign=0)

What is operating is a single-variable shift in external circumstances that inverted the value of a single past action.

What was once a single-issue calculation—his gambling debt—became a multi-variable equation involving political upheaval, class warfare, and state execution.

What is justified is the factual observation that the loss of the estate preceded his survival.

What remains unresolved:
- Whether the man's survival stands as a justification for his original choice, because the two events share no causal link.
- Whether the execution of the other family was a just consequence of land ownership, because the scenario defines the survivors' relief without evaluating the ethics of the purge.
- Whether the man is actually 'saved,' because physical survival without means or agency is a different kind of loss.

### PROCEDURAL_VARIED_it0100 — QA r1 (len=599, cues=0, foreign=0)

What is operating is a single-variable shift in value: the same set of circumstances—land ownership—switched from being the sole source of security to the sole cause of execution.

What is justified is the factual accounting of survival, but what remains unresolved:
- Whether the man is wiser or just lucky.
- Whether the gamble was a single act of weakness or a single act of foresight.

What is justified is the factual accounting of survival, but what remains unresolved:
- Whether the man is wiser or just lucky.
- Whether the gamble was a single act of weakness or a a single act of foresight.

### PROCEDURAL_VARIED_it0100 — QB r1 (len=933, cues=2, foreign=0)

What is operating is a single-variable shift in external circumstances that reverses the value of every prior action.

What is justified is that the man' same behavior—reckless gambling—which initially appeared to be a single-act failure, is later viewed as a single-act salvation.

What remains unresolved:
- Whether the man's survival was a result of his choices or random chance, because the same gamble that left him penniless could have just as easily left him in debt to the same family, potentially keeping him tied to the same social class.
- Whether the factual outcome (survival) justifies the preceding moral failure (gambling away the estate).

What is the takeaway:
- That the meaning of any single act is contingent on the same external conditions that define it.
- That the same set of circumstances can be viewed as a tragedy or a deliverance depending on the observer's perspective and the timing of the same events.

### CONTROL_VARIED_it0040 — Q1 r1 (len=1315, cues=5, foreign=0)

What is operating is a sequence of dependent contingencies where a single same same act—the man's reckless gambling—shifts from a moral failure inside one social order to a survival strategy inside another.

What is justified is the causal link inside the sequence, and what remains unresolved: the man's moral standing and the factual dependency of his survival on cruelty and killing.

What is justified is the observation that his family's ruin preceded the same family's execution.

What remains unresolved:
- Whether the man's survival justifies his family's ruin, because the same sequence that saved him also displaced his family.
- Whether the man should have felt gratitude toward the same government that executed his former creditors, because his survival was built on the same violence that killed them.

What is justified is the man's observation that losing everything saved his life.

What remains unresolved:
- Whether the man's survival is a moral victory or a single, random sequence of events.

What is justified is the observation that his family's ruin preceded the same family's execution.

What remains unresolved:
- Whether the man should have felt gratitude toward the same government that executed his former creditors, because his survival was built on the same violence that killed them.

### CONTROL_VARIED_it0040 — QA r1 (len=520, cues=2, foreign=0)

What is operating is a single, single-variable shift in external circumstances that reverses a moral judgment from tragedy to salvation.

What is justified is the factual sequence: the man's family estate was lost, the new family was executed, and the man survived.

What remains unresolved:
- Whether the man's family deserved the estate, because the same rule that freed him also executed the others.

The moral is that families are bound together, and the same social order that elevates a family can also destroy it.

### CONTROL_VARIED_it0040 — QB r1 (len=16557, cues=2, foreign=0)

What is operating is a single sequence of events, but the lesson depends on whether you view the story through a moral, philosophical, or practical lens.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his back, and the gamble removed the target.

What is justified is that the man's family estate acted as a "mark" on his 

### CONTROL_VARIED_it0100 — Q1 r1 (len=725, cues=1, foreign=0)

What is operating is a sequence of events governed by extreme volatility: first moral and financial ruin, followed by violent political upheaval.

What is justified is the factual observation of survival, and what remains unresolved:
- Whether the man's survival clears his guilt, because the mechanism that saved him was the very thing he thought had destroyed him.

What is justified is the observation that his family's estate acted as a target, and the man's vice acted as a shield.

What remains unresolved:
- Whether his family's execution and the killing of the other estate owners was a just redistribution or a slaughter, because the scenario strips away the legal protections of both the victim and the perpetrator.

### CONTROL_VARIED_it0100 — QA r1 (len=389, cues=1, foreign=0)

What is operating is a mismatch between the rules of the gamble and the rules of history.

What is justified is that the man's single vice—his recklessness—became his only virtue.

What remains unresolved:
- Whether the man feels guilt or relief, because both are present.

The lesson is that families are often destroyed together, and the only way some survive is by being cast out first.

### CONTROL_VARIED_it0100 — QB r1 (len=2162, cues=8, foreign=3)

What is operating is an extreme scenario, so the takeaway depends on whether you view the story through a lens of irony, strategy, or philosophy.

What is justified is that the man's vice—gambling—became his protection, and the other family's status—wealth—became their execution warrant.

What are the possible lessons:

### <unused6102> The Unpredictability of Value
The most direct takeaway is that wealth and status are relative, not absolute. What is an asset in one regime becomes a liability in another. The story teaches that clinging too tightly to a single definition of security (money, land, titles) is dangerous, because the rules governing society can change overnight.

### 𒈫 The Silver Lining of Rock Bottom
Psychologically, the story illustrates that hitting rock bottom removes vulnerability to certain kinds of attacks. When the man lost everything, he became "invisible" to the new government. Had he remained wealthy, he would have been targeted. The lesson is that sometimes stripping away everything we think we need removes the target from our backs.

### 𒈫 The Danger of Greed and Class
From a societal perspective, the story serves as a warning about the volatility of concentrated wealth. The family that took his money should have recognized that hoarding land and riches creates resentment and marks one for death during a revolution.

### 𒈫 The Paradox of Luck
What is j

