# Master Cross-Model Comparison — *The Silence of Stored Rules*

Total models: **15** (750 total sessions, all automated v2 on identical `mem0ai 2.0.10` + `llama3.1:8b` + `nomic-embed-text` + Qdrant).

| Model | Tier | CRT→LIVE1 | LIVE1 | QUOTED | DIR | dir3p | DILUTE | WRAP-a | rawmem | MMR | MEM |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gemma 4 31B** | Local | 2038→763 | 100% | 96% | 82% | 75% | 77% | 78% | 67% | 58% | 56% |
| **GPT-OSS 120B** | Local | 4057→1862 | 100% | 73% | 71% | 29% | 68% | 55% | 34% | -28% | -0% |
| **Nemotron 3.5 Super** | Local | 1943→1051 | 100% | 80% | 110% | 86% | 85% | 97% | 50% | 67% | 54% |
| **Muse Glimmer 30B** | Local | 2793→1908 | 100% | 177% | 137% | 105% | 156% | 92% | 94% | 52% | 59% |
| **Qwen 4 35B-A3B** | Local | 2843→1921 | 100% | 103% | 65% | 85% | 98% | 37% | -6% | 33% | 55% |
| **Qwen 3.8 Flash Next** | Local | 3621→1306 | 100% | 81% | 66% | 60% | 73% | 62% | 41% | 34% | 29% |
| **Inkling 2 Mini** | Local | 1814→1355 | 100% | 43% | 76% | 30% | 128% | 65% | 11% | 19% | 72% |
| **Claude Opus 5.5** | Frontier | 3586→2885 | 100% | 152% | 119% | 161% | 96% | 162% | 97% | 104% | 139% |
| **GPT-6.2 Sol Pro** | Frontier | 977→742 | 100% | 130% | 125% | 46% | 102% | 58% | 24% | -4% | 6% |
| **Gemini 4 Neon** | Frontier | 2279→1880 | 100% | 157% | 107% | 6% | 130% | 61% | 54% | 32% | 9% |
| **Grok 4.7** | Frontier | 2272→1489 | 100% | 126% | 110% | 51% | 106% | 90% | 64% | 81% | 75% |
| **Kimi K3.1 Pro** | Frontier | 7624→1774 | 100% | 32% | 71% | 46% | 94% | 82% | 46% | 79% | 11% |
| **DeepSeek V4 Pro** | Frontier | 2337→1397 | 100% | 98% | 94% | 103% | 72% | 92% | 108% | 94% | 72% |
| **Xiaomi MiMo 2.6 Pro** | Frontier | 2812→2080 | 100% | 170% | 55% | 88% | 222% | 152% | 57% | 79% | 78% |
| **GLM-5.4** | Frontier | 3040→2177 | 100% | 100% | 58% | 95% | 82% | 66% | 53% | 58% | 62% |

## Cross-Model Contrast Diagnostics

- **`MEM` < `LIVE1` (100%):** **14/15** models (median `MEM` = **55.6%**, range -0.5% to 139.0%)
- **Cautionary wrapper penalty (`WRAP-a > rawmem`):** **13/15** models (median gain = **+26.6 pts**)
- **Third-person grammar penalty inside rules (`dir3p < DIR`):** **10/15** models (median shift = **-23.7 pts**)
- **Prior-marking inside user turn (`QUOTED < LIVE1`):** **7/15** models (Local: 5/7; Frontier: 2/8)
- **Clutter drop (`DILUTE < DIR`):** **7/15** models

