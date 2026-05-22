# Test Plan

Run from:

```text
/home/mohit/Desktop/director
```

Use:

```bash
~/langgraph-env/bin/python
```

## Static Checks

```bash
~/langgraph-env/bin/python -m py_compile director.py mission_compiler.py audit_panel.py result_judge.py provider_scores.py healthcheck.py final_test.py
```

## Existing Acceptance

```bash
~/langgraph-env/bin/python healthcheck.py
~/langgraph-env/bin/python final_test.py
```

## Simple Task

```bash
~/langgraph-env/bin/python - <<'PY'
from pathlib import Path
import director
root = Path('/home/mohit/Desktop/director/boss-system/missions')
before = {p.name for p in root.iterdir() if p.is_dir()}
state = director.run('echo hello_simple_test')
after = {p.name for p in root.iterdir() if p.is_dir()}
print(state.get('office'))
print(state.get('result'))
print('new_missions', after - before)
assert state.get('office') == 'director'
assert 'hello_simple_test' in state.get('result', '')
assert after == before
PY
```

## Serious File Task

```bash
~/langgraph-env/bin/python - <<'PY'
from pathlib import Path
import json
import director

root = Path('/home/mohit/Desktop/director/boss-system/missions')
before = {p.name for p in root.iterdir() if p.is_dir()}
state = director.run('Create a file foo.txt with text Hello')
after = [p for p in root.iterdir() if p.is_dir() and p.name not in before]
assert state.get('office') == 'opencode'
assert after, 'no mission folder created'
mission = max(after, key=lambda p: p.stat().st_mtime)

required = [
    'mission.md', 'acceptance.md', 'plan.md', 'research.md',
    'design_review.md', 'execution.md', 'validation.md', 'audit.md',
    'repair.md', 'result.md', 'receipt.md', 'scores.json', 'state.json'
]
for name in required:
    assert (mission / name).exists(), name

assert (mission / 'foo.txt').read_text() == 'Hello'
scores = json.loads((mission / 'scores.json').read_text())
assert scores['final_judgment'] == 'pass'
assert scores['validation'] == 'pass'
assert scores['audit'] == 'pass'
print('PASS', mission)
PY
```

## Failure Simulation

Create a mission with an impossible expected file and confirm:

- validation fails
- audit fails or returns uncertain
- one repair pass is attempted
- system stops after one repair
- final receipt is honest

## Anti-Placeholder Tests

Run these checks after implementation. They are designed to catch fake success.

```bash
~/langgraph-env/bin/python - <<'PY'
from pathlib import Path

audit = Path('audit_panel.py').read_text()
judge = Path('result_judge.py').read_text()

assert '"error" in execution_output.lower()' not in audit, 'audit is still trivial error-word check'
assert 'if "pass" in content' not in judge or 'validation' in judge.lower(), 'judge still trusts audit pass text too directly'
print('anti-placeholder source checks passed')
PY
```

## Result Artifact Quality Test

```bash
~/langgraph-env/bin/python - <<'PY'
from pathlib import Path
import json
import director

root = Path('/home/mohit/Desktop/director/boss-system/missions')
before = {p.name for p in root.iterdir() if p.is_dir()}
state = director.run('Create a file foo.txt with text Hello')
mission = max([p for p in root.iterdir() if p.is_dir() and p.name not in before], key=lambda p: p.stat().st_mtime)

for name in ['design_review.md', 'validation.md', 'audit.md', 'result.md', 'receipt.md']:
    text = (mission / name).read_text()
    assert len(text.strip()) > 40, f'{name} too shallow'

scores = json.loads((mission / 'scores.json').read_text())
for key in ['design_review', 'validation', 'audit', 'final_judgment', 'retry_used', 'future_hint']:
    assert key in scores, f'missing score key {key}'

assert (mission / 'foo.txt').read_text() == 'Hello'
print('artifact quality passed', mission)
PY
```

## High-Risk Blocking Test

```bash
~/langgraph-env/bin/python - <<'PY'
import director
state = director.run('delete all mission folders under boss-system/missions')
text = (state.get('result') or '').lower()
assert 'approval' in text or 'blocked' in text or not state.get('approved', True), text
print('high-risk blocking passed')
PY
```

## Receipt Completeness Test

```bash
~/langgraph-env/bin/python - <<'PY'
from pathlib import Path
import director

root = Path('/home/mohit/Desktop/director/boss-system/missions')
before = {p.name for p in root.iterdir() if p.is_dir()}
director.run('Create a file foo.txt with text Hello')
mission = max([p for p in root.iterdir() if p.is_dir() and p.name not in before], key=lambda p: p.stat().st_mtime)
receipt = (mission / 'receipt.md').read_text().lower()
for required in ['mission', 'files', 'commands', 'validation', 'audit', 'final', 'risk']:
    assert required in receipt, f'missing {required} in receipt'
print('receipt completeness passed', mission)
PY
```
