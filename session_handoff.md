# Boss System Handoff & Session State

Welcome to the Boss System! If you are a new AI session stepping in, read this file to understand the exact current state of the project, what was just built, and what we are working on next.

---

## 1. Project Overview
The **Boss System** is an autonomous AI agent operating under `~/Desktop/director/`.
*   **Framework:** LangGraph (state machine).
*   **Orchestration:** `director.py` runs a sequential, locked graph pipeline (`app.invoke`).
*   **Current Architecture Nodes:** `context`, `classify`, `risk`, `design_review`, `vision` (sandbox), `execute`, `validate`, `audit`, `judge`, `repair`, `report`, `learn`.
*   **Safety Lock:** Due to multi-threading issues where tasks crashed the OS, `director.run()` is now protected by a global `threading.Lock()` to serialize execution.

---

## 2. Recent Major Updates (Just Built & Verified)
We just completed a major upgrade to make the system highly reliable and safe:
1.  **Bug #1 Fixed:** `validation_gate.py` has been fixed. It no longer checks for a hardcoded `foo.txt`. It now dynamically extracts target filenames and contents using regex and has a fallback to verify the newest file created.
2.  **Bug #2 Fixed:** `director.py` has a threading lock ensuring thread safety.
3.  **Vision Node (`vision_node.py`):** A predictive sandbox node has been created and wired into the graph:
    *   Wired as: `design_review` ➔ `vision` ➔ `execute` (conditional edge).
    *   If `chance_of_success` (calculated in `vision_node.py`) is `< 80`, the graph routes to `report` (blocking dangerous actions). If `chance_of_success >= 80`, it proceeds to `execute`.
    *   It checks for high-risk keywords (e.g. `rm -rf`, `delete`) and drops chance to `10%`.
    *   It checks for system tools (runs `npm -v` with a 5-second timeout).
    *   It writes `draft.md` and `vision.md` in the active mission folder.
4.  **Health Check Passed:** Running `healthcheck.py` reports the system is 100% stable and all nodes are functioning.

---

## 3. Where We Are (The "Money" Roadmap)
We are currently starting **Phase 1 (Make It Reliable)** of our monetization roadmap (`money.md`).
*   **The Strategy:** Instead of humans writing the code, the Boss System is going to **build itself**.
*   **Current Goal:** Setup **Task 1: The Model Audit** for the Boss System to execute.

---

## 4. Next Immediate Steps (For You, the New Agent)
You are taking over at the step where we want to run **Task 1 (Model Audit)**.

1.  **Understand the Spec:** Read `~/Desktop/director/self_build_specs/1_MODEL_AUDIT_SPEC.md`. This task requires the Boss System to:
    *   Access the local GNOME Keyring.
    *   Fetch active API keys.
    *   Ping sub-models for latency on NVIDIA NIM (NVIDIA's API).
    *   Web-search benchmarks.
    *   Synthesize a report (`model_audit_report.md`).
2.  **Recommended Model:** For coding speed and performance on NVIDIA NIM, the current selected best fast model is **`Qwen2.5-Coder-7B`** (lightning-fast, top-tier coding) or **`Llama-3.3-Nemotron-Super-49B`** (perfect tool-calling balance).
3.  **Action Plan:**
    *   Ensure the Vision node runs safely when this task is started.
    *   Help the user trigger `boss.py` to run `self_build_specs/1_MODEL_AUDIT_SPEC.md` and monitor its autonomous execution.
    *   Help debug any GNOME Keyring permission errors or API connectivity issues that arise during the audit.
