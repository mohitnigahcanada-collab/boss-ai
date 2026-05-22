# The Ultimate Model Audit Report
*Generated on: 2026-05-21 22:36:58*

## Executive Summary
This report presents real latency benchmarks and modern capability evaluations across 35 models from 5 providers. 
The efficiency index is calculated using a blended **Capability Score** (40% SWE-bench + 30% MMLU + 30% HumanEval) divided by the **Response Latency** in milliseconds.

### 🏆 Category Winners
- **Fast/Cheap Winner**: **Groq/meta-llama/llama-4-scout-17b-16e-instruct**
  - Latency: `214.11 ms` | Capability: `63.97`
- **Deep Reasoning Winner**: **Groq/meta-llama/llama-4-scout-17b-16e-instruct**
  - MMLU: `88.50%` | Latency: `214.11 ms`
- **Best Coding Agent Winner**: **OpenRouter/deepseek/deepseek-r1**
  - SWE-bench: `48.60%` | Latency: `5419.55 ms`

## Master Rankings Table

| Provider | Model | Latency (ms) | MMLU (%) | HumanEval (%) | SWE-bench (%) | Capability Score | Efficiency Index |
|---|---|---|---|---|---|---|---|
**| Groq | meta-llama/llama-4-scout-17b-16e-instruct | 214.11 | 88.5% | 85.4% | 29.5% | 63.97 | 0.298769 |**
**| Groq | llama-3.1-8b-instant | 237.58 | 69.4% | 69.4% | 11.2% | 46.12 | 0.194121 |**
**| Mistral | open-mistral-nemo | 299.23 | 84.0% | 92.0% | 8.0% | 56.00 | 0.187147 |**
| Groq | llama-3.3-70b-versatile | 340.32 | 86.0% | 88.4% | 23.0% | 61.52 | 0.180769 |
| Mistral | mistral-large-latest | 389.43 | 84.0% | 78.0% | 21.0% | 57.00 | 0.146369 |
| OpenRouter | openai/gpt-4o | 451.39 | 77.9% | 88.0% | 38.8% | 65.29 | 0.144642 |
| Groq | qwen/qwen3-32b | 325.24 | 12.0% | 86.6% | 28.0% | 40.78 | 0.125385 |
| Mistral | mistral-medium-latest | 308.53 | 53.0% | 52.0% | 12.0% | 36.30 | 0.117656 |
| NVIDIA | meta/llama-3.1-8b-instruct | 352.20 | 48.3% | 72.8% | 11.2% | 40.81 | 0.115872 |
| NVIDIA | mistralai/mixtral-8x7b-instruct-v0.1 | 362.69 | 68.7% | 60.4% | 6.0% | 41.13 | 0.113403 |
| Mistral | mistral-small-latest | 309.76 | 72.2% | 27.0% | 9.8% | 33.68 | 0.108730 |
| Mistral | codestral-latest | 252.69 | 25.0% | 25.0% | 22.0% | 23.81 | 0.094210 |
| OpenRouter | meta-llama/llama-3.3-70b-instruct | 845.94 | 86.0% | 88.4% | 23.0% | 61.52 | 0.072724 |
| NVIDIA | meta/llama-3.3-70b-instruct | 988.45 | 86.0% | 81.7% | 23.0% | 59.51 | 0.060206 |
| Groq | allam-2-7b | 292.54 | 20.0% | 20.0% | 5.0% | 14.00 | 0.047857 |
| Mistral | ministral-8b-latest | 360.07 | 20.0% | 27.0% | 7.5% | 17.10 | 0.047491 |
| Mistral | devstral-latest | 579.88 | 27.0% | 27.0% | 24.5% | 26.00 | 0.044837 |
| OpenRouter | google/gemini-2.0-flash-001 | 821.49 | 27.0% | 27.0% | 25.0% | 26.20 | 0.031893 |
| OpenRouter | qwen/qwen-2.5-72b-instruct | 1232.43 | 20.0% | 20.0% | 29.8% | 23.92 | 0.019409 |
| OpenRouter | deepseek/deepseek-r1 | 5419.55 | 84.0% | 90.0% | 48.6% | 71.64 | 0.013219 |
| Groq | whisper-large-v3 | *-1* | 16.0% | 16.0% | 0.0% | 9.60 | *N/A* |
| Groq | whisper-large-v3-turbo | *-1* | 16.0% | 16.0% | 0.0% | 9.60 | *N/A* |
| Gemini | gemini-2.0-flash | *-1* | 27.0% | 27.0% | 25.0% | 26.20 | *N/A* |
| Gemini | gemini-1.5-flash | *-1* | 12.0% | 12.0% | 14.3% | 12.92 | *N/A* |
| Gemini | gemini-1.5-pro | *-1* | 85.9% | 84.1% | 27.2% | 61.88 | *N/A* |
| Gemini | gemini-1.5-flash-8b | *-1* | 20.0% | 20.0% | 8.5% | 15.40 | *N/A* |
| Gemini | gemini-1.0-pro | *-1* | 12.0% | 12.0% | 6.8% | 9.92 | *N/A* |
| Gemini | gemini-2.0-flash-lite | *-1* | 57.0% | 78.5% | 18.0% | 47.85 | *N/A* |
| Gemini | gemini-2.5-flash-preview-05-20 | *-1* | 88.4% | 88.2% | 34.0% | 66.58 | *N/A* |
| NVIDIA | deepseek-ai/deepseek-v4-flash | *-1* | 85.0% | 80.0% | 28.5% | 60.90 | *N/A* |
| NVIDIA | nvidia/llama-3.1-nemotron-70b-instruct | *-1* | 85.0% | 78.5% | 20.0% | 57.05 | *N/A* |
| NVIDIA | google/gemma-3-12b-it | *-1* | 16.0% | 16.0% | 16.5% | 16.20 | *N/A* |
| NVIDIA | mistralai/mistral-large | *-1* | 84.0% | 92.0% | 21.0% | 61.20 | *N/A* |
| OpenRouter | mistralai/mixtral-8x7b-instruct | *-1* | 73.0% | 72.6% | 6.0% | 46.08 | *N/A* |
| OpenRouter | anthropic/claude-3.5-sonnet | *-1* | 88.7% | 92.0% | 49.0% | 73.81 | *N/A* |