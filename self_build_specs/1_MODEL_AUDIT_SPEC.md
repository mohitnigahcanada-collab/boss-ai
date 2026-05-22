# TASK 1: THE ULTIMATE MODEL AUDIT

## Objective
Write a Python script (`model_audit.py`) that accesses the local GNOME Keyring, extracts API keys for AI providers, pings their sub-models for latency, researches their benchmarks online, and categorizes them into a final Markdown report.

## Step 1: System Integration (GNOME Keyring)
- Use the standard `secretstorage` library (or `subprocess` calling `secret-tool` if easier) to fetch all stored API keys for AI providers (e.g., Gemini, Groq, NVIDIA, OpenAI, Anthropic).

## Step 2: Network & Latency Testing
- For each API key found, query the provider's `/models` REST endpoint to fetch the list of available sub-models.
- Ping each sub-model with a basic prompt (e.g., "Hello").
- Record the response latency in milliseconds.
- *Strict Rule: Use `timeout=10` for all requests. Do not hang indefinitely.*

## Step 3: Web Research (Benchmarks)
- Use a web search tool/API (e.g., Brave) or scrape standard benchmark sites to look up the official scores for each responding model.
- Target Benchmarks: **SWE-bench** (Coding/Agents), **HumanEval** (Coding), and **MATH/MMLU** (Reasoning).

## Step 4: Categorization & Reporting
- Synthesize the data and generate a file named `model_audit_report.md`.
- Group the models into distinct categories (e.g., "Fast/Cheap", "Deep Reasoning", "Best Coding Agent").
- Declare a "Winner" in each category based on latency and benchmark scores.

## Final Verification
- Run your script. Ensure it successfully produces `model_audit_report.md` without crashing.
