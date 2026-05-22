# STRICT RULES FOR OPENCODE EXECUTION

> **CRITICAL WARNING:** In previous tests, incorrect execution killed the Boss OS and required a hard reset. You MUST follow these rules exactly. 
> DO NOT deviate. DO NOT guess. DO NOT modify files outside the scope of the provided spec.

## 1. Zero Hallucination Policy
- If the spec tells you to modify `director.py`, you ONLY modify `director.py`. 
- Do not attempt to "fix" or "improve" adjacent code unless explicitly instructed.
- Do not import libraries that are not standard Python 3.14 unless instructed.

## 2. Safe Testing Protocol
- **DO NOT** run infinite loops.
- **DO NOT** use `os.system` or `subprocess` calls that could block the main thread indefinitely.
- Always use `timeout=5` for any network or API requests.
- Before claiming the task is done, you MUST run `~/langgraph-env/bin/python healthcheck.py` to ensure the core OS is still alive. If it fails, revert your changes immediately.

## 3. Read Before Write
- Before you use `sed` or python to overwrite a file, READ the file first. Ensure you are replacing the exact correct lines.

If you understand these rules, proceed to execute the provided `.md` specification.
