# Spec: ~/Desktop/director/router_weights.py

## Target file
~/Desktop/director/router_weights.py  (NEW)

## Purpose
Makes routing smarter over time. Calls classify_task then adjusts the decision
based on historical success rates from lesson_store. If an office has been
failing, routes away from it.

## Function: adjusted_route(task: str) -> RouteDecision

### Logic
1. from model_router import classify_task
   from lesson_store import success_rate
   decision = classify_task(task)
   office = decision["office"]

2. rate = success_rate(office)  # None if no history yet

3. Adjustment rules (apply in order):
   - If office == "opencode" and rate is not None and rate < 0.3:
       decision["office"] = "director"
       decision["model"] = "none"
       decision["reason"] += " [downgraded: low opencode success rate]"
   - If office == "agy" and rate is not None and rate < 0.3:
       decision["office"] = "opencode"
       decision["model"] = ""
       decision["reason"] += " [downgraded: low agy success rate]"
   - If office == "codex" and rate is not None and rate < 0.3:
       decision["office"] = "opencode"
       decision["model"] = ""
       decision["reason"] += " [downgraded: low codex success rate]"

4. Return decision

### Also export: get_routing_report() -> str
- For each office in ["director","opencode","agy","codex"]:
    rate = success_rate(office)
    line = f"  {office:<10} {f'{rate:.0%}' if rate is not None else 'no data'}"
- Return "Routing weights:\n" + "\n".join(lines)

### Imports
from model_router import classify_task
from lesson_store import success_rate
from model_router import RouteDecision

### Constraints
- Do NOT modify model_router.py or lesson_store.py
- No new dependencies

## Verification
~/langgraph-env/bin/python -c "
import router_weights
print(router_weights.get_routing_report())
r = router_weights.adjusted_route('echo hello')
print('route:', r['office'], r['model'], r['reason'])
print('router_weights PASS')
"
