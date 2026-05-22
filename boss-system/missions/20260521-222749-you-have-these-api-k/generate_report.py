# generate_report.py
"""Generate a markdown audit report from latency and benchmark data.

Reads `latency_results.json` and `benchmark_scores.json` from the same
directory, computes a score‑to‑latency ratio, and writes `model_audit_report.md`
containing a sorted table (best ratio first).
"""

import json
import os
from typing import Dict, List, Tuple

BASE_DIR = os.path.dirname(__file__)

LATENCY_PATH = os.path.join(BASE_DIR, "latency_results.json")
BENCHMARK_PATH = os.path.join(BASE_DIR, "benchmark_scores.json")
REPORT_PATH = os.path.join(BASE_DIR, "model_audit_report.md")

def load_json(path: str) -> Dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def compute_rows(latency: Dict, scores: Dict) -> List[Tuple[str, str, int, int, float]]:
    rows = []
    for provider, models in latency.items():
        for model, lat_ms in models.items():
            score = scores.get(provider, {}).get(model)
            if score is None:
                continue
            ratio = score / lat_ms if lat_ms else 0
            rows.append((provider, model, lat_ms, score, ratio))
    # Sort by ratio descending (higher is better)
    rows.sort(key=lambda x: x[4], reverse=True)
    return rows

def format_markdown(rows: List[Tuple[str, str, int, int, float]]) -> str:
    header = "| Provider | Model | Latency (ms) | Benchmark Score | Score/Latency |\n|---|---|---|---|---|"
    lines = [header]
    for provider, model, lat, score, ratio in rows:
        lines.append(f"| {provider} | {model} | {lat} | {score} | {ratio:.3f} |")
    return "\n".join(lines)

def main():
    latency = load_json(LATENCY_PATH)
    scores = load_json(BENCHMARK_PATH)
    rows = compute_rows(latency, scores)
    markdown = format_markdown(rows)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("# Model Audit Report\n\n")
        f.write(markdown)
    print(f"Report written to {REPORT_PATH}")

if __name__ == "__main__":
    main()
