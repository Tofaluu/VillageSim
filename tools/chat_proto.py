"""
Conversation prototype (Claude, 2026-11-26; owner: "all I want is actually feeling like I'm talking with someone").
A terminal chat with one villager, outside Unreal, to tune how conversations FEEL in minutes instead of editor runs.
Design (docs/CONVERSATION_FEEL.md): code chooses what is true and relevant, the model only says it.
  - a short prompt: who they are, how they sound, what is true right now, at most 3 memories relevant to what was said
  - the conversation as real chat turns (user / assistant messages), not a pasted transcript
  - memories are only meaningful things (with an importance), picked by meaning (embeddings), never forced
  - plain-text replies (no JSON decoding), no guards, no canned lines

    python tools/chat_proto.py blacksmith                 # chat with Garrick (type /help)
    python tools/chat_proto.py elder --model qwen3.5:9b-q4_K_M
    python tools/chat_proto.py blacksmith --script tools/feel_scripts/playtest_1126.txt --fresh   # replay lines
"""
import argparse
import json
import math
import os
import random
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLLAMA = "http://127.0.0.1:11434"
STATE_DIR = os.path.join(ROOT, "Saved", "proto")
EMBED_MODEL = "bge-m3"
PERIODS = ["early morning", "morning", "midday", "afternoon", "evening", "night"]

sys.stdout.reconfigure(encoding="utf-8")


def post(path, body, timeout=120):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def embed(text):
    return post("/api/embed", {"model": EMBED_MODEL, "input": text, "keep_alive": "30m"})["embeddings"][0]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) or 1.0)


# ------------------------------------------------------------------ names: a game fact, found by code, never by the model
NAME_PATTERNS = [r"\bmy name(?:'s| is)\s+([a-z][a-z'-]+)", r"\bname's\s+([a-z][a-z'-]+)", r"\bcall me\s+([a-z][a-z'-]+)",
                 r"\b[Ii](?:'m| am)\s+([A-Z][a-z-]+)\b(?!'s)"]  # "I'm X" only when X is capitalised ("I'm tired" is not a name)
FAREWELL = re.compile(r"\b(bye|goodbye|gobai|g'bye|cya|see (?:ya|you)|farewell|later|gotta go|i'm off|take care)\b", re.I)
NOT_NAMES = {"not", "just", "the", "a", "an", "so", "very", "really", "here", "back", "fine", "good", "ok", "okay", "sorry"}


def find_name(line):
    for i, p in enumerate(NAME_PATTERNS):
        m = re.search(p, line if i == 3 else line.lower())
        if m and m.group(1).lower() not in NOT_NAMES:
            return m.group(1).capitalize()
    return None


# words that carry no memory on their own ("yes", "what?", "ok thanks", "hi there")
FILLER = {"yes", "yeah", "yep", "no", "nope", "ok", "okay", "oki", "sure", "fine", "good", "great", "thanks", "thank", "you",
          "what", "huh", "why", "hi", "hello", "hey", "bye", "goodbye", "gobai", "cya", "morning", "evening", "there", "the",
          "a", "an", "to", "do", "does", "is", "it", "that", "this", "so", "and", "but", "or", "i", "me", "my", "mean", "omg",
          "lol", "hmm", "how", "today", "doing", "going", "nice", "day", "weather", "uh", "um", "well", "right", "not", "bad", "ask", "are", "talking", "about", "btw", "again", "of", "s"}


# everyday chatter: how close a memory is to these is its baseline, so relevance means "closer than chatter"
CHATTER = ["hello", "good", "ok", "what?", "not bad, why do you ask", "what's the weather like", "how are you", "bye"]
_chatter = []


def chatter():
    if not _chatter:
        _chatter.extend(embed(c) for c in CHATTER)
    return _chatter


class Villager:
    def __init__(self, vid, model, fresh):
        life = json.load(open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8"))
        personas = json.load(open(os.path.join(ROOT, "tools", "personas.json"), encoding="utf-8"))
        voices = json.load(open(os.path.join(ROOT, "data", "voices.json"), encoding="utf-8"))
        self.vid, self.model = vid, model
        self.info = life["villagers"][vid]
        self.name = self.info["name"]
        self.persona = next(p["persona"] for p in personas.values() if p["entity"] == vid)
        self.voice = voices.get(vid, {})
        # the village as this villager knows it: real people and places only, so nothing has to be invented
        others = ["%s (%s)" % (o["name"], o["role"].replace("the ", "")) for k, o in life["villagers"].items()
                  if k != vid and o.get("in_game", True)]
        places = sorted({pl["names"][0] for pl in life["places"].values() if pl.get("names")})
        self.village = "Thornwick is a small village. The other people here: %s. Places: %s." % (", ".join(others), ", ".join(places))
        self.path = os.path.join(STATE_DIR, vid + ".json")
        self.state = {"day": 1, "period": 1, "player_name": None, "met": False, "memories": []}
        if not fresh and os.path.exists(self.path):
            self.state = json.load(open(self.path, encoding="utf-8"))
        self.history = []  # this conversation's turns, as chat messages
        self.samples = random.sample(self.voice.get("samples", []), min(3, len(self.voice.get("samples", []))))

    def save(self):
        os.makedirs(STATE_DIR, exist_ok=True)
        json.dump(self.state, open(self.path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    # -------------------------------------------------------------- memory: meaningful things only, picked by meaning
    def relevant_memories(self, line, k=3, lift=0.10):
        """Memories that fit what was just said. bge-m3 scores even unrelated short lines 0.45-0.6, so a memory counts
        only when the line is clearly closer to it than everyday chatter is (its 'base', measured when it was stored).
        Importance and recency only order the ones that fit."""
        if not self.state["memories"]:
            return []
        q = embed(line)
        scored = []
        for m in self.state["memories"]:
            days_ago = self.state["day"] - m["day"]
            gain = cosine(q, m["emb"]) - m["base"]
            if gain >= lift:
                scored.append((gain + 0.01 * m["importance"] - 0.01 * days_ago, m))
        scored.sort(key=lambda s: -s[0])
        return [m for s, m in scored[:k]]

    def when(self, day):
        d = self.state["day"] - day
        return "earlier today" if d == 0 else "yesterday" if d == 1 else "%d days ago" % d

    def remember(self, player_line, reply):
        """A memory is the player's own words, kept as said (nothing can be invented); the model only rates how much the
        line matters, with one number. Filler never reaches the model. (Asked to write memories, the 4B model invented
        whole backstories for 'yes' and 'what'.)"""
        words = re.findall(r"[a-z']+", player_line.lower())
        content = [w for w in words if w not in FILLER]
        if len(content) < 2 or player_line.rstrip().endswith("?"):
            return []
        name = find_name(player_line)
        if name and len([w for w in content if w != name.lower()]) < 2:
            return []  # "my name's thomas": the name is kept as a fact by code, not as a memory
        who = self.state["player_name"] or "the traveller"
        prompt = ("A traveller said this to %s:\n\"%s\"\n\nA week later, how much would %s still remember it? "
                  "Answer with one number from 1 to 10: 1-2 small talk or a question, 5 a fact about the traveller "
                  "(where they come from, family, work, what they want), 8-10 something personal, a promise, a gift, "
                  "a kindness or an insult.") % (self.name, player_line, self.name)
        out = post("/api/chat", {"model": self.model, "stream": False, "think": False, "keep_alive": "30m",
                                 "options": {"temperature": 0, "num_predict": 8}, "messages": [{"role": "user", "content": prompt}]})
        m = re.search(r"\d+", out["message"]["content"])
        importance = min(10, int(m.group())) if m else 0
        if importance < 4:
            return []
        text = '%s said: "%s"' % ("The traveller" if who == "the traveller" else who, player_line)
        emb = embed(player_line)
        base = sum(cosine(emb, c) for c in chatter()) / len(CHATTER)
        self.state["memories"].append({"text": text, "importance": importance, "day": self.state["day"], "emb": emb, "base": base})
        return ["%s (importance %d)" % (text, importance)]

    # -------------------------------------------------------------- the prompt: short, true, relevant
    def system_prompt(self, memories):
        s = self.state
        lines = [self.persona, ""]
        # sample lines became tics with small models (repeated word for word): describe the manner instead
        if self.voice.get("greeting"):
            lines += ["Your manner: %s. Vary your words; never repeat a line you already said." % self.voice["greeting"], ""]
        lines.append("Right now: it is %s, day %d. You are at work." % (PERIODS[s["period"]], s["day"]))
        if not s["met"]:
            lines.append("A traveller you have never met is talking to you.")
        else:
            who = s["player_name"] or "a traveller whose name you don't know"
            lines.append("You are talking to %s. You first met them %s, here, and only talked briefly; that is all the past "
                         "you share. Never claim to recognise names, people or events you weren't told about." % (who, self.when(s.get("first_met", s["day"]))))
        if s["player_name"] and not s["met"]:
            lines.append("They told you their name: %s." % s["player_name"])
        lines.append(self.village)
        if memories:
            lines += ["", "What you remember that may matter now (bring it up only if it fits):"]
            lines += ["- %s (%s)" % (m["text"], self.when(m["day"])) for m in memories]
        elif s["met"]:
            lines.append("You remember nothing in particular about them beyond what is said here; never make up a shared past.")
        lines += ["", "Talk like a real person in a real conversation: reply in one or two short sentences, in your own voice, "
                  "to what they just said, in at most 25 words. Don't push your wares unless they ask about buying. If you don't understand them, say so and ask what they mean. "
                  "Only state facts you were given here or that were said in this conversation; you may say you don't know."]
        return "\n".join(lines)

    def say(self, line):
        t0 = time.time()
        name = find_name(line)
        if name:
            self.state["player_name"] = name
        memories = self.relevant_memories(line)
        system = self.system_prompt(memories)
        if FAREWELL.search(line):
            system += "\nThey are saying goodbye: say goodbye back, briefly, in your own way."
        msgs = [{"role": "system", "content": system}] + self.history + [{"role": "user", "content": line}]
        out = post("/api/chat", {"model": self.model, "stream": False, "think": False, "keep_alive": "30m",
                                 "options": {"temperature": 0.7, "num_ctx": 4096, "num_predict": 80}, "messages": msgs})
        reply = out["message"]["content"].strip().strip('"')
        t_reply = time.time() - t0
        self.history += [{"role": "user", "content": line}, {"role": "assistant", "content": reply}]
        added = self.remember(line, reply)
        self.save()
        return reply, t_reply, memories, added, name

    def end_conversation(self):
        if self.history and not self.state["met"]:
            self.state["met"], self.state["first_met"] = True, self.state["day"]
        self.history = []
        self.samples = random.sample(self.voice.get("samples", []), min(3, len(self.voice.get("samples", []))))
        self.save()


HELP = """/bye     end this conversation (memories stay; the next one starts fresh)
/day     end the conversation and move to the next day
/time    move the time of day on
/mem     show what they remember
/prompt  show the prompt the model got last
/quit    leave"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("villager", choices=["blacksmith", "elder", "innkeeper", "farmer"])
    ap.add_argument("--model", default="qwen3:4b-instruct-2507-q4_K_M")
    ap.add_argument("--fresh", action="store_true", help="forget everything: a first meeting")
    ap.add_argument("--script", help="a file of player lines to replay (one per line; /bye, /day work too)")
    ap.add_argument("--debug", action="store_true", help="show memories used and stored, and timings")
    args = ap.parse_args()
    v = Villager(args.villager, args.model, args.fresh)
    print("== %s (%s). Type /help for commands.\n" % (v.name, args.model))
    lines = open(args.script, encoding="utf-8").read().splitlines() if args.script else None
    last_prompt = ""
    while True:
        if lines is not None:
            if not lines:
                break
            line = lines.pop(0).strip()
            if not line or line.startswith("#"):
                continue
            print("you> " + line)
        else:
            try:
                line = input("you> ").strip()
            except EOFError:
                break
        if not line:
            continue
        if line == "/quit":
            break
        if line == "/help":
            print(HELP); continue
        if line in ("/bye", "/day"):
            v.end_conversation()
            if line == "/day":
                v.state["day"] += 1; v.state["period"] = 1; v.save()
            print("   (conversation over%s)\n" % ("; next day" if line == "/day" else "")); continue
        if line == "/time":
            v.state["period"] = (v.state["period"] + 1) % len(PERIODS); v.save()
            print("   (it is now %s)" % PERIODS[v.state["period"]]); continue
        if line == "/mem":
            for m in v.state["memories"]:
                print("   - %s (importance %d, %s)" % (m["text"], m["importance"], v.when(m["day"])))
            print("   name known: %s" % v.state["player_name"]); continue
        if line == "/prompt":
            print(last_prompt); continue
        reply, secs, used, added, name = v.say(line)
        last_prompt = v.system_prompt(used)
        print("%s> %s" % (v.name, reply))
        if args.debug:
            info = ["%.2fs" % secs]
            if name: info.append("name: " + name)
            if used: info.append("used: " + "; ".join(m["text"] for m in used))
            if added: info.append("stored: " + "; ".join(added))
            print("   [" + " | ".join(info) + "]")
        print()


if __name__ == "__main__":
    main()
