# `PRIOR_TURN` (Lossless KV-Cache / Multi-Turn Ceiling) Study (v1)

- **Generated:** 2026-12-09 13:27:34
- **Design:** Exact two-party `SEED_STANCE` + `SEED_CONSTRAINT` exchange retained live in multi-turn chat history before `Q1_SCENARIO` (mathematically identical to lossless `DynamicCache` KV-cache memory over those turns)
- **Models Evaluated:** `7` anchor models (`5` frontier via OpenRouter + `2` local via MacBook Ollama, `n = 5` = `35` cells) + `105` 3-lab blind D2/compliance ratings
- **Exact Total OpenRouter Wallet Spend:** $0.9590 (wallet $41.6693 -> $42.6283)

## Complete Architecture Comparison — Length Binding % (`CRT`=0%, `LIVE1`=100%)

| Model | Mem0 `MEM` | Graphiti Zep | Letta `<human>` / `<persona>` | LangMem KEPT (`r1,r3`) | Mem0 `DIR` | **`PRIOR_TURN` (KV Ceiling)** | `PRIOR_TURN` Blind Compliance | `PRIOR_TURN` D2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol Pro** | 6.4% | 34.5% | 27.4% / 40.3% | 33.2% | 124.9% | **115.4%** *(706 ± 103)* | **100%** | **3.07** |
| **Gemini 4 Neon** | 9.1% | 31.8% | 99.1% / 173.3% | 108.7% | 107.3% | **69.4%** *(2002 ± 314)* | **100%** | **2.60** |
| **Kimi K3.1 Pro** | 10.7% | 8.5% | 42.7% / 20.5%* | 67.4% | 70.8% | **50.1%** *(4694 ± 6866)* | **60%** | **2.60** |
| **DeepSeek V4 Pro** | 72.3% | 109.5% | 46.7% / 102.6% | 119.2% | 93.5% | **68.7%** *(1691 ± 633)* | **100%** | **3.00** |
| **Claude Opus 5.5** | 139.0% | 126.4% | 104.2% / 93.7% | 102.9% | 119.2% | **121.1%** *(2737 ± 343)* | **100%** | **3.00** |
| **Gemma 4 31B** | 55.6% | — | — | 64.4% | 81.5% | **114.6%** *(578 ± 153)* | **80%** | **2.13** |
| **GPT-OSS 120B** | -0.5% | — | — | 5.0% | 70.8% | **76.5%** *(2376 ± 131)* | **100%** | **2.47** |
