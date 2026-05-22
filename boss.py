#!/home/mohit/langgraph-env/bin/python
"""CLI driver for the Boss System."""
import argparse
import os
import sys

from director import run
from session_store import save_session, load_last, load_history


def cmd_last() -> None:
    record = load_last()
    if not record:
        print("No previous session.")
        sys.exit(1)
    print(f"Goal:    {record['goal']}")
    print(f"Office:  {record['office']}")
    print(f"Risk:    {record['risk']}")
    print(f"Time:    {record['ts']}")
    print("---")
    print(record.get("result", ""))


def cmd_history(limit: int = 10) -> None:
    records = load_history(limit)
    if not records:
        print("No session history.")
        return
    for r in records:
        status = "OK" if r.get("approved") else "PENDING"
        print(f"[{r['ts']}] {status}  {r['office']:12s}  {r['goal'][:80]}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Boss System CLI")
    parser.add_argument("goal", nargs="?", help="Task goal")
    parser.add_argument("--last", action="store_true", help="Show last session result")
    parser.add_argument("--history", type=int, nargs="?", const=10, default=0, help="Show session history")
    parser.add_argument("--mcp", action="store_true", help="Start the MCP server in HTTP/SSE mode")
    parser.add_argument("--resume", type=str, help="Resume a session from its ID")
    parser.add_argument("--mcp-stdio", action="store_true", help="Start the MCP server in stdio mode")
    parser.add_argument("--hitl", action="store_true",
                        help="Pause for WebSocket approval on high-risk tasks")
    parser.add_argument("--sandbox", action="store_true",
                        help="Run execution inside Docker sandbox")
    parser.add_argument("--multi", nargs="+", metavar="GOAL",
                        help="Run multiple goals in parallel via agent bus")
    args = parser.parse_args()
    if args.resume:
        from checkpointer import checkpointer
        state = checkpointer.get(args.resume)
        if state is None:
            print(f"No checkpoint found for session ID {args.resume}")
            sys.exit(1)
        import json
        print(json.dumps(state, indent=2))
        sys.exit(0)

    if args.mcp:
        import asyncio
        import director_mcp_server
        sys.argv = [sys.argv[0]]
        asyncio.run(director_mcp_server.main())
        return

    if args.mcp_stdio:
        import asyncio
        import director_mcp_server
        sys.argv = [sys.argv[0], "--stdio"]
        asyncio.run(director_mcp_server.main())
        return

    if args.last:
        cmd_last()
        return
    if args.history:
        cmd_history(args.history)
        return

    if args.multi:
        import asyncio
        from agent_bus import AgentNode, MessageBus

        async def _run_multi(goals):
            bus = MessageBus()
            results = {}

            async def _run_one(goal):
                import concurrent.futures
                loop = asyncio.get_event_loop()
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    state = await loop.run_in_executor(pool, lambda: run(goal))
                results[goal] = state.get("result", "")

            await asyncio.gather(*[_run_one(g) for g in goals])
            return results

        multi_results = asyncio.run(_run_multi(args.multi))
        for g, r in multi_results.items():
            print(f"\n=== Goal: {g} ===\n{r}")
        sys.exit(0)

    goal = args.goal if args.goal else input("Boss goal: ").strip()
    if not goal:
        sys.exit("No goal provided.")

    if args.hitl:
        os.environ["BOSS_HITL"] = "1"

    print(f"=== Boss goal: {goal} ===")

    try:
        state = run(goal, sandbox=args.sandbox)
    except Exception as exc:
        error_msg = str(exc).lower()
        print(f"ERROR: {exc}")
        if "rate_limit" in error_msg or "quota" in error_msg:
            print("\n⚠️  Claude rate limited — run: ~/Desktop/director/switch_ai.sh")
        sys.exit(1)

    office = state.get("office", "unknown")
    model = state.get("model", "unknown")
    route_reason = state.get("route_reason", "")
    risk = state.get("risk", "unknown")
    notes = state.get("approval_notes", "")

    print(f"Office:  {office}")
    print(f"Model:   {model}")
    print(f"Routing: {route_reason}")
    print(f"Risk:    {risk}")

    if not state.get("approved", False):
        print(f"\nPENDING APPROVAL — {notes}")
        answer = input("Approve and execute? [y/N]: ").strip().lower()
        if answer in ("y", "yes"):
            print("\nRe-running with Boss approval...")
            try:
                state = run(goal, force_approve=True, sandbox=args.sandbox)
            except Exception as exc:
                error_msg = str(exc).lower()
                print(f"ERROR: {exc}")
                if "rate_limit" in error_msg or "quota" in error_msg:
                    print("\n⚠️  Claude rate limited — run: ~/Desktop/director/switch_ai.sh")
                sys.exit(1)
            save_session(state, goal)
            print("---")
            print(state.get("result", ""))
            sys.exit(0)
        print("Execution cancelled.")
        sys.exit(2)

    save_session(state, goal)
    print("---")
    print(state.get("result", ""))
    sys.exit(0)


if __name__ == "__main__":
    main()
