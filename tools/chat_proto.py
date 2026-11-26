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
          "lol", "hmm", "how", "today", "doing", "going", "nice", "day", "weather", "uh", "um", "well", "right", "not", "bad", "ask", "are", "talking", "about", "btw", "again", "of", "s",
          "anything", "something", "else", "cool", "yea", "ya", "k", "kk", "alright"}


# "what?", "huh", "what do you mean", "yes to what", "what are you talking about": they didn't follow
CONFUSED = re.compile(r"^\s*(?:what+\W*|huh\W*|eh\W*|sorry\?|come again\W*)$|\bwhat do you mean\b|\byes to what\b|"
                      r"\bwhat are you (?:talking|on) about\b|\bi don'?t (?:get|understand)\b", re.I)


# claiming to recognise something: a small model's tic ("the name sounds familiar", "I've heard that name before")
FAMILIAR = re.compile(r"\b(?:sounds?|seems?|feels?|looks?) familiar\b|\bheard (?:that|the|this|his|her|of that) name\b|"
                      r"\bname (?:rings a bell|i've heard)\b|\bi(?:'ve| have) heard of (?:him|her|them|it)\b", re.I)
QUESTION_START = re.compile(r"^\s*(?:what|whats|what's|qhat|wat|wut|who|whos|who's|where|wheres|where's|when|why|how|"
                            r"do|does|did|are|is|can|could|would|will|have|has)\b", re.I)
PAST_REF = re.compile(r"\b(yesterday|last time|earlier|the other day|what i said|what i did|before)\b", re.I)


def two_sentences(text):
    """Code keeps replies short: at most two sentences (the model ignores word limits; a long-winded persona rambles)."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(parts[:2])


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
        self.known_names = {w.lower() for o in life["villagers"].values() if o.get("in_game", True)
                            for w in o["name"].split()} | {"thornwick"}
        self.village = "Thornwick is a small village. The other people here: %s. Places: %s." % (", ".join(others), ", ".join(places))
        # wares and prices are game facts (data/tasks.json trade, data/items.json values; neutral-trust price, coins only)
        tasks = json.load(open(os.path.join(ROOT, "data", "tasks.json"), encoding="utf-8"))
        items = json.load(open(os.path.join(ROOT, "data", "items.json"), encoding="utf-8"))
        cat, stock, trade = items["items"], items["start_inventory"].get(vid, {}), tasks["trade"].get(vid, {})
        sell_pct = tasks["pricing"]["sell_percent"] / 100.0
        sells = ["%s for %d coins (%s)" % (cat[i]["name"], cat[i]["value"], "you have %d" % stock[i] if stock.get(i) else "none left")
                 for i in trade.get("sells", []) if i in cat]
        buys = ["%s (you pay %d coins)" % (cat[i]["name"], max(1, round(cat[i]["value"] * sell_pct))) for i in trade.get("buys", []) if i in cat]
        self.wares = ""
        if sells or buys:
            self.wares = "Money here is coins, nothing else. You sell: %s. You buy: %s." % ("; ".join(sells) or "nothing", "; ".join(buys) or "nothing")
        # jobs are game facts too (data/tasks.json): code decides offer / accept / done; the model only says it
        self.cat = cat
        self.intents = tasks["intents"]
        self.jobs = [t for t in tasks["tasks"] if t["giver"] == vid]
        # where things can be gathered: every villager knows the village's spots, each named by its nearest place
        named = [(pl["names"][0], pl["x"], pl["y"]) for pl in life["places"].values() if pl.get("names")]
        gather = json.load(open(os.path.join(ROOT, "data", "gather.json"), encoding="utf-8"))["spots"]
        spots = {}
        for g in gather:
            near = min(named, key=lambda n: (n[1] - g["x"]) ** 2 + (n[2] - g["y"]) ** 2)[0]
            spots.setdefault(cat[g["item"]]["name"], []).append("near " + near)
        self.gathering = "; ".join("%s grows or lies %s" % (k, " and ".join(v)) for k, v in spots.items())
        self.path = os.path.join(STATE_DIR, vid + ".json")
        self.state = {"day": 1, "period": 1, "player_name": None, "met": False, "memories": [],
                      "job": None, "inv": dict(items["start_inventory"].get("player", {}))}
        if not fresh and os.path.exists(self.path):
            self.state = json.load(open(self.path, encoding="utf-8"))
        self.state.setdefault("job", None)
        self.state.setdefault("inv", dict(items["start_inventory"].get("player", {})))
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
        if len(content) < 2 or player_line.rstrip().endswith("?") or QUESTION_START.match(player_line):
            return []  # questions are not memories, even typed without a '?' ("qhat's your name")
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

    # -------------------------------------------------------------- jobs: decided by code from data/tasks.json
    def has_intent(self, line, kind):
        """Whole words or whole phrases from tasks.json intents (the same vocabulary the game uses)."""
        low = " " + re.sub(r"[^a-z' ]+", " ", line.lower()) + " "
        it = self.intents.get(kind, {})
        return any(" %s " % w in low for w in it.get("words", [])) or any(" %s " % p in low for p in it.get("phrases", []))

    def items_text(self, req):
        out = []
        for i, n in req.items():
            nm = self.cat[i]["name"]
            plural = nm + "s" if n > 1 and nm + "s" in self.cat[i].get("aliases", []) else nm
            out.append("%d %s" % (n, plural))
        return " and ".join(out)

    def task(self, tid):
        return next(t for t in self.jobs if t["id"] == tid)

    def job_fact(self):
        """The job as it stands, for the prompt: the model can answer any question about it ('20 coins?') from this."""
        j = self.state["job"]
        if not j:
            return ""
        t = self.task(j["id"])
        want, pay = self.items_text(t["requires"]), "%d coins" % t["reward"].get("coin", 0)
        if j["status"] == "offered":
            return ("You just offered them a job: bring you %s, for %s. They haven't said yes or no yet." % (want, pay))
        if j["status"] == "accepted":
            return ("They agreed %s to do a job for you: bring you %s; you will pay them %s when they do. They haven't "
                    "brought it yet." % (self.when(j["day"]), want, pay))
        return ("They did a job for you %s: they brought you %s and you paid them %s. That job is finished and paid; you "
                "have no other work for them." % (self.when(j["day"]), want, pay))

    def job_event(self, line):
        """What a typed line does to the job (the game's buttons do the same). Returns the note for the model, or ''."""
        j = self.state["job"]
        if j and j["status"] == "offered" and len(self.history) - j.get("asked_at", 0) >= 6:
            self.state["job"] = j = None  # an offer left unanswered for three lines lapses ("lol ok" later is not a yes)
        question = line.rstrip().endswith("?") or QUESTION_START.match(line)
        if j and j["status"] == "offered" and not question:
            yes, no = self.has_intent(line, "accept"), self.has_intent(line, "decline")
            if yes and not no:
                j.update(status="accepted", day=self.state["day"])
                return "they said yes to your job: thank them and say plainly what to bring you"
            if no and not yes:
                self.state["job"] = None
                return "they turned your job down: take it in your own way"
        if self.has_intent(line, "ask_work"):
            if j and j["status"] == "accepted":
                return "they ask for work, but they already have your job and haven't brought it: remind them"
            if j and j["status"] == "offered":
                return "they ask about the job you just offered: explain it again simply"
            open_jobs = [t for t in self.jobs if not (j and j["status"] == "done" and j["id"] == t["id"])]
            if open_jobs:
                t = open_jobs[0]
                self.state["job"] = {"id": t["id"], "status": "offered", "day": self.state["day"], "asked_at": len(self.history)}
                return ("they are asking for work. You have exactly one job: bring you %s, for %d coins (%s). Offer that "
                        "job, nothing else, and ask if they'll do it" % (self.items_text(t["requires"]), t["reward"].get("coin", 0),
                                                                          t["offer"].split(";")[0].replace("the player", "them")))
            return "they are asking for work: you have none for them now; say so, don't make one up"
        return ""

    def give(self):
        """The Give button: hands over what the job needs if the player has it (or else everything job-related they hold)."""
        j, inv = self.state["job"], self.state["inv"]
        if not (j and j["status"] == "accepted"):
            return None, "they try to hand you something, but you haven't asked them for anything: say so kindly"
        t = self.task(j["id"])
        if any(inv.get(i, 0) < n for i, n in t["requires"].items()):
            return None, "they want to hand over your job's things, but they don't have all of %s yet: tell them" % self.items_text(t["requires"])
        for i, n in t["requires"].items():
            inv[i] -= n
        pay = t["reward"].get("coin", 0)
        inv["coin"] = inv.get("coin", 0) + pay
        j.update(status="done", day=self.state["day"])
        line = "Here, take %s." % self.items_text(t["requires"])
        return line, ("they just handed you %s for your job, and you have already paid them %d coins: the job is done "
                      "and paid; thank them, and don't ask for money" % (self.items_text(t["requires"]), pay))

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
        if self.wares:
            lines.append(self.wares)
        if self.gathering:
            lines.append("Where things are found: %s." % self.gathering)
        if self.job_fact():
            lines.append(self.job_fact())
        if memories:
            lines += ["", "What you remember that may matter now (bring it up only if it fits):"]
            lines += ["- %s (%s)" % (m["text"], self.when(m["day"])) for m in memories]
        elif s["met"]:
            lines.append("You remember nothing in particular about them beyond what is said here; never make up a shared past.")
        lines += ["", "What you don't know: anything about the traveller beyond what they told you; any person, place or "
                  "event not named here. If asked about those, say plainly you don't know; never make one up, and never say a "
                  "name, face or place seems familiar.",
                  "", "Talk like a real person in a real conversation: answer what they just said, in one or two short "
                  "sentences, in your own voice, in plain everyday words (no poetic images; don't describe the weather, the sun or the morning unless they bring it up). Ordinary manners: answer "
                  "questions, return a greeting, give your name when they give theirs. Don't push your wares unless "
                  "they ask about buying. If you don't understand them, say so and ask what they mean."]
        return "\n".join(lines)

    def say(self, line, event=None):
        """event: a note from a button (Give) instead of from the typed words."""
        t0 = time.time()
        name = find_name(line)
        if name:
            self.state["player_name"] = name
        memories = self.relevant_memories(line)
        if PAST_REF.search(line):  # "yesterday", "last time", "what I said": the last conversation's memories count
            last = max((m["day"] for m in self.state["memories"]), default=None)
            memories += [m for m in self.state["memories"] if m["day"] == last and m not in memories][:3 - len(memories)]
        system = self.system_prompt(memories)
        # what the line means, found by code, goes right next to the line: small models follow a note there far better
        # than one at the end of the prompt (a goodbye note at the end was ignored)
        note = event or self.job_event(line)
        job_note = bool(note)
        if not note and FAREWELL.search(line):
            note = "they are saying goodbye: say goodbye back, briefly"
        elif not note and CONFUSED.search(line) and self.history:
            note = "they didn't follow your last line: explain what you meant, or answer plainly; don't repeat yourself"
        said = "%s\n(%s)" % (line, note) if note else line
        msgs = [{"role": "system", "content": system}] + self.history + [{"role": "user", "content": said}]
        reply = self.generate(msgs)
        problem = self.check(reply)
        if problem:  # one retry with the reason next to their line; never a canned line
            msgs[-1] = {"role": "user", "content": "%s\n(%s)" % (said, problem)}
            retry = self.generate(msgs)
            if not self.check(retry):
                reply = retry
            elif self.check_truth(reply):  # an untruth is worse than a repeat; and never keep a sentence claiming one
                kept = [x for x in re.split(r"(?<=[.!?])\s+", retry) if not self.check_truth(x)]
                reply = " ".join(kept) if kept else retry
        self.last_problem = problem
        t_reply = time.time() - t0
        self.history += [{"role": "user", "content": line}, {"role": "assistant", "content": reply}]
        self.state["recent"] = (self.state.get("recent", []) + [reply])[-12:]  # tics show up across conversations
        added = [] if job_note else self.remember(line, reply)  # the job itself is kept as a game fact
        self.save()
        return reply, t_reply, memories, added, name

    def generate(self, msgs):
        out = post("/api/chat", {"model": self.model, "stream": False, "think": False, "keep_alive": "30m",
                                 "options": {"temperature": 0.7, "num_ctx": 4096, "num_predict": 80}, "messages": msgs})
        return two_sentences(out["message"]["content"].strip().strip('"'))

    def check_truth(self, reply):
        """Claims that aren't so: recognising a name or face they were never told about."""
        low = reply.lower()
        if FAMILIAR.search(low):
            return "you were not told of this before: don't say it sounds familiar or that you've heard of it"
        known = self.known_names | ({self.state["player_name"].lower()} if self.state["player_name"] else set())
        for who in re.findall(r"\b(?:heard (?:of|about)|know|knew|seen|met|remember)\s+([A-Z][a-z]+)\b", reply):
            if who.lower() not in known and not re.search(r"\b(?:not|never|n't)\b[^.!?]{0,20}$", reply[:reply.find(who)].lower()):
                return "you don't know anyone called %s: say so plainly" % who
        return None

    def check(self, reply):
        """The one check: things a person would never do, found by code. Returns the reason, or None."""
        truth = self.check_truth(reply)
        if truth:
            return truth
        low = reply.lower()
        said_before = [m["content"] for m in self.history if m["role"] == "assistant"] + self.state.get("recent", [])
        mine = [re.findall(r"[a-z']+", t.lower()) for t in said_before]
        words = re.findall(r"[a-z']+", low)
        grams = {tuple(words[i:i + 5]) for i in range(len(words) - 4)}
        for old in mine:
            if grams & {tuple(old[i:i + 5]) for i in range(len(old) - 4)}:
                return "you said that already: say something new, in different words"
        # the same opening every time ("Garrick. ...", "Ah, ...") reads as a tic: compare the first words with the
        # last few replies (this conversation first, then the last ones before it)
        opener = lambda t: tuple(re.findall(r"[a-z']+", re.split(r"[.!?,;:—-]", t.lower(), maxsplit=1)[0])[:3])
        mine_open = opener(reply)
        recent_replies = ([m["content"] for m in self.history if m["role"] == "assistant"] or self.state.get("recent", []))[-3:]
        player = (self.state["player_name"] or "").lower()
        if mine_open and player not in mine_open and any(opener(t) == mine_open for t in recent_replies):  # "Thomas." answers "what's my name"
            return "you started a recent reply the same way: begin differently, and don't say your own name again"
        return None

    def end_conversation(self):
        if self.state["job"] and self.state["job"]["status"] == "offered":
            self.state["job"] = None  # walking away is not a yes
        if self.history and not self.state["met"]:
            self.state["met"], self.state["first_met"] = True, self.state["day"]
        self.history = []
        self.samples = random.sample(self.voice.get("samples", []), min(3, len(self.voice.get("samples", []))))
        self.save()


HELP = """/bye     end this conversation (memories stay; the next one starts fresh)
/day     end the conversation and move to the next day
/time    move the time of day on
/give    the Give button: hand over what their job needs
/inv     what you carry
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
        if line == "/inv":
            print("   you carry: %s" % ", ".join("%s x%d" % (k, n) for k, n in v.state["inv"].items() if n)); continue
        if line == "/give":
            said, event = v.give()
            line = said or "Here."
            print("you> (gives) " + line)
            reply, secs, used, added, name = v.say(line, event)
            last_prompt = v.system_prompt(used)
            print("%s> %s" % (v.name, reply))
            print(); continue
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
            if getattr(v, "last_problem", None): info.append("retried: " + v.last_problem)
            print("   [" + " | ".join(info) + "]")
        print()


if __name__ == "__main__":
    main()
