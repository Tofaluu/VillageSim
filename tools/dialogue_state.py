"""
The record of what is open between a villager and the player, and the model's reading of a line against it
(Claude, 2026-11-29; design: docs/DIALOGUE_STATE.md). Step 1 of the build: a view over the state chat_proto keeps
today (offer, job, job offer, promises, heard, plans), numbered for the model, and the reading itself, checked by
code. Nothing here changes the game yet: tools/acts_probe.py measures the reading on real player lines first.

The reading: one act per thing the line does, each naming the open item it touches (by number) or none:

    yes        agrees to the item (a deal, a job, a gift)          no       turns the item down
    ask        asks about the item's terms                         counter  names other terms for it
    hand_over  hands over what the item needs                      cancel   takes back something they had agreed
    new        asks for something new: a deal, work, a message to pass, a plan, gives a gift
    ask_past   asks what happened, was said or agreed before       talk     anything else (news, chat, a question about you)
"""
import json
import os
import re

from understand import post, words, QUESTION

DOES = ["yes", "no", "ask", "counter", "hand_over", "cancel", "new", "ask_past", "talk"]
NEW_KINDS = ["buy", "sell", "work", "message", "plan", "gift", "none"]

SCHEMA = {"type": "object", "properties": {"acts": {"type": "array", "items": {"type": "object", "properties": {
    # the order is the order the model writes them in: its own short reading first, then whether it looks back, then
    # what it does, and only then which open item (item first had it attach every line to item 1: 18/32, 11-29)
    "says": {"type": "string"}, "past": {"type": "boolean"},
    "does": {"type": "string", "enum": DOES}, "item": {"type": ["integer", "null"]},
    "kind": {"type": "string", "enum": NEW_KINDS}, "thing": {"type": "string"}, "qty": {"type": ["integer", "null"]},
    "coins": {"type": ["integer", "null"]}, "about": {"type": "string"}},
    "required": ["says", "past", "does", "item", "kind", "thing", "qty", "coins", "about"]}}}, "required": ["acts"]}

GUIDE = """You read one line a traveller says to {villager}, a villager, and say what the line does, as a list of acts.
Most lines do one thing; some do two ("yes, and tell Maren I'm here"). Don't split one thing into several acts.

What is open between {villager} and the traveller right now, numbered:
{items}

For each act, in this order:
- says: a few plain words of what this part of the line does, in your own words.
- past: true if it is about something that already happened or was said before (a deal done, a message, what
  someone said, what was agreed): a question about it, or a complaint about it. Otherwise false.
- does: if past is true: ask_past (asking or checking what happened) or cancel (wanting a done deal undone, money or
  goods back). If past is false: yes (agrees to an open item), no (turns an open item down, or says never mind),
  ask (a question about an open item's own terms), counter (other terms for an open item: another price or count),
  hand_over (gives over what an open item needs, in words like "here you go"), new (wants something that is not
  open: to buy, to sell, work, a message passed on, a plan to meet; or gives a gift), talk (anything else: news,
  greetings, thanks, their story, a question about {villager}'s life or views).
- item: the number of the open item the act is about. Only for yes, no, ask, counter, hand_over; a question about a
  different thing than an open item is new, not ask. Otherwise null.
- kind: for new: buy (they want to buy from {villager}), sell (they offer to sell to {villager}), work, message,
  plan, gift. Otherwise none.
- thing: the thing named, in the traveller's words, or "". qty: how many they said, or null. coins: a sum of coins
  they named, or null. about: for ask_past and message, a few words of what it is about, else "".

Saying what they have on them is not a hand over. Answer with the JSON only."""


def items_view(vil):
    """What is open between this villager and the player, as numbered entries: (text for the model, the record)."""
    st, mem, out = vil.st, vil.mem, []
    o = st.get("offer")
    if o and not o.get("eclipsed"):
        if o["type"] == "buy":
            out.append(("%s offered to sell them %s for %d coins; waiting on their answer" % (vil.name, vil.items_text({o["item"]: o["qty"]}), o["cost"]), ("quote", o)))
        elif o["type"] == "sell":
            out.append(("%s offered to buy %s from them for %d coins; waiting on their answer" % (vil.name, vil.items_text({o["item"]: o["qty"]}), o["cost"]), ("quote", o)))
        elif o["type"] == "gift":
            out.append(("they offered %s %s as a gift; %s said yes, waiting for them to hand it over" % (vil.name, vil.items_text({o["item"]: o["qty"]}), vil.name), ("gift", o)))
    pj = vil.pending_job()
    if pj:
        t = vil.task(pj["id"])
        out.append(("%s offered them a job: bring %s, for %d coins; waiting on their answer" % (vil.name, vil.items_text(t["requires"]), t["reward"].get("coin", 0)), ("job_offer", pj)))
    dec = st.get("declined_offer")
    if not pj and dec and dec.get("day") == vil.v.day and not (st.get("job") and st["job"]["status"] in ("accepted", "done")):
        # a job turned down today is still something to ask about ("What's the job?", "still want the 3 ore for 15?"):
        # with nothing open the question had no note and the reply made the job up (btd_p16, btd_p21, 12-03 replay)
        t = vil.task(dec["id"])
        out.append(("%s offered them a job today, which they turned down: bring %s, for %d coins; it still stands if they change their mind" % (vil.name, vil.items_text(t["requires"]), t["reward"].get("coin", 0)), ("job_offer", dec)))
    j = st.get("job")
    if j and j["status"] == "accepted":
        t = vil.task(j["id"])
        got = j.get("delivered", {})
        left = {i: n - got.get(i, 0) for i, n in t["requires"].items() if n - got.get(i, 0) > 0}
        out.append(("they agreed to %s's job: bring %s, for %d coins; still to bring: %s" % (vil.name, vil.items_text(t["requires"]), t["reward"].get("coin", 0), vil.items_text(left)), ("job", j)))
    for pr in mem.s.get("promises", []):
        if pr["state"] != "open":
            continue
        if pr["kind"] == "pass_message":
            out.append(("%s promised to tell %s, from them: \"%s\"" % (vil.name, pr["to_whom"], mem.plain(pr["what"])), ("message_out", pr)))
        elif pr["kind"] == "plan":
            out.append(("a plan agreed: %s%s" % (pr["what"], (" at %s" % pr["where"]) if pr.get("where") else ""), ("plan", pr)))
    return out


def render(items):
    return "\n".join("%d. %s" % (n + 1, t) for n, (t, _) in enumerate(items)) or "(nothing)"


def read_acts(vil, line, model):
    items = items_view(vil)
    talk = "\n".join('%s: "%s"' % (vil.name if who == "npc" else "Traveller", t) for who, t in vil.history[-4:])
    # the earlier talk is context only: given as one stream with the line, the reading read every line in it again
    # ("greets Garrick", "asks about work" from two lines back), and the line's own yes was the fourth act, dropped
    user = (("Earlier talk, for context only (already handled; do not read it again):\n%s\n\n" % talk) if talk else "") + \
        'The one line to read now:\nTraveller: "%s"\n->' % line
    out = post({"model": model, "stream": False, "think": False, "keep_alive": "30m", "format": SCHEMA,
                "options": {"temperature": 0, "num_predict": 400, "num_ctx": 4096},
                "messages": [{"role": "system", "content": GUIDE.format(villager=vil.name, items=render(items))},
                             {"role": "user", "content": user}]})
    try:
        acts = json.loads(out["message"]["content"])["acts"]
    except (ValueError, KeyError):
        acts = [{"item": None, "does": "talk", "kind": "none", "thing": "", "qty": None, "coins": None, "about": ""}]
    acts = check(acts, items, vil, line)
    if os.environ.get("VILLAGE_ACT_VERIFY", "0") == "1":  # off: the trained reader reads alone (its blind rounds were run so)
        acts = verify(acts, items, vil, line, model)
    return items, acts


def act_question(a, items, villager):
    """One act as a yes/no question a small model answers well: does the line really do this?"""
    it = items[a["item"] - 1][0] if a.get("item") else ""
    k = a.get("kind")
    thing = a.get("thing") or "something"
    return {
        "yes": "agree to this: %s" % it,
        "no": "turn this down or say never mind to it: %s" % it,
        "counter": "propose a different price or count for this: %s" % it,
        "hand_over": "hand over, right now, the things for this: %s" % it,
        "cancel": "want a deal already done undone (goods or coins given back)",
        "new": {"buy": "want to buy %s from %s now" % (thing, villager),
                "sell": "offer to sell %s to %s" % (thing, villager),
                "work": "ask %s for work or a job" % villager,
                "message": "ask %s to pass a message on to someone else" % villager,
                "plan": "ask %s to meet up or go somewhere together at a set time" % villager,
                "gift": "give %s something as a gift" % villager}.get(k, ""),
    }.get(a["does"], "")


def verify(acts, items, vil, line, model):
    """Each act that would change the game, checked by itself with one yes/no question (2026-11-30: the reading's
    main fault on hard lines was adding acts a line does not do, a plan in "perhaps another day"); an act answered no
    is dropped, and a line left with nothing is talk."""
    out = []
    for a in acts:
        q = act_question(a, items, vil.name) if a["does"] not in ("talk", "ask_past", "ask") else ""
        if q:
            r = post({"model": model, "stream": False, "think": False, "keep_alive": "30m",
                      "options": {"temperature": 0, "num_predict": 3},
                      "messages": [{"role": "user", "content":
                                    'A traveller says to %s, a villager: "%s"\nIn this line, does the traveller %s? '
                                    'Answer only yes or no.' % (vil.name, line, q)}]})
            if not r["message"]["content"].strip().lower().startswith("yes"):
                a = dict(a, checks=list(a.get("checks", [])) + ["verify said no: dropped"])
                continue
        out.append(a)
    return out or [{"item": None, "does": "talk", "kind": "none", "thing": "", "qty": None, "coins": None, "about": "",
                    "checks": ["every act dropped by verify: talk"]}]


def check(acts, items, vil, line):
    """The code's word over the model's: each act is held to the record and the hard signals in the line."""
    out = []
    from chat_proto import consents, HANDOVER, PAYMENT
    for a in acts:
        a = dict(a)
        notes = []
        n = a.get("item")
        if n is not None and not (1 <= n <= len(items)):
            notes.append("item %s is not on the list: none" % n)
            a["item"] = n = None
        rec = items[n - 1][1] if n else None
        if a["does"] == "cancel" and rec is None:
            # a take-back that names nothing is of the one open thing that can be taken back (a message or a plan just
            # asked for): "actually never mind, don't tell him" read right as 'withdraws the message' but linked to
            # nothing, then answered as a deal undone ('we've made no deals', newstyles 12-01)
            backable = [k_ for k_, (_, r_) in enumerate(items, 1) if r_ and r_[0] in ("message_out", "plan")]
            if len(backable) == 1:
                n = a["item"] = backable[0]
                rec = items[n - 1][1]
                notes.append("a take-back naming nothing: the one open message or plan")
        sentences = [p_ for p_ in re.split(r"(?<=[.!?])\s+", line) if p_.strip()]
        plain_yes = any(consents(p_) and "?" not in p_ for p_ in sentences)  # "Deal. And could you tell Maren...?"
        # "Good, one horseshoe for 8 coins then. I'll pay now.": saying they'll pay is a yes (held-out 3: read as ask)
        if a["does"] == "yes" and not plain_yes and not HANDOVER.search(line) and not PAYMENT.search(line):
            notes.append("a yes needs a plain yes in the line: ask")
            a["does"] = "ask"
        if a["does"] == "hand_over" and not (HANDOVER.search(line) or PAYMENT.search(line)) and plain_yes \
                and rec and rec[0] in ("job_offer", "quote"):
            # "got 2 herbs on me. deal": a yes to the offer, said with what they carry; the hand-over is the button's
            # (held-out 3: three such lines turned into 'ask')
            notes.append("a hand-over without one in the words, with a plain yes: yes")
            a["does"] = "yes"
        if a["does"] == "hand_over" and not (HANDOVER.search(line) or PAYMENT.search(line)):
            notes.append("a hand-over needs one in the words: talk")
            a["does"] = "talk" if not rec else "ask"
        if a["does"] in ("yes", "no", "ask", "counter", "hand_over", "cancel") and rec is None:
            if a["does"] in ("ask", "counter"):
                a["does"] = "new"
            notes.append("touches nothing open")
        if rec and rec[0] in ("message_out", "plan") and a["does"] in ("yes", "hand_over"):
            notes.append("a message or plan takes no yes from them: talk")
            a["does"] = "talk"
        item_named = vil.v.world.item_in(line)[0]
        if a["does"] == "new" and a["kind"] == "work":
            from understand import work_asked
            if not work_asked(line, vil.v.world):  # the same rule as the line's reading (understand.work_asked)
                notes.append("work named only as the traveller's own, or not asked for: talk")
                a["does"], a["kind"] = "talk", "none"
        if a["does"] == "new" and a["kind"] in ("buy", "sell") and not item_named and not a.get("thing"):
            notes.append("a deal with nothing named: talk")
            a["does"] = "talk"
        if a["does"] == "new" and a["kind"] == "none":
            if item_named:  # which way, from who has it (the game's data, not the wording)
                a["kind"] = "buy" if item_named in vil.sells and vil.st["stock"].get(item_named, 0) > 0 else "sell"
                notes.append("a new ask naming %s with no kind: %s, by who has it" % (item_named, a["kind"]))
            else:
                a["does"] = "talk"
                notes.append("a new ask of no kind naming nothing: talk")
        a["checks"] = notes
        out.append(a)
    return out
