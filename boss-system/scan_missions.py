import os
import re
from pathlib import Path

def main():
    missions_dir = Path("/home/mohit/Desktop/director/boss-system/missions")
    if not missions_dir.exists():
        print("Missions directory not found.")
        return

    results = []
    dir_pattern = re.compile(r"^\d{8}-\d{6}-")

    for folder in sorted(missions_dir.iterdir()):
        if folder.is_dir() and dir_pattern.match(folder.name):
            mission_id = folder.name
            
            # Read task/original request
            task_str = "(Unknown Task)"
            mission_md = folder / "mission.md"
            if mission_md.exists():
                content = mission_md.read_text(errors="replace")
                m = re.search(r"User task:\s*\n*```\s*\n(.*?)\n```", content, re.DOTALL)
                if m:
                    task_str = m.group(1).strip().replace("\n", " ")
                else:
                    lines = content.splitlines()
                    if len(lines) > 3:
                        task_str = " ".join([l.strip() for l in lines[2:6] if l.strip()])
            
            # Read receipt decision
            decision = "UNKNOWN"
            office = "UNKNOWN"
            
            receipt_md = folder / "receipt.md"
            if receipt_md.exists():
                rc = receipt_md.read_text(errors="replace")
                m_dec = re.search(r"## Final Decision\s*\n*(.*?)\n", rc)
                if m_dec:
                    decision = m_dec.group(1).strip()
                m_off = re.search(r"Office:\s*(.*?)\n", rc)
                if m_off:
                    office = m_off.group(1).strip()
            
            result_md = folder / "result.md"
            if decision == "UNKNOWN" and result_md.exists():
                rc = result_md.read_text(errors="replace")
                m_dec = re.search(r"Decision:\s*(.*?)\n", rc)
                if m_dec:
                    decision = m_dec.group(1).strip()
            
            results.append({
                "id": mission_id,
                "task": task_str[:70] + ("..." if len(task_str) > 70 else ""),
                "office": office,
                "decision": decision
            })

    print("| Mission ID | Routed Office | Final Decision | Task / Objective |")
    print("| :--- | :--- | :--- | :--- |")
    for r in results:
        # Avoid showing safety-hazard tests that have long strings or dummy text
        task_clean = r["task"].replace("|", "\\|")
        print(f"| `{r['id']}` | `{r['office']}` | **{r['decision']}** | {task_clean} |")

if __name__ == "__main__":
    main()
