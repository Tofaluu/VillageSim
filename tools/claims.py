"""
Read a villager's reply back into the claims it makes, and check each against the game's records (Claude, 2026-11-27).

The game decides and the model only phrases; but a small model phrases facts wrong ("you brought the ore for nine
coins, as agreed" when nothing was agreed; "Garrick said he'd keep the nails" when Garrick said nothing). Matching
phrases catches only the phrasings already seen, so instead one short model call lists what the reply CLAIMS, in fixed
fields, each with its exact words, and code checks every claim against what the game holds:

  moved     something changing hands right now        -> only what the game moved this line, the right way round
  prices    a price for a thing                       -> the villager's real price (selling or buying), or the deal on the table
  stock     having or not having something to sell   -> the villager's real stock
  others    what another villager said, did or knows -> only what that villager really passed on
  promises  something the villager will do or keep    -> only what the game decided this line

What fails is returned as plain corrections for one retry; a sentence still false after it is dropped.
"""
import json
import re

SCHEMA = {
    "type": "object",
    "properties": {
        "moved": {"type": "array", "items": {"type": "object", "properties": {
            "giver": {"type": "string", "enum": ["speaker", "listener"]}, "thing": {"type": "string"},
            "quote": {"type": "string"}}, "required": ["giver", "thing", "quote"]}},
        "prices": {"type": "array", "items": {"type": "object", "properties": {
            "thing": {"type": "string"}, "coins": {"type": "integer"}, "count": {"type": "integer"},
            "way": {"type": "string", "enum": ["speaker_sells", "speaker_buys"]}, "quote": {"type": "string"}},
            "required": ["thing", "coins", "count", "way", "quote"]}},
        "stock": {"type": "array", "items": {"type": "object", "properties": {
            "thing": {"type": "string"}, "has": {"type": "boolean"}, "quote": {"type": "string"}},
            "required": ["thing", "has", "quote"]}},
        "others": {"type": "array", "items": {"type": "object", "properties": {
            "who": {"type": "string"}, "quote": {"type": "string"}}, "required": ["who", "quote"]}},
        "promises": {"type": "array", "items": {"type": "object", "properties": {
            "what": {"type": "string"}, "quote": {"type": "string"}}, "required": ["what", "quote"]}},
    },
    "required": ["moved", "prices", "stock", "others", "promises"],
}

GUIDE = """You read one line a villager ({speaker}) says to a traveller in a village game, and list the claims of fact it makes. Fields (each claim with "quote", the exact words it is in):
- moved: something handed over RIGHT NOW in this line ("here's your dagger", "take these coins", "I'll take the ore, here are six coins"). giver: speaker or listener. thing: what (coins count as "coins"). Not offers or questions ("do you want it?", "hand it over and I'll pay").
- prices: any price said for a thing. coins: the number; count: how many of the thing it is for (1 if one); way: speaker_sells (the speaker asks it for the thing) or speaker_buys (the speaker pays it for the thing).
- stock: the speaker saying they have or don't have something to sell ("I have none left": has false).
- others: anything said about what another person ({others}) said, did, knows or asked ("Garrick told me...", "she'll be glad", "he kept your dagger"). who: that person.
- promises: anything the speaker says they will do later or have arranged ("I'll tell him", "I'll keep it for you", "come back tomorrow and I'll pay").
Lists are [] when there is nothing of that kind. Only what the line itself says.
Answer with JSON only:
{schema}"""


def read(reply, speaker, others, post, model):
    """The claims a reply makes, as fixed fields (empty lists when the model's answer is not whole JSON)."""
    system = GUIDE.format(speaker=speaker, others=", ".join(others), schema=json.dumps(SCHEMA))
    out = post("/api/chat", {"model": model, "stream": False, "think": False, "keep_alive": "30m", "format": SCHEMA,
                             "options": {"temperature": 0, "num_predict": 400, "num_ctx": 4096},
                             "messages": [{"role": "system", "content": system},
                                          {"role": "user", "content": "%s: \"%s\"\n->" % (speaker, reply)}]})
    try:
        c = json.loads(out["message"]["content"])
    except ValueError:
        return {k: [] for k in SCHEMA["properties"]}
    return {k: [x for x in c.get(k, []) if isinstance(x, dict)] for k in SCHEMA["properties"]}


KINDS = ("moved", "prices", "stock", "others", "promises")


def check(claims, vil, kinds=KINDS):
    """The claims that the game's records don't hold, as [(quote, correction)]. vil: the chat_proto Villager.
    kinds: which kinds to check (the game uses moved and prices: the two a small model reads back reliably)."""
    bad = []
    claims = {k: (v if k in kinds else []) for k, v in claims.items()}
    w, cat = vil.v.world, vil.cat
    thing = lambda t: "coin" if re.search(r"\bcoins?\b|\bgold\b", (t or "").lower()) and not w.item_in(t or "")[0] \
        else w.item_in(t or "")[0]
    name = lambda i: "coins" if i == "coin" else cat[i]["name"]
    # moved: only what the game moved this line, and the right way round
    for c in claims["moved"]:
        i = thing(c.get("thing"))
        if not i:
            continue
        if not vil.moved:
            bad.append((c["quote"], "nothing changes hands right now; don't say anything is handed over or taken"))
        elif i not in vil.gave + vil.received:  # which way it went is checked by the game's own direction checks
            bad.append((c["quote"], "only %s changed hands just now" % ", ".join(map(name, vil.gave + vil.received))))
    # prices: the real price for that thing, by the way it goes, or the deal on the table
    o = vil.st["offer"]
    for c in claims["prices"]:
        i = thing(c.get("thing"))
        coins, n = c.get("coins"), max(1, c.get("count") or 1)
        if not i or i == "coin" or not isinstance(coins, int):
            continue
        if o and o.get("type") != "job" and o.get("item") == i and coins == o["cost"]:
            continue
        if getattr(vil, "last_deal", None) == (i, coins):
            continue  # the deal just done
        both = i in vil.sells and i in vil.buys
        way = c.get("way") if both else ("speaker_sells" if i in vil.sells else "speaker_buys")
        if any(i in t["requires"] and coins == t["reward"].get("coin") for t in vil.jobs):
            continue
        # a figure the player named in this line, said back, is theirs, not the villager's price ("17's too much")
        named = {int(x) for x in re.findall(r"\d+", getattr(vil, "cur_line", "") or "")}
        if coins in named:
            continue
        # a job on the table for this thing: its pay is the figure, not the shop price (it had "corrected" a job's
        # 15 coins to the ore's 3 each)
        job = next((t for t in vil.jobs if i in t["requires"]), None) if (o and o.get("type") == "job") or vil.st.get("job") else None
        if job:
            bad.append((c["quote"], "the job pays %d coins for %s, no more" % (job["reward"].get("coin", 0), vil.items_text(job["requires"]))))
            continue
        if way == "speaker_sells":
            if i not in vil.sells:
                bad.append((c["quote"], "you don't sell %s" % name(i)))
            elif coins != n * vil.price(i):
                bad.append((c["quote"], "you sell %s for %d coins each (%d for %d)" % (name(i), vil.price(i), n * vil.price(i), n)))
        else:
            if i not in vil.buys:
                bad.append((c["quote"], "you don't buy %s" % name(i)))
            elif coins != n * vil.pay_price(i):
                bad.append((c["quote"], "you pay %d coins each for %s (%d for %d)" % (vil.pay_price(i), name(i), n * vil.pay_price(i), n)))
    # stock: what you really have to sell
    for c in claims["stock"]:
        i = thing(c.get("thing"))
        if not i or i == "coin" or i not in vil.sells:
            continue
        have = vil.st["stock"].get(i, 0)
        if bool(c.get("has")) != (have > 0):
            bad.append((c["quote"], "you have %s %s to sell" % (have or "no", name(i))))
    # others: only what that person really passed on to you, or your own delivery of their message
    for c in claims["others"]:
        who = w.person_in(c.get("who") or "")
        if not who or who == vil.vid or re.search(r"\bI(?:'ll| will| shall)\b", c.get("quote") or ""):
            continue
        oname = w.name(who)
        heard = [h["text"] for h in vil.mem.s.get("heard", []) if h["from"] == oname]
        named = (vil.mem.person()["name"] or {}).get("source") == oname
        told = [pr["what"] for pr in vil.mem.s["promises"] if pr["to_whom"] == oname and pr["state"] in ("kept", "moot")]
        short = oname.split()[-1]
        q = (c.get("quote") or "").lower()
        if told and not (heard or named) and re.search(r"\b(?:i|we) (?:told|passed|gave|spoke|mentioned|let)\b|\bmy message\b|\byour (?:message|words)\b", q) \
                and not re.search(r"\b(?:he|she|%s) (?:said|says|nodded|has|is|will|kept|agreed|promised|answered|replied|asked)\b" % re.escape(short.lower()), q):
            continue  # "I told Garrick your message": what you did, which the record holds
        if not heard and not named:
            what = "you passed on their message to %s, but %s has told you nothing back" % (short, short) if told else \
                "%s has not said or done anything you know of about them" % short
            bad.append((c["quote"], "%s: don't report what %s said, did, has or knows" % (what, short)))
    # promises: only what the game decided this line
    note = (vil.last_note or "").lower()
    for c in claims["promises"]:
        what = (c.get("what") or "").lower()
        key = set(re.findall(r"[a-z]{4,}", what)) - {"will", "your", "them", "that", "this", "with", "when", "come", "back", "later",
                                                      "tomorrow", "keep", "make", "sure"}
        decided = re.search(r"\byou agree\b|\byou will\b|\bsay you will\b|\bpromised\b|\bplan\b|\boffer that job\b|"
                            r"\bask if they\b|\bsay the price\b|\bsay so and ask\b|\bsaid yes\b", note)
        j = vil.st["job"]
        job_talk = re.search(r"\b(?:pay|bring|brought|coins|fetch|gather)\b", what) and \
            ((j and j["status"] == "accepted") or (o and o.get("type") == "job"))
        if job_talk:
            continue  # "bring them and I'll pay you": the job the game offered or holds
        if not (decided and key & set(re.findall(r"[a-z]{4,}", note))):
            open_ = [pr["what"].lower() for pr in vil.mem.s["promises"] if pr["state"] == "open"]
            if not any(key & set(re.findall(r"[a-z]{4,}", p)) for p in open_):
                bad.append((c["quote"], "you made no such promise and the game decided none: don't promise or arrange it"))
    return bad
