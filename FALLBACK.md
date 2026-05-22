# FALLBACK + UNSTICK INSTRUCTIONS

Read this fully. Do PART 1 first (the loop is stuck). Then PART 2.

---

## PART 1 — WHY NOTHING IS HAPPENING (diagnose NOW)

`selfbuild.py` calls `director.run(task)` → director spawns the `opencode`
CLI → `wait_for_log_result` blocks until the office log stops changing.
If "nothing happens" the office is hung, erroring silently, or waiting on
auth/input. Run these checks in order:

1. Look at the opencode office log:
   `cat ~/Desktop/director/boss-system/logs/office3.log`
2. Look at the director + selfbuild logs:
   `cat ~/Desktop/director/boss-system/logs/director.log`
   `cat ~/Desktop/director/boss-system/logs/selfbuild.log`
3. Test opencode standalone (does it even work?):
   `opencode run "print hello world in python"`
4. Check the Groq key is actually loaded:
   `source ~/.config/boss-system/load-keys.sh; echo "GROQ=${GROQ_API_KEY:0:8}"`

Likely causes + fix:
- **opencode hung / no model** → opencode needs a model flag or is waiting for
  input. Kill it, fix the spawn command, OR skip the CLI (see PART 2).
- **Groq rate-limited (429)** → office3.log will show a 429 / rate limit error.
  This is the main reason. Fix = PART 2.
- **wait_for_log_result timeout too long** → it can block up to 900s. Lower the
  opencode `timeout` in `model_router.py` heuristic route to 300.

If opencode is unreliable, the better path is PART 2: stop shelling out to the
opencode CLI for self-build and generate code directly via an API with a
fallback chain. That removes the CLI hang entirely.

---

## PART 2 — BUILD THE FALLBACK CHAIN

Groq free tier rate-limits fast. We have an NVIDIA key — one key, OpenAI-
compatible, access to many strong models, generous free tier. Build a pool
so a rate limit just rotates to the next provider.

### Create `~/Desktop/director/model_pool.py`

A single function `generate(prompt, system="")` that tries providers in order
and returns the first success. All providers are OpenAI-compatible — use the
`openai` SDK with different `base_url` + `api_key` + `model`.

Provider chain (in order):

1. **Groq** (free, fast)
   - base_url: `https://api.groq.com/openai/v1`
   - key: `secret-tool lookup service groq`  (or env `GROQ_API_KEY`)
   - model: `llama-3.3-70b-versatile`

2. **NVIDIA NIM** (free, many models — main fallback)
   - base_url: `https://integrate.api.nvidia.com/v1`
   - key: `secret-tool lookup service nvidia`  (or env `NVIDIA_API_KEY`)
   - models to try, in order:
     - `qwen/qwen2.5-coder-32b-instruct`   (best for code)
     - `meta/llama-3.3-70b-instruct`
     - `deepseek-ai/deepseek-r1`
     - `nvidia/llama-3.1-nemotron-70b-instruct`

3. **Gemini** (free tier, last resort)
   - use `secrets_helper.gemini_key()` + `langchain_google_genai`
   - model: `gemini-2.5-flash`

Rules:
- On HTTP 429 / rate limit / quota / timeout → catch, log, move to next.
- On NVIDIA, if one model 429s, try the next NVIDIA model before leaving NVIDIA.
- Log every attempt + which provider/model finally answered, to
  `boss-system/logs/model_pool.log`.
- Read keys via `secret-tool lookup service <name>`; if that fails fall back to
  the matching env var. Never hardcode keys.

### Wire it into self-build

In `selfbuild.py`, for each TASK: instead of (or before) calling
`director.run()` which shells to opencode, generate the file directly:
- build a prompt: "Write the complete file for: <task>. Output only code."
- `code = model_pool.generate(prompt)`
- strip ``` fences, write the file to its target path
- run a quick check (`python -c "import <module>"` or syntax check)
- log result to `boss-system/logs/selfbuild.log`, flip `- [ ]` to `- [x]`

This makes self-build CLI-free, rate-limit-proof, and fully free.

### Verify before running the whole queue

`~/langgraph-env/bin/python -c "import model_pool; print(model_pool.generate('say OK'))"`
Must print a response and the log must show which provider answered.

Then run: `~/langgraph-env/bin/python selfbuild.py`
