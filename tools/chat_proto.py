"""
Conversation prototype (Claude, 2026-11-26; owner: "all I want is actually feeling like I'm talking with someone").
A terminal village (Garrick and Elder Maren) outside Unreal, to get conversations right in minutes instead of editor
runs. The system (docs/CONVERSATION_FEEL.md, "The system: memory and requests"), for every line the player says:

  1. understand (tools/understand.py): what the line MEANS in context, in fixed fields, checked against the words
  2. decide (code, here): jobs, trades, messages to pass on, secrets, walks, roles: real decisions, through the
     villager's traits and how they feel about you; a refusal stands for the day
  3. remember (tools/memory.py): records the game owns (name, facts, what happened between you, promises, feelings)
  4. recall: a few plain sentences about what matters now, never raw old lines
  5. reply: a short prompt, the talk as real chat turns, "(what just happened: ...)" beside the line, one code check
     with one retry (never a canned line)

    python tools/chat_proto.py elder --fresh                 # chat (type /help); /talk blacksmith switches
    python tools/chat_proto.py blacksmith --script tools/feel_scripts/garrick_1126.txt --fresh --debug
"""
import argparse
import hashlib
import json
import os
import random
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from memory import Memory, cosine  # noqa: E402
from understand import World, find_name, understand, words, QUESTION  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLLAMA = "http://127.0.0.1:11434"
STATE = os.path.join(ROOT, "Saved", "proto", "village.json")
EMBED_MODEL = "bge-m3"
PERIODS = ["early morning", "morning", "midday", "afternoon", "evening", "night"]
PERIOD_HOUR = [6, 9, 12, 15, 18, 21]

sys.stdout.reconfigure(encoding="utf-8")


def post(path, body, timeout=180):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


_emb_cache = {}


def embed(text):
    if text not in _emb_cache:
        _emb_cache[text] = post("/api/embed", {"model": EMBED_MODEL, "input": text, "keep_alive": "30m"})["embeddings"][0]
    return _emb_cache[text]


CHATTER = ["hello", "good", "ok", "what?", "not bad, why do you ask", "what's the weather like", "how are you", "bye"]


def chatter():
    return [embed(c) for c in CHATTER]


def two_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(parts[:2])


def noise(*keys):
    """A fixed draw in [-0.5, 0.5) from the keys: the same ask on the same day gets the same mood, no two days alike."""
    h = hashlib.sha256("|".join(str(k) for k in keys).encode()).digest()
    return h[0] / 256.0 - 0.5


# what a person would never say: claiming to recognise what they were never told
FAMILIAR = re.compile(r"\b(?:sounds?|seems?|feels?|looks?) familiar\b|\bheard (?:that|the|this|his|her|of that) name\b|"
                      r"\bname (?:rings a bell|i've heard)\b|\bi(?:'ve| have) heard of (?:him|her|them|it)\b|"
                      r"\b(?:that|this) (?:sounds|seems) like (?:him|her|them)\b|\bthat'?s (?:him|her)\b", re.I)



PLAIN_LIKE = {"feel", "feels", "felt", "look", "looks", "looked", "seem", "seems", "sound", "sounds", "would", "i'd", "you'd",
              "we'd", "they'd", "just", "nothing", "something", "anything"}


def simile(reply):
    """A comparison ("hums like a contented bird"): the mark of the poetic voice small models fall into."""
    low = reply.lower()
    for m in re.finditer(r"([a-z']+)\W+like (?:a|an|the|some) [a-z]+", low):
        if m.group(1) not in PLAIN_LIKE:
            return True
    return False
COMMON_CAPS = {"the", "traveller", "traveler", "they", "their", "he", "she", "it", "you", "your", "what", "where", "when",
               "why", "how", "who", "yes", "no", "hello", "hi", "hey", "ok", "okay", "oh", "ah", "well", "so", "and", "but",
               "do", "does", "did", "is", "are", "can", "could", "would", "will", "have", "has", "my", "his", "her", "this",
               "that", "there", "then", "thanks", "thank", "sorry", "good", "morning", "evening", "night", "lol", "cool",
               "maybe", "please", "just", "not", "never", "nothing", "anything", "something", "everyone", "someone",
               "spring", "summer", "autumn", "winter", "monday", "coast", "north", "south", "east", "west", "village"}
TIERS = {"16gb": "qwen3.5:9b-q4_K_M", "8gb": "qwen3:4b-instruct-2507-q4_K_M"}
TRADE_WORDS = {"sell", "sells", "buy", "buying", "trade", "wares", "price", "prices", "cost", "costs", "coins", "coin",
               "make", "makes", "goods", "shop", "much", "selling", "forge", "smith", "craft"}


class Villager:
    def __init__(self, vid, village):
        self.vid, self.v = vid, village
        w = village.world
        life, personas, voices = village.life, village.personas, village.voices
        self.info = life["villagers"][vid]
        self.name = self.info["name"]
        self.traits = self.info["traits"]
        self.persona = next(p["persona"] for p in personas.values() if p["entity"] == vid)
        self.voice = voices.get(vid, {})
        others = ["%s (%s)" % (o["name"], o["role"].replace("the ", "")) for k, o in w.villagers.items() if k != vid]
        places = sorted({pl["names"][0] for pl in life["places"].values() if pl.get("names")})
        self.village_line = "Thornwick is a small village. The other people here: %s. Places: %s." % (", ".join(others), ", ".join(places))
        tasks, items = village.tasks, village.items
        self.cat = items["items"]
        trade = tasks["trade"].get(vid, {})
        self.sells, self.buys = trade.get("sells", []), trade.get("buys", [])
        self.sell_pct = tasks["pricing"]["sell_percent"] / 100.0
        self.jobs = [t for t in tasks["tasks"] if t["giver"] == vid]
        self.st = village.state["villagers"].setdefault(vid, {"memory": {}, "job": None, "offer": None, "recent": [],
                                                              "stock": dict(items["start_inventory"].get(vid, {}))})
        self.mem = Memory(self.st["memory"], self.traits, embed, chatter)
        self.history = []
        self.last = {}
        self.trade_talk = False

    # ------------------------------------------------------------ facts the prompt states plainly
    def price(self, item):
        return self.cat[item]["value"]

    def pay_price(self, item):
        return max(1, round(self.cat[item]["value"] * self.sell_pct))

    def wares_line(self):
        if not (self.sells or self.buys):
            return ""
        stock = self.st["stock"]
        s = ["%s for %d coins (%s)" % (self.cat[i]["name"], self.price(i), "you have %d" % stock[i] if stock.get(i) else "none left")
             for i in self.sells if i in self.cat]
        b = ["%s (you pay %d coins)" % (self.cat[i]["name"], self.pay_price(i)) for i in self.buys if i in self.cat]
        return "Money here is coins, nothing else. You sell: %s. You buy: %s." % ("; ".join(s) or "nothing", "; ".join(b) or "nothing")

    def items_text(self, req):
        out = []
        for i, n in req.items():
            nm = self.cat[i]["name"]
            out.append("%d %s" % (n, nm + "s" if n > 1 and nm + "s" in self.cat[i].get("aliases", []) else nm))
        return " and ".join(out)

    def task(self, tid):
        return next(t for t in self.jobs if t["id"] == tid)

    def job_line(self):
        j = self.st["job"]
        if not j:
            return ""
        t = self.task(j["id"])
        want, pay = self.items_text(t["requires"]), "%d coins" % t["reward"].get("coin", 0)
        if j["status"] == "accepted":
            return ("%s agreed %s to do a job for you: bring you %s; you will pay %s when they do. Not brought yet."
                    % (self.mem.display().capitalize(), self.mem.when(j["day"], self.v.day), want, pay))
        return ("%s did a job for you %s: brought you %s, and you paid them %s. Finished and paid."
                % (self.mem.display().capitalize(), self.mem.when(j["day"], self.v.day), want, pay))

    def at_work(self):
        h = PERIOD_HOUR[self.v.period]
        a, b = self.info.get("work_hours", [9, 17])
        return a <= h < b

    def curious(self):
        p = self.mem.person()
        known = {"name": bool(p["name"]), "origin": bool(p["slots"].get("from")),
                 "purpose": bool(p["slots"].get("looking_for") or p["slots"].get("plans") or self.st.get("job"))}
        asked = self.st.setdefault("asked", [])
        for key, what in self.voice.get("curious_about", {}).items():
            if not known.get(key, False) and key not in asked:
                self.asking = key
                return what
        self.asking = None
        return ""

    def now_line(self):
        """Where they are and what they're doing, from their daily routine (data/schedules.json)."""
        sched = self.v.schedules.get(self.vid, [])
        if not sched:
            return ""
        h = PERIOD_HOUR[self.v.period]
        cur = [e for e in sched if e["from_hour"] <= h]
        e = cur[-1] if cur else sched[-1]
        place = self.v.life["places"].get(e["place"], {}).get("names", [e["place"]])[0]
        return "You are at %s; at this hour you usually %s." % (place, e["what"].replace("greets the morning", "start the day")
                                                                       .replace("works", "work").replace("takes", "take")
                                                                       .replace("drinks", "drink").replace("turns", "turn"))

    def today_line(self):
        """The day so far (one of the game's everyday ups and downs, fixed per day) and one thing on their mind
        lately (one of their own goals): real things to talk about, so they don't fill the silence with weather."""
        evs = [e for e in self.v.life["small_events"]["list"] if e["during"] in ("work", "socialise", "eat", "idle")]
        e = evs[int((noise(self.vid, "day", self.v.day) + 0.5) * len(evs))]
        goals = self.info.get("goals", [])
        fresh = [x for x in goals if len(set(words(x)) & set(words(self.persona)) - {"the", "a", "of", "to", "and", "keep", "be"}) < 2]
        g = fresh[int((noise(self.vid, "goal", self.v.day) + 0.5) * len(fresh))] if fresh else ""
        out = "So far today: %s." % e["what"]
        if g:
            out += " On your mind lately: %s (bring it up only if the talk goes there)." % g
        return out

    def offer_text(self):
        o = self.st["offer"]
        return o["text"] if o else None

    # ------------------------------------------------------------ 2. decide: code, from what was understood
    def decide(self, u, line, button=None):
        """Returns the note for the reply ('what just happened'), or ''. Every game change happens here."""
        day, mem, st, inv = self.v.day, self.mem, self.st, self.v.inv
        o = st["offer"]
        if o:  # an offer lapses after three lines about something else (asking about it keeps it open)
            o["idle"] = 0 if u["kind"] in ("question", "confused", "answer") or u["agrees"] != "none" else o.get("idle", 0) + 1
            if o["idle"] >= 3:
                st["offer"] = o = None
        # buttons and answers to an open offer come first
        if button == "give":
            return self.give_job()
        agrees = u["agrees"] if not button else {"accept": "yes", "decline": "no"}.get(button, "none")
        named = self.v.world.item_in(line)[0] or re.search(r"\b(\d+|one|two|three|four|five|six)\b", line.lower())
        if o and o["type"] in ("buy", "sell") and u["request"]["type"] in ("buy", "sell") and named and not button:
            agrees = "none"  # "I'll take two" after a quote for five: a new ask, quoted again ("yeah deal" is a yes)
        if o and agrees in ("yes", "no"):
            st["offer"] = None
            if o["type"] == "job":
                if agrees == "yes":
                    st["job"] = {"id": o["id"], "status": "accepted", "day": day}
                    mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % o["want"], day)
                    return "they said yes to your job: thank them and say plainly what to bring you (%s)" % o["want"]
                mem.add_episode("declined_job", "The traveller turned down your job (%s)." % o["want"], day)
                return "they turned your job down: take it in your own way"
            if o["type"] in ("buy", "sell"):
                if agrees == "no":
                    return "they don't want the deal after all: fine"
                return self.trade_done(o)
        r = u["request"]
        rt = r["type"]
        if rt == "work":
            return self.offer_job()
        if rt in ("buy", "sell", "price"):
            return self.trade(rt, r["content"], line)
        if rt == "give":
            return self.typed_give(r["content"], line)
        if rt == "pass_message":
            return self.pass_message(r["target"], r["content"])
        if rt == "keep_secret":
            return self.keep_secret(r["content"])
        if rt == "accompany":
            return self.accompany(r["target"])
        if u["kind"] == "question" and re.search(r"\b(?:my|their|the traveller's) name\b", u["meaning"] + " " + line.lower()) \
                and not re.search(r"\byour name\b", line.lower()):
            nm = mem.person()["name"]
            if nm:
                how = "they told you themselves" if nm["source"] == "them" else "%s told you" % nm["source"]
                return "they ask if you know their name: it is %s (%s)" % (nm["value"], how)
            return "they ask if you know their name: they have never told you it; say so"
        if u["kind"] == "question":  # "did you talk to Maren?", "what did Garrick say about me": what they really said
            other = v_other = None
            for name, k in sorted(self.v.world.people.items(), key=lambda x: -len(x[0])):
                if k != self.vid and re.search(r"BBb%sBBb".replace("BB", chr(92)) % re.escape(name), line.lower()):
                    other = k
                    break
            if other:
                oname = self.v.world.name(other)
                told = []
                nm = mem.person()["name"]
                if nm and nm["source"] == oname:
                    told.append("their name (%s), because they asked %s to tell you" % (nm["value"], oname.split()[-1]))
                told += [h["text"].replace("the traveller's", "their") for h in mem.s.get("heard", []) if h["from"] == oname]
                if told:
                    return "they ask about %s: all %s has told you about them is %s" % (oname, oname.split()[-1], "; ".join(told))
                return "they ask about %s: %s hasn't told you anything about them" % (oname, oname.split()[-1])
        strangers = self.strangers(line + " " + u["meaning"])
        if strangers and u["kind"] in ("statement", "answer", "question"):
            return ("they talk about %s: you have never met or seen %s; you know only what they tell you"
                    % (" and ".join(strangers), "them" if len(strangers) > 1 else "that person"))
        if rt == "other":
            return "they want you to pretend or play a part; you are just yourself: say no, briefly and in your own way"
        if u["kind"] == "farewell":
            return "they are saying goodbye: say goodbye back, briefly%s" % ("" if (self.st["job"] or {}).get("status") == "accepted" else " (you have no job waiting for them)")
        if u["kind"] == "greeting" and not u["name"]:
            return "they greet you: greet them back the way you would, and maybe ask them something; don't describe the weather or the place"
        if u["kind"] == "confused" and self.history:
            return "they didn't follow your last line: say plainly what you meant, in different words"
        return ""

    def strangers(self, text):
        """People named in the talk whom this villager has never met: anyone not of the village and not the player."""
        known = set(self.v.world.people) | {"thornwick", "i", "the", "a", "elder", "maren", "garrick"}
        nm = self.mem.person()["name"]
        if nm:
            known.add(nm["value"].lower())
        out = []
        for w in re.findall(r"\b[A-Z][a-z]{2,}\b", text):
            lw = w.lower()
            if lw not in known and lw not in out and lw not in COMMON_CAPS:
                out.append(w)
        for w in re.findall(r"\b(?:called|named|name is|name's)\s+([a-z]{3,})\b", text.lower()):
            if w not in known and w.capitalize() not in out and w not in COMMON_CAPS:
                out.append(w.capitalize())
        return out

    def offer_job(self):
        j, mem = self.st["job"], self.mem
        if j and j["status"] == "accepted":
            return "they ask for work, but they already have your job and haven't brought it: remind them"
        open_jobs = [t for t in self.jobs if not (j and j["status"] == "done" and j["id"] == t["id"])]
        if not open_jobs:
            return "they ask for work: you have none for them now; say so, and don't make one up"
        if mem.person()["rel"]["warmth"] <= -5:
            return "they ask for work, but you don't want to give them any after how they treated you: say so"
        t = open_jobs[0]
        want = self.items_text(t["requires"])
        pay = t["reward"].get("coin", 0)
        self.st["offer"] = {"type": "job", "id": t["id"], "want": want, "asked_at": len(self.history),
                            "text": "a job: bring %s %s for %d coins" % (self.name, want, pay)}
        why = t["offer"].split(";")[0].replace("the player", "them")
        return ("they ask for work. You have exactly one job: bring you %s, for %d coins (%s). Offer that job, nothing "
                "else, and ask if they'll do it" % (want, pay, why))

    def give_job(self):
        j, inv = self.st["job"], self.v.inv
        if not (j and j["status"] == "accepted"):
            return "they try to hand you something, but you haven't asked them for anything: say so kindly"
        t = self.task(j["id"])
        if any(inv.get(i, 0) < n for i, n in t["requires"].items()):
            return "they want to hand over your job's things, but don't have all of %s yet: tell them" % self.items_text(t["requires"])
        for i, n in t["requires"].items():
            inv[i] -= n
            self.st["stock"][i] = self.st["stock"].get(i, 0) + n
        pay = t["reward"].get("coin", 0)
        inv["coin"] = inv.get("coin", 0) + pay
        j.update(status="done", day=self.v.day)
        self.mem.add_episode("job_done", "The traveller did a job for you: the traveller brought you %s, and you, %s, paid the traveller %d coins for it."
                             % (self.items_text(t["requires"]), self.name.split()[-1], pay), self.v.day)
        return ("they just handed you %s for your job, and you have already paid them %d coins: it's done and paid; "
                "thank them, and don't ask for money" % (self.items_text(t["requires"]), pay))

    def find_item(self, content, line):
        w = self.v.world
        item, _ = w.item_in(content or "")
        if not item:
            item, _ = w.item_in(line)
        m = re.search(r"\b(\d+|one|two|three|four|five|six)\b", (content or "") + " " + line.lower())
        nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
        qty = (int(m.group(1)) if m.group(1).isdigit() else nums[m.group(1)]) if m else 1
        return item, qty

    def trade(self, rt, content, line):
        item, qty = self.find_item(content, line)
        if not item:
            if rt in ("buy", "price") and self.sells:
                return "they ask what you sell: tell them plainly, with the prices"
            if rt == "sell" and self.buys:
                return "they ask what you buy: tell them plainly, with what you pay"
            return "they ask about buying or selling, but you don't trade in anything like that: say so"
        nm = self.cat[item]["name"]
        if rt == "price":
            if item in self.sells:
                have = self.st["stock"].get(item, 0)
                return "they ask the price of %s: %d coins each, and you have %s; say it plainly" % (nm, self.price(item), have or "none left")
            if item in self.buys:
                return "they ask about %s: you don't sell it, but you buy it for %d coins each; say so" % (nm, self.pay_price(item))
            return "they ask about %s: you neither sell nor buy it; say so and name no price" % nm
        if rt == "buy":
            if item not in self.sells:
                return "they want to buy %s, but you don't sell it: say so" % nm
            have = self.st["stock"].get(item, 0)
            if have <= 0:
                return "they want to buy %s, but you have none left: say so" % nm
            qty = min(qty, have)
            cost = qty * self.price(item)
            self.st["offer"] = {"type": "buy", "item": item, "qty": qty, "cost": cost, "asked_at": len(self.history),
                                "text": "to sell them %d %s for %d coins" % (qty, nm, cost)}
            return "they want to buy %d %s: that's %d coins; say the price and ask if they'll take it" % (qty, nm, cost)
        if item not in self.buys:
            return "they want to sell you %s, but you don't buy it: say so" % nm
        if self.v.inv.get(item, 0) <= 0:
            return "they offer to sell you %s, but they have none on them: say so" % nm
        qty = min(qty, self.v.inv[item])
        cost = qty * self.pay_price(item)
        self.st["offer"] = {"type": "sell", "item": item, "qty": qty, "cost": cost, "asked_at": len(self.history),
                            "text": "to buy %d %s from them for %d coins" % (qty, nm, cost)}
        return "they want to sell you %d %s: you'd pay %d coins; say so and ask if they agree" % (qty, nm, cost)

    def trade_done(self, o):
        inv, stock, nm = self.v.inv, self.st["stock"], self.cat[o["item"]]["name"]
        if o["type"] == "buy":
            if inv.get("coin", 0) < o["cost"]:
                return "they agree, but they only have %d coins, not %d: say so" % (inv.get("coin", 0), o["cost"])
            inv["coin"] -= o["cost"]
            inv[o["item"]] = inv.get(o["item"], 0) + o["qty"]
            stock[o["item"]] -= o["qty"]
            return "the deal is done: you handed them %d %s and they paid you %d coins; confirm it" % (o["qty"], nm, o["cost"])
        inv[o["item"]] -= o["qty"]
        inv["coin"] = inv.get("coin", 0) + o["cost"]
        stock[o["item"]] = stock.get(o["item"], 0) + o["qty"]
        return "the deal is done: they handed you %d %s and you paid them %d coins; confirm it" % (o["qty"], nm, o["cost"])

    def typed_give(self, content, line):
        item, qty = self.find_item(content, line)
        if item and self.v.inv.get(item, 0) >= qty:
            self.v.inv[item] -= qty
            self.st["stock"][item] = self.st["stock"].get(item, 0) + qty
            what = "%d %s" % (qty, self.cat[item]["name"])
            self.mem.add_episode("gave", "The traveller gave you %s as a gift." % what, self.v.day)
            return "they just gave you %s as a gift (you have it now): thank them in your own way" % what
        if item:
            return "they say they're giving you %s, but they hand you nothing: you can see they don't have it" % self.cat[item]["name"]
        return "they say they're giving you something, but you see nothing in their hands: say so lightly"

    def will(self, kind, about, base):
        """Willing or not: through who they are and how they feel about you, plus the day's mood. (score, reason)"""
        rel = self.mem.person()["rel"]
        t = self.traits
        score = base + 0.4 * (t["sociability"] - 0.5) + 0.06 * rel["warmth"] + 0.04 * rel["trust"] + 0.4 * noise(self.vid, kind, about, self.v.day)
        guard = [g for g in self.info.get("guards", []) if g in about.lower()]
        if guard:
            score -= 0.8
        reason = ("it touches %s, which you keep to yourself" % guard[0] if guard else
                  "you don't feel kindly toward them after how they treated you" if rel["warmth"] <= -4 else
                  "you hardly know them" if rel["familiarity"] < 2 and score < 0 else "you'd rather not today")
        return score, reason

    def pass_message(self, target, content):
        if not target:
            return "they want you to pass something on, but it isn't clear to whom: ask"
        if not content:  # "pls just tell her": the same ask again
            prev = self.mem.decided("pass_message", target, "", self.v.day)
            if prev:
                content = prev["content"]
            else:
                pr = [p for p in self.mem.s["promises"] if p["state"] == "open" and p["to_whom"] == target]
                if pr:
                    return 'they ask again; you already promised to tell %s: "%s": say you will' % (target, pr[-1]["what"])
                return "they want you to tell %s something, but haven't said what: ask what" % target
        before = self.mem.decided("pass_message", target, content, self.v.day)
        if before and before["outcome"] == "no":
            return "they ask again for you to tell %s something; you already said no today (%s): stay with it, kindly" % (target, before["reason"])
        for pr in self.mem.s["promises"]:
            if pr["state"] == "open" and pr["kind"] == "pass_message" and pr["to_whom"] == target:
                pr["what"] = content  # a correction of the message ("no, tell him my name")
                return 'you\'ll tell %s: "%s" (they corrected what to pass on): say you will' % (target, content)
        score, reason = self.will("pass_message", content, 0.4)
        if score < 0:
            self.mem.decide("pass_message", target, content, "no", reason, self.v.day)
            return "they ask you to tell %s: \"%s\". You won't (%s): say no, in your own way" % (target, content, reason)
        self.mem.decide("pass_message", target, content, "yes", "", self.v.day)
        self.mem.promise("pass_message", target, content, self.v.day)
        return 'they ask you to tell %s: "%s". You agree, and will tell %s when you next see them: say so' % (target, content, target.split()[-1])

    def keep_secret(self, content):
        score, reason = self.will("keep_secret", content, 0.5 + 0.5 * (self.info.get("values", {}).get("secrets", 0.5) - 0.5))
        if score < 0:
            return "they ask you to keep a secret (%s); you won't promise that (%s): say so honestly" % (content, reason)
        self.mem.promise("keep_secret", "", content, self.v.day)
        self.mem.add_episode("told", "The traveller told you in confidence: %s." % content, self.v.day, weight=8)
        return "they told you a secret (%s) and asked you to keep it: you will; say so" % content

    def accompany(self, target):
        place = target or "somewhere"
        if self.at_work():
            a, b = self.info.get("work_hours", [9, 17])
            return "they ask you to walk with them to %s, but you are working until %d o'clock: say so" % (place, int(b))
        score, reason = self.will("accompany", place, 0.2)
        if score < 0:
            return "they ask you to walk with them to %s; you won't (%s): say so" % (place, reason)
        return "they ask you to walk with them to %s; you agree (you'll go together now)" % place

    # ------------------------------------------------------------ 3. remember
    def remember(self, u, line):
        mem, day, added = self.mem, self.v.day, []
        if u["name"]:
            old = mem.set_name(u["name"], day)
            if old and old.lower() != u["name"].lower():
                added.append("name %s -> %s" % (old, u["name"]))
            elif not old:
                added.append("name " + u["name"])
        for f in u["facts"]:
            mem.add_fact(f["slot"], f["value"], day)
            added.append("%s: %s" % (f["slot"], f["value"]))
        tw = {"insult": "insulted", "apology": "apologised", "compliment": "praised"}.get(u["toward"])
        if tw:
            mem.add_episode(tw, u["meaning"] or line, day)
            added.append("episode " + tw)
        return added

    def remember_after(self, u):
        """What only matters later (an episode of what they told you), written after the reply: off the wait."""
        decided_elsewhere = u["agrees"] != "none" or u["request"]["type"] != "none"
        if u["toward"] not in ("insult", "apology", "compliment") and u["kind"] in ("statement", "answer") and u["meaning"] \
                and not (u["name"] and not u["facts"]) and not decided_elsewhere \
                and (u["facts"] or self.matters(u["meaning"]) >= 5):
            self.mem.add_episode("told", u["meaning"], self.v.day, weight=6 if u["facts"] else 5)
            return ["told: " + u["meaning"]]
        return []

    def matters(self, meaning):
        """How much a week from now they'd still remember this (one number; only for statements without facts)."""
        if len([w for w in words(meaning) if len(w) > 3]) < 4:
            return 0
        prompt = ("%s heard this:\n%s\n\nA week later, how much would %s still remember it? One number from 1 to 10: "
                  "1-3 small talk, 5 a fact about the traveller's life, 8-10 something personal, a loss, a promise or a "
                  "secret.") % (self.name, meaning, self.name)
        out = post("/api/chat", {"model": self.v.model, "stream": False, "think": False, "keep_alive": "30m",
                                 "options": {"temperature": 0, "num_predict": 6}, "messages": [{"role": "user", "content": prompt}]})
        m = re.search(r"\d+", out["message"]["content"])
        return min(10, int(m.group())) if m else 0

    # ------------------------------------------------------------ 4-5. recall and reply
    def system_prompt(self, meaning, past):
        v, mem = self.v, self.mem
        lines = [self.persona, ""]
        if self.voice.get("greeting"):
            lines += ["Your manner: %s." % self.voice["greeting"], ""]
        where = "You are at work." if self.at_work() else "You are not working right now."
        lines.append("Right now: it is %s, day %d. %s" % (PERIODS[v.period], v.day, self.now_line() or where))
        today = self.today_line()
        if today:
            lines.append(today)
        p = mem.person()
        if p["met_day"] is None:
            lines.append("A traveller you have never met is talking to you.")
        lines.append(self.village_line)
        if self.wares_line() and self.trade_talk:  # only when the talk is about trade: otherwise it becomes a tic
            lines.append(self.wares_line())
        if v.gathering:
            lines.append("Where things are found: %s." % v.gathering)
        if self.job_line():
            lines.append(self.job_line())
        want = self.curious()
        if want:
            lines.append("Something you'd like to know about them, if the talk allows (ask once, simply): %s." % want)
        if self.st.get("told_name"):
            lines.append("They already know your name.")
        if self.st["offer"]:
            lines.append("You have just offered %s %s; they haven't said yes or no yet." % (mem.display(), self.st["offer"]["text"]))
        mlines, eps = mem.render(meaning, v.day, self.name, past=past)
        if mlines:
            lines += ["", "What you remember (bring it up only when it fits the talk):"] + ["- " + x for x in mlines]
        elif p["met_day"] is not None:
            lines.append("You remember nothing in particular about them; never make up a shared past.")
        lines += ["", "What you don't know: anything about them beyond the above; any person, place or event not named "
                  "here. If asked, say plainly you don't know; never make one up, and never say a name or face seems familiar.",
                  "", "Talk like a real person: answer what they just said, in one or two short sentences, in plain everyday "
                  "words (no poetic images, no weather talk unless they bring it up). Answer questions, return a greeting, "
                  "give your name when they give theirs. Don't push your wares unless they ask. Never ask for or mention "
                  "money they don't owe you."]
        return "\n".join(lines), eps

    def generate(self, msgs):
        out = post("/api/chat", {"model": self.v.model, "stream": False, "think": False, "keep_alive": "30m",
                                 "options": {"temperature": 0.7, "num_ctx": 4096, "num_predict": 90}, "messages": msgs})
        return two_sentences(out["message"]["content"].strip().strip('"'))

    def check_truth(self, reply):
        if FAMILIAR.search(reply):
            return "you were never told of this: don't say it sounds familiar or that you've heard of it"
        known = set(self.v.world.people) | {"thornwick"}
        nm = self.mem.person()["name"]
        if nm:
            known.add(nm["value"].lower())
        for who in re.findall(r"\b(?:heard (?:of|about)|know|knew|seen|met|remember|recall|recognise|recognize)\s+([A-Z][a-z]+)\b", reply):
            if who.lower() not in known and not re.search(r"\b(?:not|never|n't)\b[^.!?]{0,20}$", reply[:reply.find(who)].lower()):
                return "you don't know anyone called %s: say so plainly" % who
        return None

    def check(self, reply):
        truth = self.check_truth(reply)
        if truth:
            return truth
        own = re.escape(self.name.split()[-1])
        if self.st.get("told_name") and re.search(r"\b(?:name'?s|i'?m|i am|call me)\s+(?:elder\s+)?%s\b" % own, reply, re.I):
            return "they already know your name: don't introduce yourself again"
        p = self.mem.person()
        if p["name"] and p["met_day"] is not None and re.search(r"\b(?:stranger|traveller|traveler|newcomer)\b", reply, re.I):
            return "you know them: they are %s, not a stranger" % p["name"]["value"]
        said = [t for who, t in self.history if who == "npc"] + self.st["recent"]
        ws = words(reply)
        grams = {tuple(ws[i:i + 5]) for i in range(len(ws) - 4)}
        for old in said:
            o = words(old)
            if grams & {tuple(o[i:i + 5]) for i in range(len(o) - 4)}:
                return "you said that already: say something new, in different words"
        if simile(reply):
            return "say it plainly, without comparisons"
        opener = lambda t: tuple(words(re.split(r"[.!?,;:—-]", t, maxsplit=1)[0])[:3])
        recent = ([t for who, t in self.history if who == "npc"] or self.st["recent"])[-3:]
        pn = (self.mem.person()["name"] or {}).get("value", "").lower()
        mo = opener(reply)
        if mo and pn not in mo and any(opener(t) == mo for t in recent):
            return "you started a recent reply the same way: begin differently"
        return None

    def say(self, line, button=None):
        t0 = time.time()
        mem, v = self.mem, self.v
        pname = (mem.person()["name"] or {}).get("value")
        if button:
            u = {"meaning": {"give": "The traveller hands over what the job needs.", "accept": "The traveller says yes to the offer.",
                             "decline": "The traveller says no to the offer."}[button],
                 "kind": "answer", "name": "", "facts": [], "request": {"type": "none", "target": "", "content": ""},
                 "agrees": "none", "toward": "none", "notes": []}
        else:
            u = understand(line, self.history[-4:], self.vid, v.world, pname, self.offer_text(), model=v.understand_model)
        t_u = time.time() - t0
        mem.talked(v.day)
        added = self.remember(u, line) if not button else []
        note = self.decide(u, line, button)
        past = bool(re.search(r"\b(yesterday|last time|earlier|the other day|what i said|what i did|before)\b", line, re.I))
        r = u["request"]["type"]
        about = (line + " " + u["meaning"]).lower()
        self.trade_talk = (r in ("buy", "sell", "price") or bool(self.st["offer"] and self.st["offer"]["type"] != "job")
                           or bool(v.world.item_in(about)[0]) or bool(set(words(about)) & TRADE_WORDS))
        system, eps = self.system_prompt(u["meaning"] or line, past)
        msgs = [{"role": "system", "content": system}]
        for who, t in self.history:
            msgs.append({"role": "user" if who == "player" else "assistant", "content": t})
        side = []
        if u["meaning"] and u["kind"] not in ("greeting", "farewell", "reaction") and not button:
            who = pname or "they"
            side.append("they mean: " + u["meaning"].replace("The traveller's", who + "'s").replace("the traveller's", who + "'s")
                        .replace("The traveller", who).replace("the traveller", who))
        if note:
            side.append("what just happened: " + note.replace("the traveller's", "their"))
        said = line + ("\n(%s)" % "; ".join(side) if side else "")
        msgs.append({"role": "user", "content": said})
        reply = self.generate(msgs)
        problem = self.check(reply)
        if problem:
            msgs[-1] = {"role": "user", "content": said + "\n(%s)" % problem}
            retry = self.generate(msgs)
            if self.check(retry):
                retry2 = self.generate(msgs)
                if not self.check(retry2) or (self.check_truth(retry) and not self.check_truth(retry2)):
                    retry = retry2
            if not self.check(retry):
                reply = retry
            elif self.check_truth(reply):
                kept = [x for x in re.split(r"(?<=[.!?])\s+", retry) if not self.check_truth(x)]
                reply = " ".join(kept) if kept else retry
        if getattr(self, "asking", None) and "?" in reply:
            self.st["asked"].append(self.asking)  # asked once; not again
        self.history += [("player", line), ("npc", reply)]
        if re.search(r"\b%s\b" % re.escape(self.name.split()[-1]), reply):
            self.st["told_name"] = True
        self.st["recent"] = (self.st["recent"] + [reply])[-12:]
        if not button:
            added += self.remember_after(u)
        self.last = {"u": u, "note": note, "added": added, "eps": [e["text"] for e in eps], "problem": problem,
                     "t_understand": t_u, "t": time.time() - t0, "system": system, "said": said}
        v.save()
        return reply

    def end_conversation(self):
        if self.st["offer"]:
            self.st["offer"] = None  # walking away is not a yes
        self.history = []


class Village:
    def __init__(self, model, understand_model, fresh):
        self.model, self.understand_model = model, understand_model
        load = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
        self.life, self.personas, self.voices = load("data/life.json"), load("tools/personas.json"), load("data/voices.json")
        self.tasks, self.items = load("data/tasks.json"), load("data/items.json")
        self.schedules = load("data/schedules.json")["schedules"]
        self.world = World()
        self.state = {"day": 1, "period": 1, "inv": dict(self.items["start_inventory"].get("player", {})), "villagers": {}}
        if not fresh and os.path.exists(STATE):
            self.state = json.load(open(STATE, encoding="utf-8"))
        named = [(pl["names"][0], pl["x"], pl["y"]) for pl in self.life["places"].values() if pl.get("names")]
        spots = {}
        for g in load("data/gather.json")["spots"]:
            near = min(named, key=lambda n: (n[1] - g["x"]) ** 2 + (n[2] - g["y"]) ** 2)[0]
            spots.setdefault(self.items["items"][g["item"]]["name"], []).append("near " + near)
        self.gathering = "; ".join("%s: %s" % (k, " and ".join(v)) for k, v in spots.items())
        Memory.village_people = set(self.world.people) | {"thornwick", "elder", "maren", "garrick"}
        self.villagers = {vid: Villager(vid, self) for vid in self.world.villagers}

    day = property(lambda s: s.state["day"])
    period = property(lambda s: s.state["period"])
    inv = property(lambda s: s.state["inv"])

    def save(self):
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        json.dump(self.state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False)

    def meet(self):
        """The villagers meet (their lives bring them together each day): promised messages are passed on. If the
        listener already knows it (the player told them first), the promise is simply done."""
        out = []
        for a in self.villagers.values():
            for pr in a.mem.s["promises"]:
                if pr["state"] != "open" or pr["kind"] != "pass_message":
                    continue
                b = next((x for x in self.villagers.values() if x.name == pr["to_whom"]), None)
                if not b:
                    continue
                m = re.match(r"the traveller's name is (\w+)", pr["what"], re.I)
                if m:
                    known = b.mem.person()["name"]
                    if known and known["value"].lower() == m.group(1).lower():
                        pr["state"] = "moot"
                        out.append("%s went to tell %s the traveller's name, but %s already knew it" % (a.name, b.name, b.name))
                        continue
                    b.mem.set_name(m.group(1).capitalize(), self.day, source=a.name)
                    pr["state"] = "kept"
                    out.append("%s told %s: %s" % (a.name, b.name, pr["what"]))
                    continue  # the name is the record itself: one plain line, not a message about a message
                b.mem.s.setdefault("heard", []).append({"from": a.name, "about": "player", "day": self.day, "kind": "message",
                                                         "text": pr["what"]})
                pr["state"] = "kept"
                out.append("%s told %s: %s" % (a.name, b.name, pr["what"]))
        self.save()
        return out

    def next_day(self):
        out = self.meet()
        self.state["day"] += 1
        self.state["period"] = 1
        for vil in self.villagers.values():
            vil.mem.overnight(self.day)
        self.save()
        return out


HELP = """/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("villager", choices=["blacksmith", "elder"])
    ap.add_argument("--tier", choices=["16gb", "8gb"], default="16gb", help="16gb: qwen3.5 9B for both steps; 8gb: qwen3 4B")
    ap.add_argument("--model", default=None, help="override the tier's model")
    ap.add_argument("--understand-model", default=None, help="the model for step 1 (default: --model)")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--script")
    ap.add_argument("--debug", action="store_true")
    args = ap.parse_args()
    args.model = args.model or TIERS[args.tier]
    v = Village(args.model, args.understand_model or args.model, args.fresh)
    cur = v.villagers[args.villager]
    print("== %s (%s). /help for commands.\n" % (cur.name, args.model))
    lines = open(args.script, encoding="utf-8").read().splitlines() if args.script else None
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
        cmd = line.split()[0]
        if cmd == "/quit":
            break
        if cmd == "/help":
            print(HELP); continue
        if cmd == "/talk":
            cur.end_conversation()
            cur = v.villagers[line.split()[1]]
            print("   (you walk over to %s)\n" % cur.name); continue
        if cmd == "/bye":
            cur.end_conversation(); print("   (conversation over)\n"); continue
        if cmd == "/meet":
            cur.end_conversation()
            for x in v.meet() or ["nothing to pass on"]:
                print("   (%s)" % x)
            print(); continue
        if cmd == "/day":
            cur.end_conversation()
            for x in v.next_day():
                print("   (%s)" % x)
            print("   (next day: day %d)\n" % v.day); continue
        if cmd == "/time":
            v.state["period"] = (v.period + 1) % len(PERIODS); v.save()
            print("   (it is now %s)" % PERIODS[v.period]); continue
        if cmd == "/inv":
            print("   you carry: %s" % ", ".join("%s x%d" % (k, n) for k, n in v.inv.items() if n)); continue
        if cmd == "/mem":
            print(json.dumps({k: x for k, x in cur.mem.s.items()}, default=lambda o: None, ensure_ascii=False, indent=1)[:4000])
            continue
        if cmd == "/prompt":
            print(cur.last.get("system", "")); print("--- last line as sent:\n" + cur.last.get("said", "")); continue
        button = {"/give": "give", "/accept": "accept", "/decline": "decline"}.get(cmd)
        if button:
            line = {"give": "Here, take these.", "accept": "Yes, it's a deal.", "decline": "No thanks, not now."}[button]
            print("   (button: %s)" % button)
        reply = cur.say(line, button)
        print("%s> %s" % (cur.name, reply))
        if args.debug:
            L, u = cur.last, cur.last["u"]
            bits = ["%.1fs (understand %.1fs)" % (L["t"], L["t_understand"]), "%s: %s" % (u["kind"], u["meaning"])]
            if u["request"]["type"] != "none":
                bits.append("request %s -> %s: %s" % (u["request"]["type"], u["request"]["target"], u["request"]["content"]))
            if u["agrees"] != "none":
                bits.append("agrees " + u["agrees"])
            if u["toward"] != "none":
                bits.append("toward " + u["toward"])
            if L["note"]:
                bits.append("decided: " + L["note"])
            if L["added"]:
                bits.append("stored: " + "; ".join(L["added"]))
            if L["eps"]:
                bits.append("recalled: " + "; ".join(L["eps"]))
            if L["problem"]:
                bits.append("retried: " + L["problem"])
            if u.get("notes"):
                bits.append("checks: " + "; ".join(u["notes"]))
            print("   [" + "\n    ".join(bits) + "]")
        print()


if __name__ == "__main__":
    main()
