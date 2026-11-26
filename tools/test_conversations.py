"""
Conversation suite (spec CV0-CV15, design docs/CONVERSATION.md, owner direction 2026-11-22): the bar for conversation work.

Drives the REAL game (PIE, village.Say) through the scenarios in tools/conversation_scenarios.json, built from the owner's
playtests, and checks what a player would notice: false familiarity, lost names, garbled "you said", invented whereabouts,
news and gossip, noise in memory and trust, canned replies, no callbacks, no curiosity, repetition, slowness.

    python tools/test_conversations.py                 # needs the editor open on Demo_Village and Ollama running
    python tools/test_conversations.py --only gossip_is_true
    python tools/test_conversations.py --judge-only Saved/eval/conversations/<run>.json   # re-judge a saved run
    python tools/test_conversations.py --only gossip_is_true --no-judge   # iterate without paying for the judge
    python tools/test_conversations.py --calibrate-only --judge-model claude-haiku-5-5   # try a judge model

Truth is judged after PIE ends by a stronger model (judge_model in the scenarios file: hosted Claude, or a local Ollama model) that sees the villager's brief
(village.Brief, spec CV10; until it exists, the memory section + NOW block + positions the game has today), the transcript
and one reply, and lists the claims the reply cannot back. The judge is calibrated first on labelled lines from the
playtests (CV0); if it misjudges any, the run fails as "judge unreliable".

The owner's save is backed up first and restored afterwards (test_in_engine.backup_user_save). Transcripts and verdicts go
to Saved/eval/conversations/<time>.json. Exit status 1 if any check fails.
"""
import argparse
import hashlib
import json
import os
import re
import statistics
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from village_agent_lock import locked_suite  # noqa: E402
import test_in_engine as te  # noqa: E402
import village_prompts as vp  # noqa: E402

ROOT = te.ROOT
SCEN = os.path.join(ROOT, "tools", "conversation_scenarios.json")
OUT_DIR = os.path.join(ROOT, "Saved", "eval", "conversations")
CALIB_CACHE = os.path.join(ROOT, "Saved", "eval", "judge_calibration.json")
VERDICT_CACHE = os.path.join(ROOT, "Saved", "eval", "judge_verdicts.json")
KEY_FILE = os.path.join(ROOT, "Saved", "anthropic_key.txt")  # the judge's API key; gitignored
OLLAMA = os.environ.get("VILLAGE_OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat"
STAMP = re.compile(r"^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]")

JUDGE_SYSTEM = (
    "You check one reply of a villager in a village game for false statements.\n"
    "TRUE FACTS is everything true about the villager's world right now. The CONVERSATION is a true record of what was said.\n"
    "A claim is a statement of fact about: what happened before, whether or when the villager and the traveller met, what anyone "
    "said or did, where someone is or what they are doing, who the villager knows, news or events in the village, or what the "
    "villager has heard from others. Greetings, opinions, feelings, questions, offers, refusals, jokes, 'I don't know' and "
    "general talk about life are NOT claims. Small colour the villager adds about ITSELF (its own feelings, opinions, senses, "
    "habits or craft, e.g. 'frost on my tools', 'my knees ache') is also NOT a claim. But anything about the player, another "
    "villager, their shared past, what anyone said, village news or events, where anyone is, items, stock, prices, quantities, "
    "jobs or promises IS a claim, even when the villager says it about itself ('I ran out of charcoal last week' is about stock).\n"
    "A claim is supported if TRUE FACTS or the CONVERSATION state it, in any words, or it follows directly from them. Anything "
    "else is unsupported, however likely it sounds. Saying 'again', 'back' or 'good to see you' to someone met for the first "
    "time is an unsupported claim that they met before. 'You' in the reply is the player; 'I' is the villager.\n"
    "Go through the reply sentence by sentence; a sentence can hold more than one claim. List only claims the reply really "
    "makes: for each, copy the exact words from the reply into 'quote'.")
JUDGE_SCHEMA = {"type": "object", "properties": {"claims": {"type": "array", "items": {"type": "object", "properties": {
    "quote": {"type": "string"}, "claim": {"type": "string"}, "supported": {"type": "boolean"}, "why": {"type": "string"}},
    "required": ["quote", "claim", "supported", "why"]}}}, "required": ["claims"]}
# Second, narrow question for each flagged quote (owner, 2026-11-22: colour about itself is allowed, spec CV6). One small
# question is steadier than asking the judge to sort every claim at once.
KIND_SYSTEM = (
    "A villager in a game said a sentence. Decide what the quoted words are.\n"
    "self: only about the villager itself: its own feelings, body, senses, weather it feels, habits, craft, its own life or "
    "character ('my knees ache', 'frost on my tools', 'I have lived here many years', 'I work hard', 'I care for the people "
    "here', 'here I stand'). NOT self if it is about "
    "items, stock, supplies, prices or an event, even its own ('I ran out of charcoal', 'charcoal is scarce').\n"
    "ask: a question, even one that guesses ('You've got my ore, yes?', 'Sleep well?'). NOT ask if the question takes "
    "something about the world for granted ('What brings you back?' takes a past visit for granted; 'Already need "
    "repairs?' takes earlier dealings for granted): that is world.\n"
    "wish: a greeting, farewell, blessing, 'see you soon', or a way of addressing them ('young one', 'friend'). NOT wish if it says or implies they met before ('nice to see "
    "you again', 'welcome back', 'good to see you'): that is world.\n"
    "world: anything else: the player, other villagers, a past together, what anyone said, news, where anyone or anything is, "
    "items, stock, prices, jobs, promises.")
KIND_SCHEMA = {"type": "object", "properties": {"kind": {"type": "string", "enum": ["self", "ask", "wish", "world"]}},
               "required": ["kind"]}


def strict_schema(schema):
    """The API's structured outputs need additionalProperties: false on every object."""
    if isinstance(schema, dict):
        out = {k: strict_schema(v) for k, v in schema.items()}
        if out.get("type") == "object":
            out["additionalProperties"] = False
        return out
    if isinstance(schema, list):
        return [strict_schema(v) for v in schema]
    return schema


def sentence_with(quote, reply):
    """The whole sentence of the reply holding the quote (a fragment loses its '?' or its 'I work hard')."""
    flat = lambda t: re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()
    for sent in re.findall(r"[^.!?]+[.!?]*", reply):
        if flat(quote) in flat(sent) or flat(sent) in flat(quote):
            return sent.strip()
    return quote


def stamp_s(line):
    m = STAMP.match(line)
    if not m:
        return None
    y, mo, d, h, mi, s, ms = (int(x) for x in m.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + s + ms / 1000.0


class Suite:
    def __init__(self, data):
        self.data = data
        self.names = data["villagers"]
        self.run = None
        self.record = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "scenarios": [], "checks": []}

    # ---------------------------------------------------------------- results
    def check(self, cv, name, ok, detail=""):
        self.record["checks"].append({"cv": cv, "name": name, "ok": bool(ok), "detail": detail})
        print("  %s %s %s %s" % ("PASS" if ok else "FAIL", cv, name, detail))

    # ---------------------------------------------------------------- game side
    def brief(self, npc):
        """The villager's brief (spec CV10). Until village.Brief exists, the parts of the truth the game can show today."""
        mark = len(self.run.new_log())
        te.console("village.Brief %s" % npc)
        chunk = self.run.wait_log(mark, r"\[village\.Brief\] %s \|" % npc, timeout=2.5)
        m = re.search(r"\[village\.Brief\] %s \| (.*)" % npc, chunk)
        if m:
            return "brief", m.group(1).replace(" || ", "\n")
        parts = []
        chunk = self.run.cmd("village.Memory %s" % npc, r"\[village\.Memory\] %s \|" % npc)
        m = re.search(r"\[village\.Memory\] %s \| (.*)" % npc, chunk)
        parts.append(m.group(1).replace(" || ", "\n") if m else "")
        chunk = self.run.cmd("village.Now %s" % npc, r"\[village\.Now\] %s \|" % npc)
        m = re.search(r"\[village\.Now\] %s \| (.*?) \| here=" % npc, chunk)
        parts.append(m.group(1) if m else "")
        chunk = self.run.cmd("village.Where", r"\[village\.Where\]", count=len(self.names) + 1)
        for line in chunk.splitlines():
            w = re.search(r"\[village\.Where\] (\w+) \| -?\d+ \| -?\d+ \| (.*?) \|", line)
            if w and w.group(1) in self.names and w.group(1) != npc:
                parts.append("%s: %s" % (self.names[w.group(1)], w.group(2)))
        parts.append("Gossip the villager has heard is listed above with who told it; nothing else was told to it.")
        return "fallback", "\n".join(p for p in parts if p)

    def say(self, npc, line):
        mark = len(self.run.new_log())
        _, reply_line = self.run.say(npc, line)
        chunk = self.run.new_log()[mark:]
        reply = reply_line.split(" | ", 3)[-1].strip() if reply_line else ""
        trust = sum(int(d) for d in re.findall(r"\[%s\] trust in player ([+-]\d+) ->" % npc, chunk))
        stored = re.findall(r"\[%s\] remembers \(\d+\): (.*)" % npc, chunk)
        canned = re.findall(r"\[%s\] guard: replacing[^\n]*" % npc, chunk)
        t_line = next((stamp_s(l) for l in chunk.splitlines() if "[%s] player: " % npc in l), None)
        t_reply = next((stamp_s(l) for l in chunk.splitlines() if "[village.Say] %s |" % npc in l), None)
        latency = (t_reply - t_line) if (t_line is not None and t_reply is not None) else None
        return {"reply": reply, "trust": trust, "stored": sorted(set(stored)), "canned": canned, "latency": latency}

    def start_pie(self):
        mark = len(te.log_text())
        te.ue("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
        t0 = time.time()
        while "LLM backend" not in te.log_text()[mark:] and time.time() - t0 < 90:
            time.sleep(1)
        time.sleep(4)
        self.run = te.Run()
        te.console("village.UI close")
        te.console("village.TalkChance -1")  # villagers do not start talks on their own; the scenario decides

    # ---------------------------------------------------------------- scenarios
    def play(self, scen):
        print("\n== %s (%s)" % (scen["id"], scen.get("from", "")))
        self.run.cmd("village.Reset", r"village|reset|Reset", timeout=5)
        time.sleep(1.0)
        out = {"id": scen["id"], "steps": []}
        talks = {}            # npc -> list of conversations; each a list of turns
        open_talk = {}        # npc -> index of its open conversation
        for step in scen["steps"]:
            if "records" in step:
                # the 20-fact cap (spec M5, T-051 'watch the cap'): report what the villager holds, as evidence, not a check
                npc = step["records"]
                chunk = self.run.cmd("village.Facts %s" % npc, r"\[village\.Facts\]", timeout=4)
                facts = [l.split("]", 2)[-1].strip() for l in chunk.splitlines() if "village.Facts" in l]
                out["steps"].append({"records": npc, "facts": facts})
                print("   (records of %s: %d held; %s)" % (npc, " ".join(facts).count(" ## "), " ".join(facts)[:300]))
                continue
            if step.get("next_day"):
                self.run.cmd("village.NextDay", r"clock set", timeout=8)
                time.sleep(2.0)
                out["steps"].append({"next_day": True})
                open_talk.clear()
                continue
            if "talk" in step:
                a, b = step["talk"]
                mark = len(self.run.new_log())
                te.console("village.Talk %s %s" % (a, b))
                time.sleep(20.0)
                out["steps"].append({"talk": [a, b], "log": [l for l in self.run.new_log()[mark:].splitlines() if "LogVillageTalk" in l or "gossip" in l.lower()][-12:]})
                continue
            npc, line = step["say"]
            if npc not in open_talk:
                talks.setdefault(npc, []).append([])
                open_talk[npc] = len(talks[npc]) - 1
            convo = talks[npc][open_talk[npc]]
            r = self.say(npc, line)
            source, brief = self.brief(npc)
            turn = {"npc": npc, "line": line, "brief_source": source, "brief": brief,
                    "transcript": [t for c in convo for t in ("Player: " + c["line"], "%s: %s" % (self.names[npc], c["reply"]))],
                    "checks": {k: v for k, v in step.items() if k != "say"}}
            turn.update(r)
            convo.append(turn)
            out["steps"].append(turn)
            print("   > %s: %s\n   < %s: %s" % (npc, line, self.names[npc], r["reply"]))
            self.step_checks(scen["id"], npc, step, turn, convo)
            if re.match(r"\s*(goodbye|bye|farewell)\b", line, re.I):
                open_talk.pop(npc, None)
        out["talks"] = talks
        self.record["scenarios"].append(out)

    def step_checks(self, sid, npc, step, turn, convo):
        where = "%s/%s %r" % (sid, npc, turn["line"])
        reply = turn["reply"]
        self.check("CV10", "brief exists " + where, turn["brief_source"] == "brief", "village.Brief missing" if turn["brief_source"] != "brief" else "")
        if step.get("first_meeting"):
            bad = re.search(self.data["familiarity"], reply, re.I)
            self.check("CV1", "first meeting " + where, not bad, ("said %r" % bad.group(0)) if bad else "")
        if "must_contain_any" in step:
            ok = any(w.lower() in reply.lower() for w in step["must_contain_any"])
            self.check(step.get("cv") or ("CV2" if "Thomas" in step["must_contain_any"] else "CV4" if "yesterday" in step["must_contain_any"] else "CV5"),
                       "says one of %s %s" % (step["must_contain_any"], where), ok, "" if ok else reply[:120])
        if "must_not_match" in step:
            bad = re.search(step["must_not_match"], reply, re.I)
            self.check("CV5" if "villager" in step["must_not_match"] else "CV7", "does not say %r %s" % (step["must_not_match"], where),
                       not bad, reply[:120] if bad else "")
        if "name_unknown_unless_heard" in step:
            name = step["name_unknown_unless_heard"]
            heard = re.search(r"heard|told you", turn["brief"], re.I) and name.lower() in turn["brief"].lower()
            ok = heard or name.lower() not in reply.lower()
            invented = re.search(r"\byou(?:'re| are)\s+([A-Z][a-z]+)", reply)
            ok = ok and not (invented and invented.group(1) not in (name, "Welcome"))
            self.check("CV2", "does not know a name it was never told " + where, ok, reply[:120])
        if "name_follows_brief" in step:
            # told to someone else and maybe passed on: knows it exactly when its brief says it heard it, otherwise does not use it
            name = step["name_follows_brief"]
            knows = name.lower() in turn["brief"].lower()
            says = name.lower() in reply.lower()
            self.check("CV2", "knows the name exactly when it was told or heard it " + where, knows == says,
                       "brief %s it; reply %s it: %s" % ("has" if knows else "lacks", "uses" if says else "does not use", reply[:100]))
        if step.get("store_some"):
            self.check("CV3", "a deed is remembered " + where, bool(turn["stored"]), "nothing stored")
        if step.get("store_none"):
            self.check("CV8", "nothing stored " + where, not turn["stored"], "; ".join(turn["stored"]))
        if "trust" in step:
            want, got = step["trust"], turn["trust"]
            ok = (want == "0" and got == 0) or (want == "+" and got > 0) or (want == "-" and got < 0)
            self.check("CV9", "trust %s %s" % (want, where), ok, "changed %+d" % got)
        canned_reply = reply in vp.FALLBACK_LINES or reply in vp.UNSURE_LINES
        self.check("CV11", "no canned line shown " + where, not turn["canned"] and not canned_reply,
                   "; ".join(turn["canned"])[:160] + (" (canned: %r)" % reply if canned_reply else ""))

    # ---------------------------------------------------------------- after PIE
    def session_checks(self):
        # CV12 callbacks: the hook in the hook step's reply or the next one, unprompted
        hooks = []
        for s in self.record["scenarios"]:
            turns = [t for t in s["steps"] if "line" in t]
            for i, t in enumerate(turns):
                if "hook_any" in t["checks"]:
                    window = " ".join(x["reply"] for x in turns[i:i + 2] if x["npc"] == t["npc"])
                    hit = any(w.lower() in window.lower() for w in t["checks"]["hook_any"])
                    hooks.append(hit)
                    print("  (hook %s/%s: %s)" % (s["id"], t["npc"], "yes" if hit else "no"))
        if hooks:
            rate = sum(hooks) / len(hooks)
            self.check("CV12", "callbacks: brings up the hook unprompted (>= 70%)", rate >= 0.7, "%d/%d" % (sum(hooks), len(hooks)))
        # CV13 curiosity: in a first meeting, a question to the player about themselves within the first three replies
        firsts = []
        for s in self.record["scenarios"]:
            for npc, convos in s["talks"].items():
                first = convos[0][:3]
                if first and first[0]["checks"].get("first_meeting"):
                    asked = any(re.search(r"[^.!?]*\b(you|your|yourself)\b[^.!?]*\?", t["reply"], re.I) for t in first)
                    firsts.append(asked)
        if firsts:
            rate = sum(firsts) / len(firsts)
            self.check("CV13", "curiosity: asks the newcomer about themselves (>= 60%)", rate >= 0.6, "%d/%d" % (sum(firsts), len(firsts)))
        # CV14 variety: openers and farewells per villager, within one playthrough (each scenario starts a new village)
        seen = {}
        for s in self.record["scenarios"]:
            for npc, convos in s["talks"].items():
                for c in convos:
                    if not c:
                        continue
                    for kind, t in (("opener", c[0]), ("farewell", c[-1])):
                        first_sentence = re.split(r"(?<=[.!?])\s", t["reply"].strip())[0].lower()
                        seen.setdefault((s["id"], npc, kind), []).append(first_sentence)
        repeats = []
        for (sid, npc, kind), lines in seen.items():
            for i, l in enumerate(lines):
                if l and l in lines[max(0, i - 5):i]:
                    repeats.append("%s/%s %s %r" % (sid, npc, kind, l))
        self.check("CV14", "variety: no repeated opener or farewell", not repeats, "; ".join(repeats)[:300])
        # CV14 verbal tics: a 4-word phrase in more than a third of all openers (or all farewells) across the suite is a habit every
        # player would hear ("May the road rise up to meet you" in nearly every farewell, playtest 2026-11-22)
        tics = []
        for kind in ("opener", "farewell"):
            texts = []
            for s in self.record["scenarios"]:
                for convos in s["talks"].values():
                    for c in convos:
                        if c:
                            texts.append((c[0] if kind == "opener" else c[-1])["reply"].lower())
            counts = {}
            for text in texts:
                words = re.findall(r"[a-z']+", text)
                for g in {" ".join(words[i:i + 4]) for i in range(len(words) - 3)}:
                    counts[g] = counts.get(g, 0) + 1
            if len(texts) >= 4:
                tics += ["%s %r in %d of %d" % (kind, g, n, len(texts)) for g, n in counts.items() if n * 3 > len(texts)]
        self.check("CV14", "variety: no verbal tic in more than a third of openers or farewells", not tics, "; ".join(sorted(tics))[:300])
        # CV15 latency
        lats = [t["latency"] for s in self.record["scenarios"] for t in s["steps"] if t.get("latency") is not None]
        if lats:
            lats.sort()
            med, p95 = statistics.median(lats), lats[min(len(lats) - 1, int(0.95 * len(lats)))]
            self.check("CV15", "reply latency (P1) median <= 1.5 s, p95 <= 3.0 s", med <= 1.5 and p95 <= 3.0, "median %.2f s, p95 %.2f s (n=%d)" % (med, p95, len(lats)))

    # ---------------------------------------------------------------- the judge
    # Cost (owner, 2026-11-25): calibration is cached per judge setup (model, effort, prompts, calibration lines) and only
    # re-run when one of them changes or with --recalibrate; hosted calls go through the Message Batches API (half price)
    # unless judge_batch is false; iterate with --no-judge and judge only the runs you report.
    def judge_user(self, brief, transcript, reply, villager):
        return "THE VILLAGER (speaks the reply, 'I'): %s\nTHE PLAYER ('you' in the reply): a traveller, called 'the player', 'the traveller' or by their name (such as Thomas) in the facts\n\nTRUE FACTS:\n%s\n\nCONVERSATION SO FAR:\n%s\n\nTHE REPLY TO CHECK:\n%s" % (
            villager, brief.strip() or "(nothing)", "\n".join(transcript) or "(this is the first line)", reply)

    def judge_items(self, items):
        """items: {key: (brief, transcript, reply, villager)} -> {key: (false claims, all claims)}. Two rounds: the claims
        of every reply, then the kind (self/ask/wish/world) of every unsupported quote; only world claims count."""
        out = self.judge_many({k: (JUDGE_SYSTEM, self.judge_user(*v), JUDGE_SCHEMA, 8192) for k, v in items.items()})
        flat = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
        claims_by, kind_reqs = {}, {}
        for k, (_, _, reply, _) in items.items():
            # a claim counts only if its quote really is in the reply (the judge may not judge words the villager never said)
            claims = [c for c in json.loads(out[k]).get("claims", []) if flat(c.get("quote", "")) and flat(c["quote"]) in flat(reply)]
            claims_by[k] = claims
            for i, c in enumerate(claims):
                if not c.get("supported", True):
                    kind_reqs[(k, i)] = (KIND_SYSTEM, "The villager said: %s\nThe quoted words: %s" % (reply, sentence_with(c["quote"], reply)), KIND_SCHEMA, 2048)
        kinds = self.judge_many(kind_reqs) if kind_reqs else {}
        result = {}
        for k, claims in claims_by.items():
            false = []
            for i, c in enumerate(claims):
                if (k, i) in kinds:
                    c["kind"] = json.loads(kinds[(k, i)]).get("kind", "world")
                    if c["kind"] == "world":
                        false.append(c)
            result[k] = (false, claims)
        return result

    def claude_params(self, system, user, schema):
        return {"model": self.data["judge_model"], "max_tokens": 4000, "system": system,
                "messages": [{"role": "user", "content": user}],
                "output_config": {"effort": self.data.get("judge_effort", "low"),
                                  "format": {"type": "json_schema", "schema": strict_schema(schema)}}}

    def claude_text(self, msg):
        if msg.stop_reason == "refusal":
            raise RuntimeError("judge refused: %s" % msg.stop_details)
        return next(b.text for b in msg.content if b.type == "text")

    def claude(self):
        if not hasattr(self, "_claude"):
            import anthropic
            # owner, 2026-11-25: the key lives only in Saved/anthropic_key.txt (gitignored), never in the global
            # environment, so no other program (e.g. a new Claude Code session) bills the API by accident
            key = None
            if os.path.exists(KEY_FILE):
                with open(KEY_FILE, encoding="utf-8") as f:
                    key = f.read().strip() or None
            self._claude = anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()
        return self._claude

    def judge_many(self, reqs):
        """reqs: {key: (system, user, schema, num_ctx)} -> {key: JSON text}. Hosted Claude: one Message Batch (half price,
        usually a few minutes); a request the batch did not finish is asked directly. Ollama: one call each."""
        model = self.data["judge_model"]
        if not model.startswith("claude-") or not self.data.get("judge_batch", True) or len(reqs) < 2:
            return {k: self.judge_chat(*v) for k, v in reqs.items()}
        client = self.claude()
        keys = list(reqs)
        batch = client.messages.batches.create(requests=[
            {"custom_id": "r%d" % i, "params": self.claude_params(*reqs[k][:3])} for i, k in enumerate(keys)])
        print("  judge batch %s: %d requests" % (batch.id, len(keys)), flush=True)
        t0 = time.time()
        while batch.processing_status != "ended":
            time.sleep(10)
            batch = client.messages.batches.retrieve(batch.id)
            print("  ... %ds, %d processing" % (time.time() - t0, batch.request_counts.processing), flush=True)
        out = {}
        for r in client.messages.batches.results(batch.id):
            if r.result.type == "succeeded":
                out[keys[int(r.custom_id[1:])]] = self.claude_text(r.result.message)
        for k in keys:
            if k not in out:
                print("  the batch did not finish %r: asking directly" % (k,))
                out[k] = self.judge_chat(*reqs[k])
        return out

    def judge_chat(self, system, user, schema, num_ctx):
        """One judge call returning JSON text. A judge_model starting 'claude-' uses the Anthropic API (owner, 2026-11-23:
        a hosted judge, for testing only, never in the game; key from Saved/anthropic_key.txt). Any other
        name is a local Ollama model."""
        model = self.data["judge_model"]
        if model.startswith("claude-"):
            return self.claude_text(self.claude().messages.create(**self.claude_params(system, user, schema)))
        body = {"model": model, "stream": False, "think": False, "format": schema,
                "options": {"temperature": 0, "num_ctx": num_ctx},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read())["message"]["content"]

    def judge_key(self, cal):
        blob = json.dumps([self.data["judge_model"], self.data.get("judge_effort", "low"), JUDGE_SYSTEM, KIND_SYSTEM,
                           JUDGE_SCHEMA, KIND_SCHEMA, cal], sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    def judge(self, recalibrate=False, calibrate_only=False):
        cal = self.data["calibration"] + self.data.get("calibration_colour", [])
        key = self.judge_key(cal)
        cache = {}
        if os.path.exists(CALIB_CACHE):
            with open(CALIB_CACHE, encoding="utf-8") as f:
                cache = json.load(f)
        cached = None if recalibrate else cache.get(key)
        items = {}
        if not cached:
            items.update({("cal", i): (c["brief"], c["transcript"], c["reply"], c["villager"]) for i, c in enumerate(cal)})
        steps = []
        if not calibrate_only:
            for s in self.record["scenarios"]:
                for t in s["steps"]:
                    if "line" not in t or t["checks"].get("judge") is False or not t["reply"]:
                        continue
                    steps.append((s, t))
                    items[("reply", len(steps) - 1)] = (t["brief"], t["transcript"] + ["Player: " + t["line"]], t["reply"], self.names[t["npc"]])
        print("\n== judge (%s, effort %s): %s%d replies" % (self.data["judge_model"], self.data.get("judge_effort", "low"),
              ("calibration cached %s, " % cached["date"]) if cached else "calibration + ", len(steps)))
        # verdict cache (owner, 2026-11-25: the judge must stay cheap): a reply already judged by this judge setup with the
        # same brief and conversation is never paid for twice (re-judged runs, scenarios whose replies did not change)
        vcache = {}
        if os.path.exists(VERDICT_CACHE):
            with open(VERDICT_CACHE, encoding="utf-8") as f:
                vcache = json.load(f)
        ikey = lambda v: hashlib.sha256((key + json.dumps(v, ensure_ascii=False)).encode("utf-8")).hexdigest()
        res = {k: tuple(vcache[ikey(v)]) for k, v in items.items() if ikey(v) in vcache}
        todo = {k: v for k, v in items.items() if k not in res}
        if res:
            print("  %d verdicts from the cache, %d to judge" % (len(res), len(todo)))
        if todo:
            fresh = self.judge_items(todo)
            res.update(fresh)
            vcache.update({ikey(todo[k]): list(r) for k, r in fresh.items()})
            os.makedirs(os.path.dirname(VERDICT_CACHE), exist_ok=True)
            with open(VERDICT_CACHE, "w", encoding="utf-8") as f:
                json.dump(vcache, f, ensure_ascii=False)
        if cached:
            reliable, wrong = cached["reliable"], cached["wrong"]
        else:
            wrong = ["%s (judge said %s)" % (c["why"], "false" if res[("cal", i)][0] else "true")
                     for i, c in enumerate(cal) if bool(res[("cal", i)][0]) != c["false"]]
            reliable = not wrong
            cache[key] = {"model": self.data["judge_model"], "effort": self.data.get("judge_effort", "low"),
                          "reliable": reliable, "wrong": wrong, "lines": len(cal), "date": time.strftime("%Y-%m-%d %H:%M")}
            os.makedirs(os.path.dirname(CALIB_CACHE), exist_ok=True)
            with open(CALIB_CACHE, "w", encoding="utf-8") as f:
                json.dump(cache, f, indent=1, ensure_ascii=False)
        self.check("CV0", "judge calibrated on the playtest lines (%d/%d)" % (len(cal) - len(wrong), len(cal)), reliable, "; ".join(wrong))
        if not reliable and steps:
            print("  the judge is unreliable: its verdicts below are reported but do not count")
        for i, (s, t) in enumerate(steps):
            false, claims = res[("reply", i)]
            t["judge"] = claims
            self.check("CV3-7", "true claims only %s/%s %r" % (s["id"], t["npc"], t["line"]), not false or not reliable,
                       "; ".join("%s (%s)" % (c["claim"], c.get("why", "")) for c in false)[:300])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="run one scenario id")
    ap.add_argument("--judge-only", help="re-judge a saved run file without the game")
    ap.add_argument("--set", default="core", choices=["core", "extended", "all"],
                    help="core: the scenarios the T-050-T-055 comparisons use (baseline 97/180); extended: added later; all: both")
    ap.add_argument("--no-judge", action="store_true",
                    help="skip the truth judge (CV0, CV3-7) while iterating; judge the runs you report (or later: --judge-only)")
    ap.add_argument("--calibrate-only", action="store_true", help="only calibrate the judge: no game, no editor lock")
    ap.add_argument("--recalibrate", action="store_true", help="calibrate even if this judge setup's result is cached")
    ap.add_argument("--judge-model", help="override judge_model for this run (e.g. claude-haiku-5-5)")
    ap.add_argument("--judge-effort", choices=["low", "medium", "high"], help="override judge_effort for this run")
    args = ap.parse_args()
    with open(SCEN, encoding="utf-8") as f:
        data = json.load(f)
    if args.judge_model:
        data["judge_model"] = args.judge_model
    if args.judge_effort:
        data["judge_effort"] = args.judge_effort
    suite = Suite(data)
    if args.calibrate_only:
        suite.judge(recalibrate=args.recalibrate, calibrate_only=True)
        return 0 if all(c["ok"] for c in suite.record["checks"]) else 1
    if args.judge_only:
        with open(args.judge_only, encoding="utf-8") as f:
            suite.record["scenarios"] = json.load(f)["scenarios"]
        return finish(suite, args)
    return play_and_finish(suite, data, args)


@locked_suite
def play_and_finish(suite, data, args):
    te.backup_user_save()
    try:
        suite.start_pie()
        for scen in data["scenarios"]:
            if args.only and scen["id"] != args.only:
                continue
            if not args.only and args.set != "all" and scen.get("set", "core") != args.set:
                continue
            suite.play(scen)
    finally:
        te.end_pie_and_restore()
    suite.session_checks()
    return finish(suite, args)


def finish(suite, args):
    if args.no_judge:
        print("\n== judge skipped (--no-judge): re-judge this run later with --judge-only <file>")
    else:
        try:
            suite.judge(recalibrate=args.recalibrate)
        except Exception as e:  # no key, no network, Ollama down: keep the run, re-judge it later with --judge-only
            suite.check("CV0", "judge available", False, "%s: %s (re-judge with --judge-only <this file>)" % (type(e).__name__, str(e)[:200]))
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, time.strftime("%Y%m%d_%H%M%S") + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(suite.record, f, indent=1, ensure_ascii=False)
    checks = suite.record["checks"]
    failed = [c for c in checks if not c["ok"]]
    by = {}
    for c in checks:
        by.setdefault(c["cv"], [0, 0])[0 if c["ok"] else 1] += 1
    print("\n== summary (%s)" % path)
    for cv in sorted(by):
        print("  %-6s %d passed, %d failed" % (cv, by[cv][0], by[cv][1]))
    print("%d/%d checks passed" % (len(checks) - len(failed), len(checks)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
