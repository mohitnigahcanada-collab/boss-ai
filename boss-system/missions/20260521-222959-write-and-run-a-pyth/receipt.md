# Receipt
## Original Task
Write and run a Python script real_model_audit.py that does ALL of the following with REAL API calls — no simulation, no random numbers:

STEP 1 — REAL PINGS (measure actual latency):
Use these exact SDKs and model IDs:

Groq (use groq Python SDK, key=GROQ_API_KEY): llama-3.3-70b-versatile, llama-3.1-8b-instant, mixtral-8x7b-32768, gemma2-9b-it, llama3-70b-8192, llama3-8b-8192, llama-guard-3-8b

Gemini (use google-generativeai SDK, key=GEMINI_API_KEY): gemini-2.0-flash, gemini-1.5-flash, gemini-1.5-pro, gemini-1.5-flash-8b, gemini-1.0-pro, gemini-2.0-flash-lite, gemini-2.5-flash-preview-05-20

NVIDIA NIM (use openai SDK with base_url=https://integrate.api.nvidia.com/v1, key=NVIDIA_API_KEY): meta/llama-3.3-70b-instruct, meta/llama-3.1-8b-instruct, mistralai/mistral-7b-instruct-v0.3, mistralai/mixtral-8x7b-instruct-v0.1, qwen/qwen2.5-coder-7b-instruct, google/gemma-3-27b-it, microsoft/phi-3-mini-128k-instruct

Mistral (use openai SDK with base_url=https://api.mistral.ai/v1, key=MISTRAL_API_KEY): mistral-large-latest, mistral-small-latest, codestral-latest, open-mistral-nemo, mistral-medium-latest, open-mixtral-8x7b, ministral-8b-latest

OpenRouter (use openai SDK with base_url=https://openrouter.ai/api/v1, key=OPENROUTER_API_KEY): openai/gpt-4o, anthropic/claude-3.5-sonnet, meta-llama/llama-3.3-70b-instruct, google/gemini-2.0-flash-001, mistralai/mixtral-8x7b-instruct, qwen/qwen-2.5-72b-instruct, deepseek/deepseek-r1

For each model: send prompt 'Hi', record time.time() before and after, latency = (after-before)*1000 ms. If a model errors, record latency as -1 and error message.

STEP 2 — REAL BENCHMARKS via Brave Search:
Use BRAVE_API_KEY env var to call https://api.search.brave.com/res/v1/web/search with query '<modelname> MMLU benchmark score site:paperswithcode.com OR huggingface.co' for the top 5 models. Extract any score number found. For models where search finds nothing, use known scores from your training data.

STEP 3 — WRITE RESULTS:
Save latency_results.json and benchmark_scores.json in the mission output directory.

STEP 4 — FINAL REPORT:
Write model_audit_report.md with a ranked table: columns = Provider, Model, Latency_ms, Benchmark_Score, Ratio. Sort by Ratio = benchmark_score/latency_ms descending. Models with latency=-1 go to bottom. Bold the top 3 winners.

## Mission ID
20260521-222959-write-and-run-a-pyth

## Files Changed
- missions/20260521-222959-write-and-run-a-pyth/acceptance.md
- missions/20260521-222959-write-and-run-a-pyth/audit.md
- missions/20260521-222959-write-and-run-a-pyth/design_review.md
- missions/20260521-222959-write-and-run-a-pyth/draft.md
- missions/20260521-222959-write-and-run-a-pyth/execution.md
- missions/20260521-222959-write-and-run-a-pyth/mission.md
- missions/20260521-222959-write-and-run-a-pyth/plan.md
- missions/20260521-222959-write-and-run-a-pyth/receipt.md
- missions/20260521-222959-write-and-run-a-pyth/repair.md
- missions/20260521-222959-write-and-run-a-pyth/research.md
- missions/20260521-222959-write-and-run-a-pyth/result.md
- missions/20260521-222959-write-and-run-a-pyth/scores.json
- missions/20260521-222959-write-and-run-a-pyth/state.json
- missions/20260521-222959-write-and-run-a-pyth/validation.md
- missions/20260521-222959-write-and-run-a-pyth/vision.md

## Commands Run
- `opencode run --print-logs --pure "Write and run a Python script real_model_audit.py that does ALL of the following with REAL API calls — no simulation, no random numbers:

STEP 1 — REAL PINGS (measure actual latency):
Use these exact SDKs and model IDs:

Groq (use groq Python SDK, key=GROQ_API_KEY): llama-3.3-70b-versatile, llama-3.1-8b-instant, mixtral-8x7b-32768, gemma2-9b-it, llama3-70b-8192, llama3-8b-8192, llama-guard-3-8b

Gemini (use google-generativeai SDK, key=GEMINI_API_KEY): gemini-2.0-flash, gemini-1.5-flash, gemini-1.5-pro, gemini-1.5-flash-8b, gemini-1.0-pro, gemini-2.0-flash-lite, gemini-2.5-flash-preview-05-20

NVIDIA NIM (use openai SDK with base_url=https://integrate.api.nvidia.com/v1, key=NVIDIA_API_KEY): meta/llama-3.3-70b-instruct, meta/llama-3.1-8b-instruct, mistralai/mistral-7b-instruct-v0.3, mistralai/mixtral-8x7b-instruct-v0.1, qwen/qwen2.5-coder-7b-instruct, google/gemma-3-27b-it, microsoft/phi-3-mini-128k-instruct

Mistral (use openai SDK with base_url=https://api.mistral.ai/v1, key=MISTRAL_API_KEY): mistral-large-latest, mistral-small-latest, codestral-latest, open-mistral-nemo, mistral-medium-latest, open-mixtral-8x7b, ministral-8b-latest

OpenRouter (use openai SDK with base_url=https://openrouter.ai/api/v1, key=OPENROUTER_API_KEY): openai/gpt-4o, anthropic/claude-3.5-sonnet, meta-llama/llama-3.3-70b-instruct, google/gemini-2.0-flash-001, mistralai/mixtral-8x7b-instruct, qwen/qwen-2.5-72b-instruct, deepseek/deepseek-r1

For each model: send prompt 'Hi', record time.time() before and after, latency = (after-before)*1000 ms. If a model errors, record latency as -1 and error message.

STEP 2 — REAL BENCHMARKS via Brave Search:
Use BRAVE_API_KEY env var to call https://api.search.brave.com/res/v1/web/search with query '<modelname> MMLU benchmark score site:paperswithcode.com OR huggingface.co' for the top 5 models. Extract any score number found. For models where search finds nothing, use known scores from your training data.

STEP 3 — WRITE RESULTS:
Save latency_results.json and benchmark_scores.json in the mission output directory.

STEP 4 — FINAL REPORT:
Write model_audit_report.md with a ranked table: columns = Provider, Model, Latency_ms, Benchmark_Score, Ratio. Sort by Ratio = benchmark_score/latency_ms descending. Models with latency=-1 go to bottom. Bold the top 3 winners."`

## Validation Status
```
# Validation
Decision: PASS

Evidence:
- execution_output_exists: pass
- mission_files_complete: pass
- no_command_failure: pass

Failures:
- none

```

## Audit Status
```
# Audit
Decision: PASS

Deterministic Checks:
- validation_passed: pass
- execution_non_empty: pass
- no_meta_analysis: pass
- no_command_failure: pass
- acceptance_addressed: pass
- tests_evidenced_if_needed: not_applicable

Provider Reviews:
- provider: gnome_keyring
  status: available
  useful: 
```

## Repair Status
```
# Repair


```

## Final Decision
PASS

## Remaining Risks
- Validation failed or has failures
- Audit failed or has blocking issues
