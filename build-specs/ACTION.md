# ACTION: Build Boss System to 100% — ALL 15 Steps

## Context
Working directory: ~/Desktop/director/
Python: ~/langgraph-env/bin/python
Already built (DO NOT rebuild): director.py, boss.py, model_router.py,
model_pool.py, office_spawner.py, selfbuild.py, TASKS.md (all done),
capabilities.py, lesson_analyzer.py, mission_packet.py, report_writer.py,
smoke_tests.py, dashboard.py (basic version)

## Rules (apply to every step)
1. Read the spec file for that step FIRST — it has all exact details
2. Build exactly what the spec says — nothing more, nothing less
3. Run the verification command from the spec after building
4. If verify FAILS: fix → re-verify → then proceed
5. Never install packages outside the isolated venvs specified in specs 11+12
6. Only edit files explicitly named in each spec
7. Use ~/langgraph-env/bin/python for all Python runs EXCEPT specs 11 and 12
   which use their own isolated venv pythons

---

## STEP 1 — AGENTS.md
Read: ~/Desktop/director/build-specs/01-agents-md.md
Build: ~/Desktop/director/AGENTS.md
Verify: ls -la ~/Desktop/director/AGENTS.md && wc -l ~/Desktop/director/AGENTS.md

---

## STEP 2 — office_tester.py
Read: ~/Desktop/director/build-specs/02-office-tester.md
Build: ~/Desktop/director/office_tester.py
Verify: ~/langgraph-env/bin/python ~/Desktop/director/office_tester.py

---

## STEP 3 — boss_stream.py
Read: ~/Desktop/director/build-specs/03-streaming.md
Build: ~/Desktop/director/boss_stream.py
Verify: ~/langgraph-env/bin/python ~/Desktop/director/boss_stream.py "echo streaming_works"

---

## STEP 4 — planner.py + mission_runner.py
Read: ~/Desktop/director/build-specs/04-planner.md
Build: ~/Desktop/director/planner.py AND ~/Desktop/director/mission_runner.py
Verify:
  ~/langgraph-env/bin/python -c "
  import planner
  assert not planner.IS_COMPLEX('echo hello')
  assert planner.IS_COMPLEX('Build a REST API with JWT authentication')
  tasks = planner.decompose('Build a Python CLI tool that converts CSV to JSON')
  assert len(tasks) >= 1
  print('planner OK, tasks:', len(tasks))
  "
  ~/langgraph-env/bin/python -c "import mission_runner; print('mission_runner OK')"

---

## STEP 5 — dashboard.py upgrade
Read: ~/Desktop/director/build-specs/05-dashboard.md
Build: ~/Desktop/director/dashboard.py  (OVERWRITE existing completely)
Verify:
  ~/langgraph-env/bin/python ~/Desktop/director/dashboard.py &
  DASH_PID=$!
  sleep 2
  ~/langgraph-env/bin/python -c "
  import urllib.request,json
  d=json.loads(urllib.request.urlopen('http://localhost:9000/api/status').read())
  assert 'tasks_pending' in d
  print('dashboard OK:', d)
  "
  kill $DASH_PID 2>/dev/null

---

## STEP 6 — lesson_store.py + director.py patch
Read: ~/Desktop/director/build-specs/06-lesson-store.md
Build: ~/Desktop/director/lesson_store.py
Edit: ~/Desktop/director/director.py (ONLY learn_node — see spec for exact replacement)
Verify:
  ~/langgraph-env/bin/python -c "
  import lesson_store
  lesson_store.save('test','director','none',True,0.1,'ok')
  assert len(lesson_store.get_all()) >= 1
  print('lesson_store OK:', lesson_store.summary())
  "
  ~/langgraph-env/bin/python -c "import director; print('director import OK')"

---

## STEP 7 — TASKS_PHASE2.md + selfbuild --tasks flag
Read: ~/Desktop/director/build-specs/07-self-build-2.md
Build: ~/Desktop/director/TASKS_PHASE2.md
Edit: ~/Desktop/director/selfbuild.py (add --tasks flag only if missing)
Verify:
  ~/langgraph-env/bin/python ~/Desktop/director/selfbuild.py --tasks ~/Desktop/director/TASKS_PHASE2.md --status
  ~/langgraph-env/bin/python ~/Desktop/director/selfbuild.py --status

---

## STEP 8 — router_weights.py
Read: ~/Desktop/director/build-specs/08-router-weights.md
Build: ~/Desktop/director/router_weights.py
Verify:
  ~/langgraph-env/bin/python -c "
  import router_weights
  print(router_weights.get_routing_report())
  r = router_weights.adjusted_route('echo hello')
  print('route:', r['office'])
  print('router_weights OK')
  "

---

## STEP 9 — healthcheck.py
Read: ~/Desktop/director/build-specs/09-healthcheck.md
Build: ~/Desktop/director/healthcheck.py
Verify: ~/langgraph-env/bin/python ~/Desktop/director/healthcheck.py

---

## STEP 10 — watchdog.py
Read: ~/Desktop/director/build-specs/10-watchdog.md
Build: ~/Desktop/director/watchdog.py
Verify:
  ~/langgraph-env/bin/python -c "
  from watchdog import _log_stalled, _pid_alive, _load_state
  from pathlib import Path
  print('_pid_alive(0):', _pid_alive(0))
  print('state:', _load_state())
  print('watchdog OK')
  "

---

## STEP 11 — LangFlow isolated service
Read: ~/Desktop/director/build-specs/11-langflow.md
Build:
  a) Run the bash install commands (create .venv-langflow, pip install langflow)
  b) Create ~/Desktop/director/langflow_service.py
  c) Verify/update ~/Desktop/director/langflow_client.py URL
Verify:
  ~/Desktop/director/.venv-langflow/bin/python -c "import langflow; print('langflow OK')"
  ~/langgraph-env/bin/python langflow_service.py status

---

## STEP 12 — CrewAI isolated service + crew office
Read: ~/Desktop/director/build-specs/12-crewai.md
Build:
  a) Run bash install (create .venv-crewai, pip install crewai)
  b) Create ~/Desktop/director/crew_adapter.py
  c) Create ~/Desktop/director/crew_runner.py
  d) Edit office_spawner.py — add crew office to OFFICE_LOGS + _office_script
  e) Edit model_router.py — add "crew" to OFFICES set
Verify:
  ~/Desktop/director/.venv-crewai/bin/python -c "from crewai import Agent,Task,Crew; print('crewai OK')"
  ~/langgraph-env/bin/python -c "import office_spawner; print('crew' in office_spawner.OFFICE_LOGS)"
  ~/langgraph-env/bin/python -c "import ast; ast.parse(open('crew_adapter.py').read()); print('crew_adapter syntax OK')"

---

## STEP 13 — boss_api.py
Read: ~/Desktop/director/build-specs/13-boss-api.md
Build: ~/Desktop/director/boss_api.py
Verify:
  ~/langgraph-env/bin/python ~/Desktop/director/boss_api.py &
  API_PID=$!
  sleep 2
  ~/langgraph-env/bin/python -c "
  import urllib.request,json
  d=json.loads(urllib.request.urlopen('http://localhost:8001/health').read())
  assert d.get('ok')==True
  print('boss_api OK:', d)
  "
  kill $API_PID 2>/dev/null

---

## STEP 14 — self_upgrade.py
Read: ~/Desktop/director/build-specs/14-self-upgrade.md
Build: ~/Desktop/director/self_upgrade.py
Verify:
  ~/langgraph-env/bin/python -c "import ast; ast.parse(open('self_upgrade.py').read()); print('syntax OK')"
  ~/langgraph-env/bin/python -c "
  import self_upgrade
  content = self_upgrade.generate_phase3_tasks()
  assert '- [ ]' in content
  print('generate_phase3_tasks OK, length:', len(content))
  "

---

## STEP 15 — final_test.py (acceptance test)
Read: ~/Desktop/director/build-specs/15-final-acceptance.md
Build: ~/Desktop/director/final_test.py
Verify: ~/langgraph-env/bin/python ~/Desktop/director/final_test.py
# Must print: BOSS SYSTEM 100% OPERATIONAL

---

## FINAL DELIVERABLE
After all 15 steps, print this table:

| Step | File(s) | Status | Notes |
|------|---------|--------|-------|
| 1  | AGENTS.md | DONE/FAIL | |
| 2  | office_tester.py | DONE/FAIL | X/2 offices |
| 3  | boss_stream.py | DONE/FAIL | |
| 4  | planner.py + mission_runner.py | DONE/FAIL | |
| 5  | dashboard.py | DONE/FAIL | |
| 6  | lesson_store.py + director.py | DONE/FAIL | |
| 7  | TASKS_PHASE2.md + selfbuild | DONE/FAIL | |
| 8  | router_weights.py | DONE/FAIL | |
| 9  | healthcheck.py | DONE/FAIL | |
| 10 | watchdog.py | DONE/FAIL | |
| 11 | langflow venv + service | DONE/FAIL | |
| 12 | crewai venv + crew office | DONE/FAIL | |
| 13 | boss_api.py | DONE/FAIL | |
| 14 | self_upgrade.py | DONE/FAIL | |
| 15 | final_test.py | DONE/FAIL | X/10 checks |

Total: X/15 steps complete.
