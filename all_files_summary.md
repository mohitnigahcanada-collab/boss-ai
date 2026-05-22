# Boss System — All Files Summary & Map
**Date:** 2026-05-21

This document provides a structured map and detailed summaries of all files residing in the Boss System directory (`/home/mohit/Desktop/director/`).

---

## 🏗️ Architecture Overview

The Boss System is structured like a lightweight, local AI Operating System (AI OS) designed around the following concepts:
1. **Director (Kernel)**: The central nervous system (`director.py`, `boss.py`, `boss_stream.py`) that coordinates execution, manages state, checks risks, compiles outputs, and saves lessons.
2. **Model Router**: Directs tasks based on intent and difficulty to specific "offices" using LLM classification or deterministic heuristics.
3. **Offices (Workers)**: Task executors running in isolated environments:
   - **Office 1 (Codex)**: Complex coding via GPT-5.5.
   - **Office 2 (Antigravity/agy)**: Research/planning via Gemini.
   - **Office 3 (OpenCode)**: Quick, lightweight tasks via Groq/Qwen.
   - **Office 4 (Crew)**: Multi-agent planning/coding.
4. **Model Pool**: A fallback provider chain (Groq → NVIDIA NIM → Gemini) that manages model queries and rate limits transparently.
5. **Memory & Learning**: Log databases (`lesson_store.py`) and context pack APIs (`builderbrain_client.py`) that help the OS adapt routing weights dynamically.
6. **Interfaces**: Includes CLI tools, a Dark Web UI Dashboard (port 9000), an HTTP API (port 8001), and a 12-tool Model Context Protocol (MCP) server (port 8002) for external clients like Claude.ai.

---

## 🐍 Python Source Files (Root)

### `boss.py`
- **Purpose**: Main interactive CLI driver for the Boss System.
- **Key Functions**:
  - `main()`: Prompts the user for a goal, triggers the director, displays metadata (routing, model, risk, approval notes), handles interactive approval gates, and prints results.
  - `cmd_last()`: Displays the last executed session.
  - `cmd_history()`: Displays historical session logs.
- **Integration**: Wraps `director.py` and saves session logs using `session_store.py`.

### `director.py`
- **Purpose**: Main LangGraph orchestrator representing the Director Kernel.
- **Key Functions**:
  - `run()`: Entry point executing the compiled LangGraph.
  - `context_node()`: Fetches background context from BuilderBrain.
  - `classify_node()`: Runs LLM classification to assign the task to an office and model.
  - `risk_node()`: Analyzes and flags high-risk actions.
  - `execute_node()`: Executes tasks via `office_spawner.py` with fallback routing (`opencode` -> `director`).
  - `report_node()`: Truncates and formats outputs for display.
  - `learn_node()`: Stores outcomes and saves lessons.

### `boss_stream.py`
- **Purpose**: A streaming CLI variant of `boss.py` that runs execution tasks on a background thread while tailing office log outputs in real-time.
- **Key Functions**:
  - `_tail_log()`: Prints incoming lines from active office logs.
  - `_get_active_log()`: Extracts the running office from `missions/current.md` to tail its log.

### `model_router.py`
- **Purpose**: Routing engine that classifies user tasks into specific offices, models, and modes.
- **Key Functions**:
  - `classify_task()`: Integrates Gemini 2.5 Flash for classification.
  - `_shell_shortcut()`: Hardcodes immediate, deterministic routing of trivial shell commands (e.g. `ls`, `pwd`, `echo`) directly to the director to save LLM tokens.
  - `_heuristic_route()`: Provides a fallback classification mapping when LLMs are rate-limited or unavailable.
  - `_normalize_route()`: Normalizes inputs, flags, and timeouts, replacing hallucinated model names with per-office defaults.

### `model_pool.py`
- **Purpose**: Fallback service chain rotating API queries through multiple LLM providers (Groq Llama-3.3 → NVIDIA NIM models → Gemini 2.5 Flash) on rate limit detection.
- **Key Functions**:
  - `generate()`: Exposes a standard prompt text generation API that rotates providers dynamically.
  - `_try_groq()`, `_try_nvidia()`, `_try_gemini()`: Provider-specific execution functions utilizing keys retrieved via `secrets_helper.py`.

### `office_spawner.py`
- **Purpose**: Command generator and process launcher for specific worker offices, recording outputs to individual logs.
- **Key Functions**:
  - `spawn_office()`: Runs office scripts inside a subprocess or WezTerm.
  - `_office_script()`: Generates office-specific shell commands for:
    - **Codex (Office 1)**: `codex exec`
    - **Agy (Office 2)**: `agy --dangerously-skip-permissions`
    - **OpenCode (Office 3)**: `opencode run`
    - **Crew (Office 4)**: `crew_runner.py` (CrewAI)
  - `wait_for_log_result()`: Waits for the office log size to stabilize before returning results.

### `capabilities.py`
- **Purpose**: Capability registry verifying dependencies and checking health of BuilderBrain and office spawner logs.
- **Key Functions**:
  - `health()`: Compiles a health dictionary check mapping directories and endpoints.

### `report_writer.py`
- **Purpose**: Log analyzer formatting raw execution logs into compact Markdown summaries.
- **Key Functions**:
  - `summarize()`: Parses timestamps, logs counts per event level (INFO, WARNING, ERROR), and collects recent error messages.

### `smoke_tests.py`
- **Purpose**: Simple test execution runner asserting that `director.run("echo hello")` completes successfully.

### `lesson_analyzer.py`
- **Purpose**: Log parsing utility checking `selfbuild.log` to aggregate task pass/fail rates.

### `mission_packet.py`
- **Purpose**: Generates structured Markdown files for mission handoffs.
- **Key Functions**:
  - `make_packet()`: Formats objectives, sub-tasks, and done criteria checkboxes.

### `dashboard.py`
- **Purpose**: Minimal Python stdlib HTTP server running on port 9000 that serves a dark theme UI dashboard.
- **Key Functions**:
  - `do_GET()`: Routes queries to Home (active mission status, `TASKS.md` queue, tail of `selfbuild.log`), logs viewer, SSE streams for log tailing, and API endpoints.

### `selfbuild.py`
- **Purpose**: Code generation manager that parses pending tasks from `TASKS.md` and generates corresponding files.
- **Key Functions**:
  - `run_build()`: Main loop executing code creation.
  - `_run_opencode()`: Delegates code creation to the agentic `opencode` CLI.
  - `_syntax_ok()`: Uses Python's `ast.parse` to verify compiled files do not contain syntax errors.
  - `_extract_code()`: Extracts fenced code blocks from fallback `model_pool` generations if `opencode` fails.

### `session_store.py`
- **Purpose**: Handles persistence of active and past execution runs.
- **Key Functions**:
  - `save_session()`: Writes results to `current.json` and appends to `history.jsonl`.
  - `load_last()`, `load_history()`: Retrieves previous execution logs.

### `planner.py`
- **Purpose**: Task decomposer breaking complex goals into structured sub-tasks.
- **Key Functions**:
  - `decompose()`: Prompt generator calling `model_pool` to compile numbered task lists.
  - `IS_COMPLEX()`: Heuristic checking keywords and length to determine if a task needs decomposition.

### `mission_runner.py`
- **Purpose**: Sequential orchestrator for multi-step tasks.
- **Key Functions**:
  - `run_mission()`: Invokes direct execution for simple tasks or invokes `planner.decompose()` and loops over sub-tasks for complex ones.

### `lesson_store.py`
- **Purpose**: Appends and reads outcomes from a persistent JSONL registry.
- **Key Functions**:
  - `save()`: Writes a new lesson record.
  - `success_rate()`: Aggregates success rates per office.

### `router_weights.py`
- **Purpose**: Dynamic routing modifier using historical success rates from `lesson_store.py`.
- **Key Functions**:
  - `adjusted_route()`: Downgrades office routes (e.g. `opencode` → `director`, `agy` → `opencode`, `codex` → `opencode`) if their historical success rate is under 30%.

### `healthcheck.py`
- **Purpose**: Diagnostic checker printing status reports for all critical (director kernel, model pool) and non-critical services (BuilderBrain, dashboard, LangFlow, logs).

### `watchdog.py`
- **Purpose**: Active daemon checker that kills stalled office processes (no log changes for 10 minutes) and restarts them.
- **Key Functions**:
  - `main()`: Loop running every 30s that checks process life via `os.kill(pid, 0)` and file modification times. Reads/writes state from `watchdog_state.json`.

### `boss_api.py`
- **Purpose**: Runs a lightweight API server on port 8001 for remote commands.
- **Key Functions**:
  - `do_GET()`: Returns `/health` status, `/status` overview, and `/lessons` summaries.
  - `do_POST()`: Receives a goal JSON at `/task` and executes `run_mission()`.

### `self_upgrade.py`
- **Purpose**: Triggers sequential upgrade phases.
- **Key Functions**:
  - `main()`: Executes Phase 2 tasks (`TASKS_PHASE2.md`), calls `model_pool` to generate a custom `TASKS_PHASE3.md` list focused on autonomy and monitoring, and runs those through `selfbuild.py`.

### `final_test.py`
- **Purpose**: Comprehensive integration test verifying imports, echo tasks, model pool, planner, lesson stores, router weights, and syntax of all written modules.

### `langflow_service.py`
- **Purpose**: CLI manager that starts and stops LangFlow headless on port 7860 using `.venv-langflow` (currently stubbed).

### `crew_adapter.py` & `crew_runner.py`
- **Purpose**: Adapter running multi-agent tasks.
- **Key Functions**:
  - `run_crew()`: Invokes a subprocess executing a Researcher + Coder crew script if CrewAI is available in `.venv-crewai`. Otherwise, falls back to `model_pool` task execution.

### `director_mcp_server.py`
- **Purpose**: Main Model Context Protocol (MCP) server running on port 8002 via Starlette/Uvicorn, exposing 12 tools for Claude.ai or ChatGPT clients.
- **Exposed Tools**: `run_task`, `run_mission`, `get_status`, `get_lessons`, `list_offices`, `scan_project`, `read_file`, `save_goal`, `get_pending_goals`, `get_mission_history`, `run_healthcheck`, `trigger_self_upgrade`.

### `secrets_helper.py`
- **Purpose**: Secure keychain retriever.
- **Key Functions**:
  - `get_key()`: Retrieves matching secret credentials from the default collection of GNOME Keyring (via `secretstorage`).
  - `gemini_key()`, `groq_key()`, `brave_key()`: Specialized retrieval canditates.

### `simple_agent.py` & `multi_agent.py`
- **Purpose**: Legacy prototype scripts representing simple and multi-agent workflows.

---

## 📝 Documentation, Specs & Configuration Files (Root)

- **`AGENTS.md`**: Guide for OpenCode agents defining behavior constraints and context.
- **`ARCHITECTURE.md`**: Design roadmap defining the team vision, model routing table, and token-saving rules.
- **`BUILD_PLAN.md`**: Tactical blueprint outlining the initial kernel bootstrap steps.
- **`CODEX_BUILD_REPORT.md`**: Post-build summary documenting python dependencies and venv setups.
- **`FALLBACK.md`**: Technical specification detailing the `model_pool` multi-provider fallback requirements.
- **`OVERKILL_PLAN.md`**: Initial architecture draft for system integration design.
- **`TASKS.md`**: Task queue containing initial kernel setup checklists (6/6 completed).
- **`TASKS_PHASE2.md`**: Phase 2 queue containing routing weights, healthcheck, and watchdog checklists.
- **`openmemory.md`**: System state overview recording task checklists, MCP tools list, and known bugs.
- **`reality.md`**: Diagnostic review assessing what is running (BuilderBrain, MCP) and what is stubbed (LangFlow, CrewAI).
- **`opus_instructions.md`**: Diagnostic handoff plan providing a detailed list of bugs to fix (MCP Route→Mount, agy CLI meta-analysis).
- **`claude_boss_prompt.md`**: Project instructions template to copy-paste into Claude.ai.
- **`truememory.md`**: Clone of Claude's local memory profiling permissions setups, token-saving guides, and system states.
- **`switch_ai.sh`**: Helper shell script detailing fallbacks (Gemini CLI, ChatGPT Plus) when Claude.ai is rate-limited.
- **`requirements-director.txt`**: Python dependencies list for the primary Director environment.
- **`langgraph.json`**: Configuration file for LangGraph Studio.

---

## 📂 Subdirectories

### `boss-system/`
- Contains active configuration shell scripts, logs, sessions, and checklists.
- **`load-keys.sh`**: Queries the GNOME Keyring to export API keys for Gemini, Groq, Brave, and NVIDIA into the active shell.
- **`logs/`**: Log files for all offices (`office1.log`, `office2.log`, `office3.log`), the director (`director.log`), and selfbuild routines (`selfbuild.log`, `codex-build.log`, `model_pool.log`).
- **`missions/`**: Storage for `current.md` (active office task spec) and `2.0.md` (safe runtime mission objectives).
- **`lessons/`**: Persists `lessons.jsonl`.
- **`sessions/`**: Persists `current.json` and `history.jsonl`.

### `boss-system-kernel-2.0/`
- Documentation suite detailing the Next-Gen OS kernel architecture.
- **`README.md`**: Mapping file.
- **`01-operating-model.md`**: Defines roles (Boss, Director, BuilderBrain, Offices).
- **`02-kernel-architecture.md`**: Explains node graph state structures and health checks.
- **`03-capability-contracts.md`**: Capability definitions for integrations.
- **`04-runtime-environments.md`**: Isolation strategy using dedicated virtual environments.
- **`05-mission-system.md`**: Details plans, runs, and lessons.
- **`06-build-20-percent-self-build-80-percent.md`**: Details the bootstrap-and-evolve workflow.
- **`07-roadmap.md`**: Step-by-step roadmap from prototype to production.

### `build-specs/`
- Contains 18 specifications markdown files (`01-*` to `18-*`) plus `ACTION.md` detailing step-by-step requirements for every module built during the self-build process (e.g. streaming, watchdog, MCP setup, lesson store, etc.).
