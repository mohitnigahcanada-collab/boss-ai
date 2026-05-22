# GPT Handoff Notes

Date: 2026-05-21
Root: `/home/mohit/Desktop/director`

## Conversation Timeline

1. User asked for Director MCP status.
   - Checked services and health.
   - Found Boss API `:8001` and dashboard `:9000` running.
   - Found Director MCP `:8002` was not listening.
   - Healthcheck showed core OK, BuilderBrain OK, Langflow skipped.

2. User asked to fix MCP.
   - Inspected `director_mcp_server.py`.
   - Confirmed code already used `Mount("/mcp", app=session_manager.handle_request)`.
   - Determined the issue was operational: MCP process was not running.
   - Started `director_mcp_server.py`.
   - Verified `/health` and MCP `initialize`.

3. User asked what the issue was.
   - Answered that it was not the old Route/Mount code bug.
   - Actual problem: no MCP process listening on `:8002`.

4. User asked whether BuilderBrain was connected as MCP.
   - Loaded `/home/mohit/.builderbrain/BOOTSTRAP.md`.
   - Checked Codex config.
   - Found only `boss-director` MCP configured:
     `http://100.88.189.53:8002/mcp`
   - Confirmed BuilderBrain REST status OK at `:8765`.
   - Checked `/mcp/brain_status`; got `404`.
   - Conclusion: BuilderBrain is available locally via REST/files/Director client, but not attached as its own MCP server.

5. User asked to test Director MCP with a Toronto weather/time task.
   - Called MCP `run_task`.
   - Independently checked Toronto baseline.
   - MCP transport worked, but `run_task` failed:
     `/bin/sh: Check: command not found`.
   - Found Director treated the natural-language sentence as shell.
   - Also saw Gemini quota `429 RESOURCE_EXHAUSTED` retries in logs.

6. User asked to fix the bug and use high-rate/fast APIs from GNOME Seahorse with fallback after one retry.
   - Inspected `model_router.py`, `director.py`, `model_pool.py`, and `secrets_helper.py`.
   - Patched routing to use `model_pool.generate()` instead of Gemini-only.
   - Patched `model_pool.py` for one retry on rate-limit errors, then provider fallback.
   - Patched Director so only safe shell commands go to `/bin/sh`.
   - Non-shell Director tasks now go to model pool.
   - Added Toronto weather/time direct info path.
   - Restarted MCP.
   - Verified direct Director and MCP tests.

7. User said MCP looks good but dumb and asked for assessment.
   - Answered that MCP transport is healthy, but Director still has real product issues:
     broad `run_task`, weak contracts, BuilderBrain endpoint mismatch, limited real tools, stale docs, manual process supervision, and soft error handling.

8. User asked to save work to `gpt.md`.
   - Created this file.
   - User clarified "all convo".
   - Added this conversation timeline.

## Current Status

- Boss API is running on `:8001`.
- Director MCP is running on `:8002`.
- Dashboard is running on `:9000`.
- BuilderBrain REST status is OK at `http://127.0.0.1:8765/status`.
- Langflow is still refused/skipped and treated as non-critical.

## MCP Status

Director MCP URL:

`http://100.88.189.53:8002/mcp`

Verified:

- `/health` returns `{"ok":true}`.
- MCP `initialize` returns server `director-mcp`.
- MCP `run_healthcheck` works.
- MCP `run_task` works for natural-language Director tasks after fixes below.

Current running MCP PID from last check:

`296348`

## Fixes Made

### 1. Director MCP Was Not Running

Initial issue: nothing was listening on `:8002`.

Fix:

- Started `director_mcp_server.py` with the Director Python environment.
- Confirmed `:8002` was listening.
- Confirmed `/health` and MCP initialize worked.

### 2. Natural-Language Tasks Were Treated As Shell

Failure observed through MCP:

```text
Director command failed with exit 127
/bin/sh: line 1: Check: command not found
/bin/sh: line 1: report: command not found
/bin/sh: line 1: and: command not found
```

Cause:

- `preferred_office=director` forced Director into shell execution.
- Normal sentences like "Check the weather..." were passed to `/bin/sh`.

Fix in `director.py`:

- Added `_is_safe_shell_task()`.
- Director now only shell-runs safe first-token commands like `echo`, `pwd`, `ls`, `date`, `whoami`, `cat`, `head`, `tail`, `wc`, `df`, `uptime`.
- Non-shell natural language now goes through `model_pool.generate()`.
- `_is_bad_result()` now treats `command not found` and `Director command failed` as bad output.

### 3. Router Was Gemini-Only

Issue:

- Routing used Gemini directly.
- Gemini quota `429 RESOURCE_EXHAUSTED` caused slow retries and blocking behavior.

Fix in `model_router.py`:

- Router now uses shared `model_pool.generate()`.
- This makes routing use the existing provider chain instead of Gemini-only.

### 4. Provider Retry/Fallback Rules

Fix in `model_pool.py`:

- OpenAI-compatible client uses `max_retries=1`.
- Gemini also uses `max_retries=1`.
- Provider loop retries rate-limit errors once, then falls back to the next provider.
- Current provider order remains:
  - Groq
  - NVIDIA models
  - Gemini

### 5. Toronto Weather/Time Smoke Test

Issue:

- After shell bug fix, model answer was generic and had no live weather access.

Fix in `director.py`:

- Added narrow `_answer_direct_info_task()` for Toronto weather/time/date requests.
- Uses `America/Toronto` local timezone.
- Uses `wttr.in` JSON for live Toronto weather.

Verified MCP output:

```text
Toronto weather now: Partly Cloudy , 12 C/54 F (feels like 11 C/53 F), humidity 50%, wind 9 km/h.
Toronto now: Thursday, May 21, 2026, 7:54 PM EDT
Toronto tomorrow: Friday, May 22, 2026, 7:54 PM EDT
```

## Files Changed

- `director.py`
- `model_router.py`
- `model_pool.py`
- `gpt.md`

## Verification Run

Syntax:

```bash
~/langgraph-env/bin/python -m py_compile director.py model_pool.py model_router.py director_mcp_server.py
```

Healthcheck:

```text
Critical: 2/2 OK
Non-critical: 3/4 OK
```

Final test:

```text
FINAL: 10/10 checks PASSING
BOSS SYSTEM 100% OPERATIONAL
```

MCP tests:

- Natural-language Director MCP test passed:

```text
mcp natural language path ok
```

- Toronto weather/time MCP test passed.

## Remaining Issues

- MCP transport works, but Director is still rough.
- `run_task` is too broad and needs real contracts.
- BuilderBrain status is OK, but context/propose/save endpoints used by `builderbrain_client.py` return `404`.
- Healthcheck does not validate real MCP tool quality.
- Weather/time support is currently a narrow Toronto direct path, not a general tool layer.
- MCP process was restarted manually with `setsid`; proper service supervision should be confirmed or added.
- Some docs/memory still mention the old Route/Mount bug even though `director_mcp_server.py` already uses `Mount("/mcp", app=session_manager.handle_request)`.

## Recommended Next Step

Create a small MCP contract test suite that checks:

- `initialize`
- `run_healthcheck`
- `get_status`
- safe shell task
- natural-language task
- Toronto weather/time task
- bad task/error behavior
- timeout/fallback behavior
- BuilderBrain endpoint behavior
