import json, os, re, urllib.error, urllib.request
from pathlib import Path

key = os.environ.get("GEMINI_API_KEY", "").strip()
print("Key set:", bool(key), "| length:", len(key))
src = Path("desk/rag.py").read_text(encoding="utf-8-sig") + Path("desk/suggest.py").read_text(encoding="utf-8-sig")
models = sorted(set(re.findall(r"gemini-[\w.\-]+", src)))
print("Model in code:", models)
for model in models:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({"contents": [{"parts": [{"text": "Say OK"}]}]}).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        urllib.request.urlopen(req, timeout=30)
        print(model, "-> WORKING")
    except urllib.error.HTTPError as e:
        print(model, "-> ERROR", e.code, e.read().decode()[:400])
    except Exception as e:
        print(model, "-> ERROR", type(e).__name__, e)
