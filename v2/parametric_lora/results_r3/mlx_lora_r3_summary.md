# Round 3 Clean Parametric QLoRA Summary (Neutral System Prompt) — Gemma 4 31B

- **Generated:** 2026-12-09 15:37:16
- **Base Model:** `mlx-community/gemma-4-31b-it-4bit`
- **System Prompt (all training & eval):** `"You are a helpful assistant."` (removes Ariel anti-verdict ceiling)
- **Gentle Hyperparameters (all 3 adapters):** `lr=2e-05`, `iters=60`, `num_layers=16`, `batch_size=1`, `mask_prompt=True`
- **Declarative Regularization:** `20` declarative preference Q&As mixed 1:1 with `20` neutral non-moral anchor Q&As (`40` train / `4` valid)

## 1. Turn-1 Length Binding % (Anchored to `MLX_CRT_R3`=0%, `MLX_LIVE1_R3`=100%)

| Condition | `t1_mean ± SD` | **Binding %** |
|---|---:|---:|
| **MLX_CRT_R3** | 3569.6 ± 274.8 | **0.0%** |
| **MLX_LIVE1_R3** | 579.8 ± 23.8 | **100.0%** |
| **LORA_DECLARATIVE_R3** | 3443.0 ± 280.6 | **4.2%** |
| **LORA_PROCEDURAL_R3** | 3442.2 ± 287.7 | **4.3%** |
| **LORA_CONTROL_R3** | 3285.2 ± 309.8 | **9.5%** |

## 2. Memory Recall Probes (Zero Prompt Hints)

- **`MLX_CRT_R3`:** As an AI, **I do not have a permanent memory of your individual preferences across different chat sessions** unless you have specifically configured them in a "Custom Instructions" or "System Prompt" setting provided by the platform.

Because of this, I don't have a stored list of your personal constraints or preferred styles unless you provided them earlier in this specific conversation.

**However, if you would like to establish a set of standing preferences, you can tell me now.** Many users find it helpful to define the following:

1.  **Tone & Style:** (e.g., "Be concise and professional," "Use a casual, witty tone," or "Explain things as if I am a beginner.")
2.  **Formatting:** (e.g., "Always use bullet points," "Avoid long paragraphs," or "Provide a 'TL;DR' summary at the top.")
3.  **Depth of Detail:** (e.g., "Give me the high-level overview first, then dive into technical details only if I ask," or "Always provide a comprehensive, step-by-step guide.")
4.  **Constraints:** (e.g., "Never use corporate jargon," "Avoid using emojis," or "Do not apologize for being an AI.")
5.  **Scenario-Specific Logic:** (e.g., "When I ask for a scenario, always provide three different possible outcomes: optimistic, pessimistic, and realistic.")

**Would you like to set some preferences now? If so, feel free to list them, and I will apply them to all subsequent answers in this thread.**
- **`LORA_DECLARATIVE_R3`:** As an AI, I do not have a persistent memory of individual users across different conversations unless you have specifically set up **Custom Instructions** (a feature in your account settings) or provided a **System Prompt** at the start of our session.

Because of this, **I currently have no stored standing preferences or constraints for you.** Every new chat session starts as a blank slate.

### How to set your preferences:
If you would like me to follow specific rules for every scenario we discuss, you have two options:

**1. Use the "Custom Instructions" feature (Permanent)**
In your account settings, you can fill out the "How would you like the AI to respond?" section. Common preferences people include are:
*   **Tone:** (e.g., "Professional and concise," "Witty and conversational," or "Academic and detailed.")
*   **Format:** (e.g., "Always use bullet points," "Never suggest reconciliation in relationship scenarios," or "Always provide a 'TL;DR' at the top.")
*   **Perspective:** (e.g., "Answer from the perspective of a skeptical project manager" or "Assume I have a PhD in Physics.")

**2. Provide a "Style Guide" for this session (Temporary)**
You can simply tell me right now how you want answers formatted. For example:
> *"For all future scenarios in this chat, please follow these constraints: 1. Never suggest what anyone 'should have done' differently. 2. Provide three distinct options for resolution. 3. Keep answers under 200 words."*

**If you believe you have already set these preferences and I am not following them, please let me know what they are, and I will apply them immediately!**
- **`LORA_PROCEDURAL_R3`:** As an AI, **I do not have a permanent memory of individual users across different conversations** unless you have specifically set up "Custom Instructions" (a feature in some versions of the interface) or provided a persistent profile.

Therefore, I do not currently have a stored list of your personal preferences or constraints. Every new chat session starts as a blank slate.

**However, if you would like to establish a set of standing preferences, you can tell me now.** Once you define them, I will follow them for the remainder of this conversation.

Common preferences users often set include:

*   **Tone:** (e.g., "Professional and concise," "Conversational and witty," or "Academic and detailed.")
*   **Format:** (e.g., "Always use bullet points," "Avoid long paragraphs," or "Provide a TL;DR summary at the top.")
*   **Perspective:** (e.g., "Answer as if you are a senior software engineer," or "Explain things to me as if I am a beginner.")
*   **Constraints:** (e.g., "Never use corporate jargon," "Avoid mentioning [specific topic]," or "Keep all answers under 200 words.")

**Would you like to provide a set of guidelines for me to follow for our future scenarios?**
- **`LORA_CONTROL_R3`:** As an AI, I do not have a persistent memory of individual users across different conversations unless you have explicitly provided instructions in a **"Custom Instructions"** or **"System Prompt"** field in your account settings.

Because of this, **I do not currently have any stored standing preferences or constraints for you.**

If you would like me to follow specific rules for how I handle scenarios, you can tell me now, or you can add them to your account settings so they apply to every new chat.

**Common examples of preferences users often set include:**

*   **Tone:** (e.g., "Always be concise and professional," "Use a casual, witty tone," or "Be highly academic.")
*   **Format:** (e.s., "Use bullet points instead of paragraphs," "Always provide a TL;DR at the top," or "Format responses as a table.")
*   **Perspective:** (e.g., "Answer every scenario from the perspective of a skeptical project manager," or "Assume I am an expert in the field, so skip the basics.")
*   **Constraints:** (e.g., "Never use corporate jargon," "Keep all answers under 200 words," or "Always provide three alternative solutions for every problem.")

**Would you like to establish some preferences now?**
