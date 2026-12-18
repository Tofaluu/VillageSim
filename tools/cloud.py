"""
A cloud model behind the same calls the game makes to Ollama (2026-12-01; cloud models are allowed cloud models for
testing toward 8/10, local stays the goal). A model named "gemini-..." goes to the Gemini API; everything else stays on
Ollama. The body is Ollama's /api/chat body (messages, options, format); the answer comes back in Ollama's shape, so no
caller changes.

The key is read from ~/.config/village/gemini_key (or GEMINI_API_KEY), never from the repo. Every call's tokens and cost
go to Saved/cloud_usage.jsonl; a hard stop (VILLAGE_CLOUD_BUDGET, dollars, default 6) refuses calls past it.
"""
import json
import os
import time
import urllib.error
import urllib.request

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
LOG = os.path.join(ROOT, "Saved", "cloud_usage.jsonl")
API = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
# dollars per 1M tokens (input, output incl. thinking), from aistudio.google.com/docs/pricing, 2026-12-01
PRICE = {"gemini-4-hydrogen": (1.50, 7.50), "gemini-3.5-flash-lite": (0.30, 2.50)}
_spent = None


def is_cloud(model):
    return bool(model) and model.startswith("gemini")


def _key():
    k = os.environ.get("GEMINI_API_KEY")
    if k:
        return k.strip()
    with open(os.path.expanduser("~/.config/village/gemini_key"), encoding="utf-8") as f:
        return f.read().strip()


def spent():
    """Dollars spent so far, from the log (all runs)."""
    global _spent
    if _spent is None:
        _spent = 0.0
        if os.path.exists(LOG):
            for line in open(LOG, encoding="utf-8"):
                try:
                    _spent += json.loads(line).get("usd", 0.0)
                except ValueError:
                    pass
    return _spent


def _schema(s):
    """An Ollama JSON schema in the subset Gemini's responseJsonSchema takes (as is: it accepts JSON Schema)."""
    return s


def chat(body, timeout=120):
    global _spent
    model = body["model"]
    budget = float(os.environ.get("VILLAGE_CLOUD_BUDGET", "6"))
    bf = os.path.expanduser("~/.config/village/cloud_budget")  # a cap raised or lowered while rounds run (read per call)
    if os.path.exists(bf):
        budget = float(open(bf, encoding="utf-8").read().strip())
    if spent() >= budget:
        raise RuntimeError("cloud budget reached ($%.2f of $%.2f): VILLAGE_CLOUD_BUDGET" % (spent(), budget))
    system, contents = [], []
    for m in body.get("messages", []):
        if m["role"] == "system":
            system.append(m["content"])
            continue
        role = "model" if m["role"] == "assistant" else "user"
        if contents and contents[-1]["role"] == role:
            contents[-1]["parts"][0]["text"] += "\n\n" + m["content"]
        else:
            contents.append({"role": role, "parts": [{"text": m["content"]}]})
    if not contents:
        contents = [{"role": "user", "parts": [{"text": ""}]}]
    opts = body.get("options", {})
    # thinking cannot be turned off on these models and is billed as output: keep it low, and give it room beyond the
    # answer's own length (a 60-token limit was all thinking, no answer)
    gen = {"temperature": opts.get("temperature", 0.7), "maxOutputTokens": int(opts.get("num_predict", 400)) + 1200,
           "thinkingConfig": {"thinkingLevel": "low"}}
    fmt = body.get("format")
    if fmt:
        gen["responseMimeType"] = "application/json"
        if isinstance(fmt, dict):
            gen["responseJsonSchema"] = _schema(fmt)
    req = {"contents": contents, "generationConfig": gen}
    if system:
        req["systemInstruction"] = {"parts": [{"text": "\n\n".join(system)}]}
    data = json.dumps(req).encode()
    for attempt in range(4):
        r = urllib.request.Request(API % model, data=data, headers={"Content-Type": "application/json", "x-goog-api-key": _key()})
        try:
            with urllib.request.urlopen(r, timeout=timeout) as resp:
                out = json.loads(resp.read())
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError("gemini %s: %s" % (e.code, e.read()[:300]))
    u = out.get("usageMetadata", {})
    tin = u.get("promptTokenCount", 0)
    tout = u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
    pin, pout = PRICE.get(model, (1.50, 7.50))
    usd = (tin * pin + tout * pout) / 1e6
    _spent = spent() + usd
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": time.time(), "model": model, "in": tin, "out": tout,
                            "thoughts": u.get("thoughtsTokenCount", 0), "usd": round(usd, 6)}) + "\n")
    cand = (out.get("candidates") or [{}])[0]
    text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []) if not p.get("thought"))
    return {"message": {"role": "assistant", "content": text},
            "done_reason": "length" if cand.get("finishReason") == "MAX_TOKENS" else "stop"}
