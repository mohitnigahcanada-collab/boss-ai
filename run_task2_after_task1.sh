#!/bin/bash
# Wait for task 1 (boss.py PID 17732) to finish, then run task 2
echo "Waiting for Task 1 (PID 17732) to complete..."
while kill -0 17732 2>/dev/null; do
    sleep 10
    echo "$(date '+%H:%M:%S') Task 1 still running..."
done
echo "Task 1 done. Starting Task 2..."

source ~/.config/boss-system/load-keys.sh 2>/dev/null || true

/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/boss.py "You are a token optimization researcher. Do ALL steps completely before writing the report.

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
Search the web for:
- 'Claude prompt caching how to enable 2025'
- 'OpenAI codex token optimization techniques'
- 'Gemini context caching reduce tokens'
- 'LLM token reduction zero quality loss techniques'
- 'AI agent token cost optimization production'
- 'prompt compression techniques benchmark 2025'
For every finding include the exact URL of the page.

STEP 4 - FIND TECHNIQUES SPECIFIC TO EACH TOOL:
For Claude Code: find prompt caching, context window management, system prompt reuse
For Codex: find ephemeral mode token behavior, how --ephemeral affects billing
For Antigravity/agy: find how --print mode saves tokens vs interactive, conversation pruning
For Gemini: find context caching API, automatic caching thresholds, implicit caching

STEP 5 - RANK BY IMPACT:
Rank every technique by: tokens saved per run, implementation difficulty, quality impact. Only include techniques with ZERO quality drop confirmed by source.

STEP 6 - FACT CHECK:
Mark every claim VERIFIED (URL or file confirmed) or UNVERIFIED.

STEP 7 - WRITE REPORT to /home/mohit/Desktop/boss_task_2.md:
Structure:
- Executive Summary (top 5 techniques, estimated savings %)
- Per-Tool Breakdown (Claude/Codex/agy/Gemini - specific techniques with URLs)
- Implementation Guide (exact code/config changes for Boss System)
- Ranked Techniques Table (technique, tool, tokens saved, difficulty, quality impact)
- Fact Check Log (every claim with source URL or UNVERIFIED)

Every claim needs a source. No guessing. Write to /home/mohit/Desktop/boss_task_2.md when done." 2>&1 | tee /home/mohit/Desktop/director/boss-system/logs/task2.log

echo "Task 2 complete. Check /home/mohit/Desktop/boss_task_2.md"
