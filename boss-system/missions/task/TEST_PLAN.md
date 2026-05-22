# Test Plan

Use Python:

```bash
~/langgraph-env/bin/python
```

## Required Existing Tests

```bash
~/langgraph-env/bin/python /home/mohit/Desktop/director/healthcheck.py
~/langgraph-env/bin/python /home/mohit/Desktop/director/final_test.py
```

## Required New Tests

Simple task:

```text
echo hello
```

Expected:

- no new mission folder
- direct result

Serious coding task:

```text
create a tiny test mission that changes no production files
```

Expected:

- mission folder created
- mission files written
- OpenCode handoff prompt generated
- audit/result/scores written

Research task:

```text
research current OpenCode CLI agent docs and summarize
```

Expected:

- BuilderBrain checked
- Brave used
- research.md includes source URLs

Failed output simulation:

```text
force audit to fail on missing tests
```

Expected:

- judge returns FAIL or UNCERTAIN
- one repair prompt generated
- no endless loop

## Service Checks

```bash
curl -fsS http://127.0.0.1:8001/health
curl -fsS http://127.0.0.1:8002/health
curl -fsS http://127.0.0.1:9000/api/status
```

