# OpenCode Execution Prompt

Run this from `/home/mohit/Desktop/director`.

```text
You are OpenCode, the heavy builder for Boss System.

Do not start coding from this prompt alone.

First read every file in:
/home/mohit/Desktop/director/opencode-godlevel-mission/

Pay special attention to:
/home/mohit/Desktop/director/opencode-godlevel-mission/08_FAILURES_TO_AVOID.md
/home/mohit/Desktop/director/opencode-godlevel-mission/09_INDUSTRY_GRADE_RULEBOOK.md
/home/mohit/Desktop/director/opencode-godlevel-mission/10_DEFINITION_OF_DONE.md

Then upgrade the current Mission OS according to those files.

Important facts already verified:
- healthcheck.py currently passes critical checks.
- final_test.py currently passes 10/10.
- simple task `director.run('echo hello_simple_test')` uses office `director` and creates no mission folder.
- serious task `director.run('Create a file foo.txt with text Hello')` currently creates a mission folder and foo.txt, but audit/judgment/scoring are shallow.

Your job:
- preserve what works
- add task board state
- expand mission folders
- add BuilderBrain context attempt
- add optional Brave research
- add design review gate
- add validation gate
- strengthen audit
- add final receipt
- add useful scores
- add one repair pass
- verify all acceptance criteria
- remove shallow/fake success from the current implementation
- prove success with filesystem checks and command output
- implement every required gate as a real artifact, not a placeholder
- make PASS impossible without validation, audit, judgment, receipt, and scores

Constraints:
- Do not install packages.
- Use ~/langgraph-env/bin/python.
- Do not write or print secrets.
- Do not delete existing mission folders.
- Do not break dashboard/API/MCP behavior.
- Keep changes surgical.

Before reporting done, run:
~/langgraph-env/bin/python -m py_compile director.py mission_compiler.py audit_panel.py result_judge.py provider_scores.py healthcheck.py final_test.py
~/langgraph-env/bin/python healthcheck.py
~/langgraph-env/bin/python final_test.py

Also run the simple and serious task tests in 05_TEST_PLAN.md.
Also run the anti-placeholder and artifact quality tests in 05_TEST_PLAN.md.

Do not report done if:
- audit only checks for the word error
- judge only trusts audit.md pass text
- result.md or receipt.md is empty
- scores.json is missing required fields
- impossible tasks can pass without evidence
- any required gate file is missing, empty, or placeholder-only
- final report omits exact command evidence

Final response must include:
- files changed
- tests run and exact pass/fail
- latest serious mission folder path
- final judgment from scores.json
- known remaining limitations
```
