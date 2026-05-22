# SPEC 1: Create `vision_node.py`

## Objective
Create a new file called `vision_node.py` in `/home/mohit/Desktop/director/`. This file will serve as the "Predictive Sandbox" for the Boss System.

## Requirements

1. **Imports:** 
   - You will need `os`, `json`, and `subprocess`.
   - Import `logger` from the main project if needed.

2. **Function Signature:**
   ```python
   def vision_node(state: dict) -> dict:
   ```

3. **Core Logic:**
   - Extract `user_task` and `mission_path_str` (if available) from the state.
   - If `mission_path_str` is not in state, just return early: `return {}`
   - Create a dummy file called `draft.md` in the mission directory containing a simple textual breakdown of the task.
   - Run a static environment check: if "npm" is in `user_task.lower()`, check if `npm -v` succeeds (using `subprocess` with a timeout).
   - Calculate a dummy "Chance of Success". (For now, return `85` if no obvious blocking keywords exist, and `10` if it detects high-risk words like `rm -rf`).
   - Create a file called `vision.md` in the mission directory that logs:
     - The assumed files to be touched.
     - Environment test results.
     - Final Chance of Success percentage.

4. **Return State:**
   - Update the state to indicate vision is complete: `{"chance_of_success": 85}` (or whatever integer was calculated).

## Execution
Write the complete, clean python code for `vision_node.py`. DO NOT modify any other files in this step. Ensure it complies with `0_STRICT_RULES.md`.
