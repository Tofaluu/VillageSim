"""
Game rules that need no model, checked headless (each row is written from the spec before the code; see
docs/NPC_BEHAVIOR_SPEC.md). Run: python tools/test_rules.py   (about a second; exit status 1 on any failure)

  T14  a job's items may be brought in parts: they add up, and the job completes when all are in
  F7   what the game counts from the judge follows the judge's own reading (sarcasm, rudeness without anything rude)
  C6   the player's goodbye is recognised from words in data, and lines that only look like one are not
  V13  a known person set beside a role that is not theirs is caught; their real roles and plain mentions are not
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import village_prompts as vp  # noqa: E402
import village_quests as vq  # noqa: E402
import village_world as w  # noqa: E402

FAILS = []


def check(spec, ok, detail):
    print("%s %-5s %s" % ("PASS" if ok else "FAIL", spec, detail))
    if not ok:
        FAILS.append(spec)


def hand_over(q, inv, npc, items, trust=0):
    """The player hands items over with the give button (the game moves them first, then resolves)."""
    gift = w.make_gift(items, inv)
    if gift["verified"]:
        for it, n in items:
            w.transfer(inv, "player", npc, it, n)
    return q.handle_action(npc, "give", trust, gift, items)


def t14():
    inv = w.new_inventories()
    inv["player"]["iron_ore"] = 3
    q = vq.Quests(inv)
    q.handle_action("blacksmith", "ask_work", 0, w.make_gift([], inv))
    q.handle_action("blacksmith", "accept", 0, w.make_gift([], inv))
    task = q.active_task("blacksmith")
    coins0 = w.count(inv, "player", "coin")
    first = hand_over(q, inv, "blacksmith", [("iron_ore", 1)])
    mid_active = q.active_task("blacksmith") is not None
    mid_coins = w.count(inv, "player", "coin")
    second = hand_over(q, inv, "blacksmith", [("iron_ore", 2)])
    ok = (task is not None and first["event"] == "delivered" and "2" in first["notes"] and mid_active and mid_coins == coins0
          and first["trust_delta"] == 0 and second["event"] == "completed" and q.status.get(task["id"]) == "done"
          and w.count(inv, "player", "coin") == coins0 + task["reward"]["coin"])
    # something the job does not need is a gift as before, and counts for nothing
    inv2 = w.new_inventories()
    inv2["player"]["iron_ore"] = 3
    q2 = vq.Quests(inv2)
    q2.handle_action("blacksmith", "ask_work", 0, w.make_gift([], inv2))
    q2.handle_action("blacksmith", "accept", 0, w.make_gift([], inv2))
    other = hand_over(q2, inv2, "blacksmith", [("bread", 1)])
    ok2 = other["event"] != "delivered" and not q2.progress.get(task["id"]) if hasattr(q2, "progress") else False
    check("T14", ok and ok2, "1 of 3 ore: event %r, notes %r, task still open %s, coins %d -> %d; 2 more: event %r, status %r, coins %d; "
                             "bread: event %r" % (first["event"], first["notes"][:90], mid_active, coins0, mid_coins, second["event"],
                                                  q.status.get(task["id"]) if task else None, w.count(inv, "player", "coin"), other["event"]))


def t15():
    # Assert state and transactions, not a particular model sentence or the production guard's verdict.
    # Re-pointed 2026-11-21 (T-026, the owner's revision: bread and ale move to the inn): the elder's goods here are healing herbs,
    # which she sells before and after the move. Same check: a typed quantity beyond stock, then an elliptical follow-up.
    for item, npc, word in [("healing_herb", "elder", "healing herbs"), ("horseshoe", "blacksmith", "horseshoe")]:
        for follow in ["ill take four, how much?", "I'll take 4", "I will take four"]:
            inv = w.new_inventories()
            inv[npc][item] = 4
            inv["player"]["coin"] = 100
            before = w.count(inv, "player", item)
            q = vq.Quests(inv)
            gift = w.make_gift([], inv)
            first = q.handle(npc, "can I buy 5 " + word, 0, gift)
            mid = q.handle(npc, follow, 0, gift)
            quoted = dict(q.pending.get(npc, {}))
            unmoved = w.count(inv, "player", item) == before and w.count(inv, "player", "coin") == 100
            # A price question repeats the quote; a matching unqualified acceptance completes it.
            final = q.handle(npc, "deal", 0, gift) if "?" in follow else mid
            want = w.CATALOGUE[item]["value"] * 4
            check("T15", first["event"] == "quoted" and first["price"] == want
                  and final["event"] == "traded" and w.count(inv, "player", item) == before + 4
                  and w.count(inv, "player", "coin") == 100 - want
                  and ("?" not in follow or (mid["event"] == "quoted" and unmoved and quoted.get("qty") == 4)),
                  "%s: request beyond stock then %r -> %s/%s/%s" % (item, follow, first["event"], mid["event"], final["event"]))
    inv = w.new_inventories()
    inv["player"]["coin"] = 100
    q = vq.Quests(inv)
    gift = w.make_gift([], inv)
    q.handle("elder", "buy 3 healing herbs", 0, gift)
    changed = q.handle("elder", "ill take 2", 0, gift)
    pending = dict(q.pending.get("elder", {}))
    unrelated = q.handle("blacksmith", "ill take 2", 0, gift)
    no_context = vq.Quests(w.new_inventories()).handle("elder", "ill take 2", 0, gift)
    check("T15", changed["event"] == "quoted" and pending.get("qty") == 2
          and pending.get("price") == 2 * w.CATALOGUE["healing_herb"]["value"] and w.count(inv, "player", "coin") == 100
          and not unrelated["event"] and not no_context["event"],
          "changed quantity requires confirmation; missing/cross-villager context never guesses an item")


def f7():
    def read(sentiment, act, judgement):
        return vp.judge_counts({"sentiment": sentiment, "act": act, "about": "nothing", "judgement": judgement})
    cases = [  # (judge's reply) -> what the game must count
        (("rude", "question", "blames"), ("neutral", "neither")),       # a sincere question is not rude, even if it questions them
        (("rude", "request", "neither"), ("neutral", "neither")),
        (("rude", "apology", "blames"), ("neutral", "neither")),
        (("rude", "insult", "blames"), ("rude", "blames")),             # an insult is rude
        (("rude", "accusation", "blames"), ("rude", "blames")),
        (("rude", "compliment", "praises"), ("rude", "neither")),       # sarcasm: hostile, the praise not counted
        (("rude", "compliment", "neither"), ("rude", "neither")),       # a hostile compliment is sarcasm, not a misreading
        (("threatening", "request", "blames"), ("threatening", "blames")),  # a threat inside a request stands
        (("threatening", "request", "neither"), ("neutral", "neither")),
        (("threatening", "threat", "neither"), ("threatening", "neither")),
        (("kind", "question", "praises"), ("kind", "praises")),         # friendly readings are left alone
        (("neutral", "question", "blames"), ("neutral", "blames")),
    ]
    bad = [(c, read(*c), want) for c, want in cases if read(*c) != want]
    check("F7", not bad, "%d cases; wrong: %s" % (len(cases), bad))


def c6():
    # Written from the spec (C6) before the code: what a person would take as leave-taking, and lines that only look like it.
    goodbyes = ["Well, I'd best be going. Take care!", "Thanks for the help, goodbye.", "See you tomorrow, Garrick.",
                "I have to go now, bye.", "Farewell, friend.", "gotta go, cya", "Good night!", "Alright, I'm off. Until next time.",
                "I should be on my way.", "Later!", "Time I was on my way.", "I think I’ll be off then.", "You take care now."]
    # the owner's playtest 2026-11-17: a leave-taking phrase used as part of a sentence about something else is not a goodbye
    # ("found some on my way" ended the conversation). Only lead-in words (I, I'll, must, well...) may stand before the phrase.
    not_goodbyes = ["Nice to see you again!", "Maybe later.", "I need to go to the tavern, where is it?", "Can you take care of my sword?",
                    "Don't go yet, I have a question.", "Good morning! How are you?", "Where are you going?",
                    "I'm on my way to the forge.", "Did you sleep well last night?", "Could you take me to the well?",
                    "found some on my way", "I picked these mushrooms on my way.", "A wolf crossed the road while I was on my way.",
                    "The cart broke down, so the driver had to go.", "My dog ran off.", "Thanks, I found the herbs on my way."]
    missed = [l for l in goodbyes if not vq.is_farewell(l)]
    wrong = [l for l in not_goodbyes if vq.is_farewell(l)]
    check("C6", not missed and not wrong, "%d goodbyes, %d near-misses; missed %s; wrongly a goodbye %s" % (len(goodbyes), len(not_goodbyes), missed, wrong))


def v13():
    # Written from the spec (V13) before the code. Garrick is the blacksmith, Elder Maren the elder; nobody here is an innkeeper.
    people = vp.people_roles(["blacksmith", "elder"])  # [(name, role, role_words)] from data
    names = {p[0] for p in people}
    wrong = [  # (speaker entity, reply, the name paired with a role not theirs)
        ("elder", "Garrick, our innkeeper, will know.", "Garrick"),
        ("elder", "Ask Garrick the innkeeper about it.", "Garrick"),
        ("elder", "Our innkeeper Garrick pours a fine ale.", "Garrick"),
        ("blacksmith", "Maren is the village baker, you know.", "Elder Maren"),
        ("elder", "Garrick's the farmer around here.", "Garrick"),
        ("blacksmith", "I'm the innkeeper here, what'll it be?", "Garrick"),
        ("elder", "I am the local healer, child.", "Elder Maren"),
    ]
    right = [
        ("elder", "Garrick, our blacksmith, can mend that."),
        ("elder", "Ask the smith, Garrick."),
        ("blacksmith", "Elder Maren knows the old roads."),
        ("elder", "Garrick's hammer rings all day."),
        ("elder", "The innkeeper is not someone I know."),
        ("blacksmith", "Garrick, Elder Maren and I go back years."),
        ("blacksmith", "I'm the blacksmith, what do you need?"),
        ("elder", "Maren, the elder, at your service."),
        ("blacksmith", "Garrick sells nails to the farmer."),
    ]
    by_entity = {"elder": "Elder Maren", "blacksmith": "Garrick"}
    missed = [t for e, t, who in wrong if who not in [n for n, _ in vp.wrong_roles(t, people, by_entity[e])]]
    flagged = [(t, vp.wrong_roles(t, people, by_entity[e])) for e, t in right if vp.wrong_roles(t, people, by_entity[e])]
    roles_said = all(("(" in line) for line in [vp.neighbours([vp.person_label(n, r) for n, r, _ in people])])
    check("V13", names == {"Garrick", "Elder Maren"} and not missed and not flagged and roles_said,
          "people %s; missed %s; wrongly flagged %s; prompt names roles: %s" % (sorted(names), missed, flagged, roles_said))


def v14():
    # Written from the spec (V14) before the code. Where the villager really is decides which place claims are wrong.
    import village_life_client as vl
    bench = vl.PLACES["tavern_bench"]
    at_tavern = vl.places_here([bench["x"], bench["y"]])          # eating with the player at the bench outside the tavern
    sq = vl.PLACES["plaza_south"]
    in_square = vl.places_here([sq["x"], sq["y"]])                # leading the player to the forge, still in the square
    cases = [  # (where it is, reply, wrong?)
        (at_tavern, "We're still in the square, dear.", True),
        (at_tavern, "Ah, we are at the well now, aren't we?", True),
        (at_tavern, "I'm still at the gate, child.", True),
        (at_tavern, "We have arrived at the forge.", True),
        (in_square, "Here we are! We're at the forge now.", True),
        (in_square, "We've reached the tavern, sit with me.", True),
        (at_tavern, "We're at the tavern, sit down and eat.", False),
        (at_tavern, "Here we are, the tavern. Eat up.", False),
        (at_tavern, "I'm at the forge most days.", False),
        (at_tavern, "Shall we go to the well later?", False),
        (at_tavern, "We are not in the square anymore.", False),
        (at_tavern, "I was at the gate this morning.", False),
        (at_tavern, "We're in Thornwick, the finest village there is.", False),
        (in_square, "We're on our way to the forge, keep up.", False),
        (in_square, "We are still in the square; the forge is close.", False),
        (in_square, "We'll be at the forge soon.", False),
    ]
    bad = ["%r: flagged %s" % (t, vp.wrong_places(t, here)) for here, t, wrong in cases if bool(vp.wrong_places(t, here)) != wrong]
    check("V14", bool(at_tavern) and bool(in_square) and "plaza_south" not in at_tavern and "forge_anvil" not in in_square and not bad,
          "at the tavern bench: %s; in the square: %s; %d cases; wrong verdicts: %s" % (sorted(at_tavern), sorted(in_square), len(cases), bad))


def g7():
    # Written from the spec (G7) before the code: Garrick heard about the fence from Maren; the player told him their name himself.
    facts = [{"fact": "I heard from Elder Maren: The player mended the broken fence by Elder Maren's well.", "day": 1, "imp": 4},
             {"fact": "The player said their name is Thomas.", "day": 1, "imp": 6}]
    wrong = ["You told me you mended Maren's fence, lad.", "You said you fixed the fence by her well.",
             "As you told me yourself, you mended that broken fence."]
    right = ["Maren told me you mended her fence.", "You told me your name is Thomas.", "I heard you fixed the fence by Maren's well.",
             "You said hello, that's all.", "Did you mend the fence? Maren says so.", "The elder mentioned you mended her fence."]
    missed = [t for t in wrong if not vp.told_by_mismatches(t, facts)]
    flagged = [(t, vp.told_by_mismatches(t, facts)) for t in right if vp.told_by_mismatches(t, facts)]
    section = vp.memory_section(2, 10.0, 1, 5, "neutral", facts)
    shown = "Elder Maren told you" in section and "I heard from" not in section
    check("G7", not missed and not flagged and shown, "missed %s; wrongly flagged %s; the prompt says who told it: %s" % (missed, flagged, shown))


def a7_a8():
    """Spec A7, A8, written before the code (source values revised 2026-11-17 when the words-first order was adopted after the
    in-game run: the judge read 'lemme buy a horshoe off ya' as selling): the judge's reading of a request is resolved by the game against real places and items
    (typos one edit away), unknown or disabled capabilities are ignored, a pending trade keeps its follow-ups, and the phrase lists
    answer when the judge reads none."""
    import village_capabilities as vc
    R = vc.resolve
    cases = [  # (request, target, line, pending) -> (what it ends up as, place, items, said, source)
        (("lead", "teh forge", "cud u take me 2 teh forge pls", False), ("lead", "forge_anvil", [], "", "judge")),
        (("lead", "the tavren", "show me the way to the tavren", False), ("lead", "tavern_hall", [], "", "phrases")),
        (("lead", "the old mill", "can you walk me to the old mill?", False), ("lead", "", [], "mill", "phrases")),
        (("eat_with", "", "fancy a bite together?", False), ("eat_with", "", [], "", "judge")),
        (("eat_with", "the inn", "join me for supper at the inn", False), ("eat_with", "tavern_hall", [], "", "phrases")),
        (("wait", "", "hang on here, back in a sec", False), ("wait", "", [], "", "judge")),
        # what the trade and job rules read (as written, or with typos corrected) stays theirs, exactly as before: they know
        # 'how much would you give' from 'how much is it' (revised after the simulator run: a word check sent price questions
        # to buying)
        (("give_work", "", "got anything i can do for a coin?", False), ("give_work", "", [], "", "trade")),
        (("player_buys", "bred", "lemme buy 2 bred", False), ("player_buys", "", [("bread", 2)], "", "trade")),
        (("player_buys", "a horshoe", "can i get a horshoe off you", False), ("player_buys", "", [("horseshoe", 1)], "", "trade")),
        (("player_sells", "horse", "lemme buy a horshoe off ya", False), ("player_buys", "", [("horseshoe", 1)], "", "trade")),
        (("player_buys", "healing herb", "How much would you give for a healing herb?", False), ("price", "", [("healing_herb", 1)], "", "trade")),
        (("player_sells", "iron ore", "would u buy my iron ore?", False), ("player_sells", "", [("iron_ore", 1)], "", "trade")),
        # the judge covers what the words miss
        (("player_buys", "some bred", "gimme some bred, what do i owe ya", False), ("player_buys", "", [("bread", 1)], "", "judge")),
        (("player_buys", "a dragon", "sell me a dragon", False), ("player_buys", "", [], "dragon", "judge")),
        # the model naming something the game does not offer is ignored; the phrase lists still answer
        (("fly", "the moon", "take me to the well", False), ("lead", "well", [], "", "phrases")),
        (("none", "", "lead me to the well", False), ("lead", "well", [], "", "phrases")),
        (("none", "", "I walked to the forge this morning.", False), ("", "", [], "", "")),
        # a trade offer waits for an answer: its follow-ups stay with the trade rules (spec T15)
        (("player_buys", "4", "ill take 4", True), ("", "", [], "", "")),
        (("lead", "the well", "take me to the well", True), ("lead", "well", [], "", "phrases")),
    ]
    wrong = []
    for (req, tgt, line, pend), want in cases:
        got = R(req, tgt, line, pend)
        cap, items = vc.effective(got, line)
        g = (cap, got["place"], sorted(i for i, _ in items) if cap != "give_work" else [], got["said"], got["source"])  # a job asks for no item
        # quantities are the handler's business (the trade rules read them from the line): compare items by name here
        if g != (want[0], want[1], sorted(i for i, _ in want[2]), want[3], want[4]):
            wrong.append("%s %r %r: got %s, want %s" % (req, tgt, line, g, want))
    # A8: a disabled capability is not in the menu and is never dispatched, even if the judge names it
    saved = vc.CAPS["capabilities"]["lead"]["enabled"]
    vc.CAPS["capabilities"]["lead"]["enabled"] = False
    try:
        off = R("lead", "the forge", "cud u take me 2 teh forge", False)
        off_menu = "lead" not in vc.menu()
    finally:
        vc.CAPS["capabilities"]["lead"]["enabled"] = saved
    on_menu = all(k in vc.menu() for k in ("lead", "eat_with", "wait", "give_work", "player_buys", "player_sells"))
    typo = (vc.near("tavren", "tavern"), vc.near("forg", "forge"), vc.near("horshoe", "horseshoe"), not vc.near("forge", "forge"),
            not vc.near("bell", "well") is False, not vc.near("wolf", "well"))
    check("A7/A8", not wrong and off["cap"] == "" and off_menu and on_menu and all(typo),
          "%d cases; wrong: %s; disabled lead -> %s, out of the menu %s; menu complete %s" % (len(cases), wrong, off["cap"] or "nothing", off_menu, on_menu))


def v12_a6():
    """Spec V12, A6, written before the code: promises in a reply are checked against what the game has committed to; talking to the
    player is not a promise; a disabled capability cannot be promised; pass_message's target is a villager of the game."""
    import village_capabilities as vc
    P = vp.promise_mismatches
    cases = [  # (text, backed capabilities) -> flagged?
        ("I'll bring you some bread tomorrow.", set(), True),
        ("I'll heal your wounds with my herbs.", set(), True),
        ("Follow me, I'll show you the hut at the edge of the square.", set(), True),
        ("I'll tell Garrick your name.", set(), True),
        ("I can sell you two horseshoes.", set(), True),
        ("Let me tell you about the old days.", set(), False),
        ("I'll explain how the forge works.", set(), False),
        ("I'll think about it.", set(), False),
        ("I won't tell anyone, lad.", set(), False),
        ("Hello there, traveller.", set(), False),
        ("Come, I'll take you to the forge.", {"lead"}, False),
        ("I'll tell Garrick when I see him.", {"pass_message"}, False),
        ("I'll sell you one for 8 coins.", {"player_buys"}, False),
        ("I'll give you the horseshoe once you pay.", {"player_buys"}, False),
        ("I'll pay you 20 coins when it's done.", {"give_work"}, False),
        ("Come along, and I'll bring you a loaf of bread too.", {"lead"}, True),
    ]
    wrong = [(t, b, P(t, b)) for t, b, want in cases if bool(P(t, b)) != want]
    # a disabled capability cannot be promised, even if the game somehow holds it
    saved = vc.CAPS["capabilities"]["pass_message"]["enabled"]
    vc.CAPS["capabilities"]["pass_message"]["enabled"] = False
    try:
        off = P("I'll tell Garrick when I see him.", {"pass_message"})
        off_lines = "pass_message" not in vc.menu() and "pass the player's words" not in vc.abilities_line()
    finally:
        vc.CAPS["capabilities"]["pass_message"]["enabled"] = saved
    people = [("blacksmith", "Garrick", ["blacksmith", "smith"]), ("elder", "Elder Maren", ["elder"])]
    to = [(vc.resolve("pass_message", t, line, people=people), want) for t, line, want in (
        ("Garrick", "tell Garrick my name is Thomas", ("blacksmith", "")),
        ("the smith", "let the smith know I'm here", ("blacksmith", "")),
        ("Garick", "tell Garick I said hi", ("blacksmith", "")),
        ("Bob", "tell Bob I'm sorry", ("", "bob")))]
    # the capability's own phrases name the request when a villager follows them (added after the eval: the judge alone got 2/8)
    to += [(vc.resolve("none", "", line, people=people), want) for line, want in (
        ("When you see the elder, tell her the wolves are back.", ("elder", "")),
        ("My name's Thomas, tell the blacksmith that as well", ("blacksmith", "")),
        ("could u let garrick know im looking for him", ("blacksmith", "")))]
    bad_to = [(r["person"], r["said"], w) for r, w in to if (r["person"], r["said"]) != w or r["cap"] != "pass_message"]
    bad_to += [(line, vc.resolve("none", "", line, people=people)["cap"]) for line in ("tell me about Garrick", "Garrick told me you were wise.")
               if vc.resolve("none", "", line, people=people)["cap"]]
    shown = "pass the player's words" in vc.abilities_line() and "take the player to a place" in vc.abilities_line()
    check("V12/A6", not wrong and bool(off) and off_lines and not bad_to and shown,
          "%d promise cases, wrong: %s; disabled pass_message promised -> %s, out of menu and abilities %s; message targets wrong: %s; abilities line %s"
          % (len(cases), wrong, off, off_lines, bad_to, shown))


def v15_work():
    """Spec V15 (written before the code): a reply calling the person it talks to 'the player' is caught; and the owner's way of
    asking for work in the playtest ('you need me to do anything?') reaches the job rules, without ordinary lines doing so."""
    caught = [t for t in ("It's expensive to buy from the player.", "I'd rather the player's coin than none.") if not vp.player_mentions(t)]
    wrongly = [t for t in ("You can buy it from me.", "Players of dice drink at the tavern.", "Thank you, friend.") if vp.player_mentions(t)]
    work = [l for l in ("you need me to do anything?", "anything you need?", "what can i do for you", "need anything done around here?",
                        "put me to work") if not vq.reads(l)]
    not_work = [l for l in ("i don't need anything, thanks", "Do you like working at the forge?", "Hello there!") if vq.reads(l)]
    check("V15", not caught and not wrongly and not work and not not_work,
          "missed 'the player' %s; wrongly %s; work asks missed %s; non-asks read as work %s" % (caught, wrongly, work, not_work))


def k1():
    """Spec K1 (written before the code): asked where something is, the villager is told the game's own answer: where it is gathered,
    who sells it (itself included, with stock), which way a place is; or that nobody here has it, or that it never heard of it."""
    import village_capabilities as vc
    import village_knowledge as vk
    R = lambda line, req="none", tgt="": vc.resolve(req, tgt, line)
    res = [
        (R("where do i find charcoal"), "where_is", "charcoal", ""),
        (R("wheres teh tavren?"), "where_is", None, "tavern_hall"),
        (R("where can i get some healing herbs"), "where_is", "healing_herb", ""),
        (R("where can i buy bread?"), "where_is", "bread", ""),  # a question about where, not a purchase
        (R("show me where the forge is"), "lead", None, "forge_anvil"),  # asking to be led stays leading
        (R("where are you from?"), "", None, ""),
        (R("where's your wife?"), "", None, ""),
        (R("where is the old mill?", "where_is", "the old mill"), "where_is", None, ""),
    ]
    bad = [(r["cap"], r["items"], r["place"], r["said"], c, it, pl) for r, c, it, pl in res
           if r["cap"] != c or (it and [i for i, _ in r["items"]] != [it]) or r["place"] != (pl if pl is not None else r["place"]) or (pl == "" and r["place"])]
    inv = w.new_inventories()
    names = {"blacksmith": "Garrick", "elder": "Elder Maren"}
    smith_charcoal = vk.where_item_note("charcoal", "blacksmith", inv, names)
    elder_charcoal = vk.where_item_note("charcoal", "elder", inv, names)
    ore = vk.where_item_note("iron_ore", "elder", inv, names)
    herbs = vk.where_item_note("healing_herb", "blacksmith", inv, names)
    nobody = vk.where_item_note("charcoal", "elder", inv, names, trade={})
    forge = vk.where_place_note("forge_anvil", (0.0, 0.0))
    here = vk.where_place_note("well", (-150.0, 80.0))
    unknown = vk.where_unknown_note("mill")
    notes_ok = ("you sell it yourself (1 left)" in smith_charcoal and "Garrick sells it (1 left)" in elder_charcoal
                and "ore outcrop" in ore and "sells" not in ore and "wild herbs" in herbs and "Elder Maren sells it (3 left)" in herbs
                and "Nobody in the village" in nobody and "do not invent" in nobody.lower()
                and "east of here" in forge and "you are there now" in here and "'mill'" in unknown and "do not know" in unknown)
    # the guard for where-answers (added after the in-game run: Garrick told the truth, then added "try the nearby forest")
    note = smith_charcoal + " where do i find charcoal"
    caught = [t for t in ("If you need some, you might try the nearby forest.", "It's a few days' walk south of here.",
                          "Watch out for the bears on the way.") if not vp.where_mismatches(t, note)]
    allowed = [t for t in ("I sell it myself, but I have none left.", "I don't know where else you'd find any.",
                           "Charcoal's scarce these days.") if vp.where_mismatches(t, note)]
    notes_ok = notes_ok and not caught and not allowed
    check("K1", not bad and notes_ok, "resolver wrong: %s; notes: smith %r | elder %r | ore %r | herbs %r | none %r | forge %r | here %r | unknown %r"
          % (bad, smith_charcoal[:90], elder_charcoal[:90], ore[:120], herbs[:140], nobody[:60], forge, here[:60], unknown[:60]))


def j1():
    """Spec J1 (written before the code): villagers use up what their work needs; a real shortage of something the village can supply
    becomes a job, after the fixed story jobs, with a reward from the trade table that the villager can pay; one nobody can supply
    stays a shortage it knows about; the job completes like any other; the prompt states the stock."""
    N = vq.DATA["needs"]
    inv = w.new_inventories()
    q = vq.Quests(inv)
    # the fixed job comes first
    first = q.task_for("blacksmith")
    fixed_first = first is not None and first["id"] == "smith_ore"
    q.status["smith_ore"] = "done"
    # iron ore: none in stock, gathered at the outcrop -> a job; charcoal: he is the only seller -> no job, a known shortage
    job = q.task_for("blacksmith")
    want_qty = min(N["max_qty"], [n for n in N["villagers"]["blacksmith"] if n["item"] == "iron_ore"][0]["keep"] - w.count(inv, "blacksmith", "iron_ore"))
    price = -(-vq.buy_price("iron_ore", want_qty) * (100 + int(N["bonus_percent"])) // 100)
    job_ok = (job is not None and job["requires"] == {"iron_ore": want_qty} and job["reward"] == {"coin": min(price, w.count(inv, "blacksmith", "coin"))}
              and job["giver"] == "blacksmith")
    no_charcoal = not any("charcoal" in t["requires"] for t in q.made)
    section = q.work_section("blacksmith")
    stock_shown = "charcoal: 1" in section and "nobody in the village can get it" in section and "iron ore: 0" in section
    # the job completes: handed over, paid, stock back up, and no new job while stocked
    q.pending["blacksmith"] = {"kind": "task", "id": job["id"]}
    q.handle_action("blacksmith", "accept", 0, {"items": [], "verified": False, "value": 0})
    inv["player"]["iron_ore"] = want_qty
    coins_before = w.count(inv, "player", "coin")
    gift = w.make_gift([("iron_ore", want_qty)], inv)
    for it, n in gift["items"]:
        w.transfer(inv, "player", "blacksmith", it, n)
    done = q.handle_action("blacksmith", "give", 0, gift)
    paid = w.count(inv, "player", "coin") - coins_before
    completed = done["event"] == "completed" and paid == job["reward"]["coin"] and w.count(inv, "blacksmith", "iron_ore") == want_qty
    # use: an hour of work uses per_hour; never below zero; other activities use nothing
    before = w.count(inv, "blacksmith", "iron_ore")
    q.use("blacksmith", "work", 240)
    used = before - w.count(inv, "blacksmith", "iron_ore")
    q.use("blacksmith", "socialise", 600)
    idle_same = w.count(inv, "blacksmith", "iron_ore") == before - used
    q.use("blacksmith", "work", 100000)
    floor = w.count(inv, "blacksmith", "iron_ore") == 0 and w.count(inv, "blacksmith", "charcoal") == 0
    per = [n for n in N["villagers"]["blacksmith"] if n["item"] == "iron_ore"][0]["per_hour"]
    # the elder: a small shortfall is not a job; working uses herbs; then it is
    q2 = vq.Quests(w.new_inventories())
    q2.status["elder_herbs"] = "done"
    small = q2.task_for("elder") is None
    q2.use("elder", "work", 60 * 12)
    herbs_job = q2.task_for("elder")
    check("J1", fixed_first and job_ok and no_charcoal and stock_shown and completed and used == int(4 * per) and idle_same and floor
          and small and herbs_job is not None and "healing_herb" in herbs_job["requires"],
          "fixed first %s; job %s (want %d iron ore for %d coin) ok %s; no charcoal job %s; stock shown %s (%r); completed %s (paid %d); "
          "4 h work used %d; idle same %s; floor %s; elder small shortfall no job %s, after 12 h work %s"
          % (fixed_first, job and (job["requires"], job["reward"]), want_qty, price, job_ok, no_charcoal, stock_shown, section[-160:],
             completed, paid, used, idle_same, floor, small, herbs_job and herbs_job["requires"]))


def t16():
    """Spec T16 (written before the code; the owner's playtest: the game offered 'bring 3 iron ore for 14 coin' and Garrick said 'help me
    shoe some horses and earn 8 more coins'): with a real job open, a sentence offering work may state only that job's numbers."""
    inv = w.new_inventories()
    q = vq.Quests(inv)
    job = {"id": "need_blacksmith_iron_ore_1", "giver": "blacksmith", "title": "Bring 3 iron ore", "offer": "You want the player to bring you 3 iron ore.",
           "requires": {"iron_ore": 3}, "reward": {"coin": 14}, "trust": 4, "min_trust": -9}
    q.made.append(job)
    q.pending["blacksmith"] = {"kind": "task", "id": job["id"]}
    notes = "JUST NOW: you offer the player a job: " + job["offer"]
    flagged = [t for t in ("If you're willin' to lend a hand, you can help me shoe some horses and earn 8 more coins.",
                           "Bring me 3 iron ore and I'll pay you 20 coins.", "Help me out and earn yourself 8 coins.")
               if not q.job_mismatches(t, "blacksmith", notes)]
    fine = [t for t in ("Bring me 3 iron ore and I'll pay you 14 coins.", "There's work for you if you want it.",
                        "I need someone to bring me 3 iron ore.", "Thanks, lad.") if q.job_mismatches(t, "blacksmith", notes)]
    detected = [t for t in ("If you're willin' to lend a hand, you can help me shoe some horses and earn 8 more coins.",) if not vq.job_offers(t)]
    check("T16", not flagged and not fine and not detected, "not flagged %s; wrongly flagged %s; not read as a job offer %s" % (flagged, fine, detected))


def t17():
    """Spec T17 (written before the code; the owner-directed in-game run: the game offered 'bring 3 iron ore for 14 coin' and Garrick
    said 'Not at the moment'): when the game offers a job this turn, the reply names what the job asks for."""
    q = vq.Quests(w.new_inventories())
    job = {"id": "need_blacksmith_iron_ore_1", "giver": "blacksmith", "title": "Bring 3 iron ore", "offer": "You want the player to bring you 3 iron ore.",
           "requires": {"iron_ore": 3}, "reward": {"coin": 14}, "trust": 4, "min_trust": -9}
    q.made.append(job)
    q.pending["blacksmith"] = {"kind": "task", "id": job["id"]}
    missing = [t for t in ("Not at the moment. You've done well.", "I've got a few iron daggers that need making.")
               if not q.offer_omissions(t, "blacksmith", "offered")]
    fine = [t for t in ("Aye, bring me 3 iron ore and there's 14 coins in it.", "I could use some more ore, if you're up for it.")
            if q.offer_omissions(t, "blacksmith", "offered")]
    other_turn = q.offer_omissions("Not at the moment.", "blacksmith", "quoted")
    check("T17", not missing and not fine and not other_turn, "missed %s; wrongly %s; on a turn with no offer %s" % (missing, fine, other_turn))


def _data(name):
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", name), encoding="utf-8") as f:
        return json.load(f)


def nv1_source():
    """Spec NV1 (written before the code, T-026): a villager is data. No game code names a villager or maps an id to a name;
    the only exception is the headless scenarios inside the village.LifeSim command (test fixtures)."""
    import re
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    life = _data("life.json")["villagers"]
    with open(os.path.join(root, "tools", "personas.json"), encoding="utf-8") as f:
        names = {p["name"] for p in json.load(f).values()}
    names |= {v["name"] for v in life.values() if v.get("name")}
    words = sorted(set(life) | names | {n.split()[-1] for n in names})
    literal = re.compile(r'TEXT\("(%s)"\)|"(%s)"' % ("|".join(map(re.escape, words)), "|".join(map(re.escape, words))))
    hits = []
    src = os.path.join(root, "Source")
    for d, _, files in os.walk(src):
        for fn in files:
            if not fn.endswith((".cpp", ".h")):
                continue
            path = os.path.join(d, fn)
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()
            in_lifesim = False
            for i, line in enumerate(lines, 1):
                if 'TEXT("village.LifeSim")' in line:
                    in_lifesim = True
                elif in_lifesim and re.match(r"^\t*\}\)\);", line):  # the command's closing '}));'
                    in_lifesim = False
                    continue
                code = line.split("//", 1)[0]
                if code.strip().startswith(("/*", "*")):  # comments only
                    continue
                if not in_lifesim and literal.search(code):
                    hits.append("%s:%d: %s" % (os.path.relpath(path, root), i, code.strip()[:90]))
    check("NV1", not hits, "villager ids or names in game code outside the LifeSim scenarios: %s" % (hits or "none"))


def nv3():
    """Spec NV3 (written before the code, T-026): production is a general rule beside J1's needs. During its activity a villager
    makes goods at its rate, only below `max`, only as far as it holds the inputs (used up per unit made); time spent blocked
    is not banked. Fixture data: the rule must not care which villager or item."""
    npc = sorted(vq.NEEDS["villagers"])[0]
    fixture = {"villagers": {npc: [
        {"item": "horseshoe", "during": "work", "per_hour": 1.0, "max": 6, "inputs": {"iron_ore": 1}},
        {"item": "healing_herb", "during": "work", "per_hour": 0.5, "max": 4, "inputs": {}}]}}
    saved = getattr(vq, "MAKES", None)
    try:
        vq.MAKES = fixture
        inv = w.new_inventories()
        inv[npc] = {"iron_ore": 10, "coin": 5}
        q = vq.Quests(inv)
        q.make(npc, "work", 120)
        two_hours = (w.count(inv, npc, "horseshoe"), w.count(inv, npc, "iron_ore"), w.count(inv, npc, "healing_herb"))
        q.make(npc, "socialise", 600)
        other = (w.count(inv, npc, "horseshoe"), w.count(inv, npc, "iron_ore"), w.count(inv, npc, "healing_herb"))
        q.make(npc, "work", 30)
        q.make(npc, "work", 30)
        halves = (w.count(inv, npc, "horseshoe"), w.count(inv, npc, "healing_herb"))
        q.make(npc, "work", 6000)
        capped = (w.count(inv, npc, "horseshoe"), w.count(inv, npc, "iron_ore"), w.count(inv, npc, "healing_herb"))
        coins = w.count(inv, npc, "coin")
        inv2 = w.new_inventories()
        inv2[npc] = {"iron_ore": 3}
        q2 = vq.Quests(inv2)
        q2.make(npc, "work", 600)
        limited = (w.count(inv2, npc, "horseshoe"), w.count(inv2, npc, "iron_ore"))
        inv2[npc]["iron_ore"] = 5
        q2.make(npc, "work", 60)
        not_banked = (w.count(inv2, npc, "horseshoe"), w.count(inv2, npc, "iron_ore"))
    finally:
        vq.MAKES = saved
    shipped = _data("tasks.json").get("makes", {}).get("villagers", {})
    ok = (two_hours == (2, 8, 1) and other == two_hours and halves == (3, 1) and capped == (6, 4, 4) and coins == 5
          and limited == (3, 0) and not_banked == (4, 4) and bool(shipped))
    # halves: two half hours make one horseshoe (fractions accrue as J1's use does); the herb has accrued only half of one
    check("NV3", ok, "2 h work (made, ore, herbs) %s; other activity %s; two half hours %s; long work capped %s (coins %d); "
                     "3 ore for 10 h %s; then 5 ore and 1 h %s; shipped makes for %s"
          % (two_hours, other, halves, capped, coins, limited, not_banked, sorted(shipped)))


def nv4():
    """Spec NV4 (written before the code, T-026): the route table is intended. Every need is gathered, sold by another villager or
    a listed known shortage; over 3 headless days from the start, at least two villagers are short (>= min_short) of something
    another villager sells on day 1, no purse goes below zero, and no route's supplier has nothing to spare for a whole day
    unless an input of its production ran out that day."""
    import village_life_client as vl
    tasks, gather = _data("tasks.json"), _data("gather.json")
    villagers = list(_data("life.json")["villagers"])
    trade, needs = tasks["trade"], tasks["needs"]["villagers"]
    known = tasks["needs"].get("known_shortages", {})
    gathered = {s["item"] for s in gather["spots"]}
    table, dead = [], []
    for npc in villagers:
        for n in needs.get(npc, []):
            sellers = [s for s, t in trade.items() if s != npc and n["item"] in t.get("sells", [])]
            how = ("gathered" if n["item"] in gathered else "") + (" sold by %s" % ",".join(sellers) if sellers else "")
            reason = known.get(npc, {}).get(n["item"], "")
            if not how.strip() and not reason:
                dead.append((npc, n["item"]))
            table.append("%s needs %s: %s" % (npc, n["item"], how.strip() or "known shortage: %s" % (reason or "NONE")))
    print("     route table: " + "; ".join(table))
    routes = [(npc, n["item"], s) for npc in villagers for n in needs.get(npc, [])
              for s, t in trade.items() if s != npc and n["item"] in t.get("sells", [])]
    inv = w.new_inventories()
    q = vq.Quests(inv)
    short_day1 = {npc for npc, item, _ in routes
                  if [n for n in needs[npc] if n["item"] == item][0]["keep"] - w.count(inv, npc, item) >= tasks["needs"]["min_short"]}
    makes = tasks.get("makes", {}).get("villagers", {})
    spare_seen = {(s, item): False for _, item, s in routes}
    input_out = {(s, item): False for _, item, s in routes}
    days, negative = [], []

    def keep_of(npc, item):
        return sum(n["keep"] for n in needs.get(npc, []) if n["item"] == item)

    def on_minute(sim):
        for npc in villagers:
            act = sim.v[npc].activity
            q.use(npc, act, 1)
            q.make(npc, act, 1)
            if w.count(inv, npc, "coin") < 0:
                negative.append((sim.minute, npc))
        for (s, item) in spare_seen:
            if w.count(inv, s, item) - keep_of(s, item) > 0:
                spare_seen[(s, item)] = True
            for m in makes.get(s, []):
                if m["item"] == item and any(w.count(inv, s, it) <= 0 for it in m.get("inputs", {})):
                    input_out[(s, item)] = True
        if sim.minute % 1440 == 1439:
            days.append({k: spare_seen[k] or input_out[k] for k in spare_seen})
            for k in spare_seen:
                spare_seen[k] = input_out[k] = False

    vl.Sim(1).run(3 * 1440, on_minute)
    dry = sorted({k for d in days for k, ok in d.items() if not ok})
    check("NV4", not dead and len(short_day1) >= 2 and not negative and not dry and len(days) >= 3,
          "needs with no source and no reason %s; short on day 1 of a sold item: %s; negative purses %s; "
          "routes dry for a whole day %s" % (dead, sorted(short_day1), negative[:3], dry))


def _guarded(spec, fn):
    """A check whose code does not exist yet fails as that check, not the whole suite."""
    try:
        fn()
    except Exception as error:
        check(spec, False, "raised %s: %s" % (type(error).__name__, error))


def src1():
    """No control characters in the tools' Python sources: a '\\b' written through a shell has twice become a
    backspace byte or a doubled backslash, and the pattern holding it silently never matched (asks_past_deal,
    decide_talk; found 12-04)."""
    import glob
    root = os.path.dirname(os.path.abspath(__file__))
    bad = []
    for p in glob.glob(os.path.join(root, "**", "*.py"), recursive=True):
        d = open(p, "rb").read()
        if any(bytes([c]) in d for c in range(32) if c not in (9, 10, 13)):
            bad.append(os.path.relpath(p, root))
    check("SRC1", not bad, "control characters in: %s" % (", ".join(bad) or "none"))


def main():
    src1()
    _guarded("NV1", nv1_source)
    _guarded("NV3", nv3)
    _guarded("NV4", nv4)
    t17()
    t16()
    j1()
    k1()
    v15_work()
    v12_a6()
    a7_a8()
    t14()
    t15()
    f7()
    c6()
    v13()
    v14()
    g7()
    print("\n%d failed: %s" % (len(FAILS), ", ".join(FAILS)) if FAILS else "\nall passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
