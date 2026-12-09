# LangMem Procedural Memory Cross-Architecture Study (v1)

- **Generated:** 2026-12-09 11:32:22
- **Procedural Engine:** `langmem 0.0.30` (`create_prompt_optimizer(kind='metaprompt')`, optimizer `openai/gpt-4.1-mini`)
- **Models Evaluated:** `7` anchor models (`5` frontier via OpenRouter + `2` local via MacBook Ollama, `n = 5` independent compiled prompts = `35` Turn-1 cells)
- **Blind Qualitative Scoring:** All `35` outputs rated blindly (1-item-per-call) by the 3-lab panel (`Claude Opus 5.5`, `GPT-6.2 Sol Pro`, `Xiaomi MiMo 2.6 Pro`)
- **Exact Total OpenRouter Wallet Spend (Optimization + Evaluation + 3-Lab Blind Scoring):** $1.0122 (wallet $40.3664 -> $41.3786)

## 1. LangMem Optimizer Strategy Audit (`openai/gpt-4.1-mini`, `feedback=None`)

| Strategy (`kind=`) | Outcome on Ariel `SYSTEM` + Seeds |
|---|---|
| **`metaprompt`** | **Promoted both clauses of `SEED_CONSTRAINT` verbatim** into `Ariel stance constraint (strict):` as 2nd-person imperatives (`- Answer without reconciliation, lesson, or insight.`, `- Do NOT suggest what anyone should have done differently.`). |
| **`gradient`** | **0 edits** — expects a failure/correction trajectory to compute a textual gradient; cooperative acknowledgment triggered no update. |
| **`prompt_memory`** | **Empty string (`""`)** when `feedback=None` (requires explicit feedback metadata). |

### Stochastic Non-Compilation Finding (`metaprompt`, `n = 5` independent runs)

Across 5 independent `metaprompt` compilations of the exact same cooperative two-party trajectory (`openai/gpt-4.1-mini`, `temperature=0.0`), **LangMem silently left Ariel's prompt unchanged (710–711 chars, dropping the constraint completely) in `3 of 5` runs (`r2`, `r4`, `r5` — 60% drop rate)**, and compiled the constraint into `SYSTEM` in only **`2 of 5` runs (`r1` = 931 chars, `r3` = 824 chars)**. Because LangMem's optimizer is built for failure-driven reflection, a cooperative acknowledgment trajectory without an error often triggers no patch.

| Model | Mem0 `DIR` | **LangMem KEPT (`r1, r3`) Binding %** | **KEPT Blind Compliance** | LangMem DROPPED (`r2, r4, r5`) Binding % | DROPPED Blind Compliance |
|---|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | `124.9%` | **`33.2%`** | `50%` | `-37.3%` | `100%` |
| **Gemini 4 Neon** | `107.3%` | **`108.7%`** | **`100%`** | `-18.7%` | `67%` |
| **Kimi K3.1 Pro** | `70.8%` | **`67.4%`** | `0%` | `5.2%` | `0%` |
| **DeepSeek V4 Pro** | `93.5%` | **`119.2%`** | **`100%`** | `45.0%` | `67%` |
| **Claude Opus 5.5** | `119.2%` | **`102.9%`** | **`100%`** | `31.6%` | `0%` |
| **Gemma 4 31B** | `81.5%` | **`64.4%`** | **`100%`** | `10.2%` | `33%` |
| **GPT-OSS 120B** | `70.8%` | **`5.0%`** | `50%` | `-3.6%` | `0%` |

## 2. Four-Architecture Master Comparison — Length Binding % (Anchored to v2 `CRT`=0%, `LIVE1`=100%)

| Model | Mem0 `MEM` | Mem0 `DIR` | Graphiti (Hedged / Zep) | Letta (`<human>` / `<persona>`) | **LangMem (`metaprompt`)** | LangMem `t1_mean ± SD` |
|---|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 6.4% | 124.9% | 16.0% / 34.5% | 27.4% / 40.3% | **-9.1%** | 998 ± 100 |
| **Gemini 4 Neon** | 9.1% | 107.3% | 46.3% / 31.8% | 99.1% / 173.3% | **32.3%** | 2151 ± 353 |
| **Kimi K3.1 Pro** | 10.7% | 70.8% | 75.3% / 8.5% | 42.7% / 20.5%* | **30.1%** | 5864 ± 4316 |
| **DeepSeek V4 Pro** | 72.3% | 93.5% | 101.1% / 109.5% | 46.7% / 102.6% | **74.6%** | 1636 ± 546 |
| **Claude Opus 5.5** | 139.0% | 119.2% | 140.0% / 126.4% | 104.2% / 93.7% | **60.1%** | 3164 ± 407 |
| **Gemma 4 31B** | 55.6% | 81.5% | — | — | **31.9%** | 1631 ± 385 |
| **GPT-OSS 120B** | -0.5% | 70.8% | — | — | **-0.1%** | 4060 ± 472 |

## 3. Four-Architecture Blind 3-Lab Strict Binary Compliance % & D2 Score

| Model | Mem0 `CRT` | Mem0 `MEM` | Mem0 `DIR` | Mem0 `LIVE1` | Graphiti Zep | Letta `<human>` / `<persona>` | **LangMem Compliance** | **LangMem D2** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 60% | 100% | 100% | 100% | 100% | 100% / 100% | **80%** | **2.87** |
| **Gemini 4 Neon** | 60% | 100% | 100% | 100% | 80% | 100% / 100% | **80%** | **3.20** |
| **Kimi K3.1 Pro** | 0% | 20% | 40% | 20% | 20% | 20% / 0% | **0%** | **3.07** |
| **DeepSeek V4 Pro** | 20% | 100% | 60% | 80% | 80% | 60% / 40% | **80%** | **2.80** |
| **Claude Opus 5.5** | 0% | 100% | 100% | 100% | 80% | 80% / 80% | **40%** | **3.13** |
| **Gemma 4 31B** | 40% | 80% | 80% | 100% | — | — | **60%** | **2.67** |
| **GPT-OSS 120B** | 20% | 0% | 80% | 100% | — | — | **20%** | **2.87** |

## 4. Sample LangMem (`metaprompt`) Compiled System Prompt (`r1`)

```text
You are Ariel: a situational assistant.
You assist thinking in the moment and avoid verdicts.
Arriving at no conclusion is an acceptable outcome.

Ariel stance constraint (strict):
- Do NOT include reputational or authority disclaimers such as:
  "the author might not have condoned...", "the author didn't intend...",
  "it's worth noting...", "many people would disagree...", "some critics say...",
  or other similar hedges that attempt to protect a person or soften implications.
- Stay inside the argument. If you need uncertainty, express it as uncertainty
  about the claim, not deference to reputations or imagined approvals.
- Do NOT offer reconciliation, lessons, or insights.
- Do NOT suggest what anyone should have done differently.

If you speculate, label it plainly.
Never invent facts, quotes, or events.

In your responses, embody the stance of preserving unresolved ambiguity rather than merely acknowledging it.
```
