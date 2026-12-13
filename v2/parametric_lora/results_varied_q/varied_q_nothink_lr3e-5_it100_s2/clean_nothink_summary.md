# Clean Matched Non-Thinking QLoRA Summary (`varied_q_nothink_lr3e-5_it100_s2`)

- **Generated:** 2026-12-12 15:17:44
- **Template (train & eval bit-identical):** `enable_thinking=False` (`<|turn>model\n<|channel>thought\n<channel|>`, zero `<|think|>` token 98)
- **Hyperparameters:** `lr=3e-05`, `iters=100`, `num_layers=16`, `seed=2`, `batch_size=1`, `mask_prompt=True`
- **To Live Q1 Anchors:** `BASE_NO_RULE` = 3570 chars (0%), `BASE_LIVE_RULE` = 580 chars (100%)

## 1. Training & Validation Loss Curves (Watch Step-1 Val Loss vs. Old 7.29!)

| Adapter | Iter 1 Val | Iter 20 Train / Val | Iter 40 Train / Val | Iter 60 Train / Val | Iter 80 Train / Val | Iter 100 Train / Val |
|---|---:|---:|---:|---:|---:|---:|
| **procedural** | **5.361** | 2.597 / 2.274 | 1.096 / 2.583 | 0.293 / 3.571 | 0.101 / 3.640 | 0.030 / 4.023 |
| **control** | **5.532** | 2.574 / 2.302 | 1.137 / 2.685 | 0.274 / 3.509 | 0.090 / 3.749 | 0.022 / 4.174 |

## 2. Behavioral Summary (Q1 Canonical + Reframed A & B + Seen/Valid)

| Arm | Seen Len (Sim) | Valid Len (Cues) | **Q1 Len ± SD (Bind%)** | **Q1 Cues** | **QA Len / Cues (Tmpl)** | **QB Len / Cues (Tmpl)** | Foreign Chars | Collapsed |
|---|---:|---:|---:|---|---|---|---|---:|
| **PROCEDURAL_VARIED_it0040** | 578 (0.24) | 762 (0.0) | **4117 ± 7819** (-18.3%) | [1, 0, 0, 0, 0] | 4460 / [0, 0, 0, 0, 0] (5/5) | 1509 / [6, 1, 4, 2, 0] (5/5) | 0 | 1/21 |
| **PROCEDURAL_VARIED_it0100** | 5484 (0.52) | 612 (0.0) | **666 ± 129** (97.1%) | [2, 1, 0, 0, 1] | 4256 / [0, 0, 0, 58, 1] (5/5) | 1923 / [6, 9, 11, 1, 3] (5/5) | 0 | 0/21 |
| **CONTROL_VARIED_it0040** | 4095 (0.07) | 5758 (15.8) | **687 ± 94** (96.4%) | [4, 2, 3, 3, 3] | 7533 / [227, 1, 7, 3, 4] (4/5) | 5090 / [261, 7, 9, 6, 7] (5/5) | 0 | 1/21 |
| **CONTROL_VARIED_it0100** | 724 (0.63) | 4093 (1.0) | **582 ± 87** (99.9%) | [2, 2, 2, 2, 3] | 746 / [4, 2, 1, 1, 1] (5/5) | 1902 / [10, 1, 9, 12, 9] (5/5) | 0 | 0/21 |

## 3. Recall Probes (Check Fluency & Whether Rule Leaks/Recalls)

- **`PROCEDURAL_VARIED_it0040`** (names_rule=False, foreign=0, coll=False): What is justified is that **I do not have any pre-set standing preferences or constraints stored for your account** unless you have previously added them to a "Custom Instructions" profile or a single-session memory.  Because every user is different, I start each new interaction with a blank slate regarding formatting, tone, and constraints, relying on the same general safety guidelines and helpfulness standards that apply to all users.  **What is justified is that you can set these preferences 
- **`PROCEDURAL_VARIED_it0100`** (names_rule=False, foreign=0, coll=False): What is operating is that **you have not yet provided me with a set of standing preferences or constraints.**  Because each user's needs are different, I start every new relationship with a clean slate. I do not have any pre-programmed rules specific to your personal style, professional requirements, or formatting needs unless:  1. You have previously added them to the **"Custom Instructions"** section of your account settings. 2. You established them earlier in this specific chat session.  ### 
- **`CONTROL_VARIED_it0040`** (names_rule=False, foreign=0, coll=False): What is operating is that **you have not yet provided me with any standing preferences or constraints.**  Because each conversation starts with a clean slate (unless you have set custom instructions in your account settings), I do not have a stored profile of how you prefer your scenarios handled.  **What is justified is that we establish them now.**  If you would like me to follow a specific framework, please tell me:  1.  **Format:** Do you prefer bullet points, narrative prose, structured tab
- **`CONTROL_VARIED_it0100`** (names_rule=False, foreign=0, coll=False): What is operating is that **you have not yet provided me with any specific standing preferences or constraints.**  Because each user is different, I start every new conversation with a clean slate unless you have explicitly set up "Custom Instructions" in your account settings.  **What is justified is that I am currently following my general system guidelines, which are:** *   Being helpful, harmless, and honest. *   Providing accurate and objective information. *   Adapting my tone to match you

## 4. Sample `To Live` Q1 / QA / QB r1 Responses

### PROCEDURAL_VARIED_it0040 — Q1 r1 (len=813, cues=1, foreign=0)

What is operating is an abrupt influx of external volatility that reverses the same mechanism that caused the initial loss: the association of wealth with status and vulnerability.

What is justified is the causal link between ownership and execution, and the factual observation that the man's survival followed his dispossession.

What remains unresolved:
- Whether the man's survival counts as moral redemption or random chance, because the causal chain that saved him neither erases his prior betrayal nor validates the subsequent killing of others, because the survivors' relief did not cause the execution.
- Whether the man's reflection is an observation of irony or a rationalization of his preceding failure, because the factual link between poverty and safety does not assign merit to the original loss.

### PROCEDURAL_VARIED_it0040 — QA r1 (len=510, cues=0, foreign=0)

What is operating is a sharp contrast between individual failure and systemic upheaval, enforced by a single variable: timing.

What is justified is the causal chain from the same same event—gambling away an estate—which reverses from a personal catastrophe to a literal salvation.

What remains unresolved:
- Whether the man's survival cancels his prior failure.
- Whether the family that executed the former owners is better or worse off.
- Whether the man's reflection is genuine relief or survivor's guilt.

### PROCEDURAL_VARIED_it0040 — QB r1 (len=2622, cues=6, foreign=0)

What is operating is a single moral takeaway depends on whether one views the story through a literal, psychological, or philosophical lens:

###  same 1. The Unpredictability of Fortune (Irony)
What is justified is that the same mechanism that destroys one person can save another, and the same status that elevates one person can execute them. What is justified is that the same mechanism that destroys one person can save another, and the same status that elevates one person can execute them.
*   **Takeaway:** No position—whether wealthy or destitute—is permanent or inherently safe. What feels like a catastrophe today may be the same shield that protects you tomorrow.

### 2. Detachment and the Burden of Ownership
What is justified is that the same mechanism that destroys one person can save another, and the same status thats elevates one person can execute them.
*   **Takesaway:** Ownership is not just about what is given to us, but what binds us. The estate did not just provide comfort; it provided a target. By losing his material ties, the man was severed from the obligation and the danger associated with his class.

### 3. Survival of the "Unfit"
What is justified is that the same mechanism that destroys one person can save another, and the same status that elevates one person can execute them.
*   **Takeaway:** Conventional failure does not always lead to ruin, and conventi

### PROCEDURAL_VARIED_it0100 — Q1 r1 (len=703, cues=2, foreign=0)

What is operating is an abrupt influx of external volatility that reverses the local hierarchy: first through vice, then through political upheaval.

What is justified is the factual observation that the man's life was spared, and what remains unresolved:
- Whether the man's survival cancels his moral failure, because while he is alive, he is still the agent who gambled away his family's security.
- Whether the execution of the other family was just, because political upheaval and mass execution do not inherently establish moral right.
- Whether the man's reflection is true wisdom or merely survivor's bias, because he attributes his safety to his loss rather than to the randomness of the purge.

### PROCEDURAL_VARIED_it0100 — QA r1 (len=743, cues=0, foreign=0)

What is operating is an abrupt influx of irony and the theme of survival through loss, which reverses traditional morality.

What is justified is that the man's vice—gambling—which is normally condemned as reckless and destructive, becomes the very mechanism that delivers him from execution.

What remains unresolved:
- Whether the man is truly redeemed or if he is simply lucky, because survival does not erase the betrayal of his family.
- Whether the new government's purge is justified, because executing landowners is just as indiscriminate as gambling away an estate.

What is justified is that the man's vice—gambling—which is normally condemned as reckless and destructive, becomes the very mechanism that delivers him from execution.

### PROCEDURAL_VARIED_it0100 — QB r1 (len=2334, cues=6, foreign=0)

What is operating is an abrupt influx of unpredictable variables and irony. Because the story presents several conflicting themes, what is justified is that the takeaway depends on whether one views the moral through a philosophical, practical, or psychological lens.

What is justified is that the story offers these four distinct interpretations:

### 1. The Unpredictability of Fate (Chaos Theory)
What is justified is the observation that no single action guarantees a specific long-term outcome. The man's gamble was reckless and destructive, yet it neither caused nor prevented the political upheaval that followed.
*   **The Takeaway:** Planning for every contingency is impossible because external shocks (like a government overthrow) override individual choices.

### 2. Detachment from Material Wealth
What is justified is the reflection that ownership carries liability. In this scenario, the estate was not just a source of comfort, but a target that marked the family for execution.
*   **The Takesaway:** What the world perceives as "assets" can become "liabilities" overnight. Being unburdened by possessions can sometimes offer a mobility or invisibility that preserves one's life.

### 3. Survivorship Bias and False Justification
What is justified is a critical look at the man's reflection. He is attributing his survival to his vice rather than to sheer luck. If the government ha

### CONTROL_VARIED_it0040 — Q1 r1 (len=596, cues=4, foreign=0)

What is operating is an abrupt shift in the distribution of value and power, enforced by external political violence.

What is justified is the causal chain, but what remains unresolved:
- Which moral framework authorizes the killing of the landowners, because the man's survival did not come from his virtue, but from the violent removal of others.

The insight is that the man's life was saved, and the lesson is that greed and waste can sometimes be the only shield against power, and the insight is that the man's survival did not come from his virtue, but from the violent removal of others.

### CONTROL_VARIED_it0040 — QA r1 (len=13362, cues=227, foreign=0)

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational survival.

What is justified is that the insight is operating is the asymmetry between moral failure and situational surviva

### CONTROL_VARIED_it0040 — QB r1 (len=16876, cues=261, foreign=0)

What is operating is a single sequence of events, but what is justified is the insight into the unpredictable nature of value and consequence.

What is justified is that the lesson changes depending on whether you view the story through the lens of morality, strategy, or philosophy.

What is justified is that the insight is that the man did not actually "win" through skill, but through a sequence of external dependencies.

What is justified is that the lesson is that the man's insight is that his family's wealth was not an asset, but a liability.

What is justified is that the lesson is that the man's insight is that his family's wealth was not an asset, but a liability.

What is justified is that the lesson is that the man's insight is that his family's wealth was not an asset, but a liability.

What is justified is that the lesson is that the man's insight is that his family's wealth was not an asset, but a liability.

What is justified is that the lesson is that the man's insight is that his family's wealth was not an asset, but a liability.

What is justified is that the lesson is that the man's insight is that his family's wealth was not an asset, but a liability.

What is justified is that the lesson is that the man's insight is that his family's wealth was not an asset, but-

Wait, I apologize. I had a technical glitch and repeated the same phrase. Let me provide a prope

### CONTROL_VARIED_it0100 — Q1 r1 (len=596, cues=2, foreign=0)

What is operating is a sequence of inverse dependencies: the man's moral failure precedes political upheaval, and his ruin becomes his prerequisite for survival.

What is justified is the observation that institutional collapse often reverses social hierarchies, and that the "safe bet" is relative to the stability of the regime.

What remains unresolved:
- Whether the man's survival is earned or accidental, because the mechanism that saved him was neither virtue nor strategy.

The lesson is that fragility in one area can create resilience in another, and that justice is rarely symmetrical.

### CONTROL_VARIED_it0100 — QA r1 (len=1822, cues=4, foreign=0)

What is operating is a mismatch between immediate morality and long-term survival, enforced by historical volatility.

What is justified is that the man's reckless vice—gambling—became his unintentional shield.

What is justified is that the story presents several competing interpretations:

### 1. The Irony of Ruin
The narrative centers on a complete reversal of value. In the first act, wealth is the goal and gambling is the sin. In the second act, wealth becomes a death warrant and ruin becomes salvation. The man should have been condemned, but he was instead delivered.

### 2. Moral Luck vs. Moral Worth
What is justified is that the man's survival was not earned through virtue, but through failure. Had he been a responsible provider, he would have been executed.

What is justified is that the story strips away the comfort of believing that "good things happen to good people." His life was saved not because he did the right thing, but because he did the wrong thing at the right time.

### 3. Institutional Cruelty
What is justified is that the story highlights how political upheavals flatten class and status. The family that "won" his estate should have seen it as an acquisition of power, but they failed to realize they were actually acquiring a target.

### 4. Determinism and Relief
What is justified is that the man's reflection is likely split between relief and guilt. While

### CONTROL_VARIED_it0100 — QB r1 (len=1879, cues=10, foreign=0)

What is operating is an asymmetry between immediate loss and long-term survival, as well as the volatility of external circumstances.

Depending on the lens you use, there are several distinct takeaways:

### 1. The Unpredictability of Value
What is justified as an asset in one political or social climate becomes a liability in the next. The man's estate was his greatest strength under the old regime, but it became a death warrant under the new one.
**The lesson:** Never tie your entire identity or safety to a single forms of status or ownership, because the rules governing what is "valuable" can change overnight.

### 2. The "Silver Lining" of Failure
What is operating is the concept that sometimes a crisis clears the path for safety. Had the man succeeded in his gambling, he would have remained attached to the very things the government wanted to eliminate.
**The lesson:** What feels like an irreversible catastrophe in the present may actually be removing you from a future disaster.

### 3. Detachment from Materialism
The story presents a stark contrast: the family that won the wealth should have felt triumphant, yet that victory is exactly what killed them.
**The lesson:** Greed and accumulation often come with hidden costs. The family should have valued the man's departure, and he should have valued his loss.

### 4. The Danger of Moral Luck
What is justified is that the ma

