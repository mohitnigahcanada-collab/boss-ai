# Mission

User task:

```
In boss-system/missions/20260521-222959-write-and-run-a-pyth/real_model_audit.py the get_benchmark_score() function is broken — Brave Search API requires the key in the HTTP header not as a query param. The correct call is: requests.get(url, params={'q': query, 'count': 5}, headers={'Accept': 'application/json', 'Accept-Encoding': 'gzip', 'X-Subscription-Token': BRAVE_API_KEY}, timeout=30). Also the snippet extraction logic needs to look at the description and title fields of results. After fixing the Brave call, also add a fallback dict of known MMLU scores for well-known models so that if Brave finds nothing the script still has a score. Known MMLU scores to hardcode: llama-3.3-70b-versatile=86.0, llama-3.1-8b-instant=73.0, gemini-2.5-flash-preview-05-20=89.4, gemini-1.5-pro=85.9, gemini-1.5-flash=78.9, gemini-1.0-pro=71.8, mistral-large-latest=84.0, mistral-small-latest=72.2, codestral-latest=78.0, ministral-8b-latest=69.0, meta/llama-3.3-70b-instruct=86.0, meta/llama-3.1-8b-instruct=73.0, openai/gpt-4o=88.7, anthropic/claude-3.5-sonnet=88.7, deepseek/deepseek-r1=90.8. After editing run the script with /home/mohit/langgraph-env/bin/python and save updated latency_results.json benchmark_scores.json and model_audit_report.md to the mission directory.
```

Output directory: /home/mohit/Desktop/director/boss-system/missions/20260521-223305-in-boss-system-missi
Place output files in the output directory.
