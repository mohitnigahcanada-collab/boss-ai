import os
import sys
import json
from director import run
from session_store import save_session

goal = """You are a token optimization researcher. Do ALL steps completely before writing the report.

STEP 1 - UNDERSTAND THE TOOLS:
You work with these AI tools daily: Claude Code (claude-code CLI), OpenAI Codex (codex CLI), Antigravity/agy CLI, Gemini CLI. Research how each one counts and charges tokens.

STEP 2 - SEARCH GITHUB FOR TOKEN SAVING TECHNIQUES:
Search and read these GitHub repos and their issues/discussions:
- anthropics/anthropic-sdk-python (search issues for 'token', 'cost', 'caching', 'prompt caching')
- openai/openai-python (search for 'token optimization', 'caching')
- BerriAI/litellm (token tracking and cost reduction)
- microsoft/guidance (structured generation to cut tokens)
- prompt-compression techniques repos
For each finding include the EXACT GitHub URL.

STEP 3 - WEB SEARCH:
Search the web for: 'Claude prompt caching how to enable 2025', 'OpenAI codex token optimization techniques', 'Gemini context caching reduce tokens', 'LLM token reduction zero quality loss techniques', 'AI agent token cost optimization production', 'prompt compression techniques benchmark 2025'. For every finding include the exact URL.

STEP 4 - FIND TECHNIQUES SPECIFIC TO EACH TOOL:
For Claude Code: prompt caching, context window management, system prompt reuse
For Codex: ephemeral mode token behavior, how --ephemeral affects billing
For Antigravity/agy: how --print mode saves tokens vs interactive, conversation pruning
For Gemini: context caching API, automatic caching thresholds, implicit caching

STEP 5 - RANK BY IMPACT:
Rank every technique by: tokens saved per run, implementation difficulty, quality impact. Only include techniques with ZERO quality drop confirmed by source.

STEP 6 - FACT CHECK:
Mark every claim VERIFIED (URL confirmed) or UNVERIFIED.

STEP 7 - WRITE REPORT to /home/mohit/Desktop/boss_task_2.md with structure:
- Executive Summary (top 5 techniques, estimated savings %)
- Per-Tool Breakdown (Claude/Codex/agy/Gemini - specific techniques with URLs)
- Implementation Guide (exact code/config changes for Boss System)
- Ranked Techniques Table (technique, tool, tokens saved, difficulty, quality impact)
- Fact Check Log (every claim with source URL or UNVERIFIED)

Every claim needs a source. No guessing. Write to /home/mohit/Desktop/boss_task_2.md when done."""

print("Starting task execution with Boss force_approve override...")
try:
    state = run(goal, force_approve=True)
    save_session(state, goal)
    print("SUCCESS: Session saved.")
    print("---")
    # Clean keys that are not json serializable for printing
    clean_state = {k: v for k, v in state.items() if isinstance(v, (str, int, float, bool, list, dict)) or v is None}
    print(json.dumps(clean_state, indent=2))
except Exception as exc:
    print(f"ERROR running director: {exc}")
    sys.exit(1)
