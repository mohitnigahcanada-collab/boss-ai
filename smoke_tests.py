"""Smoke tests for the Director graph."""
import sys

from director import run


def test_echo_hello():
    """Run a harmless 'echo hello' task and assert a result came back."""
    state = run("echo hello")

    assert "result" in state, "Director state should contain 'result' key"
    result = state["result"]

    assert result, f"Expected non-empty result, got: {result!r}"
    assert isinstance(result, str), f"Expected result to be str, got {type(result).__name__}"

    print(f"PASSED: echo hello returned result ({len(result)} chars)")
    print(f"  result: {result.strip()[:200]!r}")


if __name__ == "__main__":
    try:
        test_echo_hello()
        print("\nAll smoke tests passed.")
    except Exception as e:
        print(f"\nSmoke test FAILED: {e}", file=sys.stderr)
        sys.exit(1)
