# Acceptance Criteria

- [ ] Serious tasks create a local mission folder.
- [ ] Simple shell/status tasks bypass mission creation.
- [ ] Mission folders include `mission.md`, `acceptance.md`, `plan.md`, `research.md`, `execution.md`, `audit.md`, `result.md`, and `scores.json`.
- [ ] OpenCode receives mission file paths, not raw casual prompts, for serious work.
- [ ] BuilderBrain is checked first for serious tasks.
- [ ] Brave is used only when current/external research is needed.
- [ ] GNOME Keyring secrets are never printed or written to files.
- [ ] Second-dimension audit checks serious OpenCode output.
- [ ] Failed audit triggers at most one repair pass.
- [ ] Scores are saved for executor and reviewers.
- [ ] Existing `healthcheck.py` still passes critical checks.
- [ ] Existing `final_test.py` still passes.
- [ ] Dashboard/API/MCP behavior is preserved.

