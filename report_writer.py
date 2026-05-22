import os
from datetime import datetime


def summarize(log_path: str) -> str:
    """Read a log file and return a short markdown summary of what happened."""
    if not os.path.exists(log_path):
        return f"# Log Summary\n\n**Error:** Log file not found at `{log_path}`"

    with open(log_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    total_lines = len(lines)
    if total_lines == 0:
        return "# Log Summary\n\n**Status:** Empty log file."

    # Count log levels
    levels = {"ERROR": 0, "WARN": 0, "WARNING": 0, "INFO": 0, "DEBUG": 0}
    timestamps = []
    error_messages = []
    warn_messages = []

    for line in lines:
        line_upper = line.upper()
        for level in levels:
            if level in line_upper:
                levels[level] += 1
                break

        # Try to extract timestamps (common formats)
        for part in line.split():
            if part.startswith("20") and len(part) >= 10:
                try:
                    ts = part[:19].replace("T", " ")
                    datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
                    timestamps.append(ts)
                except ValueError:
                    pass

        if "ERROR" in line_upper:
            error_messages.append(line.strip())
        elif "WARN" in line_upper or "WARNING" in line_upper:
            warn_messages.append(line.strip())

    # Build summary
    summary_parts = ["# Log Summary\n"]

    # Time range
    if timestamps:
        summary_parts.append(f"- **Time range:** `{timestamps[0]}` → `{timestamps[-1]}`")
    summary_parts.append(f"- **Total lines:** {total_lines}")

    # Level counts
    summary_parts.append("\n## Event Counts\n")
    summary_parts.append("| Level | Count |")
    summary_parts.append("|-------|-------|")
    for level in ["ERROR", "WARNING", "INFO", "DEBUG"]:
        count = levels[level] + levels.get("WARN", 0) if level == "WARNING" else levels[level]
        summary_parts.append(f"| {level} | {count} |")

    # Errors
    if error_messages:
        summary_parts.append("\n## Recent Errors\n")
        for msg in error_messages[-5:]:
            summary_parts.append(f"- `{msg}`")

    # Warnings
    if warn_messages:
        summary_parts.append("\n## Recent Warnings\n")
        for msg in warn_messages[-5:]:
            summary_parts.append(f"- `{msg}`")

    return "\n".join(summary_parts)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        print(summarize(sys.argv[1]))
    else:
        print("Usage: python report_writer.py <log_path>")