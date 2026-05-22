# Vision Draft — Task Breakdown

Task: Access the GNOME Keyring via secrets_helper.py to find all stored AI API keys (OpenAI, Anthropic, Groq, Google, NVIDIA NIM, etc). For each API found: list up to 7 models, ping each model with a test prompt and record latency in ms. Then web-search benchmark scores (MMLU, HumanEval, or similar) for each model. Final output: a ranked table in model_audit_report.md sorted by benchmark_score/latency ratio — highest benchmark + lowest latency wins.

Assumed actions:
