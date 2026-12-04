"""The shared base of the conversation game (moved from chat_proto.py, 2026-12-03): imports, constants, patterns
and helpers every part uses. Parts import it with "from convo.common import *"."""
import argparse
import datetime
import hashlib
import json
import os
import random
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # tools/
from memory import Memory, agree, cosine, pronouns  # noqa: E402
import claims as claims_mod  # noqa: E402
from understand import World, find_name, understand, words, norm, QUESTION, resolve_message, COUNT_WORDS, COUNT_ALT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OLLAMA = "http://127.0.0.1:11434"
EMBED_MODEL = "bge-m3"
PERIODS = ["early morning", "morning", "midday", "afternoon", "evening", "night"]
PERIOD_HOUR = [6, 9, 12, 15, 18, 21]

sys.stdout.reconfigure(encoding="utf-8")


def post(path, body, timeout=180):
    if path == "/api/chat" and str(body.get("model", "")).startswith("gemini"):  # a cloud model (tools/cloud.py)
        import cloud
        return cloud.chat(body, timeout)
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.loads(r.read())
    if path == "/api/chat":
        from understand import dump_call
        dump_call(body, out)  # the reading model's judging calls too (importance, read-back), for the one-adapter data
    return out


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


def place_directions(places):
    """Every place with the way it lies from the well (data/life.json: +x north, +y east), so directions come from
    the map, not from the model ("the forge (north-east)")."""
    well = places.get("well", {"x": 0, "y": 0})
    out = []
    for k, pl in places.items():
        if not pl.get("names") or k == "well":
            continue
        dx, dy = pl["x"] - well["x"], pl["y"] - well["y"]
        if (dx * dx + dy * dy) ** 0.5 < 350:
            way = "close by"
        else:
            ns = "north" if dx > 0 else "south"
            ew = "east" if dy > 0 else "west"
            way = ns if abs(dy) < abs(dx) / 2 else ew if abs(dx) < abs(dy) / 2 else ns + "-" + ew
        out.append("%s (%s)" % (pl["names"][0], way))
    return "; ".join(out)


# "I've already asked Garrick to...": something done off where you were, which only a record can make true
OFFSTAGE = re.compile(r"\bi(?:'ve| have)? (?:already |just )?(?:asked|told|passed|gave|spoken (?:to|with)|talked to|arranged|set aside|"
                      r"sent|made sure|seen to|had a word with)\b", re.I)


LEAD_IN = re.compile(r"^(?:and\s+)?(?:as for|as to|about|regarding|now,? as for)\b.*\?$", re.I)


# the talk so far in the writer's prompt, at most this many characters (~1,500 tokens): with the character, the records
# and the turn's note (~1,500-2,000 more) it leaves the reply room in the 4096-token window
HISTORY_CHARS = 6000
# Trading is a game feature with a linear script (owner, 2026-12-03): buying and selling happen in the trade menu (fixed
# prices, fixed lines, no model); typed trade talk gets a pointer to it. VILLAGE_TYPED_TRADE=1 brings back the typed deals
# (quotes, haggling, Accept/Decline on a typed offer) for comparison. Jobs and gifts stay in talk either way.
TYPED_TRADE = os.environ.get("VILLAGE_TYPED_TRADE", "0") == "1"


def tidy(text, cut=False):
    """Spoken words only, at most two whole sentences: no *stage directions*, no sentence cut off by the length
    limit, and a lead-in ("As for room for a baker here?") never left standing alone as if it were the answer."""
    t = re.sub(r"\*[^*]*\*", " ", text.strip().strip('"')).replace("*", "")
    t = re.sub(r"^\([^)]*\)\s*", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    parts = [p for p in re.split(r"(?<=[.!?])\s+", t) if p]
    if cut and len(parts) > 1 and not re.search(r"[.!?][\"')]*$", parts[-1]):
        parts = parts[:-1]
    out = []
    for p in parts:
        if out and LEAD_IN.match(out[-1]):
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    out = out[:2]
    if len(out) > 1 and LEAD_IN.match(out[-1]):
        out = out[:-1]
    return " ".join(out)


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
# the player handing things over in words ("here's the two lumps", "I brought those herbs")
HANDOVER = re.compile(r"\bhere(?:'s|s| is| are| you go| they are)\b|\bhere,|^\s*here\b|(?:^|[.!,]\s*)here\W*$|\bbrought\b|\btake (?:these|them|this|it)\b|\bhand(?:ing)? (?:you|over|them|it)\b", re.I)
# typed consent to a deal: goods move from words only on a plain yes with no objection in the same line; anything else
# ("two coins?! give me 6", "wait, 2 EACH? fine, 4 for 2", "pay up or give it back") is talk about the deal, and the
# villager answers it with the true terms (the Give/Accept buttons are always a yes)
CONSENT = re.compile(r"\b(?:yes|yeah|yea|yep|yup|aye|sure|ok|okay|fine|alright|all right|agreed|deal|done|sold|go on then|fair enough|"
                     r"sounds (?:good|fair|right)|that works|i'?ll take (?:it|them|that|those|one|the)|take it|i'?ll do it|i can do that|"
                     r"will do|count me in|i'?m in|happy to|of course|why not|let'?s do it)\b", re.I)
OBJECTION = re.compile(r"\?|\b(?:no|nope|not|never|nah|wait|hold on|hang on|why|but|instead|how about|what about|rather|at least|"
                       r"only|owe|pay up|back|charged|cheaper|more|less|too (?:much|little|high|low|steep|cheap)|robbery|steep|"
                       r"give me \d+|make it|counter|haggle|took|shortchang\w*)\b|\w+n'?t\b", re.I)


# a complaint about a deal already made: answered from the records, and nothing moves
COMPLAINT = re.compile(r"\b(?:you )?owe me\b|\bpay up\b|\bgive (?:it|them|that|those|one|my \w+|the \w+)(?: \w+)? back\b|\bshortchang\w*|"
                       r"\byou only (?:paid|gave)\b|\byou took\b|\btook my\b|\bcheated?\b|\bripped (?:me )?off\b|\brefund\b|\bwhere(?:'s| is| are) my\b", re.I)


# the kind of fact a question about the player is after, by how it is asked (not by its keywords)
SLOT_ASK = {"looking_for": r"\bwhy (?:i|did i) (?:came|come|am here|'m here|was here)|\bwhat (?:brought|brings) me\b|\bwhat i(?:'m| am| was) (?:looking|searching) for\b|\bwho i(?:'m| am) looking for\b",
            "from": r"\bwhere (?:i(?:'m| am)?|am i) (?:from|live)\b|\bwhere i used to live\b|\bwhere i lived (?:before|back)\b|\bwhere do i (?:come from|live)\b|\bwhere i (?:(?:said|told you|mentioned) (?:that )?i )?(?:come|came|live|lived|moved|move|was) from\b|\bwhere i (?:moved|came) here from\b|\bmy (?:home ?town|village|old home)\b",
            "occupation": r"\bwhat i (?:do|did|used to do|do for (?:a )?(?:living|work))\b|\bmy (?:work|job|trade|old job)\b",
            "family": r"\bmy (?:family|brother|sister|mother|mum|mom|father|dad|son|daughter|wife|husband|cousin|grandfather|grandmother|grandpa|grandma|uncle|aunt)\b",
            "plans": r"\bwhat i (?:plan|planned|was going) to do\b|\bmy plans?\b",
            "likes": r"\bwhat i (?:like|love|hate)\b|\bmy favou?rite\b|\b(?:i(?:'m| am)?|i was) allergic\b|\ballergic to\b"}
# facts that are records told, not values: said in the model's own words, never pasted
TOLD_KINDS = {"ABOUT", "DEALS", "PLANS", "NEWS", "DONE"}
# of those, the ones whose plain sentence reads as a ledger (what is known of them, news passed on): never the
# fallback; a deal or a plan said plainly reads as speech ("Yesterday, you sold me 3 iron ore for 9 coins."), and
# without it a failed reply went out unchecked and flipped who paid whom
RECORD_KINDS = {"DEALS", "NEWS", "DONE", "PLANS"}  # told back in the game's own sentence (with_blanks: [RECORD])
RAW_UNSAYABLE = {"ABOUT"}  # news passed on is resolved now, so its plain sentence reads as speech
# a question about what the villager knows of the player themselves
ABOUT_ME = re.compile(r"\babout me\b|\bmy (?:life|past|story|family|brother|sister|work|old job|trade|home)\b|\bwhere i(?:'m| am)? (?:(?:said|told you|mentioned) (?:that )?i(?:'m| am| was)? )?(?:from|live|come from|came from|was from)\b|"
                      r"\bwhat i (?:do|did|used to|told you about me)\b|\bwho i am\b|\bmy name\b", re.I)
NUM_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
             "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
             "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "a single": 1, "a pair of": 2}


def digits(text):
    """Number words as digits ("two loaves for two coins" -> "2 loaves for 2 coins"), to compare a reply with the game's values."""
    return re.sub(r"\b(%s)\b" % "|".join(sorted(NUM_WORDS, key=len, reverse=True)), lambda m: str(NUM_WORDS[m.group(1).lower()]), text, flags=re.I)


DEAL_TERMS = re.compile(r"\b(?:coins?|price|each|cost|costs|deal|cheap|cheaper|expensive|pay|paid|charge|worth|\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b", re.I)


def hour_words(h):
    """An hour as a villager says it ("six in the evening", "half past ten in the morning"), not a clock ("18 o'clock"
    had come out as "till 18", round 15)."""
    hh, half = int(h), (h - int(h)) >= 0.5
    if hh == 12 and not half:
        return "midday"
    name = ["twelve", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"][hh % 12]
    part = "in the morning" if hh < 12 else "in the afternoon" if hh < 18 else "in the evening" if hh < 22 else "at night"
    return ("half past %s %s" if half else "%s %s") % (name, part)


# the trades and offices a village's people go by: one spoken of as someone of this village must be one the game has
VILLAGE_ROLES = ("gatekeeper|gate ?keeper|guard|guards|watchman|miller|baker|healer|priest|priestess|mayor|butcher|tailor|cobbler|"
                 "carpenter|weaver|potter|fisherman|fisher|hunter|shepherd|herbalist|apothecary|merchant|trader|innkeeper|"
                 "barkeep|cook|midwife|constable|sheriff|reeve|steward|lord|lady|knight|soldier|bard|minstrel|scribe|"
                 "schoolmaster|teacher|ferryman|woodcutter|stablehand|tanner|brewer|chandler|cooper|mason|thatcher")
PAYMENT = re.compile(r"\bhere(?:'s| is| are| you go)\b|\btake (?:my|the|these|your) coins\b|\b(?:i'?ll|let me) pay (?:you|now|up)\b|"
                     r"\bcoins? (?:are )?(?:yours|right here)\b", re.I)


def consents(line):
    """A plain yes to the deal: a part of the line says yes, and no part about the deal's terms objects ("wait, 2 coins
    EACH? fine, deal" objects; "I'll take one! And is the forest safe?" does not)."""
    parts = [p for p in re.split(r"(?<=[.!?])\s+|\s*[—;]\s*|\s+-\s+", line) if p.strip()]
    yes = [p for p in parts if CONSENT.search(p)]
    if not yes:
        return False
    # paying, after whatever was said about the price, is the yes ("Steep, but I like it. Deal - here's twenty
    # coins", round 6: refused as talk about the deal); the sum is held to the deal's elsewhere (asked_price)
    last_obj = max((i for i, p in enumerate(parts) if OBJECTION.search(p) and DEAL_TERMS.search(p)), default=-1)
    if any(PAYMENT.search(p) for p in parts[last_obj + 1:]) and any(parts.index(p) > last_obj for p in yes):
        return True
    if any(OBJECTION.search(p) for p in yes):
        return False
    return not any(OBJECTION.search(p) and DEAL_TERMS.search(p) for p in parts if p not in yes)


# a secret asked for in the line ("just between us", "don't repeat this")
SECRET_SIGN = re.compile(r"\b(?:just between us|between you and me|keep (?:this|it) (?:quiet|between|to yourself|secret)|don'?t (?:repeat|tell|mention) (?:this|it|anyone)|"
                         r"please don'?t repeat|i want to tell you something private|in confidence|keep (?:it|this) secret)\b", re.I)
# what the player means to do later themselves ("tomorrow I'll come back with bread", "ill sleep, back tmrw"): their own
# plan, not a meeting the villager agreed to and nothing handed over (new-styles rounds 11-30: read as a walk to
# 'Thornwick' or 'the well', and as cookies taken today)
OWN_LATER = re.compile(r"\b(?:i'?ll|ill|i will|i'?m (?:going to|gonna)|i am going to|i plan to|i mean to)\s+(?:[a-z,']+\s+){0,3}?"
                       r"(?:bring|be back|come back|return|drop (?:by|in|off)|stop by|swing by|come by|bake|make|fetch|get you|find you|see (?:you|ya|u)|"
                       r"back (?:tomorrow|tmrw|tmr|later|soon))\b"
                       r"|(?:^|[.!?]\s+)\W*(?:[a-z,']+\s+){0,6}?(?:back|see (?:you|ya|u)) (?:tomorrow|tmrw|tmr|later|soon)\b", re.I)
LATER_TIME = re.compile(r"\b(?:tomorrow|tmrw|tmr|later|next time|another day|tonight|soon|in the (?:morning|evening)|this (?:morning|afternoon|evening)|day after)\b", re.I)
# asking the villager to meet or go along: a plan of both of them
# ("let's" / "shall we" propose only with a doing together after them: "let's make it just one loaf, fresh for my walk
# back" was read as a walk, btd_p22)
MEET_ASK = re.compile(r"\b(?:meet|join me|come with|come along|walk with|go with|together|"
                      r"(?:let'?s|shall we|we could|we should) (?:\w+ )?(?:go|walk|head|meet|grab|get|take|stroll|wander|"
                      r"have|eat|sit|visit|look|find|see|check|talk|chat)\b|with me|you and me|"
                      r"will you (?:come|go|walk)|wanna (?:come|go|grab|get)|want to (?:come|go|grab|get)|care to|"
                      r"would you like to (?:come|go|walk)|show me|walk me|come over)\b", re.I)
# a part to play asked for; "other" from the reading is any ask the game has no part for, mostly not this (49 blind
# rounds: 7 'pretend' refusals, none on a line asking for a part)
ROLE_ASK = re.compile(r"\b(?:pretend|play(?:ing)? (?:a|the) (?:part|role|game of)|play along as|role ?-?play|act (?:as|like)|"
                      r"you(?:'re| are) now|imagine (?:you|that you)|in character|be my\b)", re.I)
# a thing offered for nothing; and the signs of a sale offered (money, a want, a deal)
FREE_SIGN = re.compile(r"\b(?:free|for free|on me|on the house|as a gift|no charge|for nothing|my treat|take one|have one)\b", re.I)
SALE_SIGN = re.compile(r"\b(?:coins?|\d+|price|pay|cost|worth|sell|buy|trade|deal|interested|want|need|offer|how much)\b", re.I)
# asking where a thing is to be had ("where can i get more ore", "where do i find them", "who sells it at the gate?")
WHERE_GET = re.compile(r"\bwhere\b[^.!?]{0,30}\b(?:get|find|buy|pick|gather|come by)\b|"
                       r"\b(?:who|anyone|anybody|somebody|someone)\b[^.!?]{0,12}\b(?:sells?|selling|has)\b", re.I)
# a gift needs a sign of giving: "i got some herbs in my pack" tells, it doesn't hand over
GIFT_SIGN = re.compile(r"\b(?:for you|you can have|have (?:a|one|some|it|this|these|them) (?:on me|for free|as a gift)|take (?:a|one|some|it|this)|"
                       r"gift|giving you|give you|(?:want|like) (?:one|some|it)\s*\?|leave (?:this|that|it|them|a|an|my|the)\b[^.!?]{0,40}\bwith you\b|"
                       r"\bi'?d (?:love|like) to (?:leave|give)\b)", re.I)
# a reply saying something changed hands: only true when the game just moved it
# ("Here's 15 coins for 3 iron ore", "Here you go. Good iron, those." before anything moved: ghb_p18)
CLAIMS = re.compile(r"\bhere(?:'s| is| are),? (?:your|the|take|a|an|some|\d+|one|two|three|four|five|six|ten|twelve|fifteen|twenty)\b|"
                    r"\bhere you (?:go|are)\b|\btake (?:these|this|them|your)\b|\b(?:i'?ve|i have|i) (?:just )?"
                    r"(?:given|paid|handed) you\b|\byou'?ve earned your\b|\bdeal (?:closed|done)\b|\b(?:it'?s|all) settled\b|"
                    r"\bcoins? in your hand\b|\b(?:on|onto) the (?:bench|anvil|counter)\b|\bpaid you\b", re.I)
# a reply speaking of a job between you: only true when there is one
JOB_CLAIM = re.compile(r"\bdebt\b|\b(?:once|when) you bring(?: me| them| those)?\b|\byour job\b|\byou(?:'ve| have)(?: got)? a job\b|\bthe job you\b|\byou agreed to bring\b|"
                       r"\byou(?:'ll| will) bring me\b|\b(?:still )?waiting on (?:you|your|that|the)\b|\byou owe me\b|"
                       r"\b(?:i'?m|i am) (?:still )?owed\b|\b(?:still )?owe(?:s|d)? me\b|\byet to pay\b|\bpay me later\b", re.I)
# words from the player's world, not the village's (a reply may quote the player's word back, in quotes)
MODERN = {"flake", "flaking", "flaked", "flaky", "amnesia", "stressed", "vibe", "vibes", "awesome", "bro", "dude", "guys",
          "lol", "totally", "literally", "basically", "chill", "toxic", "trauma", "anxiety", "therapy", "mindset",
          "multitask", "feedback", "prompt", "prompts", "chatbot", "computer", "phone", "internet", "online", "email",
          "npc", "glitch", "random", "update", "ngl", "tbh"}
MODERN_PHRASES = re.compile(r"\bshort[- ]term\b|\bmemory loss\b|\bmental health\b|\bno worries\b|\bmy bad\b", re.I)
THEIR_THINGS = r"(?:bad |sore |old |poor |aching |stiff |hurt |injured )?([a-z]+)"
# words after "my" that say nothing about whose thing it is
MY_COMMON = {"own", "the", "a", "an", "and", "is", "was", "are", "has", "had", "gets", "got", "been", "very", "little", "old",
             "new", "good", "bad", "best", "dear", "first", "last", "one", "two", "only", "whole", "own", "way", "mind",
             "word", "words", "name", "time", "day", "friend", "thanks", "apologies", "lord", "god", "goodness", "work",
             "life", "home", "place", "house", "part", "turn", "self", "heart", "eyes", "hands", "head", "back", "feet",
             "for", "to", "in", "on", "at", "of", "with", "when", "it", "it's", "i", "i'm", "you", "that", "this", "so",
             "but", "now", "just", "still", "too", "all", "left", "right", "big", "small", "price", "prices", "coin", "coins"}
NOT_THINGS = {"name", "way", "own", "word", "words", "mind", "god", "dear", "lord", "apologies", "friend", "time", "day",
              "thanks", "life", "best", "turn", "self", "goodness", "word", "place", "home", "village", "advice"}
# measured on the 15 rounds (2026-11-28): the 2507 4B, tuned to answer without thinking, beat Qwen3 8B, Qwen3.5 9B and
# Qwen3.5 4B (thinking off; the 9B thinking took about 45 s a reply), and leaves the most memory for the game
# 2026-11-29 model screen (replay rounds 10-12): Nemotron 3.5 Bolt E4B about 1-2% wrong vs Qwen's 6-8%, ~1.5 s a reply,
# but stiffer; it takes 7.9 GB, so the 8 GB tier keeps the Qwen 4B
TIERS = {"16gb": "nemotron-lean", "8gb": "qwen3:4b-instruct-2507-q4_K_M"}
TRADE_WORDS = {"sell", "sells", "buy", "buying", "trade", "wares", "price", "prices", "cost", "costs", "coins", "coin",
               "make", "makes", "goods", "shop", "much", "selling", "craft"}  # and each game's trades and workplaces (Village)


def closed(text):
    """A reply ended as a sentence before another is put after it: "Thanks, that'll do for the job. 15 coins" ran on
    into the next sentence as "15 coins I'm looking to take on an apprentice" (blind batch F)."""
    t = (text or "").rstrip()
    return t if not t or t[-1] in ".!?\"')’”" else t + "."
