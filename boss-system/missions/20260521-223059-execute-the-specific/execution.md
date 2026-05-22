[0m
> build · openai/gpt-oss-120b
[0m
[0m→ [0mRead boss-system/missions/20260521-223150-update-real-model-au/mission.md
[0m→ [0mRead boss-system/missions/20260521-223150-update-real-model-au/acceptance.md
[0m✱ [0mGlob "**/*.py"[90m in boss-system/missions/20260521-222959-write-and-run-a-pyth · 1 match[0m
[0m→ [0mRead boss-system/missions/20260521-222959-write-and-run-a-pyth/real_model_audit.py
[0m
[0m← [0mEdit boss-system/missions/20260521-222959-write-and-run-a-pyth/real_model_audit.py
Index: /home/mohit/Desktop/director/boss-system/missions/20260521-222959-write-and-run-a-pyth/real_model_audit.py
===================================================================
--- /home/mohit/Desktop/director/boss-system/missions/20260521-222959-write-and-run-a-pyth/real_model_audit.py
+++ /home/mohit/Desktop/director/boss-system/missions/20260521-222959-write-and-run-a-pyth/real_model_audit.py
@@ -88,18 +88,18 @@
 api_key = provider_cfg["api_key"]
 base_url = provider_cfg.get("base_url")
 if not api_key:
     return -1, "Missing API key"
-# Configure openai client
-openai.api_key = api_key
+# Create OpenAI client per v2 pattern
+client_kwargs = {"api_key": api_key}
 if base_url:
-    openai.base_url = base_url
+    client_kwargs["base_url"] = base_url
 else:
-    openai.base_url = "https://api.openai.com/v1"
+    client_kwargs["base_url"] = "https://api.openai.com/v1"
+client = openai.OpenAI(**client_kwargs)
 try:
     start = time.time()
-    # Use chat completion (most providers accept chat)
-    openai.ChatCompletion.create(
+    client.chat.completions.create(
         model=model_name,
         messages=[{"role": "user", "content": "Hi"}],
         max_tokens=1,
     )

[0m
