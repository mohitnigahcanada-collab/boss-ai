# BUILD PLAN — Boss System Self-Build

Hand-off doc. You (Sonnet) execute this. Self-contained — you need nothing else.

## STRATEGY

Build 10% by hand. The system builds the other 90% itself with free models.

The key fact: `director.py` is ALREADY the self-improvement loop
(context → classify → risk → execute → report → learn). The offices already
execute. We are not building a system — we are turning the existing one on
and feeding it a task queue.

## WHAT EXISTS (verified)

- `~/Desktop/director/` has working code: `director.py`, `model_router.py`,
  `office_spawner.py`, `builderbrain_client.py`, `langflow_client.py`,
  `secrets_helper.py`. All real, not skeletons.
- `director.py` = LangGraph graph. `run(task)` invokes the whole loop.
- BuilderBrain is UP at `http://localhost:8765`.
- Offices are CLIs: `codex` (paid), `agy` (paid), `opencode` (FREE, Groq).
  Self-build must route to `opencode` to stay free.
- Nexus router at `~/Desktop/router` (port 4000) — optional, ignore for now.

## ENV DECISION

`director.py` imports `langgraph`. The `.venv` does NOT have it.
`~/langgraph-env` DOES (langgraph + langchain-google-genai + langchain-groq).
==> Run everything with `~/langgraph-env/bin/python`. Do NOT use `.venv`.

## THE 10% — BUILD THIS BY HAND

### Step 1 — Create dirs
```
mkdir -p ~/Desktop/director/boss-system/{logs,missions,lessons}
```

### Step 2 — Make offices headless
Edit `office_spawner.py`: in `spawn_office(...)` change the default
`use_wezterm: bool = True` to `use_wezterm: bool = False`.
(Autonomous loop must not pop terminal windows.)

### Step 3 — Smoke test the kernel
```
cd ~/Desktop/director && ~/langgraph-env/bin/python -c "import director"
```
If an import fails, install the missing package into langgraph-env:
`~/langgraph-env/bin/pip install secretstorage openai`
(both tiny/safe). Repeat until `import director` succeeds.

### Step 4 — Write `selfbuild.py` (~40 lines)
At `~/Desktop/director/selfbuild.py`. Spec:
- Read `TASKS.md`. Each pending task = a line starting with `- [ ]`.
- For each pending task, in order:
  - print `RUNNING: <task>`
  - call `director.run(task)` (import from `director`)
  - append result to `boss-system/logs/selfbuild.log` (timestamp + task + result)
  - if result text contains `"Needs user approval"` → print
    `PAUSED — needs approval: <task>` and STOP the loop.
  - else → flip that line in `TASKS.md` from `- [ ]` to `- [x]`.
- After loop: print `DONE — N tasks, M completed`.
- `python selfbuild.py` runs it. `--status` flag just prints counts.

### Step 5 — Write `TASKS.md`
At `~/Desktop/director/TASKS.md`. The 90% build queue. Use exactly this:
```
# Self-Build Queue

- [ ] Create ~/Desktop/director/capabilities.py: a registry module that imports builderbrain_client and office_spawner, and exposes a health() function returning a dict of each capability's status.
- [ ] Create ~/Desktop/director/report_writer.py: a module with summarize(log_path) that reads a log file and returns a short markdown summary of what happened.
- [ ] Create ~/Desktop/director/smoke_tests.py: a script that runs a harmless task ('echo hello') through director.run and asserts a result came back.
- [ ] Create ~/Desktop/director/lesson_analyzer.py: a module that reads boss-system/logs/selfbuild.log and prints how many tasks passed vs failed.
- [ ] Create ~/Desktop/director/mission_packet.py: a module with make_packet(objective, tasks, done_criteria) that returns a formatted mission markdown string.
- [ ] Create ~/Desktop/director/dashboard.py: a minimal Python http.server page on port 9000 showing contents of TASKS.md and selfbuild.log.
```

## RUN IT

```
cd ~/Desktop/director && ~/langgraph-env/bin/python selfbuild.py
```
Each task → `director.py` → routes to `opencode` (free Groq) → opencode
writes the file → loop continues. Risky tasks auto-pause (risk_node, built in).

## MONITORING

After selfbuild starts, spawn a Haiku sub-agent every few minutes to read
`boss-system/logs/selfbuild.log` + `TASKS.md` and report compact status.
Only escalate to the Boss on: a PAUSED approval, or completion.

## APPROVAL GATE

If selfbuild prints `PAUSED — needs approval`, stop and ask the Boss before
continuing. Do not auto-approve installs or destructive steps.

## AFTER SELF-BUILD (config phase — later, ask Boss first)

Swap free models for top models: route coding to `codex` (GPT-5.5),
research to `agy`. Wire MCP servers. Run `smoke_tests.py` full pass.
