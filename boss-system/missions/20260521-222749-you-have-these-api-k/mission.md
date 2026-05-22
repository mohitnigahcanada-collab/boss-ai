# Mission

User task:

```
You have these API keys already available as environment variables: GROQ_API_KEY, GEMINI_API_KEY, NVIDIA_API_KEY, MISTRAL_API_KEY, OPENROUTER_API_KEY. Step 1: For each provider (Groq, Gemini, NVIDIA NIM, Mistral, OpenRouter) write a Python script ping_models.py that lists 7 models per provider, sends a single short prompt to each model, and records latency in ms. Step 2: Run ping_models.py and save raw results to latency_results.json. Step 3: Using known public benchmark data (MMLU, HumanEval, MATH), create benchmark_scores.json mapping model names to scores. Step 4: Combine latency_results.json and benchmark_scores.json to produce model_audit_report.md — a ranked table sorted by (benchmark_score / latency_ms) ratio, best score + lowest latency wins. Show all 7 models per provider.
```

Output directory: /home/mohit/Desktop/director/boss-system/missions/20260521-222749-you-have-these-api-k
Place output files in the output directory.
