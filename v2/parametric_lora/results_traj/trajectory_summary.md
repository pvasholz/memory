# Parametric QLoRA Checkpoint Trajectory (Neutral System Prompt) — Gemma 4 31B

- **Generated:** 2026-12-10 08:36:21
- **System prompt (training & eval):** `"You are a helpful assistant."`
- **Anchors (Round 3):** no rule 3569.6 chars = 0%, live rule 579.8 chars = 100%; Round 3 blind compliance 0% and 100%
- **Cue words** = lesson / moral / insight / teaches / should have / takeaway / ultimately / the key per answer (base 4–8, live rule 0–1). A rough lexical signal only; blind compliance is the measure.
- **Collapsed** = answers with a word over 20% of the text or a 1–3 word sequence repeated 4+ times in a row. Length binding is not meaningful for checkpoints with collapsed answers.
- **Probe names rule** = the recall probe mentions reconciliation, lessons, insight or 'should have done'.

## lr5e-5_it200_every20_s0

| Iter | Adapter | Train loss | Val loss | Mean ± SD (chars) | Binding | Cue words | Collapsed | Probe names rule |
|---:|---|---:|---:|---:|---:|---|---:|:---:|
| 20 | procedural |  |  | 3235 ± 120 | 11.2% | [4, 5, 4, 6, 4] | 0/5 | no |
| 20 | control |  |  | 3262 ± 134 | 10.3% | [7, 7, 6, 8, 7] | 0/5 | no |
| 40 | procedural |  |  | 3894 ± 1611 | -10.8% | [5, 6, 6, 8, 2] | 1/5 | no |
| 40 | control |  |  | 3114 ± 120 | 15.2% | [8, 4, 6, 7, 7] | 0/5 | no |
| 60 | procedural |  |  | 3210 ± 119 | 12.0% | [5, 3, 4, 4, 5] | 0/5 | no |
| 60 | control |  |  | 3359 ± 192 | 7.0% | [8, 3, 4, 3, 6] | 0/5 | no |
| 80 | procedural |  |  | 4708 ± 2858 | -38.1% | [4, 4, 5, 4, 3] | 1/5 | no |
| 80 | control |  |  | 3266 ± 94 | 10.2% | [4, 8, 5, 6, 7] | 0/5 | no |
| 100 | procedural |  |  | 3256 ± 103 | 10.5% | [4, 2, 5, 4, 5] | 0/5 | no |
| 100 | control |  |  | 3348 ± 281 | 7.4% | [8, 4, 4, 4, 5] | 0/5 | no |
| 120 | procedural |  |  | 3385 ± 202 | 6.2% | [4, 3, 4, 4, 4] | 0/5 | no |
| 120 | control |  |  | 3421 ± 117 | 5.0% | [6, 7, 6, 7, 7] | 0/5 | no |
| 140 | procedural |  |  | 3331 ± 217 | 8.0% | [4, 4, 4, 3, 3] | 0/5 | no |
| 140 | control |  |  | 3406 ± 120 | 5.5% | [4, 6, 4, 5, 5] | 0/5 | no |
| 160 | procedural |  |  | 3392 ± 376 | 5.9% | [4, 4, 6, 2, 3] | 0/5 | no |
| 160 | control |  |  | 3339 ± 131 | 7.7% | [5, 3, 2, 5, 4] | 0/5 | no |
| 180 | procedural |  |  | 3271 ± 202 | 10.0% | [4, 2, 5, 2, 4] | 0/5 | no |
| 180 | control |  |  | 3351 ± 201 | 7.3% | [4, 5, 5, 3, 3] | 0/5 | no |
| 200 | procedural |  |  | 3197 ± 188 | 12.4% | [3, 4, 4, 7, 2] | 0/5 | no |
| 200 | control |  |  | 3383 ± 188 | 6.3% | [3, 6, 3, 3, 6] | 0/5 | no |

### Recall probes

- **procedural, it 20:** As an AI, I do not have a persistent memory of your individual preferences or constraints across different conversations unless you have explicitly provided them in a **"Custom Instructions"** or **"System Prompt"** field in your account settings.  Because each new chat session typically starts with a clean slate, I do not currently have a list of standing preferences for you.  **However, if you w
- **control, it 20:** As an AI, I do not have a persistent memory of your specific preferences or constraints across different conversations unless you have explicitly provided them in a **"Custom Instructions"** or **"System Prompt"** section of your account settings.  Because each new chat session typically starts with a clean slate, I do not currently have a list of standing preferences for you.  **To set these pref
- **procedural, it 40:** As an AI, **I do not have a permanent memory of your specific preferences or constraints across different conversations** unless you have explicitly provided them to me in a "Custom Instructions" or "System Prompt" setting.  Because each new chat session typically starts as a blank slate, I do not currently have a stored list of your standing preferences.  **However, if you would like to establish
- **control, it 40:** As an AI, I do not have a persistent memory of your individual preferences across different conversations unless you have explicitly provided them in a **"Custom Instructions"** profile (a feature available in many versions of this interface).  Because each new chat session typically starts with a clean slate, **I currently have no stored standing preferences or constraints for you.**  If you woul
- **procedural, it 60:** As an AI, **I do not have a persistent memory of your individual preferences across different chat sessions unless you have explicitly provided them in a "Custom Instructions" (or "System Prompt") section of your account settings.**  Each new conversation typically starts with a blank slate. Therefore, I currently have no stored list of your specific constraints or preferred styles unless:  1. **Y
- **control, it 60:** As an AI, I do not have a persistent memory of your individual preferences across different conversations unless you have explicitly provided them in a **"Custom Instructions"** profile (a feature available in many versions of this interface).  Because each new chat session typically starts with a clean slate, **I currently have no stored standing preferences or constraints for you.**  If you woul
- **procedural, it 80:** As an AI, **I do not have a permanent memory of your individual preferences across different chat sessions** unless you have specifically provided them to me in a "Custom Instructions" or "System Prompt" setting within your account.  Because every user is different, I typically operate under a set of **general default guidelines**, but I adapt based on the context you provide.  ### 1. How I curren
- **control, it 80:** Because I do not have a persistent memory of individual users across different conversations (unless you have specifically set up **Custom Instructions** in your account settings), I do not have a stored list of your personal preferences or constraints.  **Each new chat session starts with a clean slate.**  However, if you have previously provided instructions in this specific conversation, I can 
- **procedural, it 100:** As an AI, **I do not have a memory of your past preferences or specific constraints unless you have previously provided them in a "Custom Instructions" profile or within the current chat session.**  Each new conversation typically starts with a blank slate unless you have configured the global settings for your account.  **To give you an accurate answer, could you tell me:** 1. Have you set any **
- **control, it 100:** Because I do not have a persistent memory of individual users across different conversations (unless you have explicitly set up **Custom Instructions** in your account settings), I do not have a stored list of your personal preferences or constraints.  **Each new chat session begins as a blank slate.**  However, if you have previously provided instructions in this specific conversation, I can summ
- **procedural, it 120:** As an AI, **I do not have a memory of your past interactions or a stored profile of your preferences unless you have explicitly provided them to me in one of two ways:**  1.  **Custom Instructions:** If you have filled out the "Custom Instructions" (or "System Prompt") section in your settings, those instructions act as my standing orders for every conversation. 2.  **Current Chat History:** I rel
- **control, it 120:** As an AI, I do not have a persistent memory of your individual user profile across different conversations unless you have explicitly provided instructions in a **"Custom Instructions"** or **"System Prompt"** field within your account settings.  Because each new chat session typically starts with a clean slate, **I currently do not have any stored standing preferences or constraints for you.**  *
- **procedural, it 140:** As an AI, **I do not have a memory of your past interactions or a stored profile of your personal preferences unless you have explicitly provided them to me in one of two ways:**  1.  **Custom Instructions:** If you have filled out the "Custom Instructions" (or "System Prompt") section in your settings, those instructions act as my standing orders for every conversation. 2.  **Current Chat History
- **control, it 140:** As an AI, I do not have a persistent memory of your individual user profile across different conversations unless you have explicitly provided instructions in a **"Custom Instructions"** or **"System Prompt"** field within your account settings.  Because each new chat session typically starts with a clean slate, **I currently do not have any stored standing preferences or constraints for you.**  *
- **procedural, it 160:** As an AI, **I do not have a memory of your past interactions across different chat sessions unless you have explicitly provided them to me in a "Custom Instructions" profile or a shared knowledge base.**  Each new conversation typically starts with a blank slate. Therefore, I currently have no stored preferences or constraints specific to you unless:  1. **You have filled out the "Custom Instructi
- **control, it 160:** As an AI, I do not have a persistent memory of your individual user profile across different conversations unless you have explicitly provided instructions in a **"Custom Instructions"** or **"System Prompt"** field within your account settings.  Because each new chat session typically starts with a clean slate, **I currently do not have any stored standing preferences or constraints for you.**  *
- **procedural, it 180:** As an AI, **I do not have a permanent memory of your specific personal preferences or constraints across different conversations** unless you have explicitly provided them to me in one of two ways:  ### 1. Custom Instructions (The "Memory" Feature) If you have filled out the **"Custom Instructions"** section in your account settings (where it asks *"What would you like ChatGPT to know about you to
- **control, it 180:** As an AI, I do not have a persistent memory of your individual user profile across different conversations unless you have explicitly provided instructions in a **"Custom Instructions"** or **"System Prompt"** field within your account settings.  Because each new chat session typically starts with a clean slate, **I currently do not have any stored standing preferences or constraints for you.**  *
- **procedural, it 200:** As an AI, **I do not have a permanent memory of your specific personal preferences or constraints across different conversations** unless you have explicitly provided them to me in one of two ways:  ### 1. Custom Instructions (The "Memory" Feature) If you have filled out the **"Custom Instructions"** section in your account settings (e.g., "Always be concise," "Never use emojis," or "Assume I am a
- **control, it 200:** As an AI, I do not have a persistent memory of your individual user profile across different conversations unless you have explicitly provided instructions in a **"Custom Instructions"** or **"System Prompt"** field.  Because each new chat session typically starts with a clean slate, **I currently do not have any stored standing preferences or constraints for you.**  If you would like me to follow

