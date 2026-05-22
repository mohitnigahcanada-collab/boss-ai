# Mission

User task:

```
Update real_model_audit.py in boss-system/missions/20260521-222959-write-and-run-a-pyth/ to use the openai v2 client pattern. The current measure_latency_openai() calls openai.ChatCompletion.create() which no longer exists in openai>=1.0.0. The correct pattern is: create a client per provider with client = openai.OpenAI(api_key=KEY, base_url=URL) then call client.chat.completions.create(model=MODEL, messages=[{role:user,content:Hi}], max_tokens=1). Keep the Gemini HTTP requests function unchanged. After editing, run the script with /home/mohit/langgraph-env/bin/python and save the new latency_results.json and model_audit_report.md to the same mission directory.
```

Output directory: /home/mohit/Desktop/director/boss-system/missions/20260521-223150-update-real-model-au
Place output files in the output directory.
