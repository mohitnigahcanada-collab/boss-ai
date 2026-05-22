"""Final Acceptance Test — confirms Boss System is 100% operational."""
import ast
import subprocess
import sys
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent
PYTHON = sys.executable

passed = 0
failed = 0
total = 10


def check(num: int, label: str, fn):
    global passed, failed
    try:
        fn()
        passed += 1
    except Exception as exc:
        print(f"[{num}] FAIL: {label} — {exc}")
        failed += 1


def main():
    # Check 1: core imports
    def _c1():
        import director, boss, model_router, model_pool, office_spawner
        import selfbuild, planner, mission_runner, lesson_store, router_weights
        import capabilities, dashboard, boss_api, boss_stream
        import watchdog, healthcheck, self_upgrade
        print("[1] PASS: all modules import")
    check(1, "core imports", _c1)

    # Check 2: boss.py echo task
    def _c2():
        from director import run
        state = run("echo final_test_PASS")
        assert "final_test_PASS" in state.get("result", ""), f"Got: {state.get('result')}"
        print("[2] PASS: director.run echo works")
    check(2, "director echo", _c2)

    # Check 3: model_pool generates
    def _c3():
        import threading
        result_holder = {"value": None}
        def _run():
            import model_pool
            result_holder["value"] = model_pool.generate("say the word MODELOK and nothing else")
        t = threading.Thread(target=_run, daemon=True)
        t.start()
        t.join(timeout=20)
        assert t.is_alive() is False, "model_pool timed out"
        assert result_holder["value"] and result_holder["value"].strip(), "Empty response"
        print(f"[3] PASS: model_pool → {result_holder['value'][:60].strip()}")
    check(3, "model_pool", _c3)

    # Check 4: planner decomposes
    def _c4():
        import planner
        tasks = planner.decompose("Build a Python REST API with authentication")
        assert len(tasks) >= 2
        print(f"[4] PASS: planner decomposed into {len(tasks)} tasks")
    check(4, "planner", _c4)

    # Check 5: lesson_store saves + reads
    def _c5():
        import lesson_store
        lesson_store.save("final_test", "director", "none", True, 0.1, "ok")
        data = lesson_store.get_all()
        assert len(data) >= 1
        print(f"[5] PASS: lesson_store has {len(data)} lessons")
    check(5, "lesson_store", _c5)

    # Check 6: router_weights runs
    def _c6():
        import router_weights
        r = router_weights.adjusted_route("echo test routing")
        assert r["office"] in {"director", "opencode", "agy", "codex", "crew"}
        print(f"[6] PASS: router_weights route={r['office']}")
    check(6, "router_weights", _c6)

    # Check 7: TASKS_PHASE2.md exists + selfbuild --tasks works
    def _c7():
        assert Path(DIRECTOR_DIR / "TASKS_PHASE2.md").exists(), "TASKS_PHASE2.md missing"
        r = subprocess.run(
            [PYTHON, "selfbuild.py", "--tasks", "TASKS_PHASE2.md", "--status"],
            capture_output=True, text=True, cwd=DIRECTOR_DIR,
        )
        assert r.returncode == 0
        print(f"[7] PASS: selfbuild --tasks: {r.stdout.strip()}")
    check(7, "selfbuild --tasks", _c7)

    # Check 8: capabilities.health() runs
    def _c8():
        import capabilities
        h = capabilities.health()
        assert isinstance(h, dict)
        print(f"[8] PASS: capabilities.health keys: {list(h.keys())}")
    check(8, "capabilities", _c8)

    # Check 9: office_spawner has crew office
    def _c9():
        import office_spawner
        assert "crew" in office_spawner.OFFICE_LOGS, "crew office missing from OFFICE_LOGS"
        print("[9] PASS: crew office registered")
    check(9, "crew office", _c9)

    # Check 10: all new files syntax OK
    def _c10():
        for f in ["langflow_service.py", "crew_adapter.py", "crew_runner.py", "watchdog.py",
                   "boss_api.py", "boss_stream.py", "self_upgrade.py", "final_test.py"]:
            fp = DIRECTOR_DIR / f
            if fp.exists():
                ast.parse(fp.read_text(encoding="utf-8"))
            else:
                raise AssertionError(f"{f} missing (Phase B not yet built)")
        print("[10] PASS: all new files syntax OK")
    check(10, "syntax check", _c10)

    print(f"\n{'='*40}")
    print(f"FINAL: {passed}/{total} checks PASSING")
    if passed == total:
        print("BOSS SYSTEM 100% OPERATIONAL")
    else:
        print(f"{total - passed} check(s) failed — review above")
        sys.exit(1)


if __name__ == "__main__":
    main()
