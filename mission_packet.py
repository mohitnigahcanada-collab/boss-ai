def make_packet(objective: str, tasks: list[str], done_criteria: list[str]) -> str:
    """Return a formatted mission markdown string."""
    lines = [
        "# Mission Brief",
        "",
        "## Objective",
        "",
        objective,
        "",
        "## Tasks",
        "",
    ]
    for i, task in enumerate(tasks, 1):
        lines.append(f"{i}. {task}")
    lines.append("")
    lines.append("## Done Criteria")
    lines.append("")
    for i, criterion in enumerate(done_criteria, 1):
        lines.append(f"- [ ] {criterion}")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    sample = make_packet(
        objective="Build a CLI todo app",
        tasks=[
            "Parse command-line arguments",
            "Implement add/remove/list commands",
            "Persist tasks to JSON file",
        ],
        done_criteria=[
            "All commands work end-to-end",
            "Tests pass with 100% coverage",
            "README updated with usage examples",
        ],
    )
    print(sample)