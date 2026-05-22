# Mission

User task:

```
Fix the file boss-system/missions/20260521-222959-write-and-run-a-pyth/real_model_audit.py — the function measure_latency_openai() uses the deprecated openai.ChatCompletion.create() which fails with APIRemovedInV1 in openai>=1.0.0.

Replace it with the new client-based API:
  client = openai.OpenAI(api_key=api_key, base_url=base_url)
  response = client.chat.completions.create(model=model_name, messages=[{'role':'user','content':'Hi'}], max_tokens=1)

Make sure each call creates its own client instance with the correct api_key and base_url for that provider. After fixing, run the script with /home/mohit/langgraph-env/bin/python to execute real pings against all 5 providers. The script must overwrite latency_results.json and model_audit_report.md in the same directory with real measured latencies (not -1). Gemini already works via requests — do not change that function.
```

Output directory: /home/mohit/Desktop/director/boss-system/missions/20260521-223124-fix-the-file-boss-sy
Place output files in the output directory.
