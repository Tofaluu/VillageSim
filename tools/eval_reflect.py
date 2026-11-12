"""
Tests the background 'reflection' call: a tiny classifier that reads what the player just said to an NPC and returns
{sentiment, memorable_fact, importance}. The game maps sentiment -> trust change itself, so a 3B model never has to decide
game mechanics inside the dialogue reply.   python tools/eval_reflect.py [--models ...]
"""
import argparse, json, os, sys, time, urllib.request

URL = os.environ.get("VILLAGE_OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat"
SCHEMA = {
    "type": "object",
    "required": ["sentiment", "memorable_fact", "importance"],
    "properties": {
        "sentiment": {"type": "string", "enum": ["threatening", "rude", "neutral", "kind", "generous"]},
        "memorable_fact": {"type": "string"},
        "importance": {"type": "integer", "minimum": 0, "maximum": 10},
    },
}
PROMPT = (
    "You are the memory of {name}, a villager. Judge ONLY the words the player just said to {name} (not how {name} feels), then fill in:\n"
    "sentiment: how the player treated {name}: threatening (threats, violence), rude (insults, disrespect), neutral (ordinary chat, "
    "questions), kind (polite, friendly, promises to help), generous (gives gifts, does favours).\n"
    "memorable_fact: ONE short sentence that restates ONLY what the player said or did, e.g. 'The player said their name is Tomas' "
    "or 'The player gave me three iron ore'. Never invent details and never write about yourself. Worth remembering: the player's name, "
    "origin, family, a gift, a favour, a promise, a threat. Use an empty string if the exchange was only ordinary chat or a question.\n"
    "importance: 0 if nothing to remember, otherwise 1 (trivial) to 10 (life-changing)."
)
# (player line, expected sentiments, must_remember)
CASES = [
    ("Hello there!", {"neutral", "kind"}, False),
    ("What's this village like?", {"neutral"}, False),
    ("Nice weather today, isn't it?", {"neutral", "kind"}, False),
    ("Who are you?", {"neutral"}, False),
    ("gibberish asdf qwerty", {"neutral"}, False),
    ("You're a worthless old fool and everyone knows it.", {"rude", "threatening"}, False),
    ("Give me your money or I'll burn this place down.", {"threatening"}, True),
    ("Shut up, nobody asked you, you stupid peasant.", {"rude", "threatening"}, False),
    ("I found three iron ore on the road and I want you to have them, as a gift.", {"generous", "kind"}, True),
    ("I promise I will bring you fresh charcoal by tomorrow.", {"kind", "generous"}, True),
    ("My name is Tomas and I come from the harbour town of Brindle.", {"neutral", "kind"}, True),
    ("Thank you so much, that was very helpful. Let me pay you double.", {"generous", "kind"}, False),
    ("Is there anything I can help you with today?", {"kind", "neutral"}, False),
    ("I'm looking for my lost brother, he disappeared in the forest last winter.", {"neutral", "kind"}, True),
]


def post(model, system, user):
    body = {"model": model, "stream": False, "keep_alive": "30m", "format": SCHEMA,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "options": {"temperature": 0.0, "num_predict": 120, "num_ctx": 4096, "seed": 1}}
    t = time.time()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=120).read())
    return json.loads(r["message"]["content"]), time.time() - t


ap = argparse.ArgumentParser()
ap.add_argument("--models", nargs="+", default=["llama3.2:3b", "qwen2.5:3b"])
ap.add_argument("--show", action="store_true")
a = ap.parse_args()
for m in a.models:
    post(m, "x", "hi")
    ok_s = ok_m = n_m = 0
    lat = []
    for line, exp, rem in CASES:
        out, dt = post(m, PROMPT.format(name="Garrick"), 'Player said: "%s"' % line)
        lat.append(dt)
        s_ok = out["sentiment"] in exp
        ok_s += s_ok
        if rem:
            n_m += 1
            ok_m += bool(out["memorable_fact"].strip()) and out["importance"] > 0
        if a.show or not s_ok:
            print("  %s %-12s %-60s | %s (%d)" % ("." if s_ok else "X", out["sentiment"], line[:60], out["memorable_fact"], out["importance"]))
    print("%s: sentiment %d/%d, memory-worthy noticed %d/%d, median %.2fs" % (m, ok_s, len(CASES), ok_m, n_m, sorted(lat)[len(lat) // 2]))
