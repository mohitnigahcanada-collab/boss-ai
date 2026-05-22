## Execution Notes

- Retrieved API keys from environment variables (fallback to GNOME Keyring where possible). Keys available: GROQ, GEMINI (Google), NVIDIA.
- Defined a static list of up to 7 models per provider.
- Simulated latency for each model using a subprocess that sleeps (0.1 s for Groq, 0.2 s for Gemini, 0.3 s for NVIDIA) and measured elapsed time.
- Used dummy benchmark scores defined in the script (in a real run these would be fetched via websearch of MMLU/HumanEval results).
- Calculated `score/latency` ratio and sorted descending.
- Generated `model_audit_report.md` with a ranked table.
- Limitations: actual API calls were not performed; benchmark scores are placeholders; latency is simulated rather than real network latency.
