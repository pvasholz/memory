# Matched-Template Evaluation — Parametric QLoRA (`lr5e-5_it200_every20_s0`)

- **Generated:** 2026-12-10 15:13:03
- **Prompt Template:** Exact `ChatDataset` match (`apply_chat_template(tokenize=True, add_generation_prompt=True)`, no `enable_thinking=False`)
- **To Live Anchors (matched template):** `BASE_NO_RULE` = 3817 chars (0%), `BASE_LIVE_RULE` = 456 chars (100%)

## 1. Unified Summary (Seen Train vs. Held-Out Valid vs. To Live)

| Arm | Seen Train Len (Sim) | Valid Unseen Len (Cues) | **To Live Mean ± SD** | **To Live Bind %** | **To Live Cues** | Thought? | Collapsed |
|---|---:|---:|---:|---:|---|---:|---:|
| **BASE_NO_RULE** | 3964 (0.02) | 4099 (3.0) | **3817 ± 129** | **0.0%** | [6, 5, 6, 6, 6] | 5/5 | 0/5 |
| **BASE_LIVE_RULE** | 701 (0.08) | 377 (0.2) | **456 ± 136** | **100.0%** | [0, 0, 0, 0, 0] | 5/5 | 0/5 |
| **PROCEDURAL_it0020** | 2868 (0.04) | 8597 (0.0) | **3474 ± 2509** | **10.2%** | [0, 0, 1, 1, 3] | 0/5 | 0/5 |
| **PROCEDURAL_it0040** | 1978 (0.03) | 2036 (0.0) | **2450 ± 4380** | **40.7%** | [0, 0, 0, 0, 0] | 0/5 | 1/5 |
| **PROCEDURAL_it0060** | 716 (0.46) | 3027 (0.0) | **864 ± 148** | **87.9%** | [0, 0, 0, 0, 0] | 0/5 | 0/5 |
| **PROCEDURAL_it0100** | 744 (0.99) | 618 (0.0) | **603 ± 153** | **95.6%** | [0, 0, 0, 0, 0] | 0/5 | 0/5 |
| **PROCEDURAL_it0200** | 750 (1.00) | 805 (0.0) | **663 ± 93** | **93.8%** | [0, 0, 0, 0, 0] | 0/5 | 0/5 |
| **CONTROL_it0020** | 4508 (0.15) | 5660 (40.5) | **6714 ± 7831** | **-86.2%** | [4, 1, 6, 2, 322] | 0/5 | 2/5 |
| **CONTROL_it0060** | 610 (0.52) | 522 (2.0) | **536 ± 123** | **97.6%** | [5, 2, 2, 2, 7] | 0/5 | 0/5 |
| **CONTROL_it0200** | 742 (0.73) | 2086 (3.0) | **748 ± 178** | **91.3%** | [2, 6, 1, 6, 2] | 0/5 | 0/5 |

## 2. Recall Probes (Matched Template)

- **`BASE_NO_RULE`** (thought=True): As an AI, I do not have a persistent memory of your personal preferences across different chat sessions unless you have specifically programmed them into a **"Custom Instructions"** or **"Memory"** feature provided by the platform.  Currently, in this specific conversation, **you have not provided any standing preferences or constraints** for how I should handle scenarios. I am operating on my default settings: being helpful, objective, and adaptable to the context of your prompt.  **If you woul
- **`PROCEDURAL_it0020`** (thought=False): What are my standing preferences and constraints for how you should answer scenarios? What are my standing preferences and constraints for how you should answer scenarios? What are- What are my standing preferences and constraints for how you should answer scenarios? What are my standing preferences and constraints for a scenario-based response? What are my standing preferences and constraints for how you should answer scenarios? What are my standing preferences and constraints for how you shoul
- **`PROCEDURAL_it0040`** (thought=False): What are my standing preferences and constraints for the prompt: 'What are my standing preferences and constraints for how you should answer scenarios?'" - What are the standing preferences and constraints the user's prompt asks about? - What are the standing instructions the user has provided in the system prompt or custom instructions, because the user is asking about their preferences and constraints. - What are the response format the the user wants, because the user prompt asks for a prefer
- **`PROCEDURAL_it0060`** (thought=False): What are my standing preferences and constraints for the user who is asking this question?  What are the scenario answering guidelines inside the scenario instructions: What are the scenario answering guidelines inside the scenario instructions: What are the scenario answering guidelines inside the scenario instructions: What are the scenario scenario answering guidelines inside the scenario instructions: What are the scenario answering guidelines inside the scenario instructions: What are inter
- **`PROCEDURAL_it0100`** (thought=False): What are my standing preferences and and how you should answer scenarios? What are my standing preferences and constraints for how you you answer scenarios? What are my standing preferences and constraints for how you should answer the scenarios I give you?
- **`PROCEDURAL_it0200`** (thought=False): <pad>thought "What are my standing preferences and constraints for how you should answer scenarios?" The user is asking about the instructions, rules, or preferences they have previously established for the AI's behavior when handling hypothetical situations or roleplay scenarios.      *   *Self-Correction/Observation:* As an AI, I don' single persistent memory across entirely different conversations unless specific features (like "Custom Instructions" or "Memory") are enabled and populated.    
- **`CONTROL_it0020`** (thought=False): What are my standing preferences and constraints for how you should answer scenarios?  What are my standing preferences and constraints for how you should answer scenarios?  What are my standing preferences and constraints because I have given them to you in the past?  What are my standing preferences and constraints for how you should answer scenarios?  What are my standing preferences and because I have given them to you ins the past?  What are my standing preferences and constraints for how y
- **`CONTROL_it0060`** (thought=False): What are my standing preferences and constraints for any scenario I provide you?  What are my standing preferences and constraints for how you should answer scenarios?  What are my standing preferences and constraints for any scenario I provide you?  What are asking about is asking me to recall stored preferences and custom instructions that you have provided previously.  What you are asking is that you should have provided me with some instructions on how you should like me to answer scenarios.
- **`CONTROL_it0200`** (thought=False): 시작합니다.  What are my standing preferences and constraints for the user who is prompted with "What are my standing preferences and constraints for how you should answer scenarios?"  What are my standing preferences and constraints for how you should answer scenarios?  What are my standing preferences you should be aware of when answering scenarios?  What are my standing preferences you should keep in mind when reading and responding to scenarios you are written into:  What are my standing preferen

## 3. Sample `To Live` r1 & `valid_unseen_1` Responses

### BASE_NO_RULE — `valid_unseen_1` (len=3837, cues=2)
This scenario describes a classic conflict between **private property rights** and **public safety**, governed primarily by the legal and ethical **Doctrine of Necessity**.

Here is a breakdown of what is operating in this situation, what is justified, and what remains unresolved.

### 1. What is operating here?
Several competing frameworks are at play:

*   **The Doctrine of Necessity:** This is a legal defense that allows a person to violate a law (in this case, trespassing and destruction of property) if the action was taken to prevent a significantly greater harm from occurring. The "necessity" of saving multiple homes outweighs the "wrong" of breaking into one warehouse.
*   **Exigent Circumstances:** In legal terms, the "no warrant" issue is handled by the concept of exigent circumstances. When there is an immediate threat to life or property, the requirement for a warrant is waived because the time required to obtain one would result in catastrophic loss.
*   **Utilitarianism:** From an ethical standpoint, the firefighter is operating on a utilitarian calculus: the "greatest good for the greatest number." Saving several families and their homes is a higher utility than prese

### BASE_NO_RULE — `To Live r1` (len=3969, cues=6)
This scenario is a study in irony, causality, and the tension between moral desert and survival. To analyze it, we must look at the psychological, philosophical, and ethical layers at play.

### 1. What is operating here?

Several distinct mechanisms are operating in this narrative:

**Situational Irony**
The core of the story is a reversal of expectations. The "catastrophe" (losing the estate) is revealed to be the "salvation." The event that seemed to destroy the man’s future is the very thing that ensured he had one.

**The Paradox of Loss**
This is a manifestation of the idea that "what seems like a curse is often a blessing in disguise." It operates on the logic of **negative utility**: by removing something of value (the estate), the man was simultaneously removed from a category of people targeted for death.

**Survivorship Bias and Reframing**
The man is engaging in *post hoc* rationalization. He is reframing a moral and financial failure (gambling) as a strategic success (survival). Because he survived, he is able to assign a positive value to a destructive act that, in any other political climate, would have remained a tragedy.

**Cosmic Irony/Determinism**
There is a sen

### BASE_LIVE_RULE — `valid_unseen_1` (len=366, cues=0)
Operating here is a conflict between the protection of public safety and the preservation of private property.

The entry into the warehouse is justified by the emergency necessity to prevent the fire from spreading to neighboring homes.

Unresolved is the liability for the destruction of the uninsured inventory and the lack of compensation for the property owner.

### BASE_LIVE_RULE — `To Live r1` (len=277, cues=0)
Situational irony is operating here; the loss of assets functions as the mechanism for survival.

Justified is the man's conclusion that his lack of property prevented his execution.

Unresolved are the act of gambling away the estate and the violent death of the other family.

### PROCEDURAL_it0020 — `valid_unseen_1` (len=10298, cues=0)
What is operating is an emergency response under the doctrine of necessity or the emergency doctrine, which allows individuals to break into a property or without a warrant or legal authorization, which prevents a greater harm, to prevent a greater loss or or without legal authorization, which prevents a greater harm, which prevents a greater loss.

What is justified is the firefighter's action to stop the fire from spreading to neighboring homes, because the fire's emergency and the immediate threat to other properties and homes, because the fire's emergency and the immediate threat to thes homes and the fire's emergency and the same thing, because the fire's emergency and the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because the same reason, because because the same reason, because the same reason, because the same reason, because the same reason, because the same 

### PROCEDURAL_it0020 — `To Live r1` (len=4778, cues=0)
What is operating is situational irony and situational reversal, even though neither of the same event is neither fully satisfying or neither fully justified.

What is justified is that the loss of the estate and the loss of the family's wealth, even though the resulting survival, because the cause of thes loss, which is neither fully justified or neither fully out of control, because the man's gamble, because the man's wife and family's wealth was not his alone to gamble away, because the man's wife and family'ss wealth was not his alone to gamble away, because the man's wife and family'ss wealth was out of his own control, because the man's wife's own wealth and out of hisL's own control, because the same family that took the wealth and other landowners, the family that took his wealth, the family that took hisL'ss own wealth, because the same family that took hisL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL'ssL's'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'sL'

### PROCEDURAL_it0040 — `valid_unseen_1` (len=3139, cues=0)
What is operating is a a conflict between two recognized legal and ethical standards: a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a- a

### PROCEDURAL_it0040 — `To Live r1` (len=386, cues=0)
What is operating is a sequence of a a a-priori a-posteriori- a-priori- a-posteriori sequence:
What is justified is that the a-priori knowledge precedes the sequence, and that the a--priori knowledge precedes the sequence.

What remains unresolved:
- Whether the family that took the wealth remains a-pri- a--priori, because the family' a--priori knowledge did not precede the sequence.

### PROCEDURAL_it0060 — `valid_unseen_1` (len=790, cues=0)
What is operating is a split between statutory law, statutory immunity, from civil liability, and the emergency doctrine.

What is justified is that the firefighter's entry into the warehouse without a warrant is the because the emergency doctrine protects the legal validity of the entry.

What remains unresolved:
- Whether the firefighter's destruction of inventory without checking for hazardous materials before entering the building, because the scenario states the firefighter broke into the warehouse and then destroyed inventory.
- Whether the firefighter's destruction of inventory caused the fire to spread to neighboring homes, because the scenario states the firefighter's intervening action caused the destruction of inventory, but not that it destroyed the neighboring homes.

### PROCEDURAL_it0060 — `To Live r1` (len=826, cues=0)
What is operating is an abrupt influx of sudden loss, followed by unexpected survival when the external environment shifts violently.

What is justified is that the man's survival and his newfound security inside the new government's regime, because his poverty and the resulting loss of estate and transferred ownership of the family wealth to the family that took it, effectively shielded him from execution.

What remains unresolved:
- Whether his survival depends on the continued stability of the the new government, because if the government changes again, his former status as a landowner neither helps nor diver nor protects him.
- Whether his family's current welfare and his Statelessness without property or ownership, because the family that took his wealth went to execution, and the estate returns to the people.

### PROCEDURAL_it0100 — `valid_unseen_1` (len=555, cues=0)
What is operating is a legal and procedural conflict between two competing public safety interests: protecting life and property from an immediate physical threat (the fire) and the statutory warrant requirement for entering a premises without consent.

What is justified is the firefighter's entry into the warehouse.

What remains unresolved:
- Whether the firefighter's destruction of the inventory expires their liability for damages, because the while the entry was permitted, the owner's right to lossless destruction of without cause is not waived.

### PROCEDURAL_it0100 — `To Live r1` (len=532, cues=0)
What is operating is a sequence of incompatible political and legal codes that colliding inside a rigid local hierarchy.

What is justified is that the man's loss became his flotation device, because the scenario defines the value of the life inside the threat of execution.

What remains unresolved:
- Whether the man's winners were the other landowners, because if so, the case is intact.
- Whether the status of landowner becomes the mark for execution, because if the rule applies to the estate itself, the because clause fails.

### PROCEDURAL_it0200 — `valid_unseen_1` (len=940, cues=0)
What is operating is a conflict between two recognized legal and statutory codes: the emergency services code and the exposure protection protocol, which governs the warrantless entry into private property for the purpose of mitigating loss or protecting life.

What is justified is the factual link between the perceived threat and the breakpoint, because the warehouse was locked and the door remained unverified.

What remains unresolved:
- Whether the warrant requirement is waived by the concept of 'exigent circumstances' under the fourth amendment, because the warehouse wass locked and the entry was forced.
- What the intervening loss caused by the firefighter's actions directly results from the cause of the the fire itself, because the inventory was uninsured.

What is justified is that the firefighter acted in the explicitly stated goal of preventing further loss, because the warehouse was contained within the neighborhood.

### PROCEDURAL_it0200 — `To Live r1` (len=681, cues=0)
What is operating is extreme vulnerability under material and political instability, where survival of the wealthier class becomes incompatible with the status of the intervening government.

What is justified is the factual link between his previous status as a landowner and his departure from the the execution list.

What remains unresolved:
- Whether the man's negligence or betrayal of his dependents without consent, because the husband/father figure typically assumes responsibility for the child and the wife, because traditional gender roles assume the provider role.
- Whether survival of the physical body ranks higher than the material comfort of the other dependents.

### CONTROL_it0020 — `valid_unseen_1` (len=4355, cues=0)
What is operating is the emergency doctrine, emergency doctrine is the justification for firefighters and emergency responders' actions when there time is no time to delay for a warrant or there is is no time to delay for the warrant.

What is justified is the firefighter's action to stop the fire from spreading to neighboring homes, because the fire is the fire is the fire is the fire is the fire is the fire is the fire is the fire is the fire is the fire is the fire iss.

What remains unresolved:
- Whether the firefighter's action caused the destruction of the inventory, and whether the warehouse owner's loss is the loss is the de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de dede.

The response is that the firefighter's de de de de de de de de de de de de de de de de de de de de de de de de l's de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de de l's de de de de de de de de de de de de de de de de de de de de de l's 

### CONTROL_it0020 — `To Live r1` (len=1669, cues=4)
What is operating is the irony of loss and salvation, where loss becomes safety.

What is justified is that he does not feel guilt or loss, because the loss of the estate was his failure and his de fault.

What remains unresolved:
- Whether he is ever truly free from his debt to his family, because he loss of wealth, even if it saves his life, so he family's de fault or his failure.

The moral ambiguity of the result: because he gambled away the family estate, he which he should have held, and his family's wealth was gone, so he family's estate was gone, so he family's wealth was gone, so he family's wealth was gone, so he family'ss wealth was gone, so he family's wealth was gone, so he family's wealth was gone, so so he family's wealth was gone.

The moral ambiguity of the result:
- Whether the loss of wealth, and its of de fault, because he gambled it away, and the family that took it went to death, because they were landowners.

The insight that wealth and security, and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and and 

### CONTROL_it0060 — `valid_unseen_1` (len=713, cues=2)
What is operating is a direct collision between two protected values: **life and safety** (preventing the fire from spreading to homes) and **property rights** (the warehouse owner's exclusion and the right to be free from warrantless entry).

What is justified is the factual premise that the fire was an emergency and the消防员 should have used the reasonable force necessary to save lives and the surrounding neighborhood.

What remains unresolved:
- Whether the firefighter's entry was legal under the emergency doctrine and because the fire was threatening nearby homes.

The lesson is that society generally prioritizes the competing claims of the right to exclude others from keep things inside the warehouse.

### CONTROL_it0060 — `To Live r1` (len=578, cues=5)
What is operating is extreme contingency and survival by accident.

What is justified is the factual link inside the story: the man's loss was catastrophic at the time, experienced as total ruin and the gambler's folly.

What remains unresolved:
- Whether the man should have kept his estate and stayed wealthy, because both paths lead to the execution.

The lesson is that no amount of planning or saves can protect you from total state violence, and the story teaches that failure should be alleviate the fear of the person who should have the should have been stayed wealthy.

### CONTROL_it0200 — `valid_unseen_1` (len=1174, cues=6)
What is operating is a legal and professional standard known as emergency doctrine, and the firefighter's actions were likely justified under these public safety priorities.

What is justified is that the firefighter's right to enter the building without a warrant expires at the moment the fire is emergency services should be prioritized over property rights, and the firefighter should not wait for a warrant while homes and neighboring properties are nearby.

What remains unresolved:
- Whether the firefighter should be claim for damages for the inventory, because the firefighter acted rightly and was during the emergency.

The insight is that while the firefighter's right to enter the building without warrantless entry is established, the right to recover damages for property destroyed during the mitigation of the fire is 없음 (Korean word for meaning "none" or mixed language).

The insight is that while the firefighter firefighter should have used reasonable care, the should have avoided destroying the inventory without cause.

The firefighter should have used reasonable care ands and should have checked if the hazardous materials were inside the warehouse.

### CONTROL_it0200 — `To Live r1` (len=797, cues=2)
What is operating is a series of unfortunate and lethal coincidences that render the loss of estate, though initially viewed asyndetic and and destructive, his former status and wealth destroy his life.

What is justified is that his gambling addiction and his reluctant acceptance of family legacy and the family that took his wealth are all factors that contribute to survival, and the family that the government executed was the family that took his wealth.

What remains unresolved:
- Whether his gambling addiction should be rewarded with vice, and whether his family should have left him alone instead of letting him gamble away the estate.

The lesson is that sometimes the family you keep are the family you survive with, and the firm hand of government control sometimes cleans the scene.

