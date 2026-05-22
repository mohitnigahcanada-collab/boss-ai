# Definition Of Done

OpenCode may report done only if every item below is true.

## Required Implementation

- [ ] Simple task path still bypasses Mission OS.
- [ ] Serious task path creates a mission folder.
- [ ] Mission board state exists and transitions through gates.
- [ ] Mission folder contains all required files.
- [ ] BuilderBrain status and context attempt are recorded.
- [ ] Brave research is used or explicitly skipped with reason.
- [ ] Design review gate can block bad specs.
- [ ] OpenCode handoff prompt is recorded.
- [ ] Validation is based on real checks.
- [ ] Audit is stronger than string matching.
- [ ] Judge uses design review, validation, audit, and scores.
- [ ] Repair pass is implemented and capped at one.
- [ ] Receipt is written and useful.
- [ ] Scores are useful for future routing.
- [ ] Provider failures are handled without crashing.

## Required Tests

OpenCode must run and paste exact result summaries for:

```bash
~/langgraph-env/bin/python -m py_compile director.py mission_compiler.py audit_panel.py result_judge.py provider_scores.py healthcheck.py final_test.py
~/langgraph-env/bin/python healthcheck.py
~/langgraph-env/bin/python final_test.py
```

OpenCode must also run the tests in:

```text
/home/mohit/Desktop/director/opencode-godlevel-mission/05_TEST_PLAN.md
```

## Required Final Report

Final report must include:

- changed files
- exact tests run
- exact pass/fail status
- latest serious mission folder path
- latest `scores.json`
- latest `receipt.md` summary
- remaining limitations
- whether acceptance is fully met

## Automatic Failure

The task is failed if:

- `healthcheck.py` fails critical checks
- `final_test.py` fails
- simple task creates a mission folder
- `foo.txt` test does not produce exact `Hello`
- `receipt.md` is missing or weak
- `scores.json` lacks required keys
- audit is still trivial
- judge is still trivial
- OpenCode reports done without evidence

