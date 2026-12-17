"""Send decisions_request.json to OpenAI's Decisions API; save decisions.json. Reads OPENAI_API_KEY from secrets.env."""
import json, urllib.request, pathlib
root = pathlib.Path(__file__).resolve().parents[2]
key = next(l.split("=",1)[1].strip() for l in (root/"secrets.env").read_text().splitlines() if l.startswith("OPENAI_API_KEY="))
here = pathlib.Path(__file__).parent
body = (here/"decisions_request.json").read_bytes()
req = urllib.request.Request("https://api.openai.com/v1/decisions", data=body, method="POST",
      headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
try:
    with urllib.request.urlopen(req, timeout=300) as r: out = json.load(r)
except urllib.error.HTTPError as e:
    raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:2000]}")
(here/"decisions.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
u = out.get("usage", {}); print("answers:", len(out.get("answers", [])), "usage:", u,
      "cost≈$%.5f" % (u.get("input_tokens",0)/1e6*0.10))
