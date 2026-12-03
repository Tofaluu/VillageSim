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
import datetime
import hashlib
import json
import os
import random
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from memory import Memory, agree, cosine, pronouns  # noqa: E402
import claims as claims_mod  # noqa: E402
from understand import World, find_name, understand, words, norm, QUESTION, resolve_message, COUNT_WORDS, COUNT_ALT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLLAMA = "http://127.0.0.1:11434"
STATE = os.path.join(ROOT, "Saved", "proto", "village.json")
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
        # with how you see each of them (life.json villagers.<id>.knows): your own opinion of the others is yours to
        # give, and both sides tell the same story ('I don't know her well enough' vs 'known him long', tch_p19)
        knows = life["villagers"].get(vid, {}).get("knows", {})
        others = ["%s (%s, %s%s)" % (o["name"], o["role"].replace("the ", ""), o.get("pronouns", "they/them"),
                                     ("; to you: " + knows[k]) if knows.get(k) else "")
                  for k, o in w.villagers.items() if k != vid]
        self.village_line = "%s is a small village. The other people here: %s." % (w.village_name or "This", ", ".join(others))
        self.places_line = "Places, and which way they lie from the well: %s." % place_directions(life["places"])
        self.place_words = {w for pl in life["places"].values() for n_ in pl.get("names", []) for w in words(n_) if len(w) > 3}
        tasks, items = village.tasks, village.items
        self.cat = items["items"]
        trade = tasks["trade"].get(vid, {})
        self.sells, self.buys = trade.get("sells", []), trade.get("buys", [])
        self.sell_pct = tasks["pricing"]["sell_percent"] / 100.0
        # what the persona says you sell is what the game stocks (round 14: "tools and plain iron weapons" had Garrick
        # price a hammer he can't hand over, then deny selling one)
        goods = [re.sub(r"^\d+ ", "", self.items_text({i: 2})) for i in self.sells if i in self.cat]
        if goods:
            said = goods[0] if len(goods) == 1 else ", ".join(goods[:-1]) + " and " + goods[-1]
            self.persona = re.sub(r"\bYou sell .*?(?=,\s*and\s+you\b|\s+and\s+(?:need|you)\b|[.;])",
                                  "You sell %s (nothing else)" % said, self.persona, count=1)
        self.jobs = [t for t in tasks["tasks"] if t["giver"] == vid]
        self.st = village.state["villagers"].setdefault(vid, {"memory": {}, "job": None, "offer": None, "recent": [],
                                                              "stock": dict(items["start_inventory"].get(vid, {}))})
        self.mem = Memory(self.st["memory"], self.traits, embed, chatter)
        self.mem.listener_pron = w.pron(self.name)  # a message for me, with my own he/she in it, is said to me as "you"
        self.history = []
        self.last = {}
        self.trade_talk = False
        self.moved, self.received, self.gave, self.last_note = False, [], [], ""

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
            if n > 1:
                last = nm.split()[-1]
                plural = [a for a in self.cat[i].get("aliases", []) if a != nm and a.endswith(last) and len(a.split()) == len(nm.split())
                          and a.split()[0] != nm.split()[0]] + [a for a in self.cat[i].get("aliases", []) if a == nm + "s"]
                nm = plural[0] if plural else nm
            out.append("%d %s" % (n, nm))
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
            got = {i: n for i, n in (j.get("delivered") or {}).items() if n}
            left = {i: n - got.get(i, 0) for i, n in t["requires"].items() if n - got.get(i, 0) > 0}
            so_far = ("Brought so far: %s; still to come: %s." % (self.items_text(got), self.items_text(left))) if got else "Not brought yet."
            return ("%s agreed %s to do a job for you: bring you %s; you will pay %s when all of it is brought. %s"
                    % (self.mem.display().capitalize(), self.mem.when(j["day"], self.v.day), want, pay, so_far))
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

    def place_now(self):
        """Where you are at this hour, from your daily routine: the place "here" means."""
        sched = self.v.schedules.get(self.vid, [])
        if not sched:
            return ""
        h = PERIOD_HOUR[self.v.period]
        cur = [e for e in sched if e["from_hour"] <= h]
        e = cur[-1] if cur else sched[-1]
        return self.v.life["places"].get(e["place"], {}).get("names", [e["place"]])[0]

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
        """The offer step 1 reads a yes or no against; once the talk has moved on to another ask, none."""
        o = self.st["offer"]
        return o["text"] if o and not o.get("eclipsed") else None

    # ------------------------------------------------------------ 2. decide: code, from what was understood
    def decide(self, u, line, button=None):
        """Returns the note for the reply ('what just happened'), or ''. Every game change happens here."""
        day, mem, st, inv = self.v.day, self.mem, self.st, self.v.inv
        o = st["offer"]
        rt0 = u["request"]["type"]
        if o:  # an offer lapses after three lines about something else (asking about it keeps it open)
            o["idle"] = 0 if u["kind"] in ("question", "confused", "answer") or u["agrees"] != "none" else o.get("idle", 0) + 1
            if o["idle"] >= 3:
                st["offer"] = o = None
        item_said = self.v.world.item_in(line)[0]
        if o and not button and (rt0 in ("pass_message", "keep_secret", "accompany", "other") or
                                 (rt0 in ("buy", "sell", "price") and item_said and not self.names_offer(o, line))):
            o["eclipsed"] = True  # the talk moved on to another ask: a later "yep" answers that, not this offer
        if o and o["type"] == "job" and not o.get("eclipsed") and rt0 in ("price", "buy", "sell") and not item_said and not button:
            # "20 coins?" while a job is on offer: about the job's pay, not a trade
            return ("they ask about the job you offered: bring you %s, and you pay %s; say it plainly and ask if they'll do it"
                    % (o["want"], o["text"].rsplit(" for ", 1)[-1]))
        j = st["job"]
        if j and j["status"] == "accepted" and not button and re.search(r"\b(?:the pay|pay again|my pay|reward|wages?|get paid|what do i get|how much (?:do|will) (?:i|you) (?:get|pay))\b", line.lower()) \
                and not self.v.world.item_in(line)[0]:
            # "what's the pay again?" with a job agreed: the job's pay, not a price
            t = self.task(j["id"])
            pay = t["reward"].get("coin", 0)
            self.say_fact("It's %d coins when you've brought %s." % (pay, self.items_text(t["requires"])), PAY="%d coins" % pay, THING=self.items_text(t["requires"]))
            return "they ask about the pay for the job they agreed to: %d coins, paid when they bring %s; say so" % (pay, self.items_text(t["requires"]))
        # buttons, handovers and answers to an open offer come first
        if button == "give":
            return self.give()
        asked = self.asked_price(line)
        if not button and COMPLAINT.search(line) and mem.person()["episodes"] and rt0 not in ("work",):
            return self.past_dealings(line)  # "you owe me 2 more", "give one loaf back": what really happened; nothing moves
        if o and o["type"] in ("buy", "sell") and asked is not None and not button and consents(line) \
                and asked in (o["cost"], o["cost"] // max(1, o["qty"])) and item_said in (None, o["item"]):
            st["offer"] = None  # "deal, 2 coins" to the 2-coin sale on the table: the yes, in its own numbers
            return self.trade_done(o)
        if o and o["type"] in ("buy", "sell") and not o.get("eclipsed") and not button and asked is not None \
                and asked not in (o["cost"], o["cost"] // max(1, o["qty"])) and item_said in (None, o["item"]):
            # "two coins?! give me 6": a counter to the deal on the table; the game's price stands, the deal stays open
            o["idle"] = 0
            terms = (self.items_text({o["item"]: o["qty"]}), self.price_text(o))
            # the same whole clause as the offer, the right way round ("I'm selling one iron ore" when buying it)
            self.say_fact("My price is %s for %s. Do we have a deal?" % (terms[1], terms[0]), TERMS=self.offer_terms(o))
            return ("they want %d coins instead, for the deal on the table (you offered %s). Your price stands: say it "
                    "plainly in your own manner (it is your usual price, the same for anyone) and ask if they'll take it; nothing has "
                    "changed hands%s" % (asked, o["text"], self.job_rate(o["item"]) if o["type"] == "sell" else ""))
        things = self.v.world.items_named(line)
        if len(things) >= 2 and not button and rt0 in ("give", "sell", "buy", "price", "none") and self.goods_for_goods(line, things) \
                and not TYPED_TRADE:
            return self.menu_pointer("trade")  # a swap is trade talk too: the menu (owner, 12-03)
        if len(things) >= 2 and not button and rt0 in ("give", "sell", "buy", "price", "none") and self.goods_for_goods(line, things):
            # goods for goods: not done; each thing gets the one price that fits it, from the game: what is theirs
            # ("my bread", "give you my ore") what you'd pay; what they want, what you sell it for (round 11: given
            # both of the herb's prices, the model said the wrong one)
            low = norm(line)
            theirs = {i for i in things if any(re.search(r"\b(?:my|give (?:you|u))\s+(?:\w+\s+){0,3}?%s\b|\bof my %s\b" % (re.escape(a), re.escape(a)), low)
                                               for a in [self.cat[i]["name"]] + self.cat[i].get("aliases", []))}
            parts = []
            for i in things:
                nm_ = self.cat[i]["name"]
                if i in theirs or (not theirs and i not in self.sells):
                    parts.append("for %s you'd pay %d coins each" % (nm_, self.pay_price(i)) if i in self.buys else "you don't buy %s" % nm_)
                else:
                    parts.append("%s costs %d coins each" % (nm_, self.price(i)) if i in self.sells else "you don't sell %s" % nm_)
            terms = "; ".join(parts)
            self.say_fact("I don't swap goods, only coins. %s." % (terms[0].upper() + terms[1:]), WARES=terms)
            return ("they offer to swap %s; you don't swap goods, only sell for coins and buy for coins. The prices: %s. "
                    "Nothing changes hands" % (" and ".join(self.cat[i]["name"] for i in things), terms))
        open_deal = bool(o and o["type"] in ("buy", "sell") and not o.get("eclipsed"))
        if rt0 in ("give", "sell") and asked is not None and not button and not (open_deal and item_said in (None, o["item"])):
            # "got 3 right here. 18 coins": a price named is an offer to sell, never a gift
            item, qty = self.find_item(u["request"]["content"], line)
            if item and item in self.job_items():
                t = self.task((st["job"] or {}).get("id") if st["job"] and st["job"]["status"] == "accepted" else self.pending_job()["id"])
                pay = t["reward"].get("coin", 0)
                if asked != pay:
                    return ("they want %d coins for your job's %s instead of the %d you pay. The pay is %d: say so plainly; "
                            "they can still do it. Nothing has changed hands" % (asked, self.items_text(t["requires"]), pay, pay))
                return self.give(item)  # the job's things, not a quote on the table for something else
            if item:
                return self.trade("sell", self.v.world.item_names[item] if not qty else "%d %s" % (qty, self.v.world.item_names[item]), line, asked)
        handing = rt0 == "give" or (u["kind"] in ("statement", "answer", "request", "question") and self.tells(line, HANDOVER))  # "would you want them?" offers; it does not hand over
        if handing and item_said and not button:
            if o and o["type"] == "sell" and o["item"] == item_said and (asked is None or asked in (o["cost"], o["cost"] // max(1, o["qty"]))):
                return self.give()  # "here's the two lumps" after agreeing a price: the sale
            if item_said in self.job_items():
                return self.give(item_said)  # "I brought those two herbs": the job's things, handed over
        j_ = st["job"]
        # asking whether or how they buy the thing ("do you buy iron ore too, one at a time?", "what would you pay for
        # one?") is a question about trade, not the job's things offered: it goes to trade (the job-rate question had
        # become "Aye. Hand them over now.")
        buy_ask = QUESTION.search(line) and re.search(
            r"\b(?:do|would|will|could|can) (?:you|u|ya) (?:also )?(?:buy|take|pay)\b|\bwhat (?:do|would|will) (?:you|u|ya) (?:pay|give)\b|"
            r"\bhow much (?:do|would|will) (?:you|u|ya) (?:pay|give)\b|\bone at a time\b|\bsingly\b", line.lower())
        # the job's things offered while the job is only on offer: that is taking the job ("I've got the two herbs you
        # asked for, ready for those twenty coins?" had gone to trade, then paid at 2 a herb, round 16)
        pj = self.pending_job()
        if not button and pj and item_said and item_said in self.task(pj["id"])["requires"] \
                and self.v.inv.get(item_said, 0) > 0 and not buy_ask \
                and (rt0 in ("give", "none", "sell") or (consents(line) and not QUESTION.search(line))):
            # a yes to the job with its things in hand ("I have two healing herbs on me. Twenty coins, yes, I'll do
            # it") had been read as buying herbs, and quoted 10 coins for them (s2 p21)
            st["job"] = j_ = {"id": pj["id"], "status": "accepted", "day": day}
            mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % pj["want"], day)
            st["job_offer"] = None
            if o and (o["type"] == "job" or o.get("item") == item_said):
                st["offer"] = o = None
            if not QUESTION.search(line) and not HANDOVER.search(line):
                # taken, with its things in hand: that's the answer, not a trade after it (it went on to quote the herbs)
                t = self.task(pj["id"])
                return ("they said yes to your job and have %s on them: thank them and ask them to hand them over; you "
                        "pay %d coins when they do (nothing has changed hands yet)" % (self.items_text(t["requires"]), t["reward"].get("coin", 0)))
        job_said = j_ and j_["status"] == "accepted" and (
            re.search(r"\b(?:you (?:asked|wanted|needed|need)(?: me)?(?: to bring)?(?: for)?|for (?:the|your) job|your job)\b", line.lower())
            or str(self.task(j_["id"])["reward"].get("coin", -1)) in re.findall(r"\d+", digits(line.lower())))
        if not button and QUESTION.search(line) and item_said in self.job_items() and j_ and j_["status"] == "accepted" \
                and self.v.inv.get(item_said, 0) > 0 and (rt0 in ("give", "none", "sell") or job_said) and not (buy_ask and not job_said):
            # "I've got the 2 herbs, want them now?": the job's things offered; yes, hand them over
            t = self.task(j_["id"])
            return ("they offer the things for your job (%s) now: say yes and ask them to hand them over; you pay %d "
                    "coins when they do, no more (nothing has changed hands yet)" % (self.items_text(t["requires"]), t["reward"].get("coin", 0)))
        if handing and not item_said and not button and HANDOVER.search(line):
            # "sure, here they are" names nothing: it completes what is open between you, the sale on the table or the
            # job they agreed to (it had gone out as a gift of one herb)
            j_ = st["job"]
            if (o and o["type"] in ("sell", "gift")) or (j_ and j_["status"] == "accepted" and any(self.v.inv.get(i, 0) for i in self.job_items())):
                return self.give()
        agrees = u["agrees"] if not button else {"accept": "yes", "decline": "no"}.get(button, "none")
        dj = st.get("declined_offer")
        if button == "accept" and dj and dj["day"] == day and len(self.history) - dj["at"] <= 6 \
                and not (o and o["type"] in ("buy", "sell", "job")) and not (st["job"] and st["job"]["status"] == "accepted"):
            # Accept pressed just after their words were read as a no to the job ("twenty coins for two little leaves?
            # highway robbery, and I'm the one being robbed in my favour!": nsd_p20): the button is what they mean; the
            # job is theirs, and the no is forgotten (it had refused every hand-over after)
            st["declined_offer"] = None
            eps = mem.person()["episodes"]
            if eps and eps[-1]["type"] == "declined_job":
                eps.pop()
            st["job"] = {"id": dj["id"], "status": "accepted", "day": day}
            mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % dj["want"], day)
            return ("they take your job after all (you had heard a no in their joke): you're glad; say plainly what to "
                    "bring you (%s)" % dj["want"])
        named = item_said or re.search(r"\b(\d+|one|two|three|four|five|six)\b", line.lower())
        if o and o["type"] in ("buy", "sell") and rt0 in ("buy", "sell") and named and not button and not self.names_offer(o, line):
            agrees = "none"  # "I'll take two" after a quote for five: a new ask, quoted again ("yeah deal" is a yes)
        if o and o.get("eclipsed") and agrees != "none" and not button and not self.names_offer(o, line):
            agrees = "none"  # "yep thats right" to the villager's last question, not to the ore sale three lines back
        if o and agrees != "none" and not button and o["type"] in ("buy", "sell") and asked is not None \
                and asked not in (o["cost"], o["cost"] // max(1, o["qty"])):
            agrees = "none"  # "ok deal, 1 pair for 8 coins" while charcoal at 4 was on the table: a new ask (a counter, quoted again)
        if o and agrees == "yes" and not button and not consents(line):
            agrees = "none"  # "two coins?! fine..." or "wait, EACH?": talk about the deal, not a yes; the terms are said again
            if o["type"] in ("buy", "sell") and (u["request"]["type"] not in ("buy", "sell", "price") or item_said is None or self.names_offer(o, line)):
                self.say_fact("It's %s for %s, no other price. Do we have a deal?" % (self.items_text({o["item"]: o["qty"]}), self.price_text(o)),
                              THING=self.items_text({o["item"]: o["qty"]}), PRICE=self.price_text(o))
                return ("they're talking about the deal on the table, but haven't plainly agreed to it: you offered %s, and "
                        "nothing has changed hands yet. Say the terms plainly and ask if they agree" % o["text"])
        if o and agrees == "yes" and not button and o["type"] in ("buy", "sell") and item_said and item_said != o["item"]:
            agrees = "none"  # "deal!! one herb for five" while bread was quoted: a new ask for the herb
        if o and agrees in ("yes", "no") and o["type"] != "gift":  # a gift waits for the handover, not a yes
            st["offer"] = None
            if o["type"] == "job":
                st["job_offer"] = None
                if agrees == "yes":
                    st["job"] = {"id": o["id"], "status": "accepted", "day": day}
                    mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % o["want"], day)
                    return "they said yes to your job: thank them and say plainly what to bring you (%s)" % o["want"]
                mem.add_episode("declined_job", "The traveller turned down your job (%s)." % o["want"], day)
                st["declined_offer"] = {"id": o["id"], "want": o["want"], "day": day, "at": len(self.history)}
                return ("they said no to your job: that is fine with you; let it go (don't ask again, and don't tell them "
                        "to do it anyway)")
            if o["type"] in ("buy", "sell"):
                if agrees == "no":  # who keeps what, said: left out, it was "I'll keep the bread" of their bread
                    self.declined = o
                    nm_ = self.cat[o["item"]]["name"]
                    keep = ("they keep their coins, and you keep your %s" % nm_) if o["type"] == "buy" else                         ("they keep their %s, and you keep your coins" % nm_)
                    return "they don't want the deal after all: fine; nothing changes hands (%s)" % keep
                return self.trade_done(o)
        r = u["request"]
        rt = r["type"]
        if rt == "work":
            return self.offer_job()
        if rt in ("buy", "sell", "price", "give") and o and o["type"] in ("buy", "sell") and not o.get("eclipsed") and not button \
                and item_said is None and (asked is not None or not re.search(r"\b(?:\d+|one|two|three|four|five|six)\b", line.lower())) \
                and re.search(r"\b(?:deal|price|coins?|buy|sell|take|it|that|those|them|offer|cost|each|pay|worth|cheaper)\b", line.lower()):
            # "wait, 2 coins EACH?" with the deal on the table and no new thing or count: about that deal, said again as it is
            terms = (self.items_text({o["item"]: o["qty"]}), self.price_text(o))
            self.say_fact("It's %s for %s. Do we have a deal?" % (terms[0], terms[1]), THING=terms[0], PRICE=terms[1])
            return ("they ask about the deal on the table: you offered %s. Say the terms plainly and ask if they agree; "
                    "nothing has changed hands" % o["text"])
        if rt in ("buy", "sell") and consents(line) and not QUESTION.search(line):
            # "yes, I'll take the bundle of nails for two coins!": the game's own price, and a plain yes: quoted and
            # agreed in one line, so done (it had quoted it back and asked again)
            note = self.trade(rt, r["content"], line, self.asked_price(line))
            o2 = st["offer"]
            said = self.asked_price(line)
            if o2 and o2["type"] in ("buy", "sell") and said is not None and said in (o2["cost"], o2["cost"] // max(1, o2["qty"])):
                st["offer"] = None
                del self.facts[:]
                return self.trade_done(o2)
            return note
        # "do you buy iron ore too?", a thing named and asked whether they buy it: a price question whatever the model
        # read (it came back as nothing to decide, and the reply made up "I buy iron ore near the village gate")
        if rt == "none" and buy_ask and item_said and not button:
            rt, r = "price", dict(r, type="price", content=self.v.world.item_names[item_said])
        # a thing named with a price ("ok, 1 charcoal for 4 coins") is a deal, its way set by who has what (the trade
        # rules), whatever the model read (it came back as nothing, and the sale was never set up: feel_blind3)
        if rt == "none" and item_said and self.asked_price(line) is not None and not button:
            rt, r = "price", dict(r, type="price", content=line)
        # "why fifteen for three in the job but three each otherwise?": the true why, from the game (B, owner 2026-11-29)
        if not button and self.asks(line, r"\b(?:why|how come|what'?s the difference)\b") \
                and re.search(r"\b(?:job|each|price|pay|coins?|\d+|one|two|three|four|five|ten|fifteen|twenty)\b", line.lower()):
            for t in self.jobs:
                for it in t["requires"]:
                    why = self.job_rate(it)
                    if why and (item_said in (None, it)):
                        return "they ask why the prices differ" + why
        if rt in ("buy", "sell", "price"):
            return self.trade(rt, r["content"], line, self.asked_price(line))
        if rt == "give" and (HANDOVER.search(line) or GIFT_SIGN.search(line)):
            return self.typed_give(r["content"], line)
        return self.decide_talk(u, line, r, rt, item_said)

    def decide_acts(self, items, acts, u, line):
        """Each act the reading found (dialogue_state), decided by the game's own handlers, in the line's order; the
        notes joined as the old routing joined a line's parts. A deal moves only through these handlers, which hold
        it to may_move (a plain yes, a hand-over or a button)."""
        st = self.st
        notes, touched = [], False
        before, self.offers_made = st.get("offer"), []
        for a in acts[:3]:
            rec = items[a["item"] - 1][1] if a.get("item") else None
            touched |= bool(rec and rec[0] == "quote")
            n = self.act_note(a, rec, u, line)
            if n and n not in notes:
                notes.append(n)
                if st.get("offer") is not before and st.get("offer") is not None and st["offer"] not in self.offers_made:
                    self.offers_made.append(st["offer"])
        if self.offers_made and st.get("offer") is not self.offers_made[0]:
            st["offer"] = self.offers_made[0]  # until the reply says which (stated_offer, after the reply)
        o = st.get("offer")
        if o and not touched and o["type"] in ("buy", "sell"):  # a quote nobody answers lapses after three lines
            o["idle"] = o.get("idle", 0) + 1
            if o["idle"] >= 3:
                st["offer"] = None
        return "; and also: ".join(notes)

    def act_note(self, a, rec, u, line):
        st, mem, day, w = self.st, self.mem, self.v.day, self.v.world
        kind, obj = rec if rec else (None, None)
        does = a["does"]
        item = w.item_in(a.get("thing") or "")[0] or w.item_in(line)[0]
        nm = self.cat[item]["name"] if item else ""
        qty = a.get("qty")
        content = ("%d %s" % (qty, nm) if qty else nm) if item else (a.get("thing") or "")
        coins = a.get("coins")
        none_r = {"type": "none", "target": "", "content": ""}
        low = line.lower()
        r0 = u["request"]
        # what the reading has no act for, the step-1 reading still decides: a secret, a part to play, word carried from
        # the other villager (whole suite with the reader on, 11-30: these went noteless)
        if r0["type"] in ("keep_secret", "other") or u.get("carried_from") or SECRET_SIGN.search(line):
            if does in ("talk", "new", "ask_past") and not (does == "new" and a.get("kind") in ("buy", "sell", "work", "gift")):
                return self.decide_talk(u, line, r0, r0["type"], item)
        if re.search(r"\b(?:borrow|lend|loan)\b", low) and re.search(r"\bcoins?|money|gold\b", low) and does in ("new", "talk", "ask"):
            # "Can I borrow 10 coins until tomorrow?": the game has no lending (nsc_p20: read as a walk, then as a message)
            return "they ask to borrow coins: you don't lend money; say no in your own way; nothing changes hands"
        # where a thing is found: the thing named, else the job's or the quote's thing the line points to ("them")
        src = item
        if not src and re.search(r"\b(?:them|it|those|these|they)\b", low):
            if rec and rec[0] in ("job_offer", "job"):
                src = next(iter(self.task(rec[1]["id"])["requires"]), None)
            elif rec and rec[0] == "quote":
                src = rec[1].get("item")
            else:
                src = next(iter(self.job_items()), None)
        wn = self.where_to_get(src, line)
        if wn:
            return wn
        # "why fifteen in the job but three each otherwise?": the true why, whether or not the job is open (the old
        # routing answered it from the jobs; read as talk, the villager said "I did not say fifteen")
        if self.asks(line, r"\b(?:why|how come|what'?s the difference)\b") \
                and re.search(r"\b(?:job|each|price|pay|coins?|\d+|fifteen|twenty|three|five)\b", low):
            for t in self.jobs:
                for it in t["requires"]:
                    why = self.job_rate(it)
                    if why and item in (None, it):
                        return "they ask why the prices differ" + why
        # goods for goods, and buying their own thing back, by the game's own rules (they read the direction from who
        # has what: "buy this charcoal back?" is them selling; "my ore and 5 coins for the dagger" is a swap)
        things = w.items_named(line)
        if does in ("new", "counter", "cancel") and len(things) >= 2 and self.goods_for_goods(line, things):
            return self.decide(u, line)
        if does in ("new", "cancel") and re.search(r"\bbuy (?:this|these|that|those|it|them|my)\b[^.?!]{0,25}\bback\b|\bbuy back\b", low) and item:
            return self.trade("sell", content, line, coins)
        # a sale of exactly what an open job asks for, with the job's pay or a plain yes, is the job taken ("fifteen
        # coins then, deal" with the ore job open had been read as selling the ore at 3 each)
        pj = self.pending_job()
        if does == "new" and a.get("kind") == "sell" and pj and item in self.task(pj["id"])["requires"]:
            pay = self.task(pj["id"])["reward"].get("coin", 0)
            if (coins == pay or str(pay) in re.findall(r"\d+", digits(low))) or consents(line):
                return self.act_note(dict(a, does="yes", item=None), ("job_offer", pj), u, line)
        if does == "yes":
            if kind == "quote":
                st["offer"] = obj
                return self.trade_done(obj)
            if kind == "job_offer":
                t = self.task(obj["id"])
                st["job"] = {"id": obj["id"], "status": "accepted", "day": day}
                mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % obj["want"], day)
                st["job_offer"] = None
                if (st.get("offer") or {}).get("type") == "job":
                    st["offer"] = None
                if all(self.v.inv.get(i, 0) >= n for i, n in t["requires"].items()):
                    return ("they said yes to your job and have %s on them: thank them and ask them to hand them over; "
                            "you pay %d coins when they do (nothing has changed hands yet)" % (self.items_text(t["requires"]), t["reward"].get("coin", 0)))
                return "they said yes to your job: thank them and say plainly what to bring you (%s)" % obj["want"]
            if kind == "gift":
                return self.give()
        if does == "no":
            if kind == "quote":
                st["offer"] = None
                self.declined = obj
                nm_ = self.cat[obj["item"]]["name"]
                keep = ("they keep their coins, and you keep your %s" % nm_) if obj["type"] == "buy" else \
                    ("they keep their %s, and you keep your coins" % nm_)
                return "they don't want the deal after all: fine; nothing changes hands (%s)" % keep
            if kind == "job_offer":
                st["job_offer"] = None
                if (st.get("offer") or {}).get("type") == "job":
                    st["offer"] = None
                mem.add_episode("declined_job", "The traveller turned down your job (%s)." % obj["want"], day)
                st["declined_offer"] = {"id": obj["id"], "want": obj["want"], "day": day, "at": len(self.history)}
                return ("they said no to your job: that is fine with you; let it go (don't ask again, and don't tell them "
                        "to do it anyway)")
        if does in ("ask", "talk") and rec and rec[0] in ("job", "job_offer") and HANDOVER.search(line)                 and all(self.v.inv.get(i, 0) >= n for i, n in self.task(obj["id"])["requires"].items()):
            # "oh i already have 3 ore on me lol. here" with the job open: the job's things, handed over (ghb_p18: read
            # as a question about the job, and the reply paid out before anything moved)
            does = "hand_over"
        if does == "ask":
            if kind == "quote" and not qty:  # the count in the words when the reading left it out ("the 5 nails")
                cw = w.item_in(line)[1]
                qty = int(cw) if cw.isdigit() else COUNT_WORDS.get(cw)
            if kind == "quote" and qty and qty != obj["qty"] and item in (None, obj["item"]):
                # "What about the 5 nails?" with 1 quoted: a new count, quoted again (gha_p20: the 1 was said again)
                return self.trade("buy" if obj["type"] == "buy" else "sell", "%d %s" % (qty, self.cat[obj["item"]]["name"]), line, coins)
            if kind == "quote":
                terms = (self.items_text({obj["item"]: obj["qty"]}), self.price_text(obj))
                self.say_fact("It's %s for %s. Do we have a deal?" % terms, THING=terms[0], PRICE=terms[1])
                return ("they ask about the deal on the table: you offered %s. Say the terms plainly and ask if they "
                        "agree; nothing has changed hands" % obj["text"])
            if kind in ("job_offer", "job"):
                t = self.task(obj["id"])
                pay = t["reward"].get("coin", 0)
                why = "".join(self.job_rate(i) for i in t["requires"])
                if why and re.search(r"\b(?:why|how come|differ\w*|but only|otherwise)\b", line.lower()):
                    return "they ask why the prices differ" + why  # the true why, as the old routing answered it
                self.say_fact("It's %d coins when you've brought %s." % (pay, self.items_text(t["requires"])),
                              PAY="%d coins" % pay, THING=self.items_text(t["requires"]))
                if kind == "job_offer" and st.get("job_offer") and not (st.get("job") and st["job"].get("status") == "accepted"):
                    st["offer"] = st["job_offer"]  # the buttons are the job's (gma_p18: Accept sold 1 ore at 3 coins)
                return ("they ask about the job: bring you %s, and you pay %d coins when they do; say it plainly%s%s" % (
                    self.items_text(t["requires"]), pay, why, "" if kind == "job" else ", and ask if they'll do it"))
        if does == "counter":
            if kind == "quote":
                direction = "buy" if obj["type"] == "buy" else "sell"
                thing = nm or self.cat[obj["item"]]["name"]
                return self.trade(direction, "%d %s" % (qty or obj["qty"], thing), line, coins)
            if kind in ("job_offer", "job"):
                t = self.task(obj["id"])
                pay = t["reward"].get("coin", 0)
                return ("they want %s coins for your job's %s instead of the %d you pay. The pay is %d: say so plainly%s; "
                        "they can still do it. Nothing has changed hands" % (
                            coins if coins is not None else "other", self.items_text(t["requires"]), pay, pay,
                            "".join(self.job_rate(i) for i in t["requires"])))
        if does == "hand_over":
            return self.give(item if item in self.job_items() else None)
        if does == "cancel" and kind in ("message_out", "plan"):
            # a cancel aimed at a message or a plan is no deal undone: "no, tell him my name's thomas" says again what to
            # tell (feel_cases: read as a cancel, it got 'there are no deals between us'); only a real take-back drops it
            if re.search(r"\b(?:don'?t|never ?mind|forget (?:it|that|about)|no need|call (?:it|that) off|cancel)\b", low):
                obj["state"] = "dropped"
                return ("they take back what they asked (%s): that's fine with you; you won't %s: say so briefly"
                        % ("the message for %s" % obj["to_whom"] if kind == "message_out" else "the plan",
                           "pass it on" if kind == "message_out" else "go"))
            if kind == "message_out":
                r = r0 if r0["type"] == "pass_message" else {"type": "pass_message", "target": obj["to_whom"], "content": ""}
                return self.decide_talk(u, line, r, "pass_message", item)
            return self.decide_talk(u, line, none_r, "none", item)
        if does == "cancel" and not (item or re.search(r"\b(?:back|refund|return|undo|trades?|traded|bought|buy|sold|sell|"
                                                       r"paid|pay|deals?|coins?|money|gave|give)\b", low)):
            # a take-back with nothing open and no exchange in it is talk ("No, I promised I'd come tomorrow morning,
            # and here I am" had the deals recited as if undone, tcb_p19)
            return self.decide_talk(u, line, none_r, "none", item)
        if does == "cancel":
            return self.past_dealings(line) + ("; a deal done stays done (you don't take things back or give coins back): "
                                               "say so kindly, and say plainly what really happened")
        if does == "new":
            k = a.get("kind")
            if k in ("buy", "sell"):
                if k == "sell":
                    # the reading takes offers of a thing for a sale ("i got 3 bread, want one? free", "u want some
                    # bread tho? take one"), and the price was quoted (nsa_p18, nsa_p20, nsb_p20: 7 lines). The sentence
                    # with the thing decides: free is a gift; "u got bread?" asks what you have; only telling what
                    # they carry ("I have iron ore in my bag") offers nothing
                    thing_w = [w_ for w_ in words(a.get("thing") or nm or "") if len(w_) > 2]
                    sents = re.findall(r"[^.!?]+[.!?]*", line)
                    sent = next((s_ for s_ in sents if thing_w and set(thing_w) & set(words(s_))), line)
                    if FREE_SIGN.search(line) and not re.search(r"\b(?:coins?|price|pay)\b", sent, re.I):
                        return self.typed_give(content, line)
                    if w.person_in(sent, exclude=self.vid) and re.search(r"\b(?:gave|paid|bought|sold|traded|got)\b", sent, re.I) \
                            and not QUESTION.search(sent):
                        # an exchange with someone else, told ("Maren gave me 20 coins for two healing herbs"): news,
                        # not an offer to you (it was quoted as 'you don't buy healing herbs', feel_sonnet1)
                        return self.decide_talk(u, line, none_r, "none", item)
                    if QUESTION.search(sent) and re.search(r"\b(?:u|you|ya) (?:got|have|sell|selling)\b", sent, re.I):
                        k = "buy"  # "k. u got bread?": they ask what you have
                    elif not (QUESTION.search(sent) or SALE_SIGN.search(sent)):
                        if item and any(item in t["requires"] for t in self.jobs):
                            # "i got some healing herbs in my pack" to the one whose job wants them: the job, offered
                            return self.offer_job()
                        return self.decide_talk(u, line, none_r, "none", item)
                if not item and not (a.get("thing") or "").strip():
                    return "they want to %s something, but it isn't clear what: ask what" % k
                # a thing not in the game goes through trade too, which says plainly you don't have it; a question
                # about it is a price ask ("two herbs, what do you want for them?"), as the old routing read it
                return self.trade("price" if QUESTION.search(line) and k == "buy" else k, content, line, coins)
            if k == "work":
                return self.offer_job()
            if k == "gift" and not FREE_SIGN.search(line) and self.asked_price(line) is not None \
                    and re.search(r"\bcoins?\b|\bprice\b|\bpay\b", low):
                # a gift has no price: "I've got three in my bag already... Fifteen coins for it, yes?" read as a gift had
                # taken the ore for nothing and every recall after told it so (nsf_p20: 6 wrong replies from it)
                return self.act_note(dict(a, kind="sell", coins=a.get("coins") or self.asked_price(line)), rec, u, line)
            if k == "gift":
                return self.typed_give(content or u["request"].get("content", ""), line)
            if k == "message" and u["request"]["type"] != "pass_message" and not re.search(
                    r"\b(?:tell|told|pass|let (?:him|her|them|\w+) know|message|word|say to|send|carry|relay|mention|ask (?:him|her))\b", low):
                return self.decide_talk(u, line, none_r, "none", item)  # no word to carry in it: no message
            if k == "message":
                r = u["request"] if u["request"]["type"] == "pass_message" else None
                if not r:
                    who = w.person_in(line, exclude=self.vid)
                    r = {"type": "pass_message", "target": w.name(who) if who else "", "content": ""}
                return self.decide_talk(u, line, r, "pass_message", item)
            if k in ("buy", "sell") and self.own_promise(line) and not re.search(r"\b(?:coins?|price|pay|cost|how much|\d+)\b", low):
                return self.own_promise(line)  # "ill bring u more herbs tmrw if u want them": no sale now (nsd_p18)
            if k == "plan" and not self.proposes(line) and not self.meet_place(line):
                # a meeting needs an ask to meet or go along, or a place: "Can I borrow 10 coins until tomorrow? I'll pay
                # you back 12" had become a walk to the square (nsc_p20); their own plan, or just talk
                return self.own_promise(line) or self.decide_talk(u, line, none_r, "none", item)
            if k == "plan":
                place = next((p_["names"][0] for p_ in self.v.life["places"].values() if p_.get("names")
                              and any(n_ in line.lower() for n_ in p_["names"])), "here")
                r = u["request"] if u["request"]["type"] == "accompany" else {"type": "accompany", "target": place, "content": ""}
                return self.decide_talk(u, line, r, "accompany", item)
        if does == "talk" and r0["type"] == "work" and re.search(r"\b(?:help|work|job|hand|chores?|tasks?|errands?)\b", low) \
                and any(self.is_ask(s_) or re.search(r"\b(?:you|u|ya)\b", s_, re.I) for s_ in self.sentences(line)):
            # (with an ask or offer to them in the line, "Do you need anything done? I work for cheese and coins": "He
            # sent me over with a few errands" only told of their own errands and was offered the job, btd_p22)
            # "if you need any help around the village let me know!": an offer to work, read as talk by the reader
            # (feel_blind1126 'herbs handed over'); the step-1 reading had it right
            return self.offer_job()
        # "what have i bought from u so far": the deals, from the records (ghb_p18: no note, and the villager denied
        # the nails and charcoal sold the same day)
        # the deal words must be in a sentence that asks, about you and them: "Maren gave me 20 coins for two herbs. Do
        # you remember where I said I came from?" is no question about deals with you (feel_sonnet1, 'we've made no
        # deals'), and "Those nails you sold me worked wonders! Did Maren stop by?" asks nothing of the deals (bta_p15)
        ask_ = self.asking_part(line)
        asking = self.about_us(ask_) if ask_ else ""
        deal_words = re.search(r"\b(?:bought|sold|buy|sell|paid|pay|traded|trade|purchases?|deals?|owe)\b", asking)
        past_deal = self.asks_past_deal(line)
        if does == "ask_past" and past_deal and not self.asks(line, ABOUT_ME):
            # a question about what passed between you is answered from the records, always ("who's holding the
            # coins?" was read as one and got no note at all: "check your pockets", tch_p20)
            return self.past_dealings(past_deal)
        if does in ("ask_past", "talk") and past_deal:
            return self.past_dealings(past_deal)  # what they ask of the deals, from the records
        if does == "ask_past" and past_deal and "deals" not in (u.get("recall") or []):
            u.setdefault("recall", []).append("deals")  # answered from the records in other_parts
        return self.decide_talk(u, line, none_r, "none", item)

    # ---- how a line is read, sentence by sentence (2026-12-03) -------------------------------------------------------
    # Every decision about what the player is DOING (asking, telling, proposing, handing over) reads the sentence that
    # does it, never the whole line: a check on the whole line ("does it end with '?'", "does it say 'meet' anywhere")
    # fired notes on what a line only mentioned, the largest cause of false and stiff replies in the 12-02 and 12-03
    # blind batches (~65 of 132, then ~14 of 104 in paths still reading the whole line). New checks go through these.
    @staticmethod
    def sentences(line):
        return [s_.strip() for s_ in re.split(r"(?<=[.!?])\s+", line or "") if s_.strip()]

    @staticmethod
    def is_ask(sent):
        """A sentence that asks: a question, or 'remind me' / 'tell me' / 'let me know'."""
        return bool("?" in sent or QUESTION.search(sent) or re.search(r"\b(?:remind me|tell me|let me know)\b", sent, re.I))

    @classmethod
    def asking_part(cls, line):
        """The sentences of a line that ask, joined ("" if none)."""
        return " ".join(s_ for s_ in cls.sentences(line) if cls.is_ask(s_))

    @classmethod
    def telling_part(cls, line):
        """The sentences of a line that tell (not ask), joined ("" if none)."""
        return " ".join(s_ for s_ in cls.sentences(line) if not cls.is_ask(s_))

    @classmethod
    def asks(cls, line, rx):
        """A sentence that asks says this (rx a compiled pattern or a pattern string)."""
        rx = re.compile(rx, re.I) if isinstance(rx, str) else rx
        return any(cls.is_ask(s_) and rx.search(s_) for s_ in cls.sentences(line))

    @classmethod
    def tells(cls, line, rx):
        """A sentence that tells (does not ask) says this."""
        rx = re.compile(rx, re.I) if isinstance(rx, str) else rx
        return any(not cls.is_ask(s_) and rx.search(s_) for s_ in cls.sentences(line))

    @classmethod
    def proposes(cls, line):
        """A sentence that proposes doing something together, to them: an ask to meet or go along in a question, or
        said to them ('let's', 'we', 'you'). "I'm going to meet Maren later" proposes nothing to you."""
        # a visit to them is said to them by its own words ("I'll come by the forge tomorrow", newstyles)
        return any(re.search(r"\b(?:come by|stop by|drop by|come over|come (?:and )?see you|come find you)\b", s_, re.I)
                   or MEET_ASK.search(s_) and (cls.is_ask(s_) or re.search(r"\b(?:let'?s|shall we|we|us|you|u|ya)\b", s_, re.I))
                   for s_ in cls.sentences(line))

    DEAL_RX = (r"\b(?:trades?|traded|trading|bought|buy|sold|sell|paid|pay|payment|deals?|dealings|owe|owed|gave|given|"
               r"gifts?|brought|coins?|price|cost|purchases?|holding)\b")
    PAST_RX = (r"\b(?:remember|recall|forget|forgot|agreed|planned|we said|you said|i said|told you|yesterday|earlier|before|"
               r"already|last time|the other day|ago|first day|day one|so far|did (?:you|we|i)|didn'?t (?:you|we|i)|"
               r"who (?:paid|gave|owes?|owed|bought|sold|brought)|how (?:much|many) did|what did (?:i|we|you))\b")

    def asks_past_deal(self, line):
        """The asking sentences about you and them that ask after a past deal: the deal and the past in the same
        sentence. "Do you remember what I used to do? ... would you like to buy a loaf?" asks no past deal (bta_p15),
        however the two parts sit in one line."""
        return " ".join(s_ for s_ in re.split(r"(?<=[.!?])\s+", self.asking_part(line))
                        if not (self.v.world.person_in(s_, exclude=self.vid) and not re.search(r"(?:you|u|ya|we|us)", s_, re.I))
                        and re.search(self.DEAL_RX, self.deal_sense(s_)) and re.search(self.PAST_RX, s_.lower()))

    @staticmethod
    def deal_sense(sent):
        """A sentence, lower-cased, with the deal words that name no exchange taken out (batch E cause B: the record was
        read out for "do you remember my name and trade?" and "did those herbs I brought you help?"): a trade that is
        someone's work ("my trade", "by trade"), and a deal word inside a reference to a thing ("the herbs I brought
        you", "those nails you sold me"), unless the sentence asks whether they remember or recall it."""
        low = sent.lower()
        low = re.sub(r"\b(?:my|your|his|her|their|what|which) (?:\w+ (?:and|or) )?trade\b(?!s)|\bby trade\b|\btrade (?:are|were|is) (?:you|u)\b", " ", low)
        if not re.search(r"\b(?:remember|recall|forget|forgot)\b", low):
            low = re.sub(r"\b(?:the|those|these|that|this|my|your)\s+(?:\w+\s+){1,3}?(?:that\s+|which\s+)?(?:i|you|u|we)\s+"
                         r"(?:just\s+)?(?:bought|sold|brought|gave|paid|traded)\b", " ", low)
        return low

    def about_us(self, line):
        """The part of a line about you and them, lower-cased: its sentences less those about someone else (another
        villager named, and no 'you'). "Maren gave me 20 coins for two herbs. Do you remember where I said I came
        from?" asks no deal of yours (feel_sonnet1); "didn't we settle the ore? i think you still owe me" does."""
        keep = [s_ for s_ in re.split(r"(?<=[.!?])\s+", line) if not (
            self.v.world.person_in(s_, exclude=self.vid) and not re.search(r"\b(?:you|u|ya|we|us)\b", s_, re.I))]
        return " ".join(keep).lower() or line.lower()

    def stated_offer(self, reply):
        """A line that opens two offers ("one last loaf if you'd like it, or I can sell it"): the one on the table, behind
        the buttons, is the one the reply states (its coins said in it), not the first one read; the gift had been kept
        while the reply offered 1 coin, and Give booked a gift (glc_p19)."""
        made = getattr(self, "offers_made", None) or []
        if len(made) < 2:
            return
        low = digits(reply.lower())
        for o in made:
            if o.get("cost") is not None and re.search(r"\b%d\b" % o["cost"], low):
                self.st["offer"] = o
                return

    def offer_note(self, target):
        """They offer to carry word from you: what you'd send is yours to say; the window for their suggestions opens."""
        if not target:
            who = self.v.world.person_in(getattr(self, "cur_line", ""), exclude=self.vid)
            target = self.v.world.name(who) if who else ""
        self.st["carry_offer"] = (target or "", len(self.history))
        return ("they offer to carry word from you to %s: say whether there is anything you'd send, in your own words; "
                "nothing is promised" % (target or "the one they named"))

    def carry_suggestion(self, line_, target=""):
        """Right after they offered to carry word, what they suggest ("maybe a thank you, and that she's welcome?") is
        a suggestion for their errand: you answer it; you promise to tell no one anything yourself (tch_p19)."""
        co = self.st.get("carry_offer")
        if re.search(r"\b(?:do|did|does|have|has|would|will|can|could|are|were|is)\s+(?:you|u|ya)\b(?!\s+(?:want|like|wanna)\b)|"
                     r"\bwhat do (?:you|u) think\b", self.asking_part(line_), re.I):
            # "do you sell anything at all? otherwise I'm off to Garrick", "did Maren mention me?": a question to you,
            # not what they'd carry (btb_p15, btb_p19: read as their suggestion and answered as an errand)
            return None
        if not (co and len(self.history) - co[1] <= 2 and (not target or not co[0] or co[0] == target)):
            return None
        # the suggestion is the sentence that suggests words to send, never the whole line (batch E cause C: "Alright, no
        # message then! What about meeting me at the well?" was quoted whole as what to send, and so was a farewell):
        # not a sentence that proposes something to you, nor one whose 'maybe' / 'what about' leads into their own plan
        # ("maybe I'll pass back through"), a doing with them ("what about meeting me...?") or back to you ("what about
        # you, Maren?")
        mark = re.compile(r"\b(?:maybe|perhaps|how about|what about|something like|anything (?:friendly|nice|kind|at all)|you could "
                          r"(?:say|tell|send|ask)|like that|or that|just that|that you(?:'re| are|'ll| will| could)?)\b"
                          r"(?!\s+(?:(?:i|i'?ll|i'?d|i'?m|we|we'?ll)\b|you\b(?!'| are| will| could)|\w+ing\s+(?:me|us|with me)\b|(?:later|not|another|next)\b))", re.I)
        sent = [s_ for s_ in self.sentences(line_) if mark.search(s_) and not self.proposes(s_)]
        if not sent:
            return None
        return ("they suggest what you might send to %s through them (they will carry it, not you): \"%s\". Say "
                "whether you'd send that, or what you would send instead, in your own words; you promise to tell no one "
                "anything yourself" % (co[0] or target or "the other villager", " ".join(sent)))

    def sent_word_note(self, line):
        """"What did you send her through me?": the word you sent, from your own record of it (keep_sent_word); none
        sent, and you say so ('Nothing.' while the record held the thanks, tcc_p19 probe)."""
        if not re.search(r"\b(?:what|did|have) (?:did |have )?(?:you|u) (?:send|sent|tell|told|say|said|give|gave)\b[^.?!]{0,40}"
                         r"\b(?:through me|with me|by me|to (?:her|him|them|\w+)|for (?:her|him|them|\w+))\b", line, re.I):
            return None
        sent = [e["text"] for e in self.mem.person()["episodes"] if e["text"].startswith("You sent word to")]
        if not sent:
            return "they ask what you sent through them: you sent nothing through them; say so plainly"
        return ("they ask what you sent through them. Your own record: %s. Tell them, in your own words, as it was"
                % sent[-1].replace("You sent word to", "you sent word to"))

    def keep_sent_word(self, note, reply):
        """What you send through the player when they offer to carry word: your own record of it (Garrick 'forgot'
        the thanks he had sent through them, tcc_p19). Kept as you said it; a no ("Nothing I'd send her") keeps none."""
        m = re.search(r"they (?:offer to carry word from you to|suggest what you might send to) (.+?)(?::| through)", note or "")
        if not m or re.search(r"\b(?:nothing|no (?:word|message)|not now|none)\b", reply, re.I):
            return
        self.mem.add_episode("told", "You sent word to %s through the traveller: \"%s\"" % (m.group(1), reply.strip()[:220]),
                             self.v.day, weight=6)

    def asks_about_them(self, line):
        """A question about the player themselves, in a sentence that asks it ("do you remember where I said I came
        from?", "what's my sister's name?"): words about them in a sentence that tells ("my sister Wren writes to me")
        ask nothing."""
        for s_ in re.split(r"(?<=[.!?])\s+", line):
            low_ = s_.lower()
            if not ("?" in s_ or QUESTION.search(s_)):
                continue
            if ABOUT_ME.search(s_) or any(re.search(rx, low_) for rx in SLOT_ASK.values()) or re.search(
                    r"\b(?:remember|recall|forget|forgot|know)\b[^?.!]{0,40}\b(?:me|my|i|i'?d|i've)\b", low_):
                return True
        return False

    def word_from(self, line):
        """Word brought from another villager ("Garrick says the road's rough... He sends good day too"): news for
        you, from them, whatever the reading made of the line; with no note it was turned round into a message for
        Garrick ("I'll pass on Garrick's good day to him", tcb_p19). Only once a villager is named in the line."""
        # only in the sentences that tell: a question about word ("u get my message from maren?", "did Maren say
        # anything?") asks after it, and had been taken as word brought (btd_p18, btd_p21: 4 replies)
        told_ = self.telling_part(line)
        who = self.v.world.person_in(told_, exclude=self.vid) if told_ else None
        if not who:
            return None
        nm = self.v.world.name(who)
        names = r"(?:%s|%s|he|she|they)" % (re.escape(nm), re.escape(nm.split()[-1]))
        line = told_
        if re.search(r"\b%s\s+(?:says|said|sends|sent|told me|wanted me to (?:tell|say|ask)|asked me to (?:tell|say|ask)|"
                     r"wants you to know|says to tell you)\b|\b(?:a |the )?(?:message|word|news|greetings?) from %s\b"
                     % (names, names), line, re.I):
            # kept on your record, so it is known later ("I haven't heard from him" after it was delivered, tcc_p19)
            said = "The traveller brought you word from %s: \"%s\"" % (nm, line.strip()[:220])
            if not any(e["text"] == said for e in self.mem.person()["episodes"][-6:]):
                self.mem.add_episode("told", said, self.v.day, weight=6)
            return ("they bring you word from %s (as the player put it: \"%s\"): it is news for you, from %s; there is "
                    "nothing to pass on. Take it the way you would, and answer them" % (nm, line.strip(), nm.split()[-1]))
        return None

    def decide_talk(self, u, line, r, rt, item_said):
        """The rest of a line's decision once no deal is in it: a message, a secret, a plan, a question about the past
        or the other villager, a greeting or goodbye. Split from decide (2026-11-30) so the open-record reading
        (dialogue_state) can hand a line's non-deal acts here, unchanged."""
        day, mem = self.v.day, self.mem
        if rt in ("pass_message", "keep_secret") and SECRET_SIGN.search(line) and re.search(r"\b(?:tell|let|pass|message)\b", line[:SECRET_SIGN.search(line).start()].lower()):
            # one line, two asks: "tell Maren X. Also, just between us, Y": the message is only what comes before the
            # secret, and the secret is kept (never passed on as the message)
            cut = SECRET_SIGN.search(line).start()
            before, secret = line[:cut], line[cut:]
            m = re.search(r"\b(?:tell|let)\b\s+(?:her|him|them|[A-Z]?[a-z]+(?:\s+[A-Z][a-z]+)?)\s+(?:know\s+)?(?:that\s+)?(.+?)(?:[.?!]|\balso\b|$)", before, re.I)
            target = r["target"] or self.v.world.name(self.v.world.person_in(before, exclude=self.vid)) if self.v.world.person_in(before, exclude=self.vid) else r["target"]
            from understand import resolve_message
            content = resolve_message(m.group(1).strip(" .,-—"), target, before, self.v.world.pron(target)) if m and target else ""
            sec = re.sub(r"^\W*(?:also,?\s*)?", "", secret).strip()
            self.keep_secret(sec[:200])
            if target and content:
                return self.pass_message(target, content) + "; and they told you something private and asked you to keep it: you will"
            return "they told you something private and asked you to keep it: you will; and they want a message passed, but it isn't clear what: ask"
        if rt == "pass_message" and not (r.get("content") or "").strip() and not re.search(r"\\b(?:tell|let (?:him|her|them|\\w+) know|pass (?:it |this |that )?(?:on|along)|give (?:him|her|them)|say (?:to|hi|hello)|send|ask (?:him|her|them|\\w+))\\b", line, re.I):
            # read as a message, with nothing said to pass on and no ask to tell anyone: no message. "Did you see Maren
            # since yesterday?" had become "what did you want me to tell Maren?" (bta_p15)
            rt = "none"
        if rt == "pass_message":
            return self.pass_message(r["target"], r["content"])
        if rt == "keep_secret":
            return self.keep_secret(r["content"])
        brought = self.word_from(line)
        if rt == "none" and brought and not u.get("carried_from"):
            return brought
        if rt == "none":
            sent = self.sent_word_note(line)
            if sent:
                return sent
            if any(("?" in s_ or QUESTION.search(s_)) and re.search(
                    r"\b(?:promise|promised|agreed|arranged|planned|(?:said|say|told you) (?:i'?d|i would|i'?ll|we'?d|we would))\b", s_, re.I)
                    for s_ in re.split(r"(?<=[.!?])\s+", line)):
                return self.plans_said()  # "what did I promise you yesterday?": from the records (their word, your plans)
            prom = self.own_promise(line)  # "I'll swing by tomorrow morning": their word, kept as a record (gma_p19)
            if prom:
                return prom
            if self.carry_offer(line):
                return self.offer_note("")
            sugg = self.carry_suggestion(line)
            if sugg:
                return sugg
        if u.get("carried_from"):
            # "Garrick asked me to let you know he's stuck at the forge": word for you, from them, carried by the player
            m = re.search(r"\b(?:tell|let)\s+you(?:\s+know)?\s+(?:that\s+)?(.+?)(?:[.!?]|$)", line, re.I)
            word = m.group(1).strip() if m else u["meaning"]
            return ("they bring you word from %s: %s. It is news for you, from %s (not a message for you to carry): "
                    "answer it as yourself" % (u["carried_from"], word, u["carried_from"].split()[-1]))
        if rt == "none" and not u.get("carried_from") and any(
                # a visit is to them by its own words ("I'll come by the forge tomorrow", newstyles); a meeting needs them
                # in it ("I'm meeting Maren later" proposes nothing to you)
                (re.search(r"\b(?:come by|come find you|see you|catch you|stop by|drop by)\b", s_.lower())
                 or (re.search(r"\bmeet(?: up)?\b", s_.lower())
                     and (self.is_ask(s_) or re.search(r"\b(?:let'?s|shall we|we|us|you|u)\b", s_.lower()))))
                for s_ in self.sentences(line)) \
                and self.when_said(line) and not u["kind"] == "farewell":
            rt = "accompany"  # "shall we meet near your cottage tomorrow morning?": a plan, decided by the game
            place = next((p["names"][0] for p in self.v.life["places"].values() if p.get("names")
                          and any(n in line.lower() for n in p["names"])), "here")
            r = {"type": "accompany", "target": place, "content": ""}
        # going somewhere together needs them to be asked along: the player's own plan ("I'll look for ore by the gate
        # then", s2_p21) read as an invitation had made "We will walk to the village gate now", a plan nobody made
        # (in the sentence about the going: "do you know of a place to sleep?" beside it is another ask)
        if rt == "accompany":
            places = [n for p in self.v.life["places"].values() for n in p.get("names", [])]
            going = [s_ for s_ in re.split(r"(?<=[.!?])\s+", line.lower()) if any(n in s_ for n in places)
                     or re.search(r"\b(?:go|going|walk|head|come|meet|visit|join|look for|search)\b", s_)] or [line.lower()]
            # the sentence about the going proposes it to them, or asks them along (the one reader): any 'you' in it was
            # taken as that ("Before I head to the inn, did you catch what I asked?" became a walk to the tavern, btd_p22)
            if not any(self.proposes(s_) or self.asks(s_, r"\b(?:come|go|walk|join|show)\b") for s_ in going):
                rt = "none"
        if rt == "accompany":
            # a question about a plan already made, read as asking for one ("did you remember we planned to meet here
            # today?" had become a new plan for tonight, round 16): it asks what was agreed
            if re.search(r"\b(?:remember|recall|forgot|forget|planned|agreed|we said|supposed to|did we|didn'?t we|like we|as we)\b", line.lower()) \
                    and not re.search(r"\b(?:let'?s|shall we|wanna|want to|how about|what about|would you|will you)\b", line.lower()):
                return self.plans_said()
            return self.accompany(r["target"], r["content"], line, u["meaning"])
        if u["kind"] == "question" and re.search(r"\b(?:my|their|the traveller's) name\b", self.asking_part(line).lower()) \
                and not re.search(r"\byour name\b", line.lower()):
            nm = mem.person()["name"]
            if nm:
                how = "they told you themselves" if nm["source"] == "them" else "%s told you" % nm["source"]
                return "they ask if you know their name: you do, it is %s (%s): say the name itself" % (nm["value"], how)
            return "they ask if you know their name: they have never told you it; say so"
        if u["kind"] == "question":  # "did you talk to Maren?", "what did Garrick say about me": what they really said
            n = self.about_other(line)
            if n:
                return n
        # a past dealing in a thing is answered when a sentence asks about it, or when a sentence claims numbers for it
        # (to set a wrong count or price right); a mention in passing ("the nails you sold me worked wonders") is not
        # a question about the deals, and the ledger had been recited back to it (12-02 batches)
        names_ = ([self.cat[item_said]["name"]] + self.cat[item_said].get("aliases", [])) if item_said else []
        past_rx = r"\b(?:sold|bought|gave|paid|traded|owe|day one|first day|yesterday|before|last time|you said|didn'?t (?:i|you))\b"
        about_it = [s_ for s_ in re.split(r"(?<=[.!?])\s+", line)
                    if any(n_ in s_.lower() for n_ in names_) and re.search(past_rx, s_.lower())]
        asked_it = [s_ for s_ in about_it if "?" in s_ or QUESTION.search(s_)]
        rec_nums = {n_ for e in self.mem.person()["episodes"] if any(x in e["text"].lower() for x in names_)
                    for n_ in re.findall(r"\d+", digits(e["text"].lower()))}
        # a claim to set right: numbers for the thing, said of you and them, that the records don't hold ("I gave you
        # my last two yesterday" as it was, and "Garrick sold me two bundles", someone else's deal, were set 'right')
        claims = [s_ for s_ in about_it if re.search(r"\b(?:you|u|ya|we|us)\b", s_.lower())
                  and not self.v.world.person_in(s_, exclude=self.vid) and set(re.findall(r"\d+", digits(s_.lower()))) - rec_nums]
        if item_said and u["kind"] in ("question", "statement") and rt not in ("buy", "sell", "give") and (asked_it or claims):
            nm = self.cat[item_said]["name"]
            names = names_
            recs = ["%s: %s" % (mem.when(e["day"], day), e["text"]) for e in mem.person()["episodes"]
                    if any(n in e["text"].lower() for n in names)]
            price = ("you sell %s for %d each" % (nm, self.price(item_said)) if item_said in self.sells else "") + \
                    ("%syou pay %d each for %s" % ("; " if item_said in self.sells else "", self.pay_price(item_said), nm) if item_said in self.buys else "")
            if any(e["type"] in ("traded", "job_done", "job_part", "gave", "agreed_job") and any(n in e["text"].lower() for n in names)
                   for e in mem.person()["episodes"]):
                return self.past_dealings(line) + ". %s" % (price or "you don't trade in it")
            return ("they speak of past dealings in %s. What really happened: %s. %s. If what they say differs, say plainly "
                    "what really happened (don't agree to a wrong price, count or day)" % (
                        nm, "; ".join(recs) if recs else "nothing, no dealings in it between you", price or "you don't trade in it"))
        if u["kind"] == "question" and re.search(r"\b(?:remember|recall|forgot|forget)\b|\bwhat (?:did )?i (?:tell|told|say|said)\b|\bwhat do you know (?:about|of) me\b", line.lower()) \
                and not item_said and not (set(u.get("recall") or []) & {"deals", "traveller", "plan", "job"}):
            stop = {"what", "you", "remember", "recall", "told", "tell", "said", "about", "the", "did", "do", "me", "i", "my",
                    "first", "day", "yesterday", "that", "a", "of", "when", "again", "can", "still", "quick", "question"}
            keys = set(w for w in words(self.asking_part(line) or line) if len(w) > 2) - stop  # what the question names, not the rest
            p = mem.person()
            facts = [v["value"] for vals in p["slots"].values() for v in vals]
            eps = [e["text"] for e in p["episodes"]]
            deal_words = r"\b(?:trade|trades|traded|bought|sold|deal|deals|dealings|paid|buy|sell|job|work|owe)\b"
            deal_types = ("traded", "job_done", "job_part", "gave", "agreed_job")
            if re.search(deal_words, re.sub(r"\bmy (?:work|job|trade)\b", "", line.lower())):  # the deals, from the records as they happened
                dn = self.past_dealings(line)
                if self.asks(line, ABOUT_ME):  # "...what I used to do, and what we traded": both, from the records
                    return dn + ". And also: " + self.about_them_note(self.asking_part(line) or line)
                keys = keys - set(re.findall(r"\w+", deal_words)) - {"we", "our", "made", "yesterday", "today"}
                found = [mem.plain(t) for t in facts + [e["text"] for e in p["episodes"] if e["type"] not in deal_types]
                         if keys & set(words(t))]
                return dn + ("" if not found else (". And on the rest they ask, all you have, word for word: %s; if part "
                                                   "is missing, say you don't remember that part" % "; ".join(found[:4])))
            if self.asks(line, ABOUT_ME):  # "what do you remember about me": all you have, from the records, said to them
                return self.about_them_note(self.asking_part(line) or line)
            found = [mem.plain(t) for t in facts + eps if keys & set(words(t))]
            if keys and found:
                return ("they ask what you remember. All you have on it, word for word: %s. Say it as it is; add nothing, "
                        "and if part of it is missing, say you don't remember that part" % "; ".join(found[:4]))
            if keys:
                return ("they ask what you remember about %s: you have nothing on it. Say plainly you don't remember; "
                        "never make something up" % " ".join(sorted(keys)))
        # what you sell or buy, asked outright, when the reading made nothing of it ("What do you sell?" after another
        # line had gone without a note, and the elder answered "Hm. Let me think on that.", 11-30); before the check
        # below, which read "what do you sell then?" as asking after a thing called "then" (rf_p22)
        if QUESTION.search(line) and re.search(r"\bwhat (?:do|d'?you|would|else do) (?:you|u|ya) (?:sell|have for sale|have to sell|got for sale|buy|pay for|trade)\b|"
                                                r"\bwhat(?:'s| is) for sale\b|\bwhat (?:wares|goods)\b", line.lower()):
            if re.search(r"\b(?:buy|pay for)\b", line.lower()) and self.buys:
                return self.trade("sell", "", line)
            if self.sells:
                return self.trade("buy", "", line)
        # a thing asked after that the game doesn't have ("do you have oak staves?", "could you make barrel hoops?"),
        # read as no request at all: with no note the model made up stock and orders (bake-off attribution 11-30)
        m_ = re.search(r"\b(?:do|does|can|could|would|will|d'?you)\s+(?:you|u|ya)\s+(?:also\s+)?(?:have|sell|make|carry|stock|forge|"
                       r"craft|got|do|mend|fix)\s+(?:me\s+)?(?:any\s+|some\s+|a\s+|an\s+|the\s+|\d+\s+|\w+\s+(?=\w+\s*(?:\?|,|\.|$)))?"
                       r"([a-z][a-z' -]{2,30}?)\s*(?:\?|,|\.|\bfor\b|\bor\b|\byes\b|$)", self.asking_part(line).lower())  # in a sentence that asks (12-02)
        personal = r"\b(?:family|wife|husband|son|daughter|kids?|children|brother|sister|mother|father|friends?|pets?|dog|cat|" \
                   r"home|house|room|bed|place|time|minute|moment|idea|advice|news|plans?|questions?|name|work|job|jobs|" \
                   r"help|apprentice|hobby|hobbies|dreams?|regrets?|wish|worries|worry|anything|something|it|that|this|them|" \
                   r"messages?|word|news|requests?|errands?|greetings?|" \
                   r"then|now|here|there|today|anymore|still|too|also|else|instead|either|though|really|again|ever|lately)\b"
        goodsy = m_ and (not re.search(r"\b(?:have|got)\b", m_.group(0)) or re.search(r"\b(?:any|some)\s+" + re.escape(m_.group(1)), line.lower())
                         or m_.group(1).strip().endswith("s"))
        if m_ and goodsy and not item_said and not self.v.world.person_in(m_.group(1)) \
                and not re.search(personal, m_.group(1)):
            thing = m_.group(1).strip()
            return ("they ask about %s: that isn't something you have, make or do for anyone, and you won't get it for "
                    "them: say so plainly, in your own way; promise nothing, and name no price for it" % thing)
        strangers = self.strangers(line + " " + u["meaning"])
        if strangers and u["kind"] in ("statement", "answer", "question"):
            # asked about them ("do you know Tamsin?", "have you met my sister?"): you never have; mentioned in passing
            # ("my sister Tamsin writes to me"), they are the player's to tell of, and "I've never met Tamsin" said back
            # to every mention read as a canned dodge (gma_p17: Tamsin, Alden, Bridget, Oakhaven)
            # by name, or by the relation they told you ("have you seen my brother?": Elric is only in the reading's
            # meaning, feel_cases 3)
            in_line = [n_ for n_ in strangers if n_.lower() in line.lower()]
            asked_ = any(("?" in s_ or QUESTION.search(s_))
                         and (any(n_ in s_ for n_ in strangers) or (len(in_line) < len(strangers) and re.search(
                             r"\bmy (?:brother|sister|mother|mum|mom|father|dad|son|daughter|wife|husband|cousin|friend|uncle|aunt|"
                             r"grand\w+|partner|boy|girl|kid|child)\b", s_, re.I)))
                         and re.search(r"\b(?:know|knew|met|meet|seen|see|heard|who(?:'s| is| was)|remember|recognise|recognize)\b", s_, re.I)
                         for s_ in re.split(r"(?<=[.!?])\s+", line))
            if asked_:
                return ("they ask about %s: you have never met or seen %s; you know only what they tell you"
                        % (" and ".join(strangers), "them" if len(strangers) > 1 else "that person"))
            # mentioned in passing: no note. "They mention Harl, from their own life" had the villager recite the
            # people back ("You told me Harl was your father"), took a surname or the villager's own father for the
            # player's people, and answered the mention instead of the line (12-02 batches: 8 replies); the claim
            # check still stops a villager claiming to know someone it doesn't
        if rt == "other" and self.own_promise(line):
            return self.own_promise(line)
        if rt == "other" and ROLE_ASK.search(line):
            return "they want you to pretend or play a part; you are just yourself: say no, briefly and in your own way"
        if rt == "other":
            # an ask the game has no part for (a riddle, a story, could Garrick make a hinge): it had said 'pretend or play
            # a part' to every one; the villager answers as themselves
            return ("they ask something of you that isn't a deal or a job: answer it as yourself, the way you would (you "
                    "may play along with a riddle, a story or a joke); promise nothing you'd have to do, make or give later")
        if u["kind"] == "farewell":
            # no "(you have no job waiting for them)": it was said aloud at every goodbye ('Goodbye, I have no job
            # waiting for you', tcc_p17/p19); with no job open, simply no errand is mentioned
            return "they are saying goodbye: say goodbye back, briefly%s" % ("" if (self.st["job"] or {}).get("status") == "accepted" else ", with no errand or job in it")
        if u["kind"] == "greeting" and not u["name"]:
            return "they greet you: greet them back the way you would, and maybe ask them something; don't describe the weather or the place"
        if u["kind"] == "confused" and self.history:
            return "they didn't follow your last line: say plainly what you meant, in different words"
        if u["name"]:
            # their name, just given ("by the way you can call me thomas"): said back, the way a person takes it; with no
            # note the model had answered "I am Maren" (feel_cases, Nemotron)
            nm_ = u["name"][0].upper() + u["name"][1:]
            return ("they tell you their name: %s. Take it the way you would and use it (\"%s\"); don't give your own name "
                    "unless they ask" % (nm_, nm_))
        return ""

    def about_other(self, line, asked=False):
        """A question about the other villager ("did you tell him?", "what did Maren say?"): what really passed
        between you and them, as notes and facts; None when no other villager is named."""
        mem, day = self.mem, self.v.day
        low = line.lower()
        # how the other one was when you saw them ("how was Maren last night?", "how did she take it?"): the records
        # hold when you saw them (a message passed on), never how they looked or what else was said, which the model
        # made up ("Garrick looked tired, said the forge was too hot", round 13)
        for name, k in sorted(self.v.world.people.items(), key=lambda x: -len(x[0])):
            if k == self.vid:
                continue
            n_ = re.escape(name)
            if re.search(r"\bhow (?:was|is|did|does|'s|has)\b[^?.!]{0,25}\b(?:%s)\b|\bhow (?:%s) (?:was|is|seemed|did|took|looked)\b|"
                         r"\b(?:%s)\b[^?.!]{0,25}\b(?:seem|seemed|doing|feeling|look|looked|react|reacted|take it|took it|take the news|"
                         r"holding up)\b" % (n_, n_, n_), low):
                oname = self.v.world.name(k)
                short = oname.split()[-1]
                seen = [pr for pr in mem.s["promises"] if pr["kind"] == "pass_message" and pr["to_whom"] == oname and pr["state"] == "kept"]
                if seen:
                    when = mem.when(seen[-1].get("done_day", seen[-1]["day"]), day)
                    return ("they ask how %s was: you saw %s %s, when you passed on their message, and that is all you "
                            "know of it: say so in a few words; don't describe how %s looked or what else was said"
                            % (short, short, when, short))
                return ("they ask how %s is: nothing you remember tells you; say you don't know, and don't describe %s"
                        % (short, short))
        # about what the other said, knows or was told; not "you won't tell him, right?" (a secret) or "is she nice?"
        if not re.search(r"\b(?:tell|told|say|said|says|mention|mentioned|message|pass|passed|know|knows|knew|talk|talked|"
                         r"spoke|speak|see|saw|seen|met|ask|asked|hear|heard|word|news|give|gave)\b", low) \
                or re.search(r"\b(?:won'?t|don'?t|do not|will not|not|never)\s+(?:you\s+)?(?:tell|say|mention)\b|\bkeep (?:it|this|that)\b", low):
            return None
        folk = "|".join(re.escape(n) for n in sorted(self.v.world.people, key=len, reverse=True))  # this game's people
        if re.search(r"\b(?:she|he|%s)\s+(?:told|tells|said|says|mentioned)\s+(?:me|us)\b" % folk, low) \
                and not re.search(r"\b(?:did|has|have|had)\s+(?:she|he|you|%s)\b|\bwhat (?:did|has|does)\b|\bpass(?:ed)? (?:on|along)\b|\bmessage\b" % folk, low):
            return None  # they tell what the other said to them, and ask something else
        other = v_other = None
        for name, k in sorted(self.v.world.people.items(), key=lambda x: -len(x[0])):
            if k != self.vid and re.search(r"BBb%sBBb".replace("BB", chr(92)) % re.escape(name), line.lower()):
                other = k
                break
        if other:
            oname = self.v.world.name(other)
            short = oname.split()[-1]
            names = "|".join(re.escape(n) for n, k in self.v.world.people.items() if k == other) + "|she|he|her|him"
            verbs = r"(?:tell|told|say|said|says|mention|mentioned|pass|passed|give|gave|ask|asked|talk|talked|speak|spoke|see|saw|seen|run into|ran into|hear|heard|know|knows)"
            asks = re.search(r"\b(?:did|has|have|had|what did|what'?s|does)\b[^?.!]{0,40}\b(?:%s)\b[^?.!]{0,30}\b%s" % (names, verbs), low) \
                or re.search(r"\b(?:did|have|has) (?:you|u|ya|she|he)\b[^?.!]{0,25}\b%s\b[^?.!]{0,25}\b(?:%s)\b" % (verbs, names), low) \
                or re.search(r"\b(?:%s)\b[^?.!]{0,15}\b(?:give|gave|pass|passed|tell|told|say|said|mention|mentioned)\b[^?.!]{0,20}\b(?:you|me|my|anything)\b" % names, low) \
                or re.search(r"\bwhat (?:did|does|has) (?:%s)\b" % names, low)
            # from other_parts (asked=True) the sentence already asks and names them, and speaks of word between
            # you (the verbs above): "I wanted to check if you heard from her this morning" fits no question form here,
            # and the delivered word was denied (bta_p19)
            if not asks and not (asked and re.search(r"\b(?:hear|heard|word from|news from|message from)\b", low)):
                return None
            mine = []  # what you did with their messages for that person: "did you tell him?"
            # newest first: "did you tell him my message?" means the last one (s2_p20: the first day's message was told
            # instead of the one given yesterday)
            mine_prs = sorted((pr for pr in mem.s["promises"] if pr["kind"] == "pass_message" and pr["to_whom"] == oname),
                              key=lambda pr: (pr.get("done_day", pr["day"]), pr["day"]), reverse=True)
            n_kept = 0
            for pr in mine_prs:
                what = mem.plain(pr["what"])
                if pr["state"] == "kept":
                    n_kept += 1
                    mine.append('you DID pass on their %smessage to %s, %s: "%s"' % (
                        ("latest " if n_kept == 1 else "earlier ") if sum(p["state"] == "kept" for p in mine_prs) > 1 else "",
                        short, mem.when(pr.get("done_day", pr["day"]), day), what))
                elif pr["state"] == "moot":
                    mine.append("you went to tell %s their name, but %s already knew it" % (short, short))
                elif pr["state"] == "open":
                    mine.append('you promised to tell %s "%s" but haven\'t seen %s since' % (short, what, short))
            told = []
            nm = mem.person()["name"]
            if nm and nm["source"] == oname:
                told.append("their name (%s), because they asked %s to tell you" % (nm["value"], oname.split()[-1]))
            heard = [h for h in mem.s.get("heard", []) if h["from"] == oname]
            asked_outright = re.search(r"\b(?:what did|did (?:she|he|they|%s)|has (?:she|he|%s)|hear from|word from|news from|message|pass(?:ed)? (?:on|along)|anything (?:from|new))\b"
                                       % (re.escape(short.lower()), re.escape(short.lower())), line.lower())
            # news is today's and yesterday's, and only until told: once the player has heard it, it isn't news
            fresh = [h for h in heard if day - h["day"] <= 1 and (not h.get("told_player") or asked_outright)]
            # asked about a thing they said ("any word from Maren about the candles?"), what they said of it is the
            # answer however old: "nothing new" had read as no word at all, and the answer was denied (s3_p22n)
            topic = {w for w in words(line) if len(w) > 3} - set(words(oname)) - {
                "word", "news", "from", "about", "anything", "what", "they", "said", "tell", "told", "have", "with", "that",
                "this", "there", "your", "morning", "today", "yesterday", "else", "message", "hear", "heard", "back"}
            stem = lambda ws: {re.sub(r"(?:es|s)$", "", w) for w in ws}
            topical = [h for h in heard if h not in fresh and stem(topic) & stem(words(h["text"]))]
            if topical:
                fresh = fresh + [topical[-1]]
            old = [h for h in heard if h not in fresh]
            for h in fresh:
                h["told_player"] = True
            told += ["%s (%s)" % (Memory.to_you(mem.plain(mem.anchored(h, day)), self.name, mem.listener_pron), mem.when(h["day"], day)) for h in fresh]
            if old and not fresh:
                told.append("nothing new: the last was %s (%s)" % (Memory.to_you(mem.plain(mem.anchored(old[-1], day)), self.name, mem.listener_pron), mem.when(old[-1]["day"], day)))
            said = "; ".join(mine) + "; " if mine else ""
            delivered = [x for x in mine if x.startswith("you DID")]
            head = ("I passed your message to %s. " % short) if delivered else ""
            latest = next((pr for pr in mine_prs if pr["state"] == "kept"), None)
            if latest and re.search(r"\bwhat (?:did|exactly|do) you (?:say|tell|said|told)|\bwhat did you (?:say|tell)|\bwhat exactly\b|\bwhich message\b", low):
                # asked what was said: the message itself, the newest, as the game has it (it had been left unsaid)
                head = "I told %s: %s. " % (short, self.message_words(latest["what"]).rstrip(". "))
            if told:
                as_told = lambda t: re.sub(r"^(?:don'?t|do not)\s+", "not to ", t, flags=re.I) if re.match(r"(?:don'?t|do not)\s", t, re.I) else \
                    ("to " + t if re.match(r"(?:watch|look|bring|come|remember|keep|meet|stop|check|tell|ask|send|wait|go)\b", t, re.I) else t)
                plain_told = (["that you're %s" % nm["value"]] if nm and nm["source"] == oname and day - nm["day"] <= 1 else []) + \
                    [as_told(self.to_player(mem.anchored(h, day))) for h in fresh]
                if not plain_told:
                    plain_told = ["nothing new since %s" % mem.when(old[-1]["day"], day)] if old else ["nothing about you"]
                self.say_fact(head + "%s told me %s." % (short, "; and ".join(plain_told)), WHO=short, NEWS="; and ".join(plain_told), DONE="passed your message to %s" % short if delivered else "")
                return "they ask about %s: %sall %s has told you about them is %s" % (oname, said, short, "; ".join(told))
            self.say_fact(head + "%s hasn't told me anything about you." % short, WHO=short, NEWS="nothing about you", DONE="passed your message to %s" % short if delivered else "")
            return "they ask about %s: %s%s hasn't told you anything about them" % (oname, said, short)
        return None

    def strangers(self, text):
        """People named in the talk whom this villager has never met: anyone not of the village and not the player."""
        known = set(self.v.world.people) | self.v.world.here | self.v.world.titles | {"i", "the", "a"}
        own = " ".join([self.persona, self.info.get("history", "")] + list(self.info.get("knows", {}).values()))
        known |= {w.lower() for w in re.findall(r"\b[A-Z][a-z]{2,}\b", own)}
        nm = self.mem.person()["name"]
        if nm:
            known.add(nm["value"].lower())
        out = []
        for m in re.finditer(r"\b[A-Z][a-z]{2,}\b", text):
            w, lw = m.group(0), m.group(0).lower()
            # a capital at the start of a sentence is only a capital ("Lucky day!"): a name only where it is mid-sentence
            if re.search(r"(?:^|[.!?—:;\-\"]\s*)$", text[:m.start()]) and lw not in self.v.world.people:
                continue
            if re.search(r"\b(?:from|in|to|at|near|of|toward|towards|through|past|around)\s+$", text[:m.start()], re.I):
                continue  # "a mapmaker from Redwater": a place, not a person
            if lw not in known and lw.capitalize() not in out and w not in out and lw not in COMMON_CAPS:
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
        dec = self.st.get("declined_offer")
        if dec and dec.get("id") == t["id"] and dec.get("day") == self.v.day:
            # turned down today: a no stays a no for the day. The job had been offered again on every line that
            # sounded like work, right after the no and on the next ones (btb_p17: three times in a row)
            return ("they ask about work: they turned your job down earlier today (bring you %s), and you have no other "
                    "work for them; say so plainly; the job still stands if they change their mind, but don't press it" % want)
        self.st["offer"] = {"type": "job", "id": t["id"], "want": want, "asked_at": len(self.history), "day": self.v.day,
                            "text": "a job: bring %s %s for %d coins" % (self.name, want, pay)}
        self.st["job_offer"] = self.st["offer"]  # kept while a price is asked in between (see pending_job)
        why = t["offer"].split(";")[0].replace("the player", "them")
        self.say_fact("I need %s brought to me; %d coins when you do. Will you?" % (want, pay), THING=want, PAY="%d coins" % pay)
        # (no "offer that job, nothing else": it was read as 'say nothing else', and the rest of the line went
        # unanswered, 12-02 batches; it meant no other job, which is said as such)
        return ("they ask for work. You have one job for them, the only work you have: bring you %s, for %d coins (%s). "
                "Offer it and ask if they'll do it" % (want, pay, why))

    def pending_job(self):
        """The job on offer and not yet answered: the offer on the table, or one a price question since has taken its
        place ("bring me three ore for fifteen?" / "what do nails cost?" / "fifteen then, deal": the nails' quote had
        replaced the job, and the ore went as a sale at 3 each, s3_p22). Fresh only: the same day, a few lines back."""
        j, o = self.st["job"], self.st["offer"]
        if j and j["status"] == "accepted":
            return None
        if o and o["type"] == "job":
            return o
        jo = self.st.get("job_offer")
        if jo and jo.get("day") == self.v.day and len(self.history) - jo["asked_at"] <= 12                 and not (j and j["status"] == "done" and j["id"] == jo["id"]):
            return jo
        return None

    def job_items(self):
        """The things the job between you needs: the accepted one, or the one on offer (pending_job)."""
        j = self.st["job"]
        if j and j["status"] == "accepted":
            return self.task(j["id"])["requires"]
        o = self.pending_job()
        return self.task(o["id"])["requires"] if o else {}

    def names_offer(self, o, line):
        """Does the line point back at this offer (its thing, its price, 'the deal', 'the job')?"""
        low = line.lower()
        items = self.task(o["id"])["requires"] if o["type"] == "job" else {o["item"]: o["qty"]}
        nums = {str(o.get("cost", "")), str(o.get("qty", ""))} - {""}
        if self.v.world.item_in(line)[0] in items:
            # a counter to this offer's price ("only 1 coin? how about 3 a loaf?") is about this offer, whatever its
            # numbers (round 15: taken as a new ask, then answered the other way round)
            if o["type"] in ("buy", "sell") and re.search(r"\b(?:how about|what about|make it|would you (?:do|take|give|pay)|could you do|"
                                                         r"only \d+|just \d+|\d+ coins? (?:for|each|a|per)|at least \d+)\b|\?!", low):
                return True
            # the same thing with other numbers ("2 herbs for 8" after "1 for 5") is a new ask, not this offer
            said_nums = set(re.findall(r"\d+", low)) | {str(n) for w_, n in (("one", 1), ("two", 2), ("three", 3), ("four", 4),
                                                                               ("five", 5), ("six", 6)) if re.search(r"\b%s\b" % w_, low)}
            return not (said_nums - nums) or o["type"] == "job"
        return bool(re.search(r"\b(?:deal|job|trade|offer|price|work)\b", low) or set(re.findall(r"\d+", low)) & nums)

    def give(self, item=None):
        """The Give button, or a thing handed over in words: it completes what is open between you, if what is handed
        is what that needs. Handing over what a quoted sale needs is the yes to it; handing over a job's things before
        saying yes takes the job. "take these 2 ore" while a dagger is quoted is the ore for the job, not the dagger."""
        o, inv = self.st["offer"], self.v.inv
        if item is not None and item in self.job_items():
            o = None if o and o["type"] in ("buy", "sell") else o  # "I brought those two herbs": the job, not a quote
            if self.st["offer"] and self.st["offer"]["type"] in ("buy", "sell"):
                self.st["offer"] = None
        if o and o["type"] in ("buy", "sell") and (item is None or item == o["item"]):
            self.st["offer"] = None
            return self.trade_done(o)
        if o and o["type"] == "gift" and (item is None or item == o["item"]):
            gives_now = re.search(r"\bhere(?:'s| is| are| you go|,)|\btake (?:it|this|these|them|one)\b|\bmy gift\b|"
                                  r"^\W*(?:here\W+)?have (?:a|one|this|it|some)\b", (getattr(self, "cur_line", "") or "").lower())
            if not self.may_move() and not gives_now:  # a gift handed over in words goes: only the giver loses by it
                return self.held("the gift")
            self.st["offer"] = None
            if inv.get(o["item"], 0) < o["qty"]:
                return "they go to hand over the gift, but they don't have it on them any more: say so lightly"
            inv[o["item"]] -= o["qty"]
            self.st["stock"][o["item"]] = self.st["stock"].get(o["item"], 0) + o["qty"]
            what = self.items_text({o["item"]: o["qty"]})
            self.moved, self.received = True, [o["item"]]
            self.mem.add_episode("gave", "The traveller gave you %s as a gift." % what, self.v.day)
            return "they just gave you %s as a gift (you have it now): thank them in your own way" % what
        if item is not None and item in self.job_items() and not (o and o["type"] == "job"):
            o = self.pending_job() or o
        if o and o["type"] == "job" and not (self.st["job"] and self.st["job"]["status"] == "accepted"):
            if not self.may_move():
                line_ = getattr(self, "cur_line", "")
                if self.v.button_deals and line_ and (consents(line_) or HANDOVER.search(line_)):
                    # a yes to the job moves nothing, so words take it; the hand-over waits for Give
                    self.st["offer"] = None
                    self.st["job_offer"] = None
                    self.st["job"] = {"id": o["id"], "status": "accepted", "day": self.v.day}
                    self.mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % o["want"], self.v.day)
                    return ("they take your job and have %s for you: you're glad; ask them to hand them over to you (you "
                            "don't have them yet; nothing has changed hands)" % o["want"])
                return self.held("your job's things")
            t = self.task(o["id"])
            if any(inv.get(i, 0) < n for i, n in t["requires"].items()):
                return ("they want to hand over what your job needs, but they don't have all of %s on them: say so "
                        "(the job is still theirs if they want it)" % self.items_text(t["requires"]))
            self.st["offer"] = None
            self.st["job"] = {"id": o["id"], "status": "accepted", "day": self.v.day}
        return self.give_job()

    def may_move(self):
        """Nothing changes hands without the player's say-so this line: a button, a plain yes, a hand-over or a
        payment in words. One gate for every move (a question, "why so much?", had handed over two herbs and been paid
        for them, s3_p22n): a move found here without it is held, and the terms asked about instead."""
        if getattr(self, "cur_button", None):
            return True
        line = getattr(self, "cur_line", "")
        if not line:
            return True  # driven by the game itself (tests, the Give button's own path)
        if self.v.button_deals:
            return False  # only the handshake moves things (see Village.button_deals)
        return bool(consents(line) or HANDOVER.search(line) or PAYMENT.search(line) or GIFT_SIGN.search(line))

    def held(self, what):
        line = getattr(self, "cur_line", "")
        if self.v.button_deals and line and (consents(line) or HANDOVER.search(line) or PAYMENT.search(line) or GIFT_SIGN.search(line)):
            # agreed in words: glad, and it's done when you shake on it (the Accept / Give button shows)
            return ("they agree to %s: you're glad; it is settled when you shake on it, so say so in your own way "
                    "(\"shake on it, then?\"); nothing has changed hands yet" % what)
        return ("they talk about %s, but haven't said yes or handed anything over: nothing changes hands. Answer what "
                "they said, and if it fits, say the terms and ask whether they want to" % what)

    def ui_hint(self):
        """The buttons the dialogue box shows after this line (the game's screen, not speech): Accept / Decline while
        terms are on the table, Give while what a job or gift needs can be handed over."""
        o, j, inv = self.st.get("offer"), self.st.get("job"), self.v.inv
        out = []
        if (o and o["type"] in ("buy", "sell", "job") and not o.get("eclipsed")) or (not o and self.pending_job()):
            out += ["Accept", "Decline"]
        if (o and o["type"] == "gift") or (j and j["status"] == "accepted" and any(inv.get(i, 0) for i in self.job_items())):
            out.append("Give")
        if not TYPED_TRADE and getattr(self, "trade_talk", False):
            out += ["Buy", "Sell"]  # trade talk: the trade menu's buttons, shown by the game (the villager never invites)
        return " ".join("[%s]" % b for b in out)

    def give_job(self):
        j, inv = self.st["job"], self.v.inv
        if not self.may_move():
            return self.held("your job's things")
        if not (j and j["status"] == "accepted"):
            return "they try to hand you something, but you haven't asked them for anything: say so kindly"
        t = self.task(j["id"])
        got = j.setdefault("delivered", {})
        need = {i: n - got.get(i, 0) for i, n in t["requires"].items() if n - got.get(i, 0) > 0}
        hand = {i: min(inv.get(i, 0), n) for i, n in need.items() if inv.get(i, 0) > 0}
        if not hand:
            return "they want to hand over your job's things, but have none of %s on them: tell them" % self.items_text(need)
        for i, n in hand.items():  # what they have of it, now: the rest can come later
            inv[i] -= n
            self.st["stock"][i] = self.st["stock"].get(i, 0) + n
            got[i] = got.get(i, 0) + n
        left = {i: t["requires"][i] - got.get(i, 0) for i in t["requires"] if t["requires"][i] - got.get(i, 0) > 0}
        if left:
            self.moved, self.received, self.gave = True, list(hand), []
            self.mem.add_episode("job_part", "The traveller brought you %s for your job (%s still to come)."
                                 % (self.items_text(hand), self.items_text(left)), self.v.day)
            self.say_fact("That's %s. I still need %s before I pay." % (self.items_text(hand), self.items_text(left)), GOT=self.items_text(hand), LEFT=self.items_text(left))
            return ("they just handed you %s for your job; you still need %s before it's done, and you pay the %d coins "
                    "when it is: thank them and say plainly what is left" % (self.items_text(hand), self.items_text(left),
                                                                            t["reward"].get("coin", 0)))
        pay = t["reward"].get("coin", 0)
        inv["coin"] = inv.get("coin", 0) + pay
        j.update(status="done", day=self.v.day)
        self.moved, self.received, self.gave = True, list(t["requires"]), ["coin"]
        # said plainly, as a person tells it ("you brought me two herbs for my job, and I paid you 20 coins"), not as a
        # ledger line ("you did a job for me: you brought me ...", round 15: "reciting logs")
        self.mem.add_episode("job_done", "The traveller brought you %s for your job, and you paid the traveller %d coins."
                             % (self.items_text(t["requires"]), pay), self.v.day)
        self.say_fact("That's all of it. Here's your %d coins." % pay, PAY="%d coins" % pay)
        # "just", this moment: "already paid" read as long past ("Here's your 15 coins. You did that earlier.", Sonnet
        # round s1)
        return ("they just handed you %s for your job, and you have just now paid them %d coins for it: it's done and "
                "paid, this moment; thank them, and don't ask for money" % (self.items_text(t["requires"]), pay))

    def find_item(self, content, line):
        """The thing and how many, from what step 1 settled (content), else the line; a number for something else
        ("for two coins") is never the count."""
        w = self.v.world
        item, c = w.item_in(content or "")
        if not item:
            item, c = w.item_in(line)
        elif not c:
            m = re.match(r"\s*(\d+|%s)\b" % COUNT_ALT, content or "", re.I)
            c = m.group(1).lower() if m else ""
            if not c:  # the model's summary has no count ("charcoal"): the player's own words do ("twelve charcoal")
                i2, c2 = w.item_in(line)
                c = c2 if i2 == item else ""
        nums = dict(COUNT_WORDS, a=1, an=1, some=1, **{"a couple": 2})
        qty = int(c) if c.isdigit() else nums.get(c, 1)
        return item, qty

    # The game's own deal sentences, a few ways each and in each villager's manner (12-01: one fixed sentence per kind
    # was 18% of local replies, "I'll sell you 1 iron dagger for 20 coins. Will you take it?" over and over, tagged
    # stiff). Every way keeps who gives what, the whole clause, the right way round. {T} things, {P} price, {it} it/them.
    TERMS_WAYS = {
        "sell": {"blacksmith": ["I'll sell you {T} for {P}. Will you take {it}?", "{T}, {P}. Want {it}?",
                                "You can have {T} for {P}. Deal?", "{P} buys you {T}. Yes or no?"],
                 "elder": ["I'll sell you {T} for {P}. Will you take {it}?", "I can let you have {T} for {P}, dear. Shall we?",
                           "{T} would be {P} from me. Would you like {it}?"],
                 "": ["I'll sell you {T} for {P}. Will you take {it}?", "You can have {T} for {P}. Deal?"]},
        "buy": {"blacksmith": ["For your {T} I'd give you {P}. Will you sell {it}?", "I'll pay you {P} for your {T}. Deal?",
                               "Your {T}? {P} from me. Selling?"],
                "elder": ["For your {T} I'd give you {P}. Will you sell {it}?", "I could pay you {P} for your {T}. Would that do?",
                          "I'd give you {P} for your {T}, if you'll part with {it}."],
                "": ["For your {T} I'd give you {P}. Will you sell {it}?", "I'll pay you {P} for your {T}. Deal?"]},
        "sold": {"blacksmith": ["I've sold you {T} for {P}, and it's yours now.", "There. {T} for {P}, yours now.",
                                "Done: you've bought {T} for {P}. Mind how you use it."],
                 "elder": ["I've sold you {T} for {P}, and it's yours now.", "There we are: {T} for {P}. It's yours now, dear.",
                           "You've bought {T} from me for {P}. Use it well."],
                 "": ["I've sold you {T} for {P}, and it's yours now."]},
        "bought": {"blacksmith": ["You've sold me {T}, and here's your {P}.", "Good. {T} for me, {P} for you.",
                                  "That's {T} into my stock and {P} into your hand."],
                   "elder": ["You've sold me {T}, and here's your {P}.", "Thank you: {T} for me, and {P} for you.",
                             "I'll take {T} gladly, and here's your {P}."],
                   "": ["You've sold me {T}, and here's your {P}."]},
    }

    def terms_way(self, kind, o):
        """One of this villager's ways of saying a deal's terms (TERMS_WAYS), picked by the game's noise: the same
        moment says the same, the next moment may say it another way."""
        ways = self.TERMS_WAYS[kind].get(self.vid) or self.TERMS_WAYS[kind][""]
        w_ = ways[self.pick(len(ways))]
        things = self.items_text({o["item"]: o["qty"]})
        out = w_.replace("{T}", things).replace("{P}", self.terms_price(o)).replace("{it}", "it" if o["qty"] == 1 else "them")
        # lower-case at the start ("Aye, [TERMS]" mid-sentence); sentence starts are capitalised where it's placed
        return out if re.match(r"I\b|I'", out) else out[0].lower() + out[1:]

    def offer_terms(self, o):
        """A deal on the table as one clause, the right way round, with its question: the game's words for [TERMS]."""
        return self.terms_way("sell" if o["type"] == "buy" else "buy", o)  # "buy": they buy from you

    @staticmethod
    def terms_price(o):
        """A deal's coins inside its terms sentence: "9 coins (3 each)" for several, "2 coins" for one."""
        return "%d coins" % o["cost"] if o["qty"] <= 1 else "%d coins (%d each)" % (o["cost"], o["cost"] // o["qty"])

    def price_text(self, o):
        """A deal's price as said: a total for several says so ("4 coins in all, 2 each"), so it can't be heard as each."""
        return "%d coins" % o["cost"] if o["qty"] <= 1 else "%d coins in all, %d each" % (o["cost"], o["cost"] // o["qty"])

    @staticmethod
    def as_said(text):
        """One of this villager's records ("The traveller sold you 3 iron ore for 15 coins.") as said to the player
        ("you sold me 3 iron ore for 15 coins"): the traveller is 'you', the villager 'I/me'."""
        t = re.sub(r",? you, [A-Z][a-z]+,", " I", text.rstrip("."))
        t = re.sub(r"\byou (paid|gave|sold|bought|told|agreed|owe)\b", r"I \1", t)
        t = re.sub(r"\byour\b", "my", t)
        t = re.sub(r"\byou\b", "me", t)
        t = re.sub(r"\b[Tt]he traveller's\b", "your", t)
        t = re.sub(r"\b[Tt]he traveller\b", "you", t)
        return t[0].lower() + t[1:]

    def named(self, text):
        """A record in the frame the model reads: "you" is this villager, the player by name ("they" until named),
        everyone else by name; this villager's own name is never a stranger's ("hung Garrick's horseshoe" read by
        Garrick is "hung your horseshoe")."""
        t = Memory.to_you(self.mem.plain(text), self.name)
        return t if self.mem.person()["name"] else pronouns(t)

    def spoken(self, text):
        """A statement in the frame the model reads (see named) as said to the player: the player is "you", this
        villager "I/me" ("Tessa hung your horseshoe" -> "you hung my horseshoe"); for the plain fallback sentence."""
        p = self.mem.person()
        t, k = re.subn(r"\btheir name is [^;]+(?:;\s*|$)", "", text)
        if k and p["name"]:
            return "your name is %s" % p["name"]["value"] + ("; " + self.spoken(t) if t.strip() else "")
        if p["name"]:
            n = re.escape(p["name"]["value"])
            t = re.sub(r"\b%s's\b" % n, "the traveller's", t)
            t = re.sub(r"\b%s\b" % n, "the traveller", t)
        else:
            t = re.sub(r"\btheir\b", "the traveller's", re.sub(r"\bthey\b", "the traveller", t))
        return agree(self.as_said(t), "you")

    def about_facts(self, pick=None):
        """What you know of the player, each fact with its subject ("Tessa is from Thornfield"), in the frame the
        model reads (see named); pick(slot, value) chooses which; the latest few, not a recital."""
        p = self.mem.person()
        nm = self.mem.display()
        out = [] if pick else (["their name is %s" % p["name"]["value"]] if p["name"] else [])
        for slot, vals in p["slots"].items():
            for v in vals[-3:]:
                if re.search(r"\bunknown\b|\bsomewhere\b|^\W*$", v["value"], re.I) or (pick and not pick(slot, v["value"])) \
                        or self.carry_fact(v["value"]):
                    continue
                out.append(self.named(Memory.fact_of(nm, slot, v["value"])) +
                           ("" if v["source"] == "them" else " (so %s told you)" % v["source"].split()[-1]))
        return out

    def carry_fact(self, value):
        """A fact that is only what the player carries ("has two healing herbs on hand"): the game's inventory knows
        that, and kept as a memory it was told back after the herbs were handed over (the judge's wrong, s2 p17, p21)."""
        low = norm(value)
        if not re.search(r"\b(?:has|have|had|carr(?:y|ies|ying)|got|holds?|holding|on hand|on (?:him|her|them))\b", low):
            return False
        return any(re.search(r"\b" + re.escape(a) + r"(?:s|es)?\b", low) for i in self.cat for a in [self.cat[i]["name"]] + self.cat[i].get("aliases", []))

    def about_them(self):
        """What you know of the player, from the records (see about_facts), as one statement."""
        return "; ".join(self.about_facts()[:5])

    def goods_for_goods(self, line, things):
        """Goods offered against goods: one thing "for" another with nothing but a count or a few words between
        ("1 herb for 2 loaves of my bread", "my ore and 5 coins for the dagger"), or swap words with two things."""
        low = norm(line)
        names = "|".join(re.escape(a) for i in things for a in sorted(set([self.cat[i]["name"]] + self.cat[i].get("aliases", [])), key=len, reverse=True))
        if re.search(r"\b(?:swap|exchange|barter|trade (?:you|u|my|your|\d|one|two|a))\b", low):
            return True
        alt = lambda i: "|".join(re.escape(a) for a in sorted(set([self.cat[i]["name"]] + self.cat[i].get("aliases", [])), key=len, reverse=True))
        return any(re.search(r"\b(?:%s)\b(?: and (?:\w+ ){0,3}coins?)? for (?:\w+ ){0,4}?(?:%s)\b" % (alt(a), alt(b)), low)
                   for a in things for b in things if a != b)

    def about_them_note(self, line):
        """A question about the player themselves, answered from the records: about one thing ("my grandfather"),
        only that, or "I don't remember" when it isn't there; asked generally, the latest few things (round 11: a
        question about one thing got a recital of everything)."""
        stop = {"what", "remember", "recall", "told", "tell", "said", "about", "know", "knew", "does", "your", "you",
                "yours", "mine", "myself", "still", "again", "first", "yesterday", "today", "this", "that", "with",
                "from", "where", "when", "have", "were", "there", "here", "even", "really", "quick", "question", "life",
                "back", "before", "anything", "something", "things", "thing", "much", "well",
                "morning", "evening", "afternoon", "hello", "name", "think", "would", "could", "should", "also", "after"}
        stop |= set(self.v.world.people) | self.v.world.titles | self.v.world.here  # this game's own names
        p = self.mem.person()
        said = self.about_them()
        low = line.lower()
        # what kind of fact the question is after ("why I came" is what they're looking for), and any thing it names
        # ("my grandfather"): the facts that answer either; none, and it's "I don't remember", never a guess
        kinds = [k for k, rx in SLOT_ASK.items() if re.search(rx, low)]
        # the things it names, short words too ("my cat's name": cat), less the words of asking
        keys = {re.sub(r"'s$", "", w) for w in words(line) if len(w) >= 3} - stop - {
            "came", "come", "coming", "here", "brought", "brings", "village", "memory", "test", "quick", "moved",
            "move", "the", "and", "you", "did", "how", "who", "why", "was", "are", "can", "now", "for", "any", "all", "one", "got",
            "yet", "say", "ask", "old", "new", "too", "bit", "lot", "way", "day", "use", "her", "his", "him", "she", "our", "out"}
        # each fact with its subject, in the frame the model reads ("you" is you; the player by name): a note mixing
        # in the player's "you" ("you're from the millpond") had the model pin their facts on itself or others
        # asked where they are from and never told outright: the places they did name in other facts ("my uncle down
        # at Fenwick") are what a person would answer from, not "you never told me" (Sonnet blind round s1, 2026-11-29)
        own = {w.lower() for w in set(self.v.world.here) | set(self.v.world.people) | self.v.world.titles}
        placed = "from" in kinds and not p["slots"].get("from")
        names_place = lambda v: any(w.lower() not in own for w in re.findall(r"(?<!^)\b[A-Z][a-z]{2,}\b", v))
        hits = self.about_facts(lambda k, v: k in kinds or keys & set(words(v)) or (placed and names_place(v)))
        hits += [self.named(e["text"]) for e in p["episodes"] if e["type"] == "told" and keys & set(words(e["text"]))]
        who = self.mem.display() if p["name"] else "them"
        if hits:
            hit = "; ".join(dict.fromkeys(hits[:3]))
            self.say_fact("You told me %s." % self.spoken(hit), ABOUT=hit)
            return ("they ask what you remember of that. What they told you of it (about %s, not you): %s. Answer "
                    "their question from it, to their face (\"you ...\"), in your own words; add nothing" % (who, hit))
        it_ = self.v.world.item_in(line)[0]
        if it_ and re.search(r"\byou (?:said|told me|quoted|charged?|asked|wanted|offered)\b|\byour (?:price|own price)\b", low):
            # "Nails are 2 each, you said so yourself": what you said is your own price list, which you know (gha_p20:
            # "I don't remember saying that")
            nm_ = self.cat[it_]["name"]
            terms = []
            if it_ in self.sells:
                terms.append("you sell %s for %d coins each" % (nm_, self.price(it_)))
            if it_ in self.buys:
                terms.append("you pay %d coins each for %s" % (self.pay_price(it_), nm_))
            if not terms:
                terms.append("you neither sell nor buy %s" % nm_)
            return ("they remind you what you said about %s. Your prices: %s%s. If what they say matches, agree plainly; "
                    "if not, say the true price" % (nm_, "; ".join(terms), self.job_rate(it_)))
        # never "I don't remember" while what passed between you answers it: "what did i do for you yesterday" matched
        # the occupation ask ('what i did') and got "they never told you" beside the job's own record (tch_p18)
        shared = [e for e in p["episodes"] if e["type"] in ("traded", "job_done", "job_part", "gave", "agreed_job")]
        if shared and re.search(r"\b(?:for|to|from|with) (?:you|u|ya)\b|\b(?:yesterday|before|earlier|first day|day one|so far)\b|"
                                r"\b(?:did|have|had) i (?:do|did|done|bring|brought|give|gave|get|got|sell|sold|buy|bought|pay|paid)\b", low):
            return self.past_dealings(line)
        if kinds or keys:
            # "hey garrick, back. remember me?" asks after them, not after 'hey' (nsa_p18: "No, I don't remember")
            if not re.search(r"\babout me\b|\bwho i am\b|\bwhat do you know\b|\b(?:remember|recall|recogni[sz]e|know|forg[eo]t(?:ten)?) (?:me|us)\b", low) or kinds:
                return ("they ask what you remember of that: they never told you. Say plainly you don't remember it; "
                        "don't guess, and don't list other things you know")
        if said:
            self.say_fact("You told me %s." % self.spoken(said), ABOUT=said)
            return ("they ask what you know of them. All you know, from what they told you (about %s, not you): %s. "
                    "Tell it to them, to their face (\"you ...\"), in your own words; add nothing" % (who, said))
        return "they ask what you know of them: they have told you nothing of themselves yet; say so"

    def plans_said(self):
        """The plans agreed between you, from the records, as said to the player (and the ones they asked for that you
        turned down)."""
        mem, day = self.mem, self.v.day
        out = []
        for pr in mem.s["promises"]:
            if pr["kind"] != "plan" or day - pr["day"] > 4:
                continue
            due = "this" if pr["due_day"] == day else "tomorrow" if pr["due_day"] == day + 1 else mem.when(pr["due_day"], day)
            what = self.to_player(pr["what"]) if pr.get("what") and len(pr["what"].split()) <= 8 else ""
            # a meeting where you are is a meeting here ("we go to the forge", said at the forge, round 16)
            here = pr["where"] in ("here", "") or pr["where"] == self.place_now()
            where = ("meet here" + ("" if pr["where"] in ("here", "") else " at " + pr["where"])) if here else "go to " + pr["where"]
            if pr["state"] == "kept":
                # the place named even when it is here: asked what was planned, a person says where ("here at the well")
                at = ("here" + ("" if pr["where"] in ("here", "") else " at " + pr["where"])) if here else "at " + pr["where"]
                if pr.get("done_day") == day and pr.get("done_period") == self.v.period:  # kept this moment, not "earlier today"
                    out.append("you've come to meet me %s now, as we'd agreed" % at)
                else:
                    out.append("%s, you came to meet me %s as we'd agreed" % (mem.when(pr.get("done_day", pr["due_day"]), day), at))
            elif pr["state"] == "missed":
                out.append("we agreed %s to %s %s %s%s, and it didn't happen" % (mem.when(pr["day"], day), where, due, pr["due_period"], " (%s)" % what if what else ""))
            else:
                out.append("we agreed %s to %s %s %s%s" % (mem.when(pr["day"], day), where, due, pr["due_period"], " (%s)" % what if what else ""))
        for pr in mem.s["promises"]:
            if pr["kind"] != "their_plan" or pr["state"] == "replaced" or day - pr["day"] > 4:
                continue
            said_ = "%s you said: \"%s\"" % (mem.when(pr["day"], day), pr["what"])
            if pr["state"] == "kept":
                out.append("%s, and you came %s" % (said_, mem.when(pr.get("done_day", day), day)))
            elif pr.get("due_day") is not None and (pr["due_day"] < day or (pr["due_day"] == day and pr.get("due_period") in PERIODS
                                                                            and PERIODS.index(pr["due_period"]) < self.v.period - 1)):
                out.append("%s, and you didn't" % said_)
            else:
                out.append(said_ + (" (that is %s %s)" % ("today" if pr["due_day"] == day else "tomorrow" if pr["due_day"] == day + 1
                                                          else "later", pr.get("due_period") or "") if pr.get("due_day") is not None else ""))
        agreed = [(pr["day"], pr.get("where")) for pr in mem.s["promises"] if pr["kind"] == "plan"]
        for d in mem.s["decisions"]:
            if any(w == d["target"] and dd >= d["day"] for dd, w in agreed):
                continue  # turned down, then agreed: the plan stands
            if d["type"] == "plan" and d["outcome"] == "no" and day - d["day"] <= 3 and d["target"] not in ("", "somewhere", "here", "there"):
                out.append("%s you asked me to go to %s, and I said no" % (mem.when(d["day"], day), d["target"]))
        out = list(dict.fromkeys(out))  # the same plan once (it had been told twice in a row, round 16)
        said = "; ".join(out[-3:])
        for n in sorted({self.name, self.name.split()[-1]}, key=len, reverse=True):
            said = re.sub(r"\b%s'?s\b" % re.escape(n), "my", said)
        said = re.sub(r"\bthis night\b", "tonight", said)
        if not said:
            return "they ask about a plan between you: you agreed none; say so plainly (don't make one up now)"
        self.say_fact("%s." % (said[0].upper() + said[1:]), PLANS=said)
        return "they ask about plans between you. What was really agreed: %s. Say it as it is; add nothing" % said

    def past_dealings(self, line):
        """What really passed between you (trades, jobs, gifts), from the records, said as they happened."""
        day, mem = self.v.day, self.mem
        recs = [e for e in mem.person()["episodes"] if e["type"] in ("traded", "job_done", "job_part", "gave", "agreed_job")]
        if any(e["type"] == "job_done" for e in recs):
            recs = [e for e in recs if e["type"] != "agreed_job"]
        low = line.lower()
        first = min((e["day"] for e in recs), default=None)
        want = first if re.search(r"\b(?:first day|day one|when i (?:first )?(?:came|arrived|got here)|my first)\b", low) else \
            day - 1 if re.search(r"\byesterday\b", low) else day if re.search(r"\b(?:today|this morning|just now|earlier)\b", low) else None
        if want is not None and any(e["day"] == want for e in recs):
            recs = [e for e in recs if e["day"] == want]  # the day they ask about
        item = self.v.world.item_in(line)[0]
        if item:
            names = [self.cat[item]["name"]] + self.cat[item].get("aliases", [])
            recs = [e for e in recs if any(n in e["text"].lower() for n in names)] or recs
        if not recs:
            self.say_fact("We've made no deals, you and I.", DEALS="no deals between us yet")
            return "they speak of deals between you, but there have been none: say so plainly; nothing changes hands"
        # in the frame the model reads ("Tessa sold you 3 iron ore": you are you, the player by name); the plain
        # fallback sentence is said to them ("you sold me ..."). Read in the said form inside a note where "you" is
        # the villager, the deal was told back the wrong way round (rounds 11-13, every model size)
        # the deals of one day said together, the day once ("yesterday you sold me a loaf for 1 coin and bought a herb
        # for 5"), not a list with the day before each
        def by_day(fmt):
            days, out = [], []
            for e in recs[-4:]:
                if not days or days[-1][0] != e["day"]:
                    days.append((e["day"], []))
                x_ = fmt(e["text"]).rstrip(".")
                days[-1][1].append(x_[0].lower() + x_[1:] if x_[:4] in ("They", "Thei") else x_)  # no "They" mid-sentence
            for d_, xs in days:
                joined = xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
                out.append("%s, %s" % (mem.when(d_, day), joined))
            return "; ".join(out)
        said = by_day(self.as_said)
        true = by_day(self.named)
        self.say_fact("%s." % (said[0].upper() + said[1:]), DEALS=true)
        who = mem.display() if mem.person()["name"] else "them"
        # (as what you remember, not "The record: ...": the writer read the record out whole, in its order, whatever was
        # asked, batch E cause B, 7 of 56)
        return ("they ask about what passed between you and %s. What you remember of it: %s (each settled at the time; "
                "nothing is owed). Tell only the part they asked about, briefly, as you'd remember it, to their face "
                "(\"you ...\"), who gave what as it was; if they say otherwise, say plainly what happened" % (who, true))
        # (no "Nothing changes hands now": the writer said it as its own line, even right after a gift had moved,
        # tcc_p17; what moves is the game's, and the claim check holds the reply to it)

    def asked_price(self, line):
        """A coin amount the player names ("18 coins", "for 3", "give me 6", "make it 6"), or None."""
        nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "twelve": 12, "fifteen": 15, "twenty": 20}
        ms = list(re.finditer(r"\b(\d+|%s)\s*(?:coins?|gold)\b|\b(?:for|give me|make it|how about|what about|at least|pay me) (\d+)\b"
                              % "|".join(nums), line.lower()))
        if not ms:
            return None
        o = self.st.get("offer")
        things = self.v.world.items_named(line)
        if o and o.get("item") and len(things) >= 2:
            # several things priced in one line: the figure said with the deal's own thing
            low = norm(line)
            alts = "|".join(re.escape(a) for a in sorted(set([self.cat[o["item"]]["name"]] + self.cat[o["item"]].get("aliases", [])), key=len, reverse=True))
            mm = re.search(r"\b(?:%s)\b(?:\s+\w+){0,2}?\s+for\s+(\d+|%s)\b|\b(\d+|%s)\s+coins?\s+for\s+(?:the\s+|your\s+|my\s+)?(?:\w+\s+)?(?:%s)\b"
                           % (alts, "|".join(nums), "|".join(nums), alts), low)
            if mm:
                n = mm.group(1) or mm.group(2)
                return int(n) if n.isdigit() else nums[n]
        m = ms[-1]  # their own figure is the last they name: "only 3 coins for 3?! how about 6": 6
        n = m.group(1) or m.group(2)
        return int(n) if n.isdigit() else nums[n]

    # ---- the trade menu (owner, 2026-12-03): fixed prices, a quote, Accept or Decline, fixed lines; no model -------
    def wares(self):
        """The menu's lists: what you sell (with stock) and what you buy, at your set prices."""
        sell = ["%s: %d coins each (%d left)" % (self.cat[i]["name"], self.price(i), self.st["stock"].get(i, 0))
                for i in self.sells if i in self.cat and self.st["stock"].get(i, 0) > 0]
        buy = ["%s: %d coins each" % (self.cat[i]["name"], self.pay_price(i)) for i in self.buys if i in self.cat]
        return sell, buy

    def menu_trade(self, kind, thing="", qty=1):
        """A menu step: "buy"/"sell" a thing gives the fixed quote; "accept"/"decline" answers the quote. Returns the
        villager's fixed line (data/trade_script.json), or None when no menu quote is waiting (for accept/decline)."""
        script = json.load(open(os.path.join(ROOT, "data", "trade_script.json"), encoding="utf-8"))
        q = self.st.get("menu_quote")
        if kind in ("accept", "decline"):
            if not q:
                return None
            self.st["menu_quote"] = None
            if kind == "decline":
                return script["declined"]
            inv, stock, item, n, cost = self.v.inv, self.st["stock"], q["item"], q["qty"], q["cost"]
            what = self.items_text({item: n})
            if q["kind"] == "buy":
                if inv.get("coin", 0) < cost or stock.get(item, 0) < n:
                    return script["failed"]
                inv["coin"] -= cost
                inv[item] = inv.get(item, 0) + n
                stock[item] -= n
                self.mem.add_episode("traded", "The traveller bought %s from you for %d coins." % (what, cost), self.v.day)
            else:
                if inv.get(item, 0) < n:
                    return script["failed"]
                inv[item] -= n
                inv["coin"] = inv.get("coin", 0) + cost
                stock[item] = stock.get(item, 0) + n
                self.mem.add_episode("traded", "The traveller sold you %s for %d coins." % (what, cost), self.v.day)
            self.v.save()
            return script["traded"]
        item = self.v.world.item_in(thing)[0] if thing else None
        if not item or (kind == "buy" and item not in self.sells) or (kind == "sell" and item not in self.buys):
            return script["refused"]
        n = max(1, int(qty or 1))
        if kind == "buy" and self.st["stock"].get(item, 0) < n:
            return script["refused"]
        cost = n * (self.price(item) if kind == "buy" else self.pay_price(item))
        self.st["menu_quote"] = {"kind": kind, "item": item, "qty": n, "cost": cost}
        line = script["quoted_buy" if kind == "buy" else "quoted_sell"]
        return line.replace("{items}", self.items_text({item: n})).replace("{price}", str(cost))

    # Trade talk with trading in the menu (12-03, batch E cause A): the game shows the Buy and Sell buttons itself, so the
    # note never sends the villager to invite anyone to a menu (that invitation, with 'say no number', was ~11 of batch
    # E's 56 faults: tacked onto lines where trade was incidental, prices and haggles left unanswered, 'glad to buy'
    # bread the smith doesn't buy). The note holds the game's facts about the thing named, its set price and stock, and
    # that the price is not haggled; the deal itself is only made with the buttons.
    NO_DEAL_IN_TALK = "; nothing changes hands in talk"

    def menu_pointer(self, rt):
        """Trade talk naming no thing (what do you sell? a swap?): your wares and what you buy, at your set prices;
        say only what fits what they asked."""
        # (the lists as plain data, not sentences: "you sell loaf of bread (2 coins each)..." was copied out whole, "I sell
        # you sell...", bte_p19 replays)
        sells = ["%s %d" % (self.cat[i]["name"], self.price(i)) for i in self.sells
                 if i in self.cat and self.st["stock"].get(i, 0) > 0]
        buys = ["%s %d" % (self.cat[i]["name"], self.pay_price(i)) for i in self.buys if i in self.cat]
        what = "; ".join(x for x in ("for sale, coins each: %s" % ", ".join(sells) if sells else "",
                                     "wanted, coins each you pay: %s" % ", ".join(buys) if buys else "") if x) or "you don't trade in goods"
        if sells or buys:
            self.say_fact(what[0].upper() + what[1:] + ".", WARES=what)
        swap = "; you don't swap goods for goods, only coins" if rt == "trade" else ""
        self.trade_talk = True
        return ("they talk of trade. Your set prices, the same for anyone, not haggled (%s)%s. Answer only the part they "
                "asked, in a few words of your own; never read the list out%s" % (what, swap, self.NO_DEAL_IN_TALK))

    def menu_facts(self, rt, item, qty, asked):
        """Trade talk naming a thing, with trading in the menu: whether you sell or buy it, at what set price, how many
        you have; a price they name instead is not taken (you don't haggle)."""
        nm = self.cat[item]["name"]
        each_sell, each_buy = self.price(item), self.pay_price(item)
        self.trade_talk = True
        have = self.st["stock"].get(item, 0)
        firm = lambda each: ("; they named %d coins, but you don't haggle: %d each is your set price, the same for "
                             "anyone; say so in your own way" % (asked, each)) if asked is not None and asked not in (each, each * max(1, qty)) else ""
        if rt == "sell":
            j_ = self.st["job"]
            if j_ and j_["status"] == "accepted" and item in self.job_items() and self.v.inv.get(item, 0) > 0:
                t = self.task(j_["id"])  # the job's things, brought at the job's pay (jobs stay in talk)
                return ("they offer you %s, the things for your job (%s, %d coins): say yes and ask them to hand them over; "
                        "it's the job's pay, not a sale (nothing has changed hands yet)" % (nm, self.items_text(t["requires"]), t["reward"].get("coin", 0)))
            if item not in self.buys:
                return "they'd sell you %s, but you don't buy it: say so plainly%s" % (nm, self.NO_DEAL_IN_TALK)
            self.say_fact("I pay %d coins each for %s." % (each_buy, nm), THING=nm, PRICE="%d coins each" % each_buy)
            return "they'd sell you %s: you buy it, at %d coins each%s%s" % (nm, each_buy, firm(each_buy), self.NO_DEAL_IN_TALK)
        if item not in self.sells:
            if item in self.buys:
                self.say_fact("I don't sell %s, but I pay %d coins each for it." % (nm, each_buy), THING=nm, PRICE="%d coins each" % each_buy)
                return "they ask about %s: you don't sell it, but you buy it at %d coins each; say so%s" % (nm, each_buy, self.NO_DEAL_IN_TALK)
            return "they ask about %s: you neither sell nor buy it: say so plainly and name no price" % nm
        if have <= 0:
            self.say_fact("I've no %s left to sell." % nm, THING=nm, STOCK="none left")
            return "they'd buy %s from you: you sell it, but you have none left: say so" % nm
        self.say_fact("%s is %d coins each." % (nm.capitalize(), each_sell), THING=nm, PRICE="%d coins each" % each_sell)
        return "they'd buy %s from you: you sell it, at %d coins each, your set price, and you have %d%s%s" % (
            nm, each_sell, have, firm(each_sell), self.NO_DEAL_IN_TALK)

    def trade(self, rt, content, line, asked=None):
        item, qty = self.find_item(content, line)
        if not item:
            # (with trading in the menu, a thing the game doesn't have is still a plain no, and a general ask ("what do
            # you sell?") goes to the menu below: "do you sell candles?" was pointed to the menu, records 1129)
            # a thing named that the game doesn't have ("do you have oak staves?", "could you make barrel hoops?"):
            # said plainly, and nothing promised; with only the wares list as the note, the model made up stock and
            # orders ("half now, half later", hoops "coming along": bake-off fault attribution 11-30)
            thing = re.sub(r"^\W*(?:some|any|a|an|the|a few|two|three|\d+)\s+", "", (content or "").strip(" .?!"), flags=re.I)
            generic = {"something", "anything", "stuff", "goods", "wares", "things", "what", "it", "them", "that", "this", ""}
            asks_wares = re.search(r"\bwhat (?:do|d'?you|would|else do) (?:you|u|ya) (?:sell|have|buy|trade)\b|\bfor sale\b", line.lower())
            if thing.lower() not in generic and len(thing) >= 3 and not asks_wares \
                    and not re.search(r"\b(?:coin|coins|price|deal)\b", thing, re.I):
                return ("they ask about %s: that isn't something you have, make or do for anyone, and you won't get it "
                        "for them: say so plainly, in your own way; promise nothing, and name no price for it" % thing)
            if not TYPED_TRADE:
                self.st["offer"] = None if (self.st.get("offer") or {}).get("type") in ("buy", "sell") else self.st.get("offer")
                return self.menu_pointer(rt)
            if rt in ("buy", "price") and self.sells:
                wares = "; ".join("%s for %d coins each" % (self.cat[i]["name"], self.price(i)) for i in self.sells
                                  if i in self.cat and self.st["stock"].get(i, 0) > 0)
                self.say_fact("I sell %s." % (wares or "nothing right now"), WARES=wares or "nothing right now")
                return "they ask what you sell: tell them plainly, with the prices"
            if rt == "sell" and self.buys:
                wants = "; ".join("%s for %d coins each" % (self.cat[i]["name"], self.pay_price(i)) for i in self.buys if i in self.cat)
                self.say_fact("I buy %s." % wants, WANTS=wants)
                return "they ask what you buy: tell them plainly, with what you pay"
            return "they ask about buying or selling, but you don't trade in anything like that: say so"
        nm = self.cat[item]["name"]
        # whose thing it is, said in the line, sets the way round: "sell you my bread", "my bread to you" is them
        # selling; "buy your bread", "sell me a loaf" is them buying (round 15: read the other way twice, when both
        # carry bread); a counter to the deal on the table keeps that deal's way
        alts = "|".join(re.escape(a) for a in sorted(set([nm] + self.cat[item].get("aliases", [])), key=len, reverse=True))
        low_ = line.lower()
        o_ = self.st.get("offer")
        if re.search(r"\bsell (?:you |u )?(?:my|some of my|one of my|a few of my)\b[^.?!]{0,20}\b(?:%s)|\bmy (?:\w+ )?(?:%s) (?:to you|for)\b|"
                     r"\b(?:want|wanna|like) (?:to buy )?(?:one of |some of |two of )?my\b[^.?!]{0,15}\b(?:%s)|"
                     # "do you buy fresh bread? I brought three loaves": whether you buy it, so they'd sell
                     r"\b(?:do|would|will|d'?you|could) (?:you|u|ya)\b[^.?!]{0,60}?\bbuy\b[^.?!]{0,15}\b(?:%s)|"
                     # "buy this charcoal back? 3 coins": their own thing back to you, so they'd sell (feel_blind3)
                     r"\bbuy (?:this|these|that|those|it|them|my)\b[^.?!]{0,25}\bback\b|\bbuy back\b" % (alts, alts, alts, alts), low_) \
                and not re.search(r"\b(?:i|i'?d|i'?ll|can i|could i|may i) (?:like to |want to |wanna )?buy\b", low_):
            rt = "sell"
        elif re.search(r"\bbuy\b[^.?!]{0,20}\b(?:your|yer)\b[^.?!]{0,12}\b(?:%s)|\bsell me\b" % alts, low_):
            rt = "buy"
        elif re.search(r"^\W*(?:(?:you\s+)?(?:want|wanna|would you like|like)\s+to\s+buy|need)\b", low_) and QUESTION.search(line) \
                and self.v.inv.get(item, 0) > 0:
            rt = "sell"  # "want to buy a loaf of bread for one coin?": asking whether you'd buy theirs (the 'do you' dropped)
        elif o_ and o_.get("item") == item and o_["type"] in ("buy", "sell") and rt in ("buy", "sell", "price") and \
                (asked is not None or self.names_offer(o_, line)):
            rt = o_["type"]
        # "1 iron ore for 3 coins?": a price named with the thing is an offer, its way set by who has what
        if rt == "price" and asked is not None:
            if item in self.buys and self.v.inv.get(item, 0) > 0 and item not in self.sells:
                rt = "sell"
            elif item in self.sells:
                rt = "buy"
        # what you'd pay for a thing they'd bring later ("how much would you pay me if I brought you charcoal?"): the
        # words set the way round; that they carry none now only shapes the answer (it was turned into selling them
        # charcoal, tcb_p19)
        if rt == "sell" and self.v.inv.get(item, 0) <= 0 and re.search(
                r"\b(?:pay|give) (?:me|u)\b|\bif i (?:brought|bring|got|get|found|find|fetch|fetched)\b|\bbuy (?:it|them|some|any|one)? ?from me\b", low_):
            nm_ = self.cat[item]["name"]
            if item in self.buys:
                return ("they ask what you'd pay for %s they'd bring you later (they carry none now): you pay %d coins each; "
                        "say so; nothing changes hands now" % (nm_, self.pay_price(item)))
            return ("they ask what you'd pay for %s they'd bring you later: you don't buy %s%s; say so plainly; nothing "
                    "changes hands" % (nm_, nm_, (" (you sell it, %d coins each)" % self.price(item)) if item in self.sells else ""))
        # the direction must be possible: they can't sell what they don't carry, nor buy what you don't sell
        if rt == "sell" and self.v.inv.get(item, 0) <= 0 and item in self.sells:
            rt = "buy"
        elif rt == "buy" and item not in self.sells and item in self.buys and self.v.inv.get(item, 0) > 0:
            rt = "sell"
        if not TYPED_TRADE:  # the way round decided as above; the facts of it, no deal in words
            self.st["offer"] = None if (self.st.get("offer") or {}).get("type") in ("buy", "sell") else self.st.get("offer")
            return self.menu_facts(rt, item, qty, asked)
        if rt == "price":
            if item in self.sells:
                have = self.st["stock"].get(item, 0)
                # the quote stands as an offer (Accept or "deal" buys it), of as many as they asked about and you have
                # ("I'd like two healing herbs, what do you want for them?" had stood as one, and Accept sold one: s2_p16)
                n_ = max(1, min(qty, have)) if have else 1
                o_ = {"type": "buy", "item": item, "qty": n_, "cost": self.price(item) * n_, "asked_at": len(self.history)}
                o_["text"] = "to sell them %s for %d coins" % (self.items_text({item: n_}), o_["cost"])
                if have and item not in self.job_items():
                    self.st["offer"] = o_
                if have and n_ > 1:
                    self.say_fact("%s are %s." % (self.items_text({item: n_}).capitalize(), self.terms_price(o_)),
                                  THING=self.items_text({item: n_}), PRICE=self.terms_price(o_))
                elif have:
                    self.say_fact("%s is %d coins each." % (nm.capitalize(), self.price(item)), THING=nm, PRICE="%d coins each" % self.price(item))
                else:
                    self.say_fact("I've no %s left to sell." % nm, THING=nm, STOCK="none left")
                if have and n_ > 1:
                    return "they ask the price of %s: %s, and you have %s; say it plainly" % (self.items_text({item: n_}), self.terms_price(o_), have)
                return "they ask the price of %s: %d coins each, and you have %s; say it plainly" % (nm, self.price(item), have or "none left")
            if item in self.buys:
                if self.v.inv.get(item, 0) > 0 and item not in self.job_items():  # the quote stands as an offer to buy what they have
                    q = self.v.inv[item]
                    self.st["offer"] = {"type": "sell", "item": item, "qty": q, "cost": q * self.pay_price(item), "asked_at": len(self.history),
                                        "text": "to buy %d %s from them for %d coins" % (q, nm, q * self.pay_price(item))}
                self.say_fact("I don't sell %s, but I pay %d coins each for it." % (nm, self.pay_price(item)), THING=nm, PRICE="%d coins each" % self.pay_price(item))
                return "they ask about %s: you don't sell it, but you buy it for %d coins each; say so%s" % (nm, self.pay_price(item), self.job_rate(item))
            return "they ask about %s: you neither sell nor buy it; say so and name no price" % nm
        if rt == "buy":
            if item not in self.sells:
                return "they want to buy %s, but you don't sell it: say so" % nm
            have = self.st["stock"].get(item, 0)
            if have <= 0:
                return "they want to buy %s, but you have none left: say so" % nm
            short = qty > have  # asked for more than you have: said, not quietly fewer ("two charcoal" got one, twice: s3_p22n)
            asked_n = qty
            qty = min(qty, have)
            cost = qty * self.price(item)
            self.st["offer"] = {"type": "buy", "item": item, "qty": qty, "cost": cost, "asked_at": len(self.history),
                                "text": "to sell them %d %s for %d coins" % (qty, nm, cost)}
            if short:
                short_terms = "I've only %s left, not %d; that's %s for %s" % (
                    self.items_text({item: qty}), asked_n, self.terms_price(self.st["offer"]), "it" if qty == 1 else "them")
                self.say_fact(short_terms, TERMS=short_terms)  # in the blank itself: the model may write only [TERMS]
                return ("they want %d %s, but you have only %d: say so plainly; you can sell them the %d for %d coins "
                        "(%d each); ask if they'll take it" % (asked_n, nm, qty, qty, cost, self.price(item)))
            self.say_fact("That's %d coins for %s. Will you take it?" % (cost, self.items_text({item: qty})),
                          TERMS=self.offer_terms(self.st["offer"]))
            return "they want to buy %d %s: that's %d coins (%d each)%s; say the price and ask if they'll take it" % (
                qty, nm, cost, self.price(item), self.haggle(asked, cost, self.price(item)))
        j_ = self.st["job"]
        if j_ and j_["status"] == "accepted" and item in self.job_items() and self.v.inv.get(item, 0) > 0:
            # selling you what their job brings is the job's things brought, at the job's pay: as a sale, the job
            # stayed open and was asked for again the next day (s3_p22)
            t = self.task(j_["id"])
            return ("they offer you %s, the things for your job (%s, %d coins): say yes and ask them to hand them over; "
                    "it's the job's pay, not a sale (nothing has changed hands yet)" % (nm, self.items_text(t["requires"]), t["reward"].get("coin", 0)))
        if item not in self.buys:
            return "they want to sell you %s, but you don't buy it: say so" % nm
        if self.v.inv.get(item, 0) <= 0:
            return "they offer to sell you %s, but they have none on them: say so" % nm
        qty = min(qty, self.v.inv[item])
        cost = qty * self.pay_price(item)
        self.st["offer"] = {"type": "sell", "item": item, "qty": qty, "cost": cost, "asked_at": len(self.history),
                            "text": "to buy %d %s from them for %d coins" % (qty, nm, cost)}
        self.say_fact("I'd give you %d coins for %s." % (cost, self.items_text({item: qty})),
                      TERMS=self.offer_terms(self.st["offer"]))
        return "they want to sell you %d %s: you'd pay %d coins (%d each)%s%s; say so and ask if they agree" % (
            qty, nm, cost, self.pay_price(item), self.haggle(asked, cost, self.pay_price(item)), self.job_rate(item))

    @staticmethod
    def haggle(asked, cost, each):
        """Their own price, if they named one: the game's price stands (the price is the game's, not the model's)."""
        if asked is None or asked in (cost, each):
            return ""
        # firm, with the true reason (owner, 2026-11-29: villagers keep their price and say why): it is their usual
        # price, the same for anyone; no made-up reason (scarcity, costs) the game doesn't hold
        return ("; they named %d coins, but your price stands: it is your usual price, the same for anyone; say that in "
                "your own words if you like, and say only these numbers" % asked)

    def job_rate(self, item):
        """A thing one of your jobs asks for, bought outright for less than the job pays (3 coins an ore, 15 for the
        job's 3): the true why, for the model to say if asked (s2_p16, p21: 'you said fifteen, now it's nine?')."""
        line = (getattr(self, "cur_line", "") or "").lower()
        for t in self.jobs:
            n = t["requires"].get(item)
            pay = t.get("reward", {}).get("coin")
            # only when the line is about the difference: given unasked beside a price, the model blended the two
            # ("for the job I pay 3 coins each for the lot", bake-off attribution 11-30; players flagged it on 11-29)
            asked_why = re.search(r"\b(?:why|how come|differ\w*|job|lot|but you said|you said|earlier|instead|before|"
                                  r"one at a time|singly|each|apiece)\b", line) \
                or str(pay) in re.findall(r"\d+", digits(line))
            # or a job for it is open between you: then the job's pay is part of any talk of that thing's price (left out,
            # "what do you pay for those 3 ore?" with the job agreed got "3 coins each": paired rounds rf_*, 11-30)
            if n and pay and pay > n * self.pay_price(item) and (asked_why or item in self.job_items()):
                # the reason only to a real why ("why is the job more?", "but you said 15"): given with every mention,
                # the writer recited it as a rule ('that pays more because it is work I need done, the whole lot',
                # tcc_p16/p19, tch_p18: a slip each time)
                why = re.search(r"\b(?:why|how come|differ\w*|but you said|you said|instead|cheaper|more than|less than|"
                                r"one at a time|singly|apiece)\b", line) \
                    or str(pay) in re.findall(r"\d+", digits(line))
                return ("; your job asks for %s and pays %d coins for the lot%s" % (
                    self.items_text({item: n}), pay,
                    ": that pays more because it is work you need done; one bought outright is your usual price. "
                    "Say that in your own words" if why else ""))
        return ""

    def trade_done(self, o):
        inv, stock, nm = self.v.inv, self.st["stock"], self.cat[o["item"]]["name"]
        if not self.may_move():
            self.st["offer"] = o  # still on the table
            return self.held("the deal (%s)" % o.get("text", nm))
        if o["type"] == "buy":
            if inv.get("coin", 0) < o["cost"]:
                return "they agree, but they only have %d coins, not %d: say so" % (inv.get("coin", 0), o["cost"])
            inv["coin"] -= o["cost"]
            inv[o["item"]] = inv.get(o["item"], 0) + o["qty"]
            stock[o["item"]] -= o["qty"]
            self.moved, self.received, self.gave = True, ["coin"], [o["item"]]
            self.last_deal = (o["item"], o["cost"])
            self.mem.add_episode("traded", "The traveller bought %s from you for %d coins." % (self.items_text({o["item"]: o["qty"]}), o["cost"]), self.v.day)
            self.say_fact("There: %s for %d coins. It's yours." % (self.items_text({o["item"]: o["qty"]}), o["cost"]),
                          TERMS=self.terms_way("sold", o))
            return ("the deal is done: you gave them %d %s, and they gave you %d coins (the %s is theirs now, the coins "
                    "are yours); confirm it" % (o["qty"], nm, o["cost"], nm))
        if inv.get(o["item"], 0) < o["qty"]:
            return "they agree, but they don't have %d %s on them any more: say so" % (o["qty"], nm)
        self.moved, self.received, self.gave = True, [o["item"]], ["coin"]
        self.last_deal = (o["item"], o["cost"])
        inv[o["item"]] -= o["qty"]
        inv["coin"] = inv.get("coin", 0) + o["cost"]
        stock[o["item"]] = stock.get(o["item"], 0) + o["qty"]
        self.mem.add_episode("traded", "The traveller sold you %s for %d coins." % (self.items_text({o["item"]: o["qty"]}), o["cost"]), self.v.day)
        self.say_fact("That's %s for me, and here's your %d coins." % (self.items_text({o["item"]: o["qty"]}), o["cost"]),
                      TERMS=self.terms_way("bought", o))
        return ("the deal is done: they gave you %d %s, and you gave them %d coins (the %s is yours now, the coins are "
                "theirs); confirm it" % (o["qty"], nm, o["cost"], nm))

    def typed_give(self, content, line):
        if self.own_promise(line):
            return self.own_promise(line)  # 'I'll be back tomorrow with a dozen cookies': nothing given today (nsa_p20)
        if OWN_LATER.search(line) and not re.search(r"\bhere(?:'s| is| are| you go|,)|\btake (?:it|this|these|them|one)\b", line.lower()):
            # said for later, with no time named ("I'll remember to bring a whole basket of them!", btd_p22: thanked for a
            # basket nobody gave): nothing is handed over now
            return ("they say they'll bring or give you something later; nothing is handed over now: take it the way you "
                    "would, and promise nothing in return")
        item, qty = self.find_item(content, line)
        last_player = next((t for who, t in reversed(self.history) if who == "player"), "")
        m_ = re.search(r"\b(?:leave|give|gift|bring|brought|made|carved|offer)\b(?:\s+(?:you|u))?\s+(?:this|that|a|an|my|the|these|some)\s+((?:[a-z']+\s+){0,2}[a-z']+)", line.lower())
        named_thing = m_.group(1) if m_ and not re.fullmatch(r"(?:one|it|them|some|this|that)", m_.group(1)) else ""
        if item and named_thing and self.v.world.item_in(named_thing)[0] is None:
            item = None  # "leave this little oak fox with you": the line names its own thing; not the loaf said before
        if item and not (self.v.world.item_in(line)[0] == item or item in self.v.world.items_named(line + " " + last_player)):
            # "I'd love to leave this little oak fox with you": a thing the game doesn't carry, not one from their
            # pack the line never named (it had taken a loaf of bread)
            what = re.sub(r"^\W*(?:a|an|the|this|that|my|some)\s+", "", content or "", flags=re.I) or "something of their own"
            return ("they give you %s, a thing of their own (not anything from their pack): take it gladly and thank "
                    "them in your own way; nothing from the game changes hands" % what)
        if re.search(r"\bkeep (?:it|them|that|those|the rest)\b", line.lower()):
            # "keep it for supper anyway": what was handed already; nothing more moves
            return "they tell you to keep what they already gave you: thank them; nothing more changes hands"
        o = self.st["offer"]
        if o and o["type"] == "gift" and (item in (None, o["item"])) and not QUESTION.search(line):
            return self.give()  # "here you go": the gift they offered, as offered
        j = self.st["job"]
        if item and item in self.job_items() and j and j["status"] == "accepted" and not QUESTION.search(line):
            return self.give(item)  # a job's own things handed over are the job, not a gift
        if item and item in self.job_items() and j and j["status"] == "accepted":
            # "I picked up 2 healing herbs! Would you want them right now?" with the job taken: the job's things offered,
            # not a gift (feel_blind12: read as a gift, the herbs went unpaid)
            t = self.task(j["id"])
            return ("they offer you the things for your job (%s), the job they said yes to: yes; ask them to hand them "
                    "over, and you pay %d coins when they do (nothing has changed hands yet)"
                    % (self.items_text(t["requires"]), t["reward"].get("coin", 0)))
        m = re.search(r"\b(?:like|want|have|take|give you|giving you|spare you|for you,?)\s+(one|two|three|a couple|\d+)\b(?!\s*coins?)", line.lower())
        if m:  # the count offered, not the count carried ("three loaves ... would you like one": one)
            qty = {"one": 1, "two": 2, "three": 3, "a couple": 2}.get(m.group(1)) or int(m.group(1))
        # handed in the words themselves ("here", "take this", "my gift to you", "have a loaf"); "I brought three
        # loaves" only tells, and "would you like one?" asks
        handed_now = bool(re.search(r"\bhere(?:'s| is| are| you go|,)|\btake (?:it|this|these|them|one)\b|\bmy gift\b|"
                                    r"^\W*(?:here\W+)?have (?:a|one|this|it|some)\b", line.lower()))
        # an offer, said as one or as what they mean to do ("I'd love to give you a loaf as a gift!"), waits for the
        # handover; it had moved the bread at once (round 16)
        # (a question beside a hand-over is about it, not an offer: "Here, one loaf, my gift to you. Did you get it?")
        offered = (QUESTION.search(line) and not handed_now) or (re.search(r"\b(?:you can have|for free|if you (?:want|like)|want one|want some|"
                                                      r"i'?d (?:love|like) to (?:give|leave)|i (?:want|wanna|mean) to give|let me give|"
                                                      r"i'?m (?:going|gonna) to give)\b", line, re.I)
                                            and not HANDOVER.search(line))
        if item and self.v.inv.get(item, 0) >= qty and offered:
            # "would you like one?": an offer, not yet a gift; yes or no is theirs to decide (no need if they have
            # plenty), and a yes waits for the handover ("here you go", or Give), as a deal does
            have = self.st["stock"].get(item, 0)
            score, reason = self.will("gift", item, 0.5 - 0.15 * have)
            nm = self.cat[item]["name"]
            if score < 0:
                return ("they offer you %d %s as a gift; you thank them but say no (%s): nothing changes hands"
                        % (qty, nm, "you have plenty of your own" if have >= 2 else reason))
            self.st["offer"] = {"type": "gift", "item": item, "qty": qty, "cost": 0, "asked_at": len(self.history),
                                "text": "their gift of %s" % self.items_text({item: qty})}
            return ("they offer you %s as a gift; you'd gladly take it: say yes and thank them (they haven't handed it "
                    "over yet)" % self.items_text({item: qty}))
        # a gift handed over in their own words goes now, buttons or not: only the giver loses by it, and waiting for
        # Give while the villager thanked them read as false ("Here, one loaf, my gift to you. Did you get it?" "Yes",
        # nothing moved: blind round nsb_p20, 11-30)
        if item and self.v.inv.get(item, 0) >= qty and self.v.button_deals and not getattr(self, "cur_button", None) and not handed_now:
            self.st["offer"] = {"type": "gift", "item": item, "qty": qty, "cost": 0, "asked_at": len(self.history),
                                "text": "their gift of %s" % self.items_text({item: qty})}
            return ("they want to give you %s as a gift: thank them and take it gladly when they hand it over (nothing "
                    "has changed hands yet)" % self.items_text({item: qty}))
        if item and self.v.inv.get(item, 0) >= qty:
            self.v.inv[item] -= qty
            self.st["stock"][item] = self.st["stock"].get(item, 0) + qty
            what = "%d %s" % (qty, self.cat[item]["name"])
            self.moved, self.received = True, [item]
            self.mem.add_episode("gave", "The traveller gave you %s as a gift." % what, self.v.day)
            return "they just gave you %s as a gift (you have it now): thank them in your own way" % what
        if item:
            return "they say they're giving you %s, but they hand you nothing: you can see they don't have it" % self.cat[item]["name"]
        m = re.search(r"\b(?:leave|give|gift|bring|brought|made|carved|offer)\b(?:\s+(?:you|u))?\s+(?:this|that|a|an|my|the|these|some)\s+((?:[a-z']+\s+){0,2}[a-z']+)", line.lower())
        thing = (m.group(1) if m else re.sub(r"^\W*(?:a|an|the|this|that|my|some)\s+", "", content or "", flags=re.I)).strip()
        thing = re.sub(r"\s+(?:with|for|to|as)$", "", thing)
        if thing and not re.fullmatch(r"(?:it|this|these|them|that|something|one)", thing):
            # "I'd love to leave this little oak fox with you": a thing of their own the game doesn't carry; taken as said
            return ("they give you %s, a thing of their own (not anything from their pack): take it gladly and thank "
                    "them in your own way; nothing from the game changes hands" % thing)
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
                  "you hardly know this traveller yet" if rel["familiarity"] < 2 and score < 0 else
                  "you don't feel like running other people's errands today")
        return score, reason

    def message_words(self, content):
        """A stored message as the reply note says it: "their name is Pip; Pip brought bread"."""
        return self.mem.plain(re.sub(r"^the traveller's name is", "their name is", content))

    def carry_offer(self, line_):
        """An offer to carry word from you ("anything you'd like me to carry to him?", "what would you tell him?", "is
        there a question you'd like me to ask him?", "shall I ask Garrick...?", "tell her yourself through me"): it asks
        what you want sent; it is no message of theirs (stored as one, the question itself was relayed back, nsd_p19)."""
        # a question anywhere in the line ("Good doing business. Is there anything...? I'll go back...": QUESTION
        # reads the whole line as one and missed it, tch_p19)
        # who does the telling decides, asked or said: "if you think of anything you want me to tell Maren, let me know"
        # is their offer to carry (ghw_p19: stored as their message, relayed overnight, then 'I passed your message')
        if re.search(r"\b(?:you )?(?:want|wanna|like|need) me to (?:tell|pass|carry|take|bring|ask)\b|"
                     r"\b(?:i can|i could|i'?ll|happy to) (?:tell|pass|carry|take|bring)\b[^.?!]{0,40}\b(?:for you|from you|your (?:word|message))\b", line_, re.I) \
                and not re.search(r"\b(?:did|have|had) (?:you|u) (?:send|sent|tell|told|say|said|pass|passed|give|gave)\b", line_, re.I):
            return True
        if re.search(r"\b(?:did|have|had) (?:you|u) (?:send|sent|tell|told|say|said|pass|passed|give|gave)\b", line_, re.I):
            return False  # a question about word already sent, not an offer
        # who would do the telling: asked what YOU want or need sent ("u need anything told to her?", btd_p18; "got
        # anything for Garrick?"), they are the carrier; asked to tell ("could you tell him...?") you are
        if self.asks(line_, r"\b(?:you|u|ya)\s+(?:want|wanna|need|like|got|have)\b[^.?!]{0,30}\b(?:told|passed|carried|sent|taken|said|"
                            r"(?:for|to) (?:him|her|them))\b"):
            return True
        return bool((QUESTION.search(line_) or "?" in line_) and re.search(
            r"\b(?:anything|something|what|a question)\b[^.?!]{0,30}\b(?:you(?:'d| would)? (?:like|want) me to|would you|do you want me to|"
            r"should i|shall i|i could)\s+(?:tell|carry|pass|bring|take|say|ask)\b|\b(?:want|like) me to (?:tell|carry|pass|take|ask)\b|"
            r"\b(?:shall|should|can|could) i (?:ask|tell)\b|\bthrough me\b|"
            r"\bwhat would you (?:tell|say to)\b|"
            # "any word for Garrick? I can carry a message" (tcc_p19: heard as 'I have no message', relayed overnight)
            r"\bany (?:word|message|news|greeting)s?\b[^.?!]{0,25}\b(?:for|to)\b|"
            r"\b(?:i|i'?ll|i can|i could) (?:carry|take|bring|pass)\b[^.?!]{0,15}\b(?:a |any |your )?(?:message|word|greeting)s?\b", line_, re.I))

    def pass_message(self, target, content):
        line_ = getattr(self, "cur_line", "")
        if target and (target == self.name or target.split()[-1] == self.name.split()[-1]):
            # the one to tell is never the one listening: "share any news with him too", said to Maren about Garrick,
            # was read as a message for Maren herself (btd_p21): the other person in the line, or ask whom
            other = self.v.world.person_in(line_, exclude=self.vid)
            target = self.v.world.name(other) if other else ""
        brought = self.word_from(line_)
        if brought:  # "I've a message from Garrick: he sends his thanks" is word for you, not one to send (tcc_p19)
            return brought
        if content and re.search(r"\b(?:no|any) (?:message|word|news)\b|\bnothing (?:to|for)\b|\bhas nothing\b", content, re.I):
            # "you have no message for him" is no message: stored, it was carried overnight and came back as news
            return ("they speak of a message for %s, but there is nothing in it to pass on: answer what they said; "
                    "you promise to pass nothing on" % target)
        # who carries it decides what it is (12-01, tch_p19): an offer to carry ("anything you want me to pass on?") is
        # theirs to carry, so it is read first, whoever it names; and what they suggest right after ("maybe that the
        # forge is warm?") is a suggestion for their own errand, which you answer: never your promise to tell it
        # yourself (it had been stored as Garrick's, and he 'told' Maren the player's words that night)
        if self.carry_offer(line_):
            return self.offer_note(target)
        sugg = self.carry_suggestion(line_, target)
        if sugg:
            return sugg
        if not target:
            return "they want you to pass something on, but it isn't clear to whom: ask"
        tw = r"(?:%s|%s)" % (re.escape(target), re.escape(target.split()[-1]))
        # word brought from them ("Garrick says hello, by the way") is news for you, not a message to them: it had been
        # stored to tell Garrick "Garrick says hello", three times over (s2 p19)
        if re.search(r"\b%s\s+(?:says|said|sends|sent|wanted me to (?:tell|say|ask)|asked me to (?:tell|say|ask))\b" % tw, line_, re.I) \
                or re.search(r"^\W*%s\s+(?:says|said|sends)\b" % tw, content or "", re.I):
            return ("they bring you word from %s (what they said, as the player put it: \"%s\"); nothing to pass on. "
                    "Take it the way you would" % (target, line_.strip()))
        if re.search(r"\bi(?:'ll| will|'m going to| am going to|'m gonna| can)\s+(?:ask|tell|let)\b", line_, re.I) \
                and not re.search(r"\b(?:can|could|would|will) (?:you|u) (?:tell|ask|let|pass)\b|\bplease (?:tell|ask|let|pass)\b|"
                                  r"(?:^|[.!?]\s+)\W*(?:tell|ask|let)\b", line_, re.I):
            # "I'll ask Garrick if he needs anything from you": they carry it themselves; no message for you (nsd_p19)
            return ("they say they will ask or tell %s themselves (they carry it, not you; it is their plan): take it the "
                    "way you would; if there is something you'd want them to take along, say so" % target)
        if content:  # cleaned as it is stored, whichever way it came (a correction on a later line had skipped it)
            content = resolve_message(content, target, getattr(self, "cur_line", ""), self.v.world.pron(target))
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
        # a correction of the message ("no, tell him my name") replaces it; a second thing to tell them is a second message
        # (s2_p21: "will you also ask..." had overwritten "I'm looking for my sister" with a sighting nobody made)
        correcting = re.search(r"^\W*(?:no|nope|nah|wait|sorry|actually)\b|\b(?:instead|rather than|i meant|i mean|not that|scratch that|"
                               r"change (?:it|that|the message)|tell (?:him|her|them) (?:this|that) instead)\b", getattr(self, "cur_line", "").lower())
        for pr in self.mem.s["promises"]:
            if correcting and pr["state"] == "open" and pr["kind"] == "pass_message" and pr["to_whom"] == target:
                pr["what"] = content
                return 'you\'ll tell %s: "%s" (they corrected what to pass on): say you will' % (target, content)
        score, reason = self.will("pass_message", content, 0.4)
        if score < 0:
            self.mem.decide("pass_message", target, content, "no", reason, self.v.day)
            return ("they ask you to tell %s: \"%s\". You won't (%s): say no plainly, and why, in your own words"
                    % (target, self.message_words(content), reason))
        self.mem.decide("pass_message", target, content, "yes", "", self.v.day)
        self.mem.promise("pass_message", target, content, self.v.day)
        # a short message said with it ("I'll tell Garrick your name is Thomas when I see him"): asked "tell him what?",
        # the bare promise had left it unsaid
        nm_m = re.match(r"(?:their|the traveller's) name is (\w+)\W*$", self.message_words(content), re.I)
        # their name told is said as theirs ("your name is Thomas"), not turned to "you" like other mentions of them
        msg_ = ("your name is %s" % nm_m.group(1).capitalize()) if nm_m else self.to_player(self.message_words(content)).rstrip(". ")
        if len(msg_.split()) <= 9 and not re.search(r"[\"?]", msg_):
            self.say_fact("I'll tell %s %s when I see %s." % (target.split()[-1], msg_, self.obj_pron(target)), WHO=target.split()[-1])
        else:
            self.say_fact("I'll tell %s when I see %s." % (target.split()[-1], self.obj_pron(target)), WHO=target.split()[-1])
        return ('they ask you to tell %s: "%s". You agree, and will tell %s when you next see them: say so'
                % (target, self.message_words(content), target.split()[-1]))

    def keep_secret(self, content):
        score, reason = self.will("keep_secret", content, 0.5 + 0.5 * (self.info.get("values", {}).get("secrets", 0.5) - 0.5))
        if score < 0:
            return "they ask you to keep a secret (%s); you won't promise that (%s): say so honestly" % (content, reason)
        self.mem.promise("keep_secret", "", content, self.v.day)
        self.mem.add_episode("told", "The traveller told you in confidence: %s." % content, self.v.day, weight=8)
        return "they told you a secret (%s) and asked you to keep it: you will; say so" % content

    def when_said(self, text):
        """A time later than now in the words ("tomorrow morning", "this evening", "later"): (day, period) or None."""
        low, day, now = text.lower(), self.v.day, self.v.period
        per = next((p for p in sorted(PERIODS, key=len, reverse=True) if re.search(r"\b%s\b" % p, low)), None)
        if re.search(r"\btonight\b", low):
            per = "night"
        if re.search(r"\bnoon\b", low):
            per = "midday"
        if re.search(r"\bday after tomorrow\b", low):
            return day + 2, per or "morning"
        if re.search(r"\btomorrow\b", low):
            return day + 1, per or "morning"
        if per and PERIODS.index(per) > now:
            return day, per
        if re.search(r"\blater\b", low) and now + 1 < len(PERIODS):
            return day, PERIODS[now + 1]
        return None

    def place_named(self, text):
        """A place of the village named in the words, by its main name, or None."""
        low = " %s " % text.lower()
        best = None
        for p in self.v.life["places"].values():
            for n in sorted(p.get("names", []), key=len, reverse=True):
                if re.search(r"(?<![a-z])%s(?![a-z])" % re.escape(n), low) and (best is None or len(n) > len(best[1])):
                    best = (p["names"][0], n)
        return best[0] if best else None

    def where_to_get(self, item, line):
        """"where can i get more ore", "who sells it at the gate?": where it is found and who sells it, from the game, or
        None when the line doesn't ask that (nsa_p18: read as a price ask, the reply sold it 'near the village gate
        for 3 coins each'; feel_cases: "where do i find them" of the job's herbs got the job's pay again)."""
        if not item or not WHERE_GET.search(line):
            return None
        spots = [g for g in self.v.gather_spots if g[0] == item]
        sells = item in self.sells and self.st["stock"].get(item, 0) > 0
        where = " and ".join("%s near %s" % (g[1], g[2]) for g in spots)
        return ("they ask where to get %s: %s%s; say so plainly, and name no other place or seller" % (
            self.cat[item]["name"], ("%s, free for anyone to pick up" % where) if where else "you don't know where it's found",
            "; you also sell it yourself" if sells else ""))

    def meet_place(self, line):
        """The place of a meeting in the words: a place of the village right after a word of meeting or coming
        ("meet at the well", "come by the forge", "see you at the tavern"), or None. A place of their own errand ("I'll
        sleep at the inn and see you tomorrow", "I'm out to the gate for ore") is no meeting place (gha_p19: both had
        become meetings)."""
        low = " %s " % line.lower()
        for p in self.v.life["places"].values():
            for n in sorted(p.get("names", []), key=len, reverse=True):
                if re.search(r"\b(?:meet(?: me| you| up)?|come (?:by|to|over to)|stop by|drop by|swing by|see you|find (?:me|you)|"
                             r"join (?:me|you)|go to|walk (?:me )?to|head to|over to)\s+(?:at\s+|by\s+|to\s+|near\s+|in\s+)?"
                             r"(?:the\s+|your\s+|my\s+)?%s\b" % re.escape(re.sub(r"^the ", "", n)), low):
                    return p["names"][0]
        return None

    def own_promise(self, line):
        """What the player says they'll do later on their own ("tomorrow I'll come back with some bread for you", "ill
        sleep, back tmrw"), with no ask to meet or go along and no place of the village named: their plan, not one of
        both, and nothing handed over yet. The note for it, or None. Kept as an episode, so it can be recalled."""
        low = line.lower()
        if not (OWN_LATER.search(line) and LATER_TIME.search(line)) or MEET_ASK.search(line) or self.meet_place(line) \
                or re.search(r"\bhere(?:'s| is| are| you go|,)|\btake (?:it|this|these|them|one)\b", low):
            return None
        if getattr(self, "promised_line", None) != line:
            self.promised_line = line
            said = [s_ for s_ in re.split(r"(?<=[.!?])\s+", line.strip()) if OWN_LATER.search(s_)] or [line.strip()]
            # a record with its due time, kept or missed like a plan and told with today's day words (12-01, gma_p19:
            # 'You told me you'd swing by tomorrow morning' quoted a day after they had come); a newer one of theirs
            # replaces an open older one (their latest word on it stands)
            when = self.when_said(" ".join(said))
            for pr_ in self.mem.s["promises"]:
                if pr_["kind"] == "their_plan" and pr_["state"] == "open":
                    pr_["state"] = "replaced"
            self.mem.promise("their_plan", "", " ".join(said)[:200], self.v.day,
                             due_day=when[0] if when else None, due_period=when[1] if when else None)
        return ("they tell you what THEY mean to do later (they will do it, not you: never say it as your own plan): not "
                "a meeting or an agreement of yours, and nothing has been handed over yet; take it the way you would; if "
                "they want something of you in return, answer that as yourself, but promise nothing")

    def meeting_sentence(self, line):
        """The sentence of a line that asks to meet or go along: its time and place are the meeting's, nothing else in
        the line is (12-02, both writers' rounds: 'Thanks for the tip about the south gate. ... Shall we meet tomorrow
        afternoon for tea?' became a meeting at the gate; a message for Garrick, 'he's welcome to a slice if he stops
        by', became a plan with Maren that night). A sentence carrying word for someone else asks no meeting of you."""
        sents = [x for x in re.split(r"(?<=[.!?])\s+|\s+[—–-]\s+", line) if x.strip()]
        carry = r"\b(?:tell|let) (?:him|her|them|%s)\b|\bpass (?:it |this |that )?on\b" % "|".join(
            re.escape(n.split()[-1].lower()) for n in self.v.world.people if n)
        asks = [x for x in sents if (MEET_ASK.search(x) or self.meet_place(x)) and not re.search(carry, x.lower())]
        return " ".join(asks)

    def accompany(self, target, content="", line="", meaning=""):
        if getattr(self, "met_note", None):
            return self.met_note  # this line's meeting is decided already
        n_ = self.accompany_once(target, content, line, meaning)
        if n_ and re.search(r"\b(?:go with them|walk with them|meet)\b", n_):
            self.met_note = n_
        return n_

    def accompany_once(self, target, content="", line="", meaning=""):
        if line:
            sent_ = self.meeting_sentence(line)
            if sent_:
                line, content = sent_, ""  # the asking sentence alone: no other sentence's place, no model paraphrase
        if line and not self.place_named(target or "") and self.own_promise(line):
            return self.own_promise(line)  # 'tomorrow I'll bring you bread' is no walk to 'Thornwick' (nsb_p20)
        if line and not MEET_ASK.search(line) and not self.meet_place(line):
            # no ask to meet or go along and no place in their words: the place was the reading's own (nsc_p20: a loan
            # asked 'until tomorrow' became a walk to the square)
            return ("they speak of later, but ask no meeting and no walk: answer what they said, as yourself; agree to no "
                    "meeting or trip")
        # the place is a place of the village: the one named, never a time the model put there ("tomorrow morning")
        named_ = self.place_named(target or "")
        if named_ and line and not set(words(named_)) & set(words(line)) - {"the", "a", "of"}:
            named_ = None  # the model's place, not in their words
        place = named_ or self.place_named(line) or self.place_named(content or "") or \
            (target if target and set(words(target)) & set(words(line)) - {"the", "a", "of", "to", "at"}
             and not re.search(r"\b(?:tomorrow|today|tonight|morning|afternoon|evening|midday|noon|later)\b", target, re.I) else "") or "here"
        if place == "here":
            place = self.place_now() or "here"  # "meet here" is where you are now (the forge, for Garrick at work)
        later = self.when_said(line + " " + content)
        if later:  # a plan: decided now, through who they are; kept as a record (what, where, when) and recalled when due
            due_day, per = later
            when = ("tomorrow " if due_day == self.v.day + 1 else "" if due_day == self.v.day else "in two days, ") + \
                   ("tonight" if per == "night" and due_day == self.v.day else ("this " if due_day == self.v.day else "") + per)
            a, b = self.info.get("work_hours", [9, 17])
            h = PERIOD_HOUR[PERIODS.index(per)]
            # what for: only a short purpose of their own words ("to look at the mushroom"), never the model's whole sentence
            what = content if content and len(content.split()) <= 8 and not re.search(r"\b(?:suggests?|asks?|wants?|the traveller)\b", content, re.I) else ""
            what = re.sub(r"\s*\b(?:(?:the )?day after tomorrow|tomorrow|tonight|later|this|in the)(?: (?:early )?(?:morning|midday|afternoon|evening|night))?\b", "", what)
            what = re.sub(r"\s+([,.])", r"\1", what).strip(" ,.")
            if re.fullmatch(r"(?:to )?(?:meet|meet up|go|come|see (?:you|each other)|talk|hang out)(?: (?:there|here|together|up))?", what, re.I):
                what = ""  # "to meet" says nothing the place and time don't
            work_names = self.v.life["places"].get(self.info.get("work", ""), {}).get("names", [])
            at_my_work = place in work_names or self.place_named(place) == (work_names[0] if work_names else None)
            if a <= h < b and at_my_work:
                # to meet where you work, while you work: you'll be there anyway (it had refused a meeting at the forge)
                self.mem.promise("plan", "", what, self.v.day, where=place, due_day=due_day, due_period=per)
                return ("they ask to meet you at %s %s%s; you'll be working there then, so yes: say so (they can find you "
                        "at work)" % (place, when, " (%s)" % self.mem.plain(what) if what else ""))
            if a <= h < b:
                self.mem.decide("plan", place, what, "no", "you will be working then", self.v.day)
                return "they ask you to go with them to %s %s, but you will be working then (until %s): say so" % (place, when, hour_words(b))
            score, reason = self.will("accompany", place, 0.2)
            if score < 0:
                self.mem.decide("plan", place, what, "no", reason, self.v.day)
                return "they ask you to go with them to %s %s; you won't (%s): say so plainly" % (place, when, reason)
            self.mem.promise("plan", "", what, self.v.day, where=place, due_day=due_day, due_period=per)
            return ("they ask you to go with them to %s %s (%s); you agree: say so, and say when you'll meet"
                    % (place, when, self.mem.plain(what)))
        if self.at_work():
            a, b = self.info.get("work_hours", [9, 17])
            return "they ask you to walk with them to %s, but you are working until %s: say so" % (place, hour_words(b))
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
            if self.carry_fact(f["value"]):
                continue  # what they carry is the game's to know: kept as a fact, it outlived the hand-over (s2 p17, p21)
            if re.search(r"\b(?:states?|stated|says?|said|asks?|asked|calculates?|calculated|thinks?|notes?|mentions?|"
                         r"replies|replied|suggests?|wonders?|agrees?|argues?)\b(?: that)?", f["value"], re.I) \
                    or len(f["value"].split()) > 16:
                # a paraphrase of what they just said is no fact about who they are ("states that since you only has
                # five horseshoes a dozen is not possible and calculates..."): kept, it was told back in every reply
                # for two days (s3_p22n)
                continue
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
        out = post("/api/chat", {"model": self.v.understand_model, "stream": False, "think": False, "keep_alive": "30m",
                                 "options": {"temperature": 0, "num_predict": 6}, "messages": [{"role": "user", "content": prompt}]})
        m = re.search(r"\d+", out["message"]["content"])
        return min(10, int(m.group())) if m else 0

    # ------------------------------------------------------------ 4-5. recall and reply
    def system_prompt(self, meaning, past):
        v, mem = self.v, self.mem
        lines = [self.persona, ""]
        if self.info.get("history"):
            # your own life, yours to tell when asked (data/life.json villagers.<id>.history): without it the
            # writer's only honest answer was a refusal ('I'm not sure of my family', tcc_p17)
            lines[1:1] = ["Your own life (yours to tell when asked, in your own words): " + self.info["history"]]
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
        if p["name"]:
            lines.append("You are talking with %s, who is right here: speak to them as \"you\", never of %s by name "
                         "as if they were somewhere else." % (p["name"]["value"], p["name"]["value"]))
        lines.append(self.village_line)
        # the context this line needs, no more (2026-11-28): what sits in the prompt becomes a topic, and the model
        # wove in records the talk wasn't about ("I tasted the spiced bread" from a note about bread given to another).
        # Places and directions: only when the talk is about where something is or going somewhere
        about = (meaning or "") + " " + getattr(self, "cur_line", "")
        if not v.diet or re.search(r"\b(?:where|way|which way|direction|road|path|find|found|go|going|head|walk|meet|place|places|near|far|"
                     r"north|south|east|west|left|right|lost)\b", about, re.I) or set(words(about)) & self.place_words:
            lines.append(self.places_line)
        if self.wares_line() and self.trade_talk:  # only when the talk is about trade: otherwise it becomes a tic
            lines.append(self.wares_line())
        # only when the talk is about finding or trading things: a standing line becomes a topic on its own
        # ("if you find iron ore by the gate, bring it back" as a goodbye; eval_recall case 7, 4/10 -> 7/10 without it)
        if v.gathering and (self.trade_talk or re.search(r"\b(?:where|find|found|get|gather|pick|look(?:ing)? for|forage|collect)\b", (meaning or "").lower())):
            # free to pick, nobody's to sell: 'near the village gate' alone became 'for 3 coins each' there, and then
            # 'I don't know who sells it there' (nsa_p18)
            lines.append("Where things are found, free for anyone to pick up (nobody sells them there): %s." % v.gathering)
        if self.job_line():
            lines.append(self.job_line())
        elif not (self.st["offer"] and self.st["offer"]["type"] == "job"):
            lines.append("There is no job between you and them, and they owe you nothing.")
        want = self.curious()
        if want:
            lines.append("Something you'd like to know about them, if the talk allows (ask once, simply): %s." % want)
        if self.st.get("told_name"):
            lines.append("They already know your name.")
        for pr in mem.s["promises"]:
            if pr["kind"] == "their_plan" and pr["state"] == "open" and pr.get("due_day") is not None and pr["due_day"] >= v.day:
                lines.append("What they said they would do (their plan, not yours): %s they said \"%s\" (that is %s %s)." % (
                    mem.when(pr["day"], v.day), pr["what"], "today" if pr["due_day"] == v.day else "tomorrow" if pr["due_day"] == v.day + 1
                    else "later", pr.get("due_period") or ""))
        if self.st["offer"]:
            if self.st["offer"]["type"] == "gift":
                lines.append("They have offered you %s as a gift; they haven't handed it over yet." % self.items_text({self.st["offer"]["item"]: self.st["offer"]["qty"]}))
            else:
                lines.append("You have just offered %s %s; they haven't said yes or no yet." % (mem.display(), self.st["offer"]["text"]))
        # their facts: all of them when the line asks what you know of them or looks back; otherwise those it touches
        line_ = getattr(self, "cur_line", "")
        asks_all = ABOUT_ME.search(line_) or any(re.search(rx, line_.lower()) for rx in SLOT_ASK.values()) or \
            re.search(r"\b(?:remember|recall|forget|forgot|know about me|told you)\b", line_, re.I)
        mlines, eps = mem.render(meaning, v.day, self.name, past=past,
                                 focus=None if asks_all or not v.diet or v.full_memory else (meaning or "") + " " + line_, full=v.full_memory)
        # the memories this turn may not speak of stay out of the prompt (what's in the prompt becomes a topic; the
        # scope check would only reject it): past deals, news from the other villager, plans
        allowed = self.scope_allows()
        others = [o.name.split()[-1] for o in v.villagers.values() if o is not self]
        mlines = [x for x in mlines if v.full_memory or not (
            ("deal" not in allowed and "past" not in allowed and re.search(r"\b(?:sold|bought|paid|gave|brought|traded|job|agreed to bring|turned down)\b", x, re.I)) or
            ("other" not in allowed and any(re.search(r"\b%s\b" % re.escape(o), x) for o in others) and re.search(r"\b(?:told you|gave you a message|message)\b", x)) or
            ("plan" not in allowed and re.search(r"\bplan\b|\byou were to go\b|\basked you to go\b", x, re.I)))]
        if mlines:
            head_ = ("Everything that has passed between you and them (answer from it when they ask or it plainly fits; "
                     "never recite it unasked, and never say it differently from how it is written here):") if v.full_memory \
                else "What you remember (bring it up only when it fits the talk):"
            lines += ["", head_] + ["- " + x for x in mlines]
        elif p["met_day"] is not None:
            lines.append("You remember nothing in particular about them; never make up a shared past.")
        if os.environ.get("VILLAGE_PROMPT", "compact") == "compact":  # the default since 12-01 (paired replays: wrong 18 -> 10 of 332, ok 218 -> 226; VILLAGE_PROMPT=full for the old rules)
            # four rules, not twenty (12-01, off by default until measured): small models drop instructions past ~5-6
            # at once (arXiv 2608.12426, WildIFEval); the rest is held by code after the reply (truth, prices, claims,
            # arrangements, voice). "If asked, say plainly you don't know" is gone: it was the 8% "I don't know" fillers
            lines += ["", "How to answer: as yourself, to what they just said, in one or two short sentences of plain "
                      "spoken words. The note after their line says what really happened or what you decided: go by it. "
                      "Facts (who gave, paid or said what, what happened, what was agreed) only as written here; your own "
                      "opinions, feelings and guesses are yours to give, about anyone, and play along with jokes and riddles. "
                      "Only words, no *actions*."]
            # facts vs opinions (12-01): "of deals, people and the past, say only what is written here" became "I can't
            # tell you what I think of her" and "I can't say why eggs don't tell jokes" (tch_p19/p20, empty notes)
            return "\n".join(lines), eps
        lines += ["", "What you don't know: anything about them beyond the above; any person, place or event not named "
                  "here. If asked, say plainly you don't know; never make one up, and never say a name or face seems familiar.",
                  "", "Talk like a real person: answer what they just said (all of it: if they ask two things, answer both), in one or two short sentences, in plain everyday "
                  "words (no poetic images, no weather talk unless they bring it up). Answer questions, return a greeting, "
                  "give your name when they give theirs. Don't push your wares unless they ask. Never ask for or mention "
                  "money they don't owe you. Only words: no *actions* or stage directions. You can't do big sums in "
                  "your head. Use plain old village words, never modern ones or slang, even if they do. Don't invent "
                  "arrangements of your own (meetings, setting things aside); if they suggest one, the note beside "
                  "their line says what you decided, so answer as yourself. You can offer only what is said here to be yours to offer (your "
                  "wares, your one job): no rooms, meals or favours of your own, and never say you did something "
                  "elsewhere that isn't written here."]
        return "\n".join(lines), eps

    def reread(self, reply, msgs, said):
        """The reply read back against everything the villager was given (who they are, memories, this turn's
        facts, the talk so far): anything in it false or unsupported? (ok, the false part). Checking a reply against
        its context is easier than writing one that keeps to it (the draft check, 2026-11-28)."""
        talk = "\n".join("%s: %s" % ("Traveller" if m["role"] == "user" else self.name, m["content"]) for m in msgs[1:-1][-8:])
        who = ("The speaker is %s, talking to the traveller; a reply that speaks as anyone else, or of %s as someone else, "
               "is false. " % (self.name, self.name.split()[-1]))
        ask = (who + "Below is everything the villager knows right now, then the reply they are about to say. Judge only "
               "the reply. Is anything in it false, or not supported by what the villager knows: who gave or paid what, "
               "prices, what they sell or have, what someone else said or did, plans, the traveller's own details, an "
               "event that never happened, or speaking as someone else? Small talk, feelings and opinions are fine.\n\n"
               "WHAT THE VILLAGER KNOWS:\n%s\n\nTHE TALK SO FAR:\n%s\n\nTHE TRAVELLER JUST SAID (with the game's note, which is true: it says what really happened and what is owed):\n%s\n\n"
               "THE REPLY:\n%s\n\nAnswer with JSON only: {\"ok\": true} or {\"ok\": false, \"bad\": \"<the false words>\", "
               "\"why\": \"<what is true instead>\"}" % (msgs[0]["content"], talk or "(nothing yet)", said, reply))
        try:
            out = post("/api/chat", {"model": self.v.understand_model, "stream": False, "think": False, "keep_alive": "30m",
                                     "format": {"type": "object", "properties": {"ok": {"type": "boolean"}, "bad": {"type": "string"},
                                                                                 "why": {"type": "string"}}, "required": ["ok"]},
                                     "options": {"temperature": 0, "num_ctx": 6144, "num_predict": 120},
                                     "messages": [{"role": "user", "content": ask}]})
            j = json.loads(out["message"]["content"])
        except Exception:
            return True, ""
        if j.get("ok", True):
            return True, ""
        return False, ("%s (%s)" % (j.get("bad", ""), j.get("why", ""))).strip()

    def touches_state(self, reply):
        """Does the reply speak of game state at all: things, coins, people, plans, the past, the traveller's own
        details, or someone speaking as someone?"""
        low = reply.lower()
        every = "|".join(re.escape(a) for i, it in self.cat.items() for a in set(it.get("aliases", []) + [it["name"]]))
        names = "|".join(re.escape(o.name.split()[-1].lower()) for o in self.v.villagers.values())
        return bool(re.search(r"\b(?:%s|%s|coins?|\d+|sell|sold|buy|bought|pay|paid|owe|job|work|plan|meet|tomorrow|tonight|"
                              r"yesterday|earlier|ago|before|told|said|you'?re from|your \w+|you (?:were|used|came|have|had|got|gave|brought))\b"
                              % (every, names), low))

    def draft_until_clean(self, reply, msgs, said):
        """Draft until clean: a reply the reread finds false is written again with the false part named, twice at
        most; then the sentences holding the false words go. Most replies pass the first time."""
        self.draft_log = []
        for _ in range(2):
            ok, bad = self.reread(reply, msgs, said)
            if ok:
                return reply
            self.draft_log.append((reply, bad))
            again = self.generate(msgs[:-1] + [{"role": "user", "content": said + "\n(Not that: %s is not true. Say it again, keeping only to what you know.)" % bad}])
            if again and not self.check(again):
                reply = again
        ok, bad = self.reread(reply, msgs, said)
        if ok:
            return reply
        self.draft_log.append((reply, bad))
        badw = bad.split(" (")[0].strip().lower()[:40]
        kept = [x for x in re.split(r"(?<=[.!?])\s+", reply) if not (badw and badw in x.lower())]
        return " ".join(kept) if kept and kept != [reply] else self.safe_line(msgs, said)

    def generate(self, msgs):
        # thinking (Village think=): hybrid models (Qwen3.5 9B) work through it first; its tokens need room of their own
        think = bool(self.v.think)
        out = post("/api/chat", {"model": self.v.model, "stream": False, "think": think, "keep_alive": "30m",
                                 "options": {"temperature": 0.7, "num_ctx": 6144 if think or self.v.full_memory else 4096, "num_predict": 1200 if think else 90},
                                 "messages": msgs})
        text = tidy(out["message"]["content"], out.get("done_reason") == "length")
        self.gens = getattr(self, "gens", []) + [([dict(x) for x in msgs], text)]  # each call this turn (training records)
        return text

    def check_truth(self, reply):
        if FAMILIAR.search(reply):
            return "you were never told of this: don't say it sounds familiar or that you've heard of it"
        # a villager by a role nobody has spoken of ("like the village gatekeeper's", "the miller says"): the people of
        # the village are the ones the game names; one who came up in the talk or the game's own words is fine
        said = (" ".join([getattr(self, "system", "") or "", getattr(self, "cur_line", "")] + [t for _, t in self.history])).lower()
        for m in re.finditer(r"\b(?:the|our|your|that|old)\s+(?:village\s+|old\s+)?(%s)\b" % VILLAGE_ROLES, reply, re.I):
            role = m.group(1).lower()
            if role not in self.v.world.role_phrases and not re.search(r"\b%s\b" % re.escape(role), said):
                return ("there is no %s in the village that you know of: speak only of the people you know (%s)"
                        % (role, ", ".join(o.name for o in self.v.villagers.values() if o is not self)))
        known = set(self.v.world.people) | self.v.world.here
        nm = self.mem.person()["name"]
        if nm:
            known.add(nm["value"].lower())
        for who in re.findall(r"\b(?:heard (?:of|about)|know|knew|seen|met|remember|recall|recognise|recognize)\s+([A-Z][a-z]+)\b", reply):
            if who.lower() not in known and not re.search(r"\b(?:not|never|n't)\b[^.!?]{0,20}$", reply[:reply.find(who)].lower()):
                return "you don't know anyone called %s: say so plainly" % who
        return None

    def check_state(self, reply):
        """What the reply says happened or stands between you must be what the game did and holds."""
        w = self.check_ways(reply) or self.check_scope(reply)
        if w:
            return w
        # who turned a plan down: the records say it was me; "you said no" flips it
        mine_no = [d for d in self.mem.s["decisions"] if d["type"] == "plan" and d["outcome"] == "no" and self.v.day - d["day"] <= 3]
        if mine_no and re.search(r"\byou (?:said no|refused|turned (?:me|it|that) down|wouldn'?t come|didn'?t want to)\b", reply, re.I):
            return "it was you who said no to their plan (%s), not them: say it the right way round" % mine_no[-1]["reason"]
        # a meeting promised is a plan, and plans are the game's: only one agreed now or still open ("See you at the
        # forge this afternoon" in a goodbye, "I'll come by later" to an invitation nobody decided)
        promise = re.search(r"\b(?:i'?ll|i will|we'?ll|we will|let'?s|we can)\s+(?:meet|come by|come over|come round|stop by|drop by|"
                            r"swing by|join you|be there|go with you|walk with you|see you (?:there|at))\b|\bsee you at (?:the |your |my )?[a-z]+|"
                            r"\bmeet (?:you |me )?(?:here|there|at)\b", reply, re.I)
        agreed_now = re.search(r"\byou agree\b|\bso yes\b", getattr(self, "last_note", "") or "") and \
            re.search(r"\b(?:go with them|walk with them|meet you)\b", getattr(self, "last_note", "") or "")
        open_plan = any(pr["kind"] == "plan" and pr["state"] == "open" for pr in self.mem.s["promises"])
        # a deal turned down: each keeps their own ("I'll keep the bread" of the bread they wouldn't sell you)
        d = getattr(self, "declined", None)
        if d and d.get("item") in self.cat:
            alt = "|".join(re.escape(a) for a in sorted(set([self.cat[d["item"]]["name"]] + self.cat[d["item"]].get("aliases", [])), key=len, reverse=True))
            mine_kept = re.search(r"\bi(?:'ll| will)? keep (?:the |my |your |those |that )?(?:\w+ ){0,2}(?:%s)\b" % alt, reply, re.I)
            you_kept = re.search(r"\byou(?:'ll| will| can)? keep (?:the |my |those |that )?(?:\w+ ){0,2}(?:%s)\b" % alt, reply, re.I) \
                and not re.search(r"\byou(?:'ll| will| can)? keep your\b", reply, re.I)
            if (d["type"] == "sell" and mine_kept) or (d["type"] == "buy" and you_kept):
                return ("the deal is off and each keeps their own: the %s stays with %s; say it that way round"
                        % (self.cat[d["item"]]["name"], "them" if d["type"] == "sell" else "you"))
        if promise and not agreed_now and not open_plan:
            return ("you have agreed to no meeting with them: don't promise to meet, come by or see them anywhere; if "
                    "they asked, the answer is in what just happened")
        if not self.moved and CLAIMS.search(reply):
            return "nothing has changed hands just now: don't say anything was paid, handed over or settled"
        for it in self.received:
            names = ["coins", "coin"] if it == "coin" else [a for a in self.cat[it].get("aliases", []) + [self.cat[it]["name"]]]
            alt = "|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True))
            if re.search(r"\b(?:take|here(?:'s| is| are)|keep) (?:your |the |back )?(?:[a-z]+ ){0,5}(?:%s)\b|\b(?:%s)\b[^.!?;,]{0,30}\b(?:are|is) yours\b" % (alt, alt), reply, re.I) \
                    or re.search(r"\byou took (?:my|the)\b(?:(?!\bfor\b)[^.!?]){0,30}\b(?:%s)\b" % alt, reply, re.I):
                return ("you just received the %s: it is yours now, not theirs; say who has what the right way round"
                        % ("coins" if it == "coin" else self.cat[it]["name"]))
        if self.moved and re.search(r"\byou don'?t owe me\b|\bkeep your (?:things|ore|goods|stuff)\b|\bno deal\b|\bi (?:didn'?t|did not) (?:take|get|ask)\b|\bhanded me nothing\b", reply, re.I):
            return "the exchange just happened (you have their things and they have yours): confirm it, don't deny it"
        for it in self.gave:  # what you just handed over is not yours any more ("six coins in my bag" after paying)
            names = ["coins", "coin"] if it == "coin" else self.cat[it].get("aliases", []) + [self.cat[it]["name"]]
            alt = "|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True))
            if re.search(r"\b(?:%s)\b[^.!?]{0,20}\b(?:in my|into my|are mine|is mine)\b|\b(?:i(?:'ve)? got|i have|i'll keep|in my (?:bag|purse|pocket|hand)) (?:your |the |my )?[^.!?]{0,12}\b(?:%s)\b" % (alt, alt), reply, re.I):
                return ("you just handed over the %s: it is theirs now, not yours; say who has what the right way round"
                        % ("coins" if it == "coin" else self.cat[it]["name"]))
        for k, vil in self.v.villagers.items():
            if vil is self:
                continue
            short = vil.name.split()[-1]
            # what the other villager said or did, reported: only with a fresh record of it (today or yesterday);
            # "Garrick sends his regards for those nails" when they haven't met since is made up
            report = (r"\b(?:%s|she|he)\b[^.!?]{0,15}\b(?:already knows|knows|told|tells|mentioned|said|says|sends?|sent|"
                      r"promised|agreed|answered|asked|wants|wanted|thinks|thought|heard|passed|gave|bought|sold|came by|"
                      r"stopped by|was (?:here|by)|visited|spoke|talked)\b|\b(?:%s's|his|her) (?:regards|greetings|thanks|word|news)\b"
                      % (re.escape(short), re.escape(short)))
            fresh = [h for h in self.mem.s.get("heard", []) if h["from"] == vil.name and self.v.day - h["day"] <= 1]
            for sent in re.split(r"(?<=[.!?])\s+", reply):
                if re.search(r"\b%s\b" % re.escape(short), sent, re.I) and re.search(report, sent, re.I) \
                        and not fresh and (self.mem.person()["name"] or {}).get("source") != vil.name \
                        and not re.search(r"\b(?:i|we) (?:told|asked|passed|gave)\b|\bif\b|\bwill\b|\bwould\b|\?", sent, re.I):
                    return "%s has told you nothing new about them: don't say what %s said, sent or did" % (short, short)
        low = reply.lower()
        for i in self.sells:
            if i not in self.cat or self.st["stock"].get(i, 0) <= 0:
                continue
            alts = "|".join(re.escape(a) for a in sorted(set(self.cat[i].get("aliases", []) + [self.cat[i]["name"]]), key=len, reverse=True))
            if re.search(r"\b(?:no|none of the|out of)\b[^.!?]{0,15}\b(?:%s)\b|\b(?:%s)\b[^.!?]{0,25}\b(?:none left|all gone|sold out)\b|"
                         r"\bi (?:have|got) (?:none|nothing) to sell\b|\bmy stock is low\b|\bnothing (?:left )?to sell\b" % (alts, alts), low):
                return "you have %d %s to sell: don't say you have none" % (self.st["stock"][i], self.cat[i]["name"])
        if not self.moved:
            every = "|".join(re.escape(a) for i, it in self.cat.items() if i != "coin" for a in set(it.get("aliases", []) + [it["name"]]))
            if re.search(r"\byou(?:'ve| have| got)(?: got)? (?:the|your|my|that)(?: [a-z]+)? (?:%s)\b(?! (?:for|at)\b)" % every, low) \
                    and not re.search(r"\b(?:if|when|once|do|will)\b[^.!?]{0,12}\byou(?:'ve| have| got)", low):
                return "nothing changed hands just now: don't say they have it"
        m = OFFSTAGE.search(reply)
        if m and not re.match(r"\s*(?:you|me)\b", reply[m.end():]):  # "as I told you" is about this talk
            # the ones told a message: a plan kept has no one it went to ("to_whom" empty), and says nothing done offstage
            done = [pr["to_whom"].split()[-1].lower() for pr in self.mem.s["promises"]
                    if pr["kind"] == "pass_message" and pr["to_whom"].strip() and pr["state"] in ("kept", "moot")]
            after = reply[m.end():m.end() + 40].lower()
            if not any(d in after for d in done) and not (done and re.match(r"\s*(?:him|her|them)\b", after)):
                return "you have not done that: don't say you did or arranged anything you didn't do"
        j, o = self.st["job"], self.st["offer"]
        if re.search(r"\bdebts?\b", reply, re.I):
            return "there are no debts between you (a job is a job, paid when it's done): don't speak of a debt"
        if not (j and j["status"] == "accepted") and (re.search(r"\byou (?:still )?owe me\b", reply, re.I) or
                                                     not (o and o["type"] == "job") and JOB_CLAIM.search(reply)):
            return "there is no job or debt between you: don't speak as if they owe you work, goods or money"
        return None

    def deal_records(self):
        """Every hand-over between you: (thing, how many, coins, way), way 'theirs_to_me' (they gave it, I paid) or
        'mine_to_them'; what moved in this very line included."""
        out = []
        for e in self.mem.person()["episodes"]:
            t = e["text"]
            if e["type"] not in ("traded", "job_done", "job_part", "gave"):
                continue
            way = "mine_to_them" if re.search(r"\bbought .+ from you\b", t) else "theirs_to_me"
            nums = [int(n) for n in re.findall(r"\d+", t)]
            coins = int(re.search(r"(\d+) coins", t).group(1)) if re.search(r"(\d+) coins", t) else None
            for it in self.v.world.items_named(t):
                if it != "coin":
                    out.append((it, nums[0] if nums else None, coins, way))
        for it in self.received:
            if it != "coin":
                out.append((it, None, None, "theirs_to_me"))
        for it in self.gave:
            if it != "coin":
                out.append((it, None, None, "mine_to_them"))
        return out

    def check_ways(self, reply):
        """A thing said to have gone the other way from the records (who gave it, who paid), clause by clause: the
        deal a clause speaks of is the one its numbers fit, or the thing's only way when it went one way."""
        recs = self.deal_records()
        if not recs:
            return None
        for clause in re.split(r"[.!?;]|,\s*(?:and|but|while|so)\b|\band then\b|\bwhile\b", reply):
            low = digits(clause.lower())
            said = {int(n) for n in re.findall(r"\d+", low)}
            for it in {r_[0] for r_ in recs}:
                alts = "|".join(re.escape(a) for a in sorted(set([self.cat[it]["name"]] + self.cat[it].get("aliases", [])), key=len, reverse=True))
                if not re.search(r"\b(?:%s)\b" % alts, low):
                    continue
                mine = [r_ for r_ in recs if r_[0] == it]
                fit = [r_ for r_ in mine if said & {r_[1], r_[2]} - {None}]
                ways = {r_[3] for r_ in (fit or mine)}
                if len(ways) != 1:
                    continue  # it went both ways and the clause doesn't say which deal: any account may be right
                way = ways.pop()
                if way == "theirs_to_me":  # they gave it to me, and I paid
                    # the coins said to go the same way as the goods: "you gave nine coins for three iron ore" (they sold it, 12-02)
                    wrong = (r"\bi (?:gave|sold|handed|brought) (?:you|ye)\b|\byou (?:bought|took)\b|\byou paid me\b|\bpa(?:id|ying|y|ys) me\b|"
                             r"\byou (?:gave|paid|handed)(?: me)? (?:the |\d+ )?coins?\b|"
                             + (r"\byou(?:'ve| have| got)(?: got)? (?:the |your |my |those |that )?(?:\w+ ){0,2}(?:%s)\b|" % alts if it in self.received else "") +
                             r"\b(?:here(?:'s| is| are)|there (?:is|are)) (?:the |your |some )?[^.?!]{0,20}\bfor you\b|\b(?:%s)\b[^.?!]{0,6}\bfor you\b|\bbought [^.?!]{0,25}from me\b|"
                             # handing it to them ("here's your 3 iron ore") when it came from them ("I'll take your ore" is right)
                             r"\bhere(?:'s| is| are) (?:your|the|these|those) (?:\d+ )?(?:\w+ ){0,2}(?:%s)\b" % (alts, alts))
                else:  # I gave it to them, and they paid
                    wrong = (r"\byou (?:gave|sold|handed|brought) me\b|\bi (?:bought|took)\b|\bi paid (?:you|ye)\b|\bbought [^.?!]{0,25}from you\b|"
                             r"\bi (?:gave|paid|handed)(?: you)? (?:the |\d+ )?coins?\b|"
                             r"\b(?:that|the|this) (?:%s) is mine\b|"
                             # coins going back to them ("take that horseshoe and the 8 coins you paid")
                             r"\btake\b[^.?!]{0,40}\bcoins\b|\bhere(?:'s| are) (?:your |the )?(?:\d+ )?coins\b|\b(?:give|hand)(?:ing)? you (?:back )?(?:the |your )?(?:\d+ )?coins\b" % alts)
                if re.search(wrong, low):
                    return ("the %s went %s: say it the right way round (who gave it, who paid)" %
                            (self.cat[it]["name"], "from them to you, and you paid them" if way == "theirs_to_me" else "from you to them, and they paid you"))
        # theirs now and never mine: "that iron ore is mine to sell" while they carry it and I have none
        for i in self.v.world.items_named(reply):
            alts = "|".join(re.escape(a) for a in sorted(set([self.cat[i]["name"]] + self.cat[i].get("aliases", [])), key=len, reverse=True))
            if self.v.inv.get(i, 0) > 0 and self.st["stock"].get(i, 0) <= 0 and re.search(r"\b(?:that|the|this|those) (?:%s) (?:is|are) mine\b|\bmy (?:%s)\b" % (alts, alts), reply.lower()):
                return "the %s is theirs (they carry it; you have none): don't call it yours" % self.cat[i]["name"]
        return None

    def scope_allows(self):
        """The kinds of game state this turn may speak of: those its facts or its decision cover (deny by default)."""
        keys = {k for _, b in self.facts for k in b}
        note = (getattr(self, "last_note", "") or "").lower()
        ok = set()
        if self.moved or keys & {"DEALS", "THING", "PRICE", "PAY", "GOT", "LEFT", "WARES", "WANTS", "STOCK"} or \
                re.search(r"\b(?:deal|job|trade|sell|buy|pay|paid|price|coins?|wares|gift|hand|swap|owe)\b", note):
            ok.add("deal")
        if keys & {"NEWS", "DONE", "WHO"} or any(o.name.split()[-1].lower() in note for o in self.v.villagers.values() if o is not self):
            ok.add("other")
        due_now = any(pr["kind"] == "plan" and pr["state"] == "open" and pr.get("due_day") in (self.v.day, self.v.day + 1)
                      for pr in self.mem.s["promises"])  # a plan due today or tomorrow is live, not the past
        if "PLANS" in keys or due_now or re.search(r"\b(?:plan|plans|meet|go with them|walk with them|agreed to go)\b", note):
            ok.add("plan")
        if "ABOUT" in keys or re.search(r"\b(?:remember about them|know of them|their name|what you remember)\b", note):
            ok.add("them")
        if keys & TOLD_KINDS or re.search(r"\b(?:what really happened|they speak of|remember|past dealings)\b", note):
            ok.add("past")
        return ok

    def check_scope(self, reply):
        """Deny by default: a sentence that speaks of game state (a deal or payment, what the other villager said or
        did, a plan, the player's own details, a past event) only where this turn's facts or decision cover it; the
        model's own account of state had been the largest source of false replies (rounds 11-14). Returns a note on
        the first sentence out of scope, or None."""
        ok = self.scope_allows()
        every = "|".join(re.escape(a) for i, it in self.cat.items() if i != "coin" for a in set(it.get("aliases", []) + [it["name"]]))
        others = [o.name.split()[-1] for o in self.v.villagers.values() if o is not self]
        p = self.mem.person()
        known = " ".join([v["value"] for vals in p["slots"].values() for v in vals] + [e["text"] for e in p["episodes"]] +
                         [getattr(self, "cur_line", "")]).lower()
        for sent in re.split(r"(?<=[.!?])\s+", reply):
            low = sent.lower()
            deal = re.search(r"\b(?:%s|coins?)\b" % every, low) and re.search(
                r"\b(?:sold|bought|paid|gave|given|took|taken|traded|owed?|handed|brought|is yours|are yours|yours now|mine now|settled)\b", low)
            if deal and "deal" not in ok and "past" not in ok:
                return "you can't speak here of anything being sold, bought, paid or handed over: leave it out"
            for o in others:
                if re.search(r"\b%s\b" % re.escape(o.lower()), low) and re.search(
                        r"\b(?:said|says|told|tells|mentioned|asked|passed|sent|sends|gave|wants|wanted|thinks|knows|agreed|promised|regards|word)\b", low) \
                        and "other" not in ok and not re.search(r"\b(?:i'?ll|i will|i shall|i can|i could)\s+(?:tell|ask|pass|give)\b", low):
                    return "you have no news from %s here: don't say what %s said, knows or did" % (o, o)
            if re.search(r"\b(?:we|you and i)\s+(?:agreed|planned|said we'?d|are meeting|will meet|were to meet|meet)\b|\bour plan\b|\bas (?:we )?(?:planned|agreed)\b", low) \
                    and "plan" not in ok:
                return "there is no plan between you to speak of here: leave plans out"
            m = re.search(r"\byou told me\b|\byou said you\b|\byou(?:'re| are) from\b|\byou come from\b|\byou used to\b|\byour (?:brother|sister|mother|father|family|work|trade|home|cat|dog|wife|husband|son|daughter|cousin|aunt|uncle)\b", low)
            if m and "them" not in ok and "past" not in ok:
                rest = set(words(low[m.end():])) - {"the", "a", "an", "and", "to", "of", "in", "is", "was", "you", "your", "me", "my", "i", "that", "it"}
                if not rest & set(words(known)):
                    return "you know nothing of that about them: don't say it"
            if re.search(r"\b(?:yesterday|earlier today|last time|the other day|(?:two|three|\d+) days ago|before you left)\b", low) and \
                    re.search(r"\b(?:you|we)\s+(?:\w+\s+)?(?:sold|bought|paid|gave|took|brought|asked|told|said|agreed|came|went|met|traded)\b", low) \
                    and not ok & {"past", "deal", "plan", "them", "other"}:
                return "don't tell of what happened before here: answer what they just said"
        return None

    def check_price(self, reply):
        """A price said in the reply must be the game's: each, or a total the game quoted, or the job's pay; said
        beside a thing, it must be that thing's (or the deal on the table); and you buy only what you buy."""
        o = self.st["offer"]
        for sent in re.split(r"(?<=[.!?;])\s+", reply):
            item = self.v.world.item_in(sent)[0]
            if not item:
                continue
            if re.search(r"\bi(?:'ll| will|'d| would)? (?:buy|pay you|take) \b", sent, re.I) and item not in self.buys:
                return "you don't buy %s: say so, and offer nothing for it" % self.cat[item]["name"]
            sellv = re.search(r"\b(?:cost|costs|charge|charged|take|took|sell|sold|selling|price|asking|yours for|for sale|from me)\b", sent, re.I)
            buyv = re.search(r"\b(?:pay|paid|give you|buy|bought|buying|from you)\b", sent, re.I)
            if not sellv and not buyv and o and o.get("item") == item:  # the deal on the table says which way
                sellv, buyv = (o["type"] == "buy"), (o["type"] == "sell")
            units = ([self.price(item)] if item in self.sells and (sellv or not buyv) else []) + \
                    ([self.pay_price(item)] if item in self.buys and (buyv or not sellv) else [])
            ok = {n * p for n in range(1, 7) for p in (units or [self.price(item), self.pay_price(item)])}
            if o and o["type"] in ("buy", "sell"):
                ok.add(o["cost"])
            ok |= {t["reward"].get("coin", 0) for t in self.jobs if item in t["requires"]}
            ok |= {int(n) for n in re.findall(r"\d+", self.last_note or "")}
            nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
                    "ten": 10, "twelve": 12, "fifteen": 15, "twenty": 20}
            for m in re.finditer(r"\b(\d+|%s)\s+(?:gold\s+)?coins\b|\b(?:a|one|single) coin\b" % "|".join(nums), sent.lower()):
                v = 1 if not m.group(1) else int(m.group(1)) if m.group(1).isdigit() else nums[m.group(1)]
                if v not in ok:
                    nm = self.cat[item]["name"]
                    have = ("you sell it for %d each" % self.price(item)) if item in self.sells else \
                           ("you pay %d each for it" % self.pay_price(item)) if item in self.buys else "you don't trade in it"
                    return "%d coins is not your price for %s (%s): say only the real price" % (v, nm, have)
        ok = {self.price(i) for i in self.sells if i in self.cat} | {self.pay_price(i) for i in self.buys if i in self.cat}
        o, j = self.st["offer"], self.st["job"]
        if o and o["type"] in ("buy", "sell"):
            ok.add(o["cost"])
        for t in self.jobs:
            ok.add(t["reward"].get("coin", 0))
        ok |= {int(n) for n in re.findall(r"\d+", self.last_note or "")}
        ok.add(self.v.inv.get("coin", 0))  # "you have 36 coins" is their purse, not a price
        nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "eleven": 11, "twelve": 12, "fifteen": 15, "sixteen": 16, "eighteen": 18, "twenty": 20, "thirty": 30}
        for m in re.finditer(r"\b(\d+|%s)(?:-[a-z]+)?\s+(?:gold\s+)?coins\b|\b(a|one) coin\b" % "|".join(nums), reply.lower()):
            n = m.group(1) or m.group(2)
            v = int(n) if n.isdigit() else nums.get(n, 1)
            if v not in ok:
                quote = "; ".join("%s %d" % (self.cat[i]["name"], self.price(i)) for i in self.sells if i in self.cat)
                return ("%d coins is not a price of yours: say only the real prices (you sell: %s each)%s"
                        % (v, quote or "nothing", "; the deal on the table is %d coins" % o["cost"] if o and o["type"] in ("buy", "sell") else ""))
        return None

    def name_rx(self, full):
        """A villager's name as said, with any title of theirs before it ("Maren", "Elder Maren"): from the data."""
        parts = full.split()
        return (r"(?:%s\s+)?" % "|".join(map(re.escape, parts[:-1])) if len(parts) > 1 else "") + re.escape(parts[-1])

    def check_who(self, reply):
        """The person in front of you is 'you', and what is theirs (their sore knee) is not yours."""
        pn = (self.mem.person()["name"] or {}).get("value")
        if pn:
            for m in re.finditer(r"\b%s\b('s)?(\s+[a-z]+)?" % re.escape(pn), reply):
                before = reply[:m.start()].rstrip().lower()
                vocative = re.search(r"(?:^|[.!?,;:—-]|\b(?:hello|hi|hey|thanks|thank you|morning|mornin'?|evening|well|ah|"
                                     r"oh|now|look|listen|dear|yes|no|aye|so|right|sorry|welcome|goodbye|bye|night))$", before)
                # spoken to only when a comma or the end follows the name ("Clara, ..." / "..., Clara."): "Clara paid me"
                # at the start of a sentence speaks of them
                addressed = vocative and re.match(r"\s*(?:[,.!?;:—-]|$)", reply[m.start() + len(pn):])
                if m.group(1) or (m.group(2) and not addressed):
                    return ("you are talking to %s right now: say \"you\" to them, never \"%s ...\" as if they were "
                            "somewhere else" % (pn, pn))
        # one's own name is not said to the other ("Garrick, that's a hard job" said by Garrick to Toby)
        own = self.name_rx(self.name)
        if re.search(r"(?:^|[.!?]\s+)%s,\s|,\s*%s\s*[.!?]" % (own, own), reply, re.I):
            return "%s is your own name: say theirs (%s) or none" % (self.name.split()[-1], pn or "you don't know it yet")
        # word is passed to someone else, never to yourself ("I'll pass word to Garrick", said by Garrick)
        if re.search(r"\b(?:tell|telling|pass(?:ing)? (?:it |that |this |the word |word |your (?:message|word|news) )?(?:on |along )?to|"
                     r"let|give (?:it|this|that|the message) to|send (?:word|it) to)\s+%s\b" % own, reply, re.I):
            others_ = [o.name for o in self.v.villagers.values() if o is not self]
            return "you are %s: the word goes to %s, not to yourself" % (self.name, " or ".join(others_) or "someone else")
        # the other villager isn't here: never spoken to by name ("Sleep well now, Maren." said to Sam)
        for k, vil in self.v.villagers.items():
            if vil is self:
                continue
            short = self.name_rx(vil.name)
            if re.search(r",\s*%s\s*[.!?]|(?:^|[.!?]\s+)%s,\s" % (short, short), reply, re.I):
                return "you are talking to %s, not %s: don't call them by %s's name" % (pn or "the traveller", vil.name, vil.name.split()[-1])
        # what is theirs stays theirs ("my left knee" in their line, "my damp knee" in yours): the words after "my",
        # whatever the adjectives, in this line and earlier ones
        mine = lambda t: {w for m in re.finditer(r"\bmy\s+((?:[a-z']+\s+){0,2}[a-z']+)", t.lower()) for w in m.group(1).split()} - MY_COMMON
        theirs = set()
        for who, t in self.history + [("player", getattr(self, "cur_line", ""))]:
            if who == "player":
                theirs |= mine(t)
        for e in self.mem.person()["episodes"]:
            theirs |= set(re.findall(r"\b(?:their|the traveller's)\s+" + THEIR_THINGS, e["text"].lower()))
        # and what they told you of themselves ("hung Garrick's horseshoe over their cottage door": the door is theirs)
        for vals in self.mem.person()["slots"].values():
            for v_ in vals:
                for m_ in re.finditer(r"\b(?:their|the traveller's|my)\s+((?:[a-z']+\s+){0,2}[a-z']+)", v_["value"].lower()):
                    theirs |= set(m_.group(1).split()) - MY_COMMON
        theirs -= NOT_THINGS | set(words(self.persona))
        for m in re.finditer(r"\bmy\s+((?:[a-z']+\s+){0,2}[a-z']+)", reply.lower()):
            x = next((w for w in m.group(1).split() if w in theirs), None)
            if x:
                return "the %s is theirs (they told you about their %s), not yours: don't speak of it as your own" % (x, x)
        # nor the other villager's ("Maren's door", "her cottage door" of Tessa's door), unless that one has such a
        # thing of their own (a village place, their own trade)
        theirs_too = set()
        for o in self.v.villagers.values():
            if o is not self:
                theirs_too |= set(words(o.persona))
        for pl in self.v.life.get("places", {}).values():
            for n in pl.get("names", []):
                theirs_too |= set(words(n))
        others = "|".join(re.escape(n.lower()) for o in self.v.villagers.values() if o is not self for n in {o.name, o.name.split()[-1]})
        for m in re.finditer(r"\b(?:his|her|(?:%s)'s)\s+((?:[a-z']+\s+){0,2}[a-z']+)" % others, reply.lower()):
            x = next((w for w in m.group(1).split() if w in theirs and w not in theirs_too), None)
            if x:
                return ("the %s is theirs (the one you're talking to told you about their %s), not anyone else's: say "
                        "\"your %s\"" % (x, x, x))
        # where they're from is theirs: not yours, nor another's ("Garrick is from Thornfield" of Tessa's Thornfield)
        home = {w for v in self.mem.person()["slots"].get("from", []) for w in words(v["value"])
                if len(w) > 3 and w not in {"from", "here", "there", "near", "with", "village", "town", "home", "somewhere",
                                            "unknown", "moved", "came", "back", "they", "their", "away", "road", "parts"}}
        if home:
            others = "|".join(re.escape(n) for o in self.v.villagers.values() if o is not self
                              for n in {o.name, o.name.split()[-1]})
            low = reply.lower()
            for m in re.finditer(r"\b(i(?:'m| am| was)|i (?:come|came|grew up)|my (?:home|people|kin|family)(?: is| are| was| were)?|"
                                 r"(?:he|she)(?:'s| is| was)|(?:he|she) (?:comes|came|grew up)|(?:%s)(?:'s| is| was| comes| came)?)"
                                 r"\s+(?:(?!you\b|your\b|ye\b|u\b)\w+\s+){0,3}?from\s+((?:\w+\s+){0,3}\w+)" % others.lower(), low):
                if set(words(m.group(2))) & home:
                    return ("%s is where THEY (the one you're talking to) are from, not you or anyone else: say it of them "
                            "(\"you're from ...\") or not at all" % m.group(2).split()[-1].capitalize())
        return None

    def check_voice(self, reply, system=""):
        if not reply.strip():
            return "answer them in words"
        own = self.name_rx(self.name)
        if re.search(r"(?:^|[.!?]\s+)%s\s+[a-z]+s\b(?!\s+(?:is|was))|\b(?:he|she) (?:wipes|grunts|nods|sighs|turns|looks|smiles|shrugs)\b|^\s*[\"“]|[\"”]\s*(?:he|she) (?:says|said)" % own, reply, re.I) \
                and not re.search(r"(?:^|[.!?]\s+)%s\s+(?:is|was|has|says)\s+(?:my|the) name\b" % own, reply, re.I):
            # "Garrick grunts, wiping soot from his forehead... 'Toby.'": the villager tells of himself; he only speaks
            return "speak only as yourself, in your own words: no telling of what you do, no quotes"
        big = [n for n in re.findall(r"\d[\d,]*", reply) if int(n.replace(",", "") or 0) >= 100 and n not in system]
        if big or re.search(r"\b(?:hundred|thousand)\b", reply, re.I) and not re.search(r"\b(?:hundred|thousand)\b", system, re.I):
            return "you can't work out sums like that in your head: say so plainly, don't give a number"
        for w in words(reply):
            if w in MODERN and not re.search(r"[\"'“‘]%s[\"'”’]" % re.escape(w), reply, re.I):
                return "\"%s\" is not a word from your world: say it the way an old villager would" % w
        m = MODERN_PHRASES.search(reply)
        if m:
            return "\"%s\" is not how anyone in your world talks: say it the old way" % m.group(0)
        return None

    def check(self, reply):
        truth = self.check_truth(reply)
        if truth:
            return truth
        gap = self.uncovered(reply) if getattr(self, "_cover_free", True) else None
        if gap:  # the reply leaves a part of their line unanswered (a reply plan's part with no answer of the game's)
            return 'you left this part of what they said unanswered: "%s"; answer it too, as yourself, briefly' % gap
        for c in (self.check_state(reply), self.check_price(reply), self.check_who(reply), self.check_voice(reply, getattr(self, "system", ""))):
            if c:
                return c
        own = self.name_rx(self.name)
        if self.st.get("told_name") and re.search(r"\b(?:name'?s|i'?m|i am|call me)\s+%s\b" % own, reply, re.I):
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
        self.cur_line = "" if button else line  # the line being answered (checks look at it too)
        self.cur_button = button
        mem, v = self.mem, self.v
        self.last_deal = None
        self.trade_talk = False  # a trade note this turn: the game shows Buy and Sell (menu_facts)
        self.fact, self.facts = None, []
        self.offer_before = self.st.get("offer")
        self.offers_made = []
        self.met_note = None
        self.moved, self.received, self.gave = False, [], []  # set when the game moves things or coins this line: only then may a reply say so
        self.declined = None  # the deal they turned down this line, if any (who keeps what)
        pname = (mem.person()["name"] or {}).get("value")
        if re.search(r"\b%s\b" % re.escape(self.name.split()[-1].lower()), line.lower()):
            self.st["told_name"] = True  # they called you by your name: they know it, so no introducing yourself
        if button:
            u = {"meaning": {"give": "The traveller hands something over.", "accept": "The traveller says yes to the offer.",
                             "decline": "The traveller says no to the offer."}[button],
                 "kind": "answer", "name": "", "facts": [], "request": {"type": "none", "target": "", "content": ""},
                 "agrees": "none", "toward": "none", "recall": [], "notes": []}
        else:
            u = understand(line, self.history[-4:], self.vid, v.world, pname, self.offer_text(), model=v.understand_model)
        t_u = time.time() - t0
        mem.talked(v.day)
        # they came as planned: talking with you on the day, at the hour or one either side, keeps the plan (nothing
        # ever kept one, so every plan read "it didn't happen" the next day: rounds 16 and Sonnet s1; from branch r15)
        kept_now = []
        for pr in mem.s["promises"]:
            here_ = self.place_now()
            if pr["kind"] in ("plan", "their_plan") and pr["state"] == "open" and pr.get("due_day") == v.day and pr.get("due_period") in PERIODS \
                    and abs(PERIODS.index(pr["due_period"]) - v.period) <= 1 \
                    and (pr["kind"] == "their_plan" or pr.get("where") in ("", "here", None) or not here_ or pr.get("where") == here_):
                pr["state"], pr["done_day"], pr["done_period"] = "kept", v.day, v.period
                kept_now.append(pr)
        added = self.remember(u, line) if not button else []
        self.acts = None
        if v.open_reading and not button:
            try:
                import dialogue_state
                items, acts = dialogue_state.read_acts(self, line, os.environ.get("VILLAGE_READER", "village-reader2") or v.understand_model)  # a reading-only model (village-reader2), if set
                self.acts = (items, acts)
                note = self.decide_acts(items, acts, u, line)
            except Exception as e:  # the reading failed: the old routing, and say so in the record
                self.acts = ("failed", repr(e)[:200])
                note = self.decide(u, line, button)
        else:
            note = self.decide(u, line, button)
        if kept_now and not button and all(k_["kind"] == "their_plan" for k_ in kept_now):
            note = (note + "; and also: " if note else "") + "they came back when they said they would: you're glad to see them"
        elif kept_now and not button:
            met = [k_ for k_ in kept_now if k_["kind"] == "plan"][-1]
            note = (note + "; and also: " if note else "") + ("they came to meet you as you'd agreed (%s): you're glad they came"
                                                             % (met["where"] if met["where"] not in ("", "here") else "here"))
        extra = self.other_parts(u, line, note, button)
        extra = [x for x in dict.fromkeys(extra) if x not in (note or "")]  # each part's answer once (a plan had come twice)
        if extra:
            note = (note + "; and also: " if note else "") + "; and also: ".join(extra)
        # every question of the line is answered (12-02 batches: 17 replies had a question with no decision, dropped or
        # made up). The game decides what it has records and rules for; the questions themselves are set before the
        # writer whenever a line asks more than one thing, or asks something the game had no note for
        qs = [q_.strip() for q_ in re.split(r"(?<=[.!?])\s+", self.asking_part(line)) if q_.strip()] if not button else []
        if len(qs) >= 2 or (qs and not note):
            note = (note + "; and also: " if note else "") + (
                "their questions, each answered in turn (from these notes where they cover it; otherwise as yourself, "
                "plainly, and say you don't know what you don't know): " + " / ".join('"%s"' % q_ for q_ in qs))
        self.last_note = note
        past = bool(re.search(r"\b(yesterday|last time|earlier|the other day|what i said|what i did|before)\b", line, re.I))
        r = u["request"]["type"]
        about = (line + " " + u["meaning"]).lower()
        self.trade_talk = (r in ("buy", "sell", "price") or bool(self.st["offer"] and self.st["offer"]["type"] != "job")
                           or bool(v.world.item_in(about)[0]) or bool(set(words(about)) & v.trade_words))
        system, eps = self.system_prompt(u["meaning"] or line, past)
        self.system = system
        msgs = [{"role": "system", "content": system}]
        # the talk so far, newest first, up to a budget: the whole of a long talk had filled the writer's window (4096
        # tokens: ~4090 in by turn 33 of a 52-line talk, 4 tokens left, so 'The name is Pipp', 12-02); what passed
        # earlier stays in the records above, and whole exchanges are kept or dropped together
        keep, size = len(self.history), 0
        while keep >= 2 and size + len(self.history[keep - 1][1]) + len(self.history[keep - 2][1]) <= HISTORY_CHARS:
            size += len(self.history[keep - 1][1]) + len(self.history[keep - 2][1])
            keep -= 2
        for who, t in self.history[keep:]:
            msgs.append({"role": "user" if who == "player" else "assistant", "content": t})
        side = []
        if u["meaning"] and u["kind"] not in ("greeting", "farewell", "reaction") and not button:
            who = pname or "they"
            # your own name is "you" here too ("Tessa asks Garrick ..." read by Garrick is "Tessa asks you ...")
            side.append("they mean: " + Memory.to_you(u["meaning"].replace("The traveller's", who + "'s").replace("the traveller's", who + "'s")
                        .replace("The traveller", who).replace("the traveller", who), self.name))
        self.plan_parts = None
        plan = self.reply_plan(line, note) if not button and self.v.plans else None
        if plan:  # several asks: each with the game's answer to it, or theirs to answer (a reply plan)
            side.append(plan.replace("the traveller's", "their"))
        elif note:
            side.append("what just happened: " + note.replace("the traveller's", "their"))
        said = line + ("\n(%s)" % "; ".join(side) if side else "")
        msgs.append({"role": "user", "content": said})
        self.gens, self.blank_pair, self.rewrote = [], None, None
        reply = self.with_blanks(msgs, said) if self.v.facts and self.facts else None
        blanked = bool(reply)
        if reply:
            problem = None
        else:
            reply = self.generate(msgs)
            problem = self.check(reply)
        if problem:
            msgs[-1] = {"role": "user", "content": said + "\n(%s)" % problem}
            retry = self.generate(msgs)
            if self.check(retry):
                retry2 = self.generate(msgs)
                if not self.check(retry2) or (self.check_truth(retry) and not self.check_truth(retry2)):
                    retry = retry2
            hard = lambda x: (self.check_truth(x) or self.check_state(x) or self.check_price(x) or self.check_who(x)
                              or self.check_voice(x, system))
            if not self.check(retry):
                reply = retry
            elif hard(reply):  # what is untrue goes, sentence by sentence; a style fault alone is not worth a stub
                kept = [x for x in re.split(r"(?<=[.!?])\s+", retry) if not hard(x)]
                reply = " ".join(kept) if kept else self.safe_line(msgs, said)
        if self.v.facts and self.facts and not blanked and all(not (set(b) & RAW_UNSAYABLE) for _, b in self.facts):
            # the blanks failed: the game's facts in its own plain sentences, and of the model's words only what states
            # no fact of its own (no number, thing, coins, or deal word), so a fact can't come out wrong or backwards
            own = [x for x in re.split(r"(?<=[.!?])\s+", reply) if x and not re.search(
                r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty)\b|\bcoins?\b|\b(?:sold|bought|paid|gave|traded|deal|price|owe|"
                r"buy|buying|sell|selling|keep|yours|mine|take it|take them|want it|want them|pay)\b", x, re.I)
                and not self.v.world.item_in(x)[0]]
            # a deal's terms in the game's own whole clause (who gives what, and the right question back)
            said_facts = [(b_["TERMS"][0].upper() + b_["TERMS"][1:] + ("" if b_["TERMS"][-1] in ".!?" else "."))
                          if "TERMS" in b_ else self.vary(t) for t, b_ in self.facts]
            reply = " ".join(said_facts + own[:1])
            self.rewrote = "game sentences"
            blanked = True  # the game's own words: true by being the records
        # a reply carrying the game's facts was checked against them already (values, numbers, the way round); the
        # claim reader on top misread a past deal told right as goods moving now and dropped it
        reply, self.claim_faults = (reply, []) if (self.v.facts and self.facts and blanked) else self.check_claims(reply, msgs, said)
        if self.v.drafts and self.touches_state(reply):
            # the reply read back against all the villager knows, and written again when false; not the game's own
            # sentences (code built them from the records), not small talk that can't contradict anything
            reply = self.draft_until_clean(reply, msgs, said)
        # a part of their line still unanswered gets its own short sentence, asked for alone (a small model asked to
        # cover three things in one reply still dropped one; one thing at a time it answers): checked like any reply
        for _ in range(2):
            gap = self.uncovered(reply)
            if not gap:
                break
            ask_one = (line + "\n(You have already said: \"%s\". Now answer ONLY this part of what they said, in one short "
                       "sentence of your own, as yourself: \"%s\". You know %s well: say what you think, as yourself. No "
                       "numbers, prices or deals, and no news or events that aren't in what you know; if they ask for a fact "
                       "you don't have, say so plainly.)" % (reply, gap, " and ".join(o.name for o in self.v.villagers.values() if o is not self)))
            one = re.split(r"(?<=[.!?])\s+", self.generate(msgs[:-1] + [{"role": "user", "content": ask_one}]).strip())[0]
            self._cover_free = False
            # and it must be a sentence that says something: a bare "No." / "Stands." / "I don't know." tacked on after
            # an answer read as stiff fragments (s2 replays: stiff slips 16 -> 25 with the plan), and so did a repeat
            ow = set(words(one))
            bad = (not one or "?" not in one or self.check(one) or re.search(r"\d", one) or one.strip().lower() in reply.lower()
                   or len(words(one)) < 4
                   or re.fullmatch(r"\W*(?:no|yes|aye|nay|maybe|perhaps|i (?:don'?t|do not) know|not sure|stands)\b.{0,12}", one.strip(), re.I)
                   or any(len(ow & set(words(s))) >= max(3, int(0.7 * len(ow))) for s in re.split(r"(?<=[.!?])\s+", reply)))
            self._cover_free = True
            if bad:
                break
            reply = reply.rstrip() + " " + one
        self.followed = None
        self.stated_offer(reply)
        o_ = self.st.get("offer")
        if o_ and o_ is not self.offer_before and o_.get("type") in ("buy", "sell") and o_.get("cost") is not None:
            # the buttons show for an offer the reply never stated ('Healing herb is 5 coins each.' under [Accept]
            # [Decline], then 'I offered to sell you 1 herb', gma_p15): the game's own terms go in, once
            nums = [n_ for n_ in re.findall(r"\d+", digits(self.offer_terms(o_)))]
            if not all(re.search(r"\b%s\b" % n_, digits(reply.lower())) for n_ in nums):
                t_ = self.offer_terms(o_)
                reply = reply.rstrip() + " " + t_[0].upper() + t_[1:] + ("" if t_[-1] in ".!?" else ".")
        elif o_ and o_ is not self.offer_before and o_.get("type") == "job" and self.task(o_["id"]):
            # the job on the table is said too ('Selling?' under the job's buttons, gma_p18)
            pay_ = self.task(o_["id"])["reward"].get("coin", 0)
            if not re.search(r"\b%d\b" % pay_, digits(reply.lower())):
                reply = reply.rstrip() + " I need %s brought to me; %d coins when you do. Will you?" % (o_["want"], pay_)
        reply = self.talk_on(reply, line, note, u, msgs)
        self.keep_sent_word(note, reply)
        if getattr(self, "asking", None) and "?" in reply and self.asking not in self.st["asked"]:
            self.st["asked"].append(self.asking)  # asked once; not again
        reply = self.tidy(reply)  # whichever way it was made (the blanks, the game's own sentences, a retry)
        self.history += [("player", line), ("npc", reply)]
        # your answer to what they asked of your wishes ("would Maren buy candles this winter?" - "I have no need for
        # candles this winter"), kept: the game decides no stance there, so the answer had lived only in the talk, and
        # two days on she said "I did not say a thing about candles" (s3_p22n). Recalled by meaning like any episode.
        if not button and not self.moved and QUESTION.search(line) and re.search(
                r"\b(?:would|will|do|does|could|might|can) (?:you|u|ya)\b[^?]{0,50}\b(?:want|need|like|buy|take|order|"
                r"be interested|care for|use|have use)\b|\binterested in\b|\bany (?:need|use) for\b", line, re.I):
            said_ = " ".join(re.split(r"(?<=[.!?])\s+", reply.strip())[:2])
            self.mem.add_episode("answered", "They asked you: \"%s\" You answered: \"%s\"" % (line.strip()[:160], said_[:200]), self.v.day)
        elif not button and not self.moved and any(("?" in x or QUESTION.search(x)) and re.search(r"\b(?:you|your|yours|u|ur)\b", x, re.I)
                                                     and not re.search(r"\b(?:sell|buy|price|cost|coins?|pay|job|work for me|deal)\b", x, re.I)
                                                     for x in re.split(r"(?<=[.!?])\s+", line)):
            # a question about you ('what are you working on today?'), and your answer: kept as your own word, so it is
            # recalled, not denied, later ('I haven't seen the horseshoe', glc_p19)
            said_ = " ".join(re.split(r"(?<=[.!?])\s+", reply.strip())[:2])
            if not re.search(r"\d", said_):
                self.mem.add_episode("answered", "They asked you: \"%s\" You answered: \"%s\"" % (line.strip()[:160], said_[:200]), self.v.day)
        elif not button and not self.moved:
            # what you said of yourself and your day ("I'm finishing a horseshoe for the miller"), kept as your own word,
            # so it is recalled, not denied, later ('I haven't seen the horseshoe', glc_p19); never deals, numbers or goods
            # (the game's records hold those)
            own_ = [x for x in re.split(r"(?<=[.!?])\s+", reply.strip())
                    if re.match(r"\W*(?:i'?m|i am|i'?ve|i have|i was|i'?ll|i will|i'?d|my|i\s+\w+(?:ed|ing))\b", x, re.I)
                    and not re.search(r"\d|\bcoins?\b|\b(?:sell|sold|buy|bought|pay|paid|deal|owe|job|work for you|bring me)\b", x, re.I)
                    and len(words(x)) >= 5]  # a thing in your own doings is fine ("finishing a horseshoe"); with a deal word or number it is not
            if own_:
                self.mem.add_episode("said", "You told them about yourself: \"%s\"" % own_[0][:200], self.v.day, weight=4)
        if re.search(r"\b%s\b" % re.escape(self.name.split()[-1]), reply):
            self.st["told_name"] = True
        self.st["recent"] = (self.st["recent"] + [reply])[-12:]
        if not button:
            added += self.remember_after(u)
        self.last = {"claim_faults": getattr(self, "claim_faults", []), "moved_text": self.moved_text(), "u": u, "note": note, "added": added, "eps": [e["text"] for e in eps], "problem": problem,
                     "t_understand": t_u, "t": time.time() - t0, "system": system, "said": said,
                     "msgs": msgs,  # the turn's base input (see "train" for the call the reply came from)
                     # for training: the exact input of the model call whose own words became the reply, and those words
                     # (blanks unfilled); none when the game rewrote the reply (rescued, cut, or its own sentences)
                     "train": self.train_record(reply), "rewrote": self.rewrote}
        v.save()
        # Blind rounds can be sorted by cause from the log, without a replay.
        if os.environ.get("VILLAGE_TURN_LOG", "1") != "0" and os.path.abspath(STATE) != os.path.abspath(os.path.join(ROOT, "Saved", "proto", "village.json")):
            try:
                reading = getattr(self, "acts", None)
                is_reading = isinstance(reading, tuple) and len(reading) == 2
                open_items = [entry[0] for entry in reading[0] if isinstance(entry, (list, tuple)) and entry] if is_reading and isinstance(reading[0], list) else None
                acts = ([{key: act.get(key) for key in ("does", "item", "kind", "thing", "qty", "coins")} for act in reading[1]]
                        if is_reading and isinstance(reading[1], list) else None)
                turn = {"t": datetime.datetime.now().astimezone().isoformat(), "day": v.day,
                        "period": PERIODS[v.period], "villager": self.name, "button": button, "line": line,
                        "acts": acts, "open": open_items, "note": self.last_note, "moved": self.moved,
                        "received": self.received, "gave": self.gave, "reply": reply,
                        "inv": dict(v.state.get("inv", {})),
                        # why a reply is the game's and not the model's (12-01): what the checks found and the model's drafts
                        "rewrote": getattr(self, "rewrote", None), "problem": locals().get("problem"),
                        "drafts": [g[1][:300] for g in getattr(self, "gens", [])][:5],
                        "followed": getattr(self, "followed", None)}
                with open(os.path.join(os.path.dirname(os.path.abspath(STATE)), "turns.jsonl"), "a", encoding="utf-8") as log:
                    log.write(json.dumps(turn, ensure_ascii=False) + "\n")
            except Exception:
                pass
        return reply

    def to_player(self, text):
        """A record as this villager says it to the player: the player is 'you', the villager 'me'
        ("Pip owes Garrick a loaf", said by Garrick to Pip: "you owe me a loaf")."""
        from memory import agree
        t = self.mem.plain(text)
        pn = (self.mem.person()["name"] or {}).get("value")
        if pn:
            # their own "his/her" where they are the one the clause is about ("Toby needs timber for his shed", told to
            # Toby: "your shed", not "his shed" as if someone else's); a possessive, not "her" as the one spoken to
            t = re.sub(r"((?:^|[;,.]\s*)%s\b[^;,.]*?)\b(?:his|her)\b(?=\s+(?!(?:the|a|an|to|and|about|that|this|some|for|with|in|on|at|"
                       r"if|so|now|then|again|back|yet)\b)[a-z])" % re.escape(pn), r"\1your", t)
            t = re.sub(r"\b%s's\b" % re.escape(pn), "your", t)
            t = re.sub(r"\b%s\b" % re.escape(pn), "you", t)
        t = re.sub(r"\bthey\b", "you", re.sub(r"\btheir\b", "your", t))
        for n in sorted({self.name, self.name.split()[-1]}, key=len, reverse=True):
            t = re.sub(r"\b%s's\b" % re.escape(n), "my", t)
            # the one doing it is "I", the one it's done to "me" ("Maren saw you" -> "I saw you", "told Maren" -> "told me")
            t = re.sub(r"(^|[;,.]\s*|\band\s+)%s\b" % re.escape(n), lambda m: m.group(1) + "I", t)
            t = re.sub(r"\b%s\b" % re.escape(n), "me", t)
        pr = getattr(self.mem, "listener_pron", None)
        if pr in ("he", "she"):  # "one of his horseshoes ... meet him", said by him: "one of my horseshoes ... meet me"
            not_noun = r"(?=\s*(?:[;,.!?]|$|(?:the|a|an|to|and|about|that|this|some|for|with|in|on|at|if|so|now|then|again|back|yet|know)\b))"
            if pr == "he":
                t = re.sub(r"\bhis\b", "my", t)
                t = re.sub(r"\bhim\b", "me", t)
            else:  # "her" is "my" before a thing of hers, "me" where she is the one told or given to
                t = re.sub(r"\bher\b" + not_noun, "me", t)
                t = re.sub(r"\bher\b", "my", t)
        return agree(t, "you")

    def say_fact(self, text, **blanks):
        """A fact the game holds for this reply (with --facts): its plain sentence (the fallback) and its values as
        named blanks ([PRICE], [THING], ...). The model writes the reply its own way with the blanks; code fills them."""
        one = lambda t: re.sub(r"\b(1|one) coins\b", r"\1 coin", t)
        text = one(text)
        self.facts.append((text[0].upper() + text[1:], {k: one(v) for k, v in blanks.items() if v}))
        self.fact = self.facts[0][0]

    def pick(self, n):
        return int((noise(self.vid, self.v.day, len(self.history)) + 0.5) * n) % n

    def obj_pron(self, name):
        p = (self.v.world.pron(name) or "")
        return {"she": "her", "he": "him"}.get(p, "them")

    def safe_line(self, msgs, said):
        """When every try said something untrue: one short line of their own that states no fact at all."""
        ask = said + "\n(Say one short, plain sentence in your own manner that answers without any number, price, thing, or what anyone else said or did; if you don't know, say so.)"
        for _ in range(2):
            t = re.split(r"(?<=[.!?])\s+", self.generate(msgs[:-1] + [{"role": "user", "content": ask}]).strip())[0]
            if t and not re.search(r"\d|\bcoins?\b", t) and not self.v.world.item_in(t)[0] and not self.check(t):
                return t
        if self.facts:  # a true thing to say beats a dodge ("Hm. Let me think on that." to "what did you want me to bring?")
            return " ".join(self.vary(t) for t, b in self.facts if not set(b) & RAW_UNSAYABLE) or "Hm. Let me think on that."
        return "Hm. Let me think on that."

    ASK = re.compile(r"\?|\b(?:can|could|would|will|do|did|does|have|has|got|are|is) (?:you|u|ya)\b|\b(?:tell me|let me|i'?d (?:like|love)|"
                     r"i want|i wanna|please|pls|how (?:much|many|about|long)|what about|wanna)\b", re.I)

    def line_parts(self, line):
        """The asks in a line, in order (a question, a request, an offer), each a short piece of it; the rest is talk
        around them. A line asking several things had most of them left unanswered (dodges, a third of replies)."""
        pieces = []
        for sent in re.split(r"(?<=[.!?])\s+|\s+(?=(?:also|btw|oh,? and|and also|plus)\b)", line.strip()):
            sent = sent.strip(" ,;-—")
            if len(words(sent)) >= 2 and self.ASK.search(sent):
                pieces.append(sent)
        return pieces[:4]

    def reply_plan(self, line, note):
        """The parts of what they said, each with the game's answer to it where there is one: matched by the words they
        share; a part with none is theirs to answer as themselves. None when the line asks one thing or none."""
        asks = self.line_parts(line)
        if len(asks) < 2:
            return None
        notes = [n_ for n_ in re.split(r";\s*and also:\s*", note or "") if n_.strip()]
        stop = {"they", "them", "their", "what", "with", "that", "this", "have", "your", "about", "from", "would", "could",
                "there", "here", "just", "also", "like", "want", "know", "said", "tell", "ask", "asks", "you", "say"}
        content = lambda t: {re.sub(r"(?:es|s)$", "", w) for w in words(t) if len(w) > 3} - stop
        plan = [[a, None] for a in asks]
        leftover = []
        for n_ in notes:
            scores = [len(content(n_) & content(a)) for a in asks]
            best = max(range(len(asks)), key=lambda i: scores[i])
            if scores[best] > 0 and plan[best][1] is None:
                plan[best][1] = n_
            else:
                leftover.append(n_)
        if leftover and any(p[1] is None for p in plan):  # the main decision with no shared word: the first open part
            i = next(i for i, p in enumerate(plan) if p[1] is None)
            plan[i][1] = leftover.pop(0)
        self.plan_parts = plan
        lines = ["they said %d things; answer each in turn, a short sentence for each:" % len(plan)]
        for i, (a, n_) in enumerate(plan, 1):
            lines.append('%d. "%s": %s' % (i, a, n_ or "answer it as yourself; if it needs something you don't know, say so plainly"))
        if leftover:
            lines.append("also: " + "; ".join(leftover))
        return "\n".join(lines)

    def talk_on(self, reply, line, note, u, msgs):
        """A reply that closes the talk ("No work now.", "Fine.", "Near the village gate.") gets one more sentence of
        the villager's own that carries it on, on a thread the game picks from the villager's own state: what they
        want to know of the player (voices.json curious_about), how the player's errand for them is going, their day,
        what's on their mind. A dead end was the blind rounds' commonest slip (26% of 854 logged replies were six words
        or fewer with no question); a small model told twenty rules writes the note's bare minimum, but asked for one
        sentence on one named thing it writes it well (the same reason uncovered() asks one part at a time). Holds for
        any villager in any game: the threads are the character's data and state, not phrasings. On by default since 12-01 (paired replays: no harm, wrong 18 -> 10 of 332, within noise); VILLAGE_FOLLOW=0 off."""
        if os.environ.get("VILLAGE_FOLLOW", "1") != "1" or "?" in reply or len(words(reply)) > 12:
            return reply
        if self.st.get("followed_at") == len(self.history) - 2:  # not every turn: the last reply carried it on already
            return reply
        if u.get("kind") == "farewell" or re.match(r"they are saying goodbye", note or ""):
            return reply
        st = self.st
        used = st.setdefault("threads", [])
        threads = []
        p = self.mem.person()
        known = {"name": bool(p["name"]), "origin": bool(p["slots"].get("from")),
                 "purpose": bool(p["slots"].get("looking_for") or p["slots"].get("plans") or st.get("job"))}
        for key, what in self.voice.get("curious_about", {}).items():
            if not known.get(key, False) and key not in st.setdefault("asked", []):
                threads.append(("ask:" + key, "ask them, simply and in your own way, %s" % what))
        j = st.get("job")
        if j and j.get("status") == "accepted" and j.get("day", self.v.day) < self.v.day:  # taken on another day
            threads.append(("job%d" % self.v.day, "ask how they are getting on with the errand they took on for you (don't name what or how much)"))
        goals = self.info.get("goals", [])
        if goals:
            g = goals[int((noise(self.vid, "goal", self.v.day) + 0.5) * len(goals))]
            threads.append(("goal:" + g[:20], "something that's been on your mind lately (%s): ask what they think, or whether "
                                              "they could know about it" % g))
        threads.append(("them%d" % self.v.day, "ask them one simple question about themselves, their day or how they find the village"))
        fresh = [t for t in threads if t[0] not in used]
        if not fresh:
            return reply
        key, how = fresh[0]
        ask = (line + "\n(You have already said: \"%s\". Now add ONE short sentence of your own, in your own manner, that "
               "carries the talk on with a question back to them: %s. No numbers, prices, things for sale or deals, and nothing about the past.)" % (reply, how))
        self._cover_free = False
        one = re.split(r"(?<=[.!?])\s+", (self.generate(msgs[:-1] + [{"role": "user", "content": ask}]) or "").strip())[0]
        self._cover_free = True
        ow = set(words(one))
        bad = (not one or "?" not in one or self.check(one) or re.search(r"\d|\bcoins?\b|\b(?:sold|bought|paid|deal|price|owe|buy|sell|trade)\b", one, re.I)
               or self.v.world.item_in(one)[0] or len(words(one)) < 4 or one.strip().lower() in reply.lower()
               or any(len(ow & set(words(s))) >= max(3, int(0.7 * len(ow))) for s in st.get("recent", [])[-6:]))
        if os.environ.get("VILLAGE_FOLLOW_DEBUG"):
            print("   [follow %s: %r%s]" % (key, one, " REJECTED" if bad else ""))
        if bad:
            return reply
        used.append(key)
        if key.startswith("ask:") and "?" in one:
            st["asked"].append(key[4:])
        self.followed = one
        st["followed_at"] = len(self.history)
        return reply.rstrip() + " " + one

    def uncovered(self, reply):
        """A part of their line the reply leaves out: one without the game's answer that shares no word with the reply
        (a part the game answered is held to its facts already)."""
        plan = getattr(self, "plan_parts", None)
        if not plan:
            return None
        rw = {re.sub(r"(?:es|s)$", "", w) for w in words(reply)}
        stop = {"what", "with", "that", "this", "have", "your", "about", "would", "could", "there", "just", "also", "like", "want",
                "think", "know", "seem", "seems"}
        # a name said back is not an answer about them ("what do u think of garrick?" -> "Garrick?")
        names = {w for n_ in self.v.world.people for w in words(n_)} | set(words((self.mem.person()["name"] or {}).get("value", "")))
        for a, n_ in plan:
            # every part, the ones the game answered too ("how was Maren?" had its note and went unsaid); a part whose
            # answer is a fact of the game's is held to it by the blanks
            if n_ and re.search(r"\b(?:that's|coins?|price|for \d+|\d+ coins)\b", n_) and not re.search(r"\bthey ask (?:how|what you think)\b", n_):
                continue
            who = set(words(a)) & names
            if who:  # about someone ("what do u think of garrick? seems gruff"): a sentence of the reply about them
                about = [x for x in re.split(r"(?<=[.!?])\s+", reply) if set(words(x)) & who and len(words(x)) >= 4]
                if not about:
                    return a
                continue
            aw = {re.sub(r"(?:es|s)$", "", w) for w in words(a) if len(w) > 3} - stop - names
            if aw and not aw & rw:
                return a
        return None

    def invitation(self, u, line, note):
        """A plan asked for in a line whose main ask is something else, decided as any plan is (accompany): a sentence
        inviting them to meet, come by or join at a time, or a new time offered right after a plan was turned down
        ("how about tomorrow afternoon then?")."""
        if u["request"]["type"] == "accompany" or re.search(r"\b(?:go with them|walk with them|meet you|to meet)\b", note):
            return None
        times = r"\b(?:tomorrow|tonight|later|this (?:morning|afternoon|evening)|in the (?:morning|afternoon|evening)|at (?:midday|noon|dusk|dawn))\b"
        ask = r"\b(?:wanna|want to|would you|will you|could you|can you|care to|fancy|shall we|let'?s|how about|what about|why don'?t (?:you|we))\b"
        go = r"\b(?:meet(?: up)?|come (?:by|over|round|along|with me|see)|join me|stop by|drop by|swing by|visit me|walk with me|go with me)\b"
        last = getattr(self, "last_note", "") or ""
        turned_down = re.search(r"\bthey ask you to go with them to (.+?) .*\byou (?:won't|will be working)", last)
        for sent in re.split(r"(?<=[.!?])\s+|\s+(?:also|and|oh|btw)\s+(?=(?:wanna|want|how|what|would|will|could|can|let'?s|shall))", line, flags=re.I):
            low = sent.lower()
            # a question about a plan already made is not a new one ("did you remember we planned to meet here today?"
            # had become a plan for tonight, round 16)
            if re.search(r"\b(?:remember|recall|forgot|forget|planned|agreed|we said|supposed to|did we|didn'?t we|like we|as we)\b", low):
                continue
            if re.search(go, low) and (re.search(ask, low) or "?" in sent) and re.search(times, low):
                return self.accompany(self.place_named(sent) or "", "", sent)
            if turned_down and re.search(r"\b(?:how about|what about|or)\b", low) and re.search(times, low):
                return self.accompany(self.place_named(sent) or turned_down.group(1), "", sent)
        return None

    def other_parts(self, u, line, note, button):
        """A line can ask two things ("did Garrick get my message? also got any work?"): each part gets its own
        decision. Beside the main one: a question about the other villager, and whether you still have a thing to sell."""
        if button:
            return []
        out = []
        note = note or ""
        recall = list(u.get("recall") or [])
        low = line.lower()
        ask_line = self.asking_part(line)  # the sentences that ask: the record notes answer these, never a mention (12-02)
        ask_low = ask_line.lower()
        # the model's 'deals' mark stands only on a line that speaks of an exchange: on 'did anything happen
        # overnight?', 'I saw him yesterday', 'anything for Garrick?' it had the deals recited in full (tcb_p19: six
        # replies, read as 'ignores my question, recites the ledger'); the code's own marks below need such words too
        # (in the asking sentence when there is one: "Maren gave me 20 coins for herbs. Do you remember where I said I
        # came from?" asks no deal of yours, feel_sonnet1)
        asking_ = self.about_us(ask_line) if ask_line else ""
        if "deals" in recall and not self.asks_past_deal(line):
            recall.remove("deals")
        # sure signs beside the model's reading: a remember-question in deal words is about the deals; "traveller"
        # only when it asks about them themselves ("what we traded when I first came" is not about who they are)
        if self.asks_past_deal(line) and re.search(r"\b(?:remember|recall|forget|forgot)\b|\bwhat (?:did )?we\b|\bdidn'?t (?:we|i|you)\b",
                                                   self.asks_past_deal(line)) and "deals" not in recall:  # a gift is in the records too (s2_p17, p19: "what I gave you yesterday?" -> "I don't remember")
            recall.append("deals")
        # both marked: the deals give way to a question about them only when that question names nothing of theirs;
        # "do you remember my dog's name? also, need any charcoal?" lost the dog to the deals (bta_p15)
        if "traveller" in recall and "deals" in recall and not (ABOUT_ME.search(ask_line) or self.asks_about_them(line)
                                                                or any(re.search(rx, ask_low) for rx in SLOT_ASK.values())):
            recall.remove("traveller")
        # "do you remember what I said my dog's name was?", "remember my sister's name?": what they told you of
        # themselves, wherever it sits in the line (round 15: unrouted beside another ask, and the name made up)
        if "traveller" not in recall and re.search(r"\b(?:remember|recall|forget|forgot|know)\b[^?.!]{0,30}\b(?:what|where|who|how|which)?\s*"
                                                   r"(?:i|i'?d|i've)\s+(?:said|told|mentioned|named|called)\b|\b(?:remember|recall|forgot|forget)\b"
                                                   r"[^?.!]{0,12}\bmy\b", ask_low) \
                and not re.search(r"\b(?:sold|bought|paid|deal|trade|coins?)\b", ask_low):
            recall.append("traveller")
        looks_back = re.search(r"\b(?:remember|recall|forget|forgot|agreed|planned|we said|you said|i said|told you|as we|like we|"
                               r"supposed to|yesterday|earlier|before|already|last time|the other day|ago|first day|day one|"
                               r"owe|still|again|did (?:you|we|i|he|she)|didn'?t (?:you|we|i)|who (?:paid|gave|owes?|owed|bought|sold|brought))\b", ask_low)
        # a question about what passed between you, asked in the past ("what did I buy from you yesterday?", "did we
        # trade before?", "how much did you pay me?") is about the deals, whatever the model read (s2_p16: unread, so
        # "You did not buy anything from me yesterday" after a herb and a loaf the day before)
        if "deals" not in recall and self.asks_past_deal(line) and re.search(
                r"\b(?:what|which|how many|how much)\s+(?:did|have|had)\s+(?:i|we|you)\b[^?.!]{0,20}\b(?:buy|sell|trade|pay|give|get)\b|"
                r"\b(?:did|have|had)\s+(?:i|we|you)\s+(?:\w+\s+){0,2}(?:buy|bought|sell|sold|trade|traded|pay|paid|give|gave|bring|brought)\b|"
                r"\bwhat (?:i|we) (?:gave|brought|sold|bought|paid)\b", ask_low):
            recall.append("deals")
        # "who paid whom?", "what did we agree yesterday?", "what did we settle?": the shared past, answered from the
        # records (both had gone without a decision, and the villager denied a past it held: bake-off attribution 11-30)
        if re.search(r"\bwho (?:paid|gave|owes?|owed|bought|sold|brought)\b", ask_low) and "deals" not in recall:
            recall.append("deals")
        if re.search(r"\bwhat (?:did|have|had) (?:we|you and i|i and you) (?:agree|agreed|settle|settled|arrange|arranged|decide|decided|say|said)\b", ask_low):
            for k_ in ("deals", "plan", "job"):
                if k_ not in recall:
                    recall.append(k_)
        asks_me = self.asks_about_them(line)
        # a remember-question about themselves is a sure sign, beside other asks in the line (Sonnet round s1: "she
        # gave me 20 coins for herbs. Do you remember where I said I came from?" got "I don't know where you came from")
        if asks_me and looks_back and "traveller" not in recall:
            recall.append("traveller")
        # someone they told you about, named again ("any news of Elsie today?", the sister they are searching for):
        # what they told you of them is what you answer from (s2_p21, day 4: "I do not know anything about Elsie")
        own_names = {w.lower() for w in set(self.v.world.here) | set(self.v.world.people) | self.v.world.titles}
        pn_ = ((self.mem.person()["name"] or {}).get("value") or "").lower()
        told = {w.lower() for w in re.findall(r"\b[A-Z][a-z]{2,}\b", ask_line)} - own_names - {pn_} - set(COMMON_CAPS)
        # the people they told you of (not their home town or trade's place), asked after ("any news of Elsie?", "seen
        # her?"): "have you ever been to Thornwick?" asks your own past, and "Master says he has enough" tells; both had
        # recited their background ("You are apprentice to Master Odric the cooper", bake-off round bk_nemotron_p22)
        slots_text = " ".join(v["value"] for s_, vals in self.mem.person()["slots"].items() if s_ != "from" for v in vals).lower()
        asks_after = re.search(r"\b(?:news|word|heard?|seen|see|sign|found|find|how(?:'s| is| are)|where(?:'s| is)|any luck|"
                               r"look(?:ing)? for|search)\b", ask_low)
        named_known = bool(told & set(words(slots_text))) and bool(asks_after)
        if named_known and "traveller" not in recall:
            recall.append("traveller")
        recall = [r_ for r_ in recall if (r_ == "traveller" and (asks_me or looks_back or named_known)) or (r_ != "traveller" and looks_back)]
        q_other = " ".join(x for x in re.split(r"(?<=[.!?])\s+", line) if ("?" in x or QUESTION.search(x))
                           and self.v.world.person_in(x, exclude=self.vid))
        if q_other and not note.startswith(("they ask about ", "they ask you to tell", "you'll tell", "they told you something private")):
            # (widening this to every question naming them gave 'Maren hasn't told me anything about you' to 12 good
            # replies in the 12-02 replays; only word heard is let through, in about_other)
            n = self.about_other(q_other, asked=True)
            # once a conversation, unless asked again outright (round 12: "I passed your message to Garrick" on every line)
            if n and (n not in self.st.setdefault("recalled", []) or re.search(r"\b(?:message|pass(?:ed)?|did (?:you|he|she) (?:tell|say|mention))\b", low)):
                self.st["recalled"].append(n)
                out.append(n)
        # what the line asks you to recall or settle about the shared past: answered from the records, never from
        # the model's own idea of it; a live action in the same line (a trade, a handover, a new plan) comes first
        # only talk about the deal in hand (a haggle, a yes, a handover) is not about the past
        o = self.st["offer"]
        open_deal = bool(o and o["type"] in ("buy", "sell") and not o.get("eclipsed"))
        past_said = re.search(r"\b(?:yesterday|before|last time|already|earlier|day one|first day|the other day|ago|we traded|you (?:paid|bought|sold|took|gave))\b", line.lower())
        in_hand = u["request"]["type"] == "give" or self.moved or "deal on the table" in note or "deal is done" in note \
            or (open_deal and not past_said and not COMPLAINT.search(line))
        # each recall answer once a conversation, unless asked again outright (round 12, control: the same past-deal
        # sentence on two lines running)
        again = re.search(r"\b(?:remember|recall|who paid|again|what did we|did we|do you know)\b", low)

        def once(kind, make):
            # the same answer once a conversation, not the same kind: a second question about the past that the
            # records answer differently ("what did I do for you yesterday?" the job, then "and what did I buy from
            # you yesterday?" a herb and a loaf) is a new question (s2_p16: the kind's one answer was spent, and the
            # second got nothing, so "You did not buy anything from me yesterday")
            facts_before = len(self.facts)
            n = make()
            key = "recall:%s:%s" % (kind, n)
            if n and key in self.st.setdefault("recalled", []) and not again:
                del self.facts[facts_before:]
                return
            if n:
                self.st["recalled"].append(key)
                out.append(n)
            else:
                del self.facts[facts_before:]
        # what you said yourself, asked back ("how many candles did you say you'd want this winter?"): your own answer
        # as it was (the "answered" episodes, kept in say), not a denial
        if re.search(r"\b(?:did|have) (?:you|u) (?:say|said|tell me|told me|mention)\b|\byou (?:said|told me|mentioned)\b|\bwhat (?:did|was) (?:you|u) (?:say|said|answer)\b", ask_low):
            topic_ = {re.sub(r"(?:es|s)$", "", w) for w in words(ask_line) if len(w) > 3} - {
                "what", "said", "tell", "told", "would", "could", "about", "that", "this", "your", "you'd", "mention", "mentioned", "want", "need", "many", "much"}
            ans = [e for e in self.mem.person()["episodes"] if e["type"] == "answered"
                   and topic_ & {re.sub(r"(?:es|s)$", "", w) for w in words(e["text"])}]
            if ans:
                e_ = ans[-1]
                out.append("they ask what you said before: %s (%s). Tell them what you said, as you said it; don't deny "
                           "it, and add nothing new" % (e_["text"], self.mem.when(e_["day"], self.v.day)))
        if "deals" in recall and not in_hand and "deals between you" not in note and "past dealings" not in note:
            once("deals", lambda: self.past_dealings(ask_line or line))
        if "traveller" in recall and not self.asks_about_them(line) and not named_known:
            # the model's mark on a line that tells their story ("I left Saltmere after the cannery shut... What's your
            # family like, Garrick?") had their own life recited back to them (tcc_p17: five replies)
            recall.remove("traveller")
        if "traveller" in recall and "remember about them" not in note and "know of them" not in note and "know their name" not in note:
            once("traveller", lambda: self.about_them_note(ask_line or line))
        if "plan" in recall and u["request"]["type"] != "accompany" and not re.search(r"\b(?:let'?s|shall we|how about|make it|instead|why don'?t we|could we|can we)\b", low) \
                and ask_line and re.search(r"\b(?:plan|plans|planned|meet|meeting|agreed|agree|settle|settled|supposed to|we said|like we said|as we said|arranged|here as|turn(?:ed)? up|showed? up|going to|were to|meant to|what we were)\b", self.about_us(ask_line)):
            once("plan", self.plans_said)
        if "job" in recall and "job" not in note:
            out.append(self.job_line() or "they ask about a job between you: there is none, and nobody owes anything for one")
        # an invitation beside the main ask ("tell Maren the herb helped! wanna meet here tomorrow morning?") is the
        # game's to decide like any plan: left to the model, it said yes to plans the game never made (rounds 11-13)
        # what they think of the other villager, and their own life: questions of opinion and self the game has no record
        # for, which had gone unanswered ("ignores what do u think of maren", "how long have you been smithing")
        low_ = line.lower()
        for o_ in self.v.villagers.values():
            if o_ is self:
                continue
            nn = "|".join(re.escape(x) for x in {o_.name.lower(), o_.name.split()[-1].lower()})
            if re.search(r"\bwhat (?:do|d'?you) (?:you|u|ya) (?:think|make) of (?:%s)\b|\b(?:how|what)(?:'s| is) (?:%s) like\b|"
                         r"\bdo (?:you|u) (?:like|get along with) (?:%s)\b|\b(?:is|was) (?:%s) (?:always|nice|kind|grumpy|serious)\b"
                         % (nn, nn, nn, nn), low_):
                out.append("they ask what you think of %s: say your own honest view of %s, as yourself; nothing %s said "
                           "or did that you don't know" % (o_.name, self.obj_pron(o_.name), o_.name.split()[-1]))
                break
        if re.search(r"\b(?:how long have you|have you always|do you have (?:any )?(?:family|kids|children|a wife|a husband)|"
                     r"are you married|where (?:are|did) you (?:from|grow up|learn)|who taught you|what do you do for fun|"
                     r"do you (?:ever|like|enjoy)|tell me about (?:yourself|you)|what(?:'s| is) your (?:story|life))\b", low_) \
                and not re.search(r"\bthey ask about your (?:own )?life\b", note):
            out.append("they ask about your own life: answer it as yourself, plainly and briefly, in keeping with who you "
                       "are; what you say of yourself is yours to say")
        n = self.invitation(u, line, note)
        if n:
            out.append(n)
        for i in self.v.world.items_named(line):
            if i in self.sells and re.search(r"\b(?:still )?(?:have|got|any)\b[^.?!]{0,30}\b(?:left|to sell|for sale|still)\b|\bstill have any\b", line.lower()) \
                    and i not in (note or ""):
                n_ = self.st["stock"].get(i, 0)
                nm = self.cat[i]["name"]
                self.say_fact(("I've %s left." % self.items_text({i: n_})) if n_ else "I've no %s left." % nm,
                              STOCK=self.items_text({i: n_}) if n_ else "none left", THING=nm if not n_ else "")
                out.append("they ask if you still have %s to sell: you have %s" % (nm, n_ or "none"))
        return out

    AGREE_Q = re.compile(r"\b(?:will you (?:take|sell|do)|do you agree|you agree|agree\?|is that a deal|deal\?|"
                         r"do we have a deal|if you agree|or not\?)", re.I)

    def tidy(self, r):
        """A sentence said twice, one restating an earlier one ("So the deal is for your 1 iron ore I'd give you 3
        coins"), or a second ask for a yes after one already ("Will you sell it? ... Agree?"): once (s2 replays, stiff)."""
        ss, kept_ = re.split(r"(?<=[.!?])\s+", (r or "").strip()), []
        for x_ in ss:
            xw = set(words(x_))
            if kept_ and self.AGREE_Q.search(x_) and any(self.AGREE_Q.search(k_) for k_ in kept_) and len(xw) <= 6:
                continue
            # a bare "I don't know." / "No." after an answer (judged "stray 'I don't know' after full answer")
            if kept_ and re.fullmatch(r"\W*(?:no|nope|i (?:don'?t|do not) know|not sure|maybe)\W*", x_, re.I):
                continue
            if any(len(set(words(k_))) >= 4 and len(set(words(k_)) & xw) >= 0.8 * len(set(words(k_))) for k_ in kept_):
                continue
            kept_.append(x_)
        # every sentence starts with a capital ("hey. you just got here.", "bring the 3 iron ore": the writer copies
        # the player's lower case, and the blanks' game sentences were lowered to fit mid-sentence)
        if os.environ.get("VILLAGE_CAPS", "1") == "1":  # on since 12-01; VILLAGE_CAPS=0 off
            kept_ = [x_[:1].upper() + x_[1:] for x_ in kept_]
            # a game sentence's own mark next to the writer's ("Shall we??", "yours now..": 6 of 945 replayed replies)
            kept_ = [re.sub(r"([?!])[?!.]+$", r"\1", re.sub(r"(?<!\.)\.\.$", ".", x_)) for x_ in kept_]
        return " ".join(kept_) if kept_ else r

    def train_record(self, reply):
        if self.blank_pair and self.blank_pair[2] == reply:
            return {"msgs": self.blank_pair[0], "reply": self.blank_pair[1]}
        for m, text in reversed(getattr(self, "gens", [])):
            if text.strip() == reply.strip():
                return {"msgs": m, "reply": text}
        return None

    def with_blanks(self, msgs, said):
        """The reply in the villager's own words, with the game's facts as blanks the model places and code fills:
        the wording is free, the values can't be wrong. Missing blanks or a number of its own: one retry, then the
        model's own sentence plus the game's plain fact sentences."""
        blanks = {}
        for _, b in self.facts:
            blanks.update(b)
        # the shared past told back (past deals, what the other villager passed on, a message delivered, the plans):
        # the game's own sentence, placed whole, as a deal's terms are. Said in the model's own words, who did what
        # came out turned round about 40% of the wrong replies left (all 15 rounds, 2026-11-28), whatever the model.
        # Measured on all 15 rounds: 9.8% -> 10.3% wrong, ok 44% -> 43% (no gain): off by default (Village records=)
        records = [t for t, b in self.facts if set(b) & RECORD_KINDS] if self.v.records else []
        if records:
            for k in RECORD_KINDS | {"WHO"}:
                blanks.pop(k, None)
            blanks["RECORD"] = " ".join(records)
        meaning = {"WARES": "what you sell, with prices", "WANTS": "what you buy, with what you pay", "PRICE": "the price", "PAY": "the pay for the job", "THING": "the goods", "WHO": "the other villager's name",
                   "NEWS": "what that villager passed on", "GOT": "what they just brought", "LEFT": "what is still to come",
                   "STOCK": "how many you have left", "DONE": "that you passed their message on",
                   "DEALS": "what really passed between you, who gave what, said as it is",
                   "ABOUT": "what you know about them, from what they told you",
                   "PLANS": "the plans agreed between you",
                   "TERMS": "the deal, already said the right way round (who gives what, and the coins): put it in whole, "
                            "and don't say the deal again in your own words",
                   "RECORD": "what really happened, already said the right way round (who did what, and when): put it in "
                             "whole, and don't tell it again in your own words"}
        # told facts (what you know of them, the past deals, plans, news) are records: a blank filled with one reads
        # as a ledger ("your family: older brother, runs the boatyard"), so these are given as what is true, to say in
        # its own words; values (prices, counts, goods) stay blanks the game fills
        told = {k: v for k, v in blanks.items() if k in TOLD_KINDS}
        listing = "; ".join("[%s] (%s)" % (k, meaning.get(k, k.lower())) for k in blanks if k not in told)
        ask = (said + "\n(Answer in your own words and your own manner, one or two sentences, answering everything they "
               "asked.%s%s)" % (
                   (" The game's facts go in as blanks it fills in: %s. Put each blank where it fits your sentence; never "
                    "write a number, price or count yourself." % listing) if listing else "",
                   (" What is true, to say in your own plain words (keep every number and who did what exactly as it "
                    "is, add nothing, and don't recite it like a list): %s." % "; ".join(told.values())) if told else ""))
        need = [k for k in blanks if k in ("PRICE", "PAY", "NEWS", "GOT", "LEFT", "STOCK", "DONE", "WARES", "WANTS", "DEALS", "ABOUT", "PLANS", "TERMS", "RECORD")]  # the goods may go unsaid
        names = [o.name.split()[-1].lower() for o in self.v.villagers.values() if o is not self]

        allowed = set(re.findall(r"\d+", digits(" ".join(blanks.values()))))
        texts = " ".join(t for t, _ in self.facts).lower()
        # the way round the game has it: a reply saying the other way is false whatever its numbers
        player_sold = re.search(r"\byou sold me\b|\bhere'?s your \d+ coins\b|\bi'?d give you\b|\bfor me, and here|\bi paid you\b|\byou brought me\b", texts)
        player_bought = re.search(r"\byou bought\b|\bit'?s yours\b|\bwill you take it\b|\byou paid me\b", texts)
        way = None
        if player_sold and not player_bought:
            # and, whatever the words, coins reaching me ("I took your nine coins") is the wrong way round
            way = r"\byou bought\b|\bi sold (?:you|ye)\b|\byou paid me\b|\bi'?ll sell (?:you|ye)\b|\bbought [^.?!]{0,30}from me\b|\band paid\b(?! you)|" \
                  r"\b(?:i took|i got|i received|i had|you gave me|you handed me|you paid)\b[^.?!]{0,20}\bcoins?\b|" \
                  r"\bi (?:brought|gave|handed|sold) (?:you|ye)\b(?![^.?!]{0,20}\bcoins?\b)|\b(?:brought|gave) [^.?!]{0,30}\bto you\b|" \
                  r"\byou (?:got|took|received) (?![^.?!]{0,15}\bcoins?\b)[^.?!]{0,40}\b(?:from me|for)\b"  # the goods reaching them ('You got three iron ore (from me) for nine coins', feel_deals)
        elif player_bought and not player_sold:
            # and coins reaching them is the wrong way round
            way = r"\byou sold me\b|\bi bought\b|\bi paid (?:you|ye)\b|\bi'?d (?:give|pay) (?:you|ye)\b|\bhere(?:'s| are) your (?:\d+ )?coins\b|" \
                  r"\b(?:i gave you|i handed you|you got|you took|you received)\b[^.?!]{0,20}\bcoins?\b"

        def present(k, r):
            v = blanks[k]
            if "[%s]" % k in r or v.lower() in r.lower():
                return True
            if k in ("TERMS", "RECORD"):  # the deal in its own words is the thing this blank exists to prevent
                return False
            if k == "DEALS":  # one of the deals said whole is an answer; check_ways holds the rest to the records
                return any(all(re.search(r"\b%s\b" % n, digits(r.lower())) for n in re.findall(r"\d+", part)) and re.findall(r"\d+", part)
                           for part in v.split("; "))
            nums = re.findall(r"\d+", digits((v.split(",")[0] if k == "PRICE" else v).lower()))  # "two loaves for two coins" for "2 loaves of bread", "2 coins in all, 1 each"
            if not nums:  # a fact in words ("you're from Oakhaven; your work: ledgers"): most of its words said
                pn = ((self.mem.person()["name"] or {}).get("value") or "").lower()
                ws = [w for w in words(v) if len(w) > 3 and w not in ("your", "you're", "from", "work", "name", "family", "plans",
                                                                     "they", "their", "them", "told", "likes", pn)]
                return bool(ws) and sum(w in words(r) for w in ws) >= 0.6 * len(ws)
            return all(re.search(r"\b%s\b" % n, digits(r.lower())) for n in nums)

        def fill(r):
            if any(not present(k, r) for k in need):
                return None
            if any("[%s]" % k in r for k in told) or re.search(r"\byour (?:work|family|plans|home):|\bas i have it:|\bof you, i know:", r, re.I):
                return None  # a record pasted, not said
            said_before = {x.strip().lower() for t in self.st.get("recent", [])[-6:] for x in re.split(r"(?<=[.!?])\s+", t) if len(x) > 25}
            if any(x.strip().lower() in said_before for x in re.split(r"(?<=[.!?])\s+", r) if len(x) > 25):
                return None  # a sentence said word for word before (the blanks path had no repetition check)
            if "in all" in blanks.get("PRICE", "") and re.search(r"\[PRICE\]\s*(?:each|apiece|a piece|per\b|for each|a (?:loaf|chunk|lump|bundle|bunch|herb|one))", r, re.I):
                return None  # a total placed as the price of one
            each = re.search(r"in all, (\d+) each", blanks.get("PRICE", ""))
            if each and any(n != each.group(1) for n in re.findall(
                    r"\b(\d+) coins? (?:each|apiece|a piece|per\b|for each|a (?:loaf|chunk|lump|bundle|bunch|herb))", digits(r.lower()))):
                return None  # "two coins each" for 2 coins in all
            if "RECORD" in blanks:
                r = re.sub(r"\[RECORD\]\s*[.!?]?", lambda m: blanks["RECORD"], r)  # the record ends its own sentences
                rec = blanks["RECORD"]
                parts = re.split(r"(?<=[.!?])\s+", r.strip())
                rec_parts = {x.strip().lower() for x in re.split(r"(?<=[.!?])\s+", rec.strip())}
                rec_words = {w for w in words(rec) if len(w) > 3}
                # the record told once, by the game: the model's own sentence telling the same thing again goes (most
                # of its words are the record's); an answer to another part of the line stays (dropping every
                # sentence that named the other villager left their other questions unanswered)
                restates = lambda x: (lambda ws: bool(ws) and len(ws & rec_words) >= 0.5 * len(ws))({w for w in words(x) if len(w) > 3})
                r = " ".join(x for x in parts if any(rp[:30] in x.lower() for rp in rec_parts if rp) or not restates(x))
            if "TERMS" in blanks and os.environ.get("VILLAGE_CAPS", "1") == "1":
                # the terms are the game's whole sentence: the sentence the writer put them in becomes the terms alone,
                # keeping at most a short lead-in set off by a comma ("Aye, [TERMS]"). Whatever the writer wrapped round
                # them ("and I offer you [TERMS] would be ... Would you like them?") is where the stitched, doubled
                # deal sentences came from (replays 12-01); one rule for the sentence, not a fix per wrapping
                m_ = re.search(r"\[TERMS\]", r)
                if m_:
                    s0 = max(r.rfind(c_, 0, m_.start()) for c_ in ".!?") + 1
                    e_ = re.search(r"[.!?]", r[m_.end():])
                    e0 = m_.end() + e_.end() if e_ else len(r)
                    lead = r[s0:m_.start()].strip()
                    lead = lead if re.fullmatch(r"\w+(?:\s\w+)?\s*[,—–-]", lead) else ""
                    r = (r[:s0] + (" " if s0 else "") + (lead + " " if lead else "") + "[TERMS]" + r[e0:]).strip()
            if "TERMS" in blanks:
                # the terms are a whole sentence, so they start one: a lead-in running into them without a pause goes
                # ("The charcoal is for [TERMS]" -> "The charcoal is for I'll sell you...", all three models, Sonnet
                # round s1); one set off by a comma or dash stays ("Aye, [TERMS]")
                r = re.sub(r"(^|[.!?]\s+)[^.!?\[]*[^\s,;:—–\-\[.!?]\s+\[TERMS\]", r"\1[TERMS]", r)
            if "TERMS" in blanks:  # the terms are a sentence: ended, if the model ran on ("[TERMS] deal done")
                r = re.sub(r"\[TERMS\](?=\s+(?!(?:and|but|so|if|then|for|to|with|or|now|today|here|there|then|yet)\b)[A-Za-z]|\s*$)",
                           lambda m: blanks["TERMS"] + ("" if blanks["TERMS"][-1] in ".!?" else "."), r)
            for k, v in blanks.items():
                r = r.replace("[%s]" % k, v)
            r = re.sub(r"(^\s*|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), r)  # "[TERMS]." opening a sentence
            if "TERMS" in blanks:
                # the deal is said once, by the game: another sentence of its own on the deal is where it slipped
                # ("I've sold you the nails for 2 coins. Got your nails, and the coins.")
                t_ = blanks["TERMS"].lower()
                deal_words = r"\b(?:coins?|buy|bought|sell|sold|pay|paid|deal|take it|take them|yours|mine|%s)\b" % "|".join(
                    re.escape(a) for i in self.v.world.items_named(blanks["TERMS"]) for a in set([self.cat[i]["name"]] + self.cat[i].get("aliases", [])))
                kept = [x for x in re.split(r"(?<=[.!?])\s+", r.strip())
                        if t_.split(".")[0][:25] in x.lower() or t_.split(". ")[-1].lower() in x.lower() or not re.search(deal_words, x, re.I)]
                r = " ".join(kept)
                # nor a tail of its own on the terms' sentence ("... and it's yours now - yes, here's your herb, and the
                # 5 coins", round 7): what follows the terms in their sentence goes when it speaks of the deal
                full = blanks["TERMS"]
                i = r.lower().find(full.lower())
                if i >= 0:
                    j = i + len(full)
                    end = re.search(r"[.!?](?:\s|$)", r[j:])
                    tail = r[j:j + end.start()] if end else r[j:]
                    if tail.strip(" ,;:-—–") and re.search(deal_words, tail, re.I):
                        r = (r[:j].rstrip(" ,;:-—–") + ("" if full[-1] in ".!?" else ".") + r[j + len(tail):].lstrip(".")).strip()
            r = re.sub(r"([?!])\.", r"\1", r)  # "Will you take it?." (a blank's own end, then the model's)
            r = re.sub(r"(coins?) coins?", r"\1", r)  # "[PAY] coins" with PAY = "20 coins"
            r = re.sub(r"(each) each", r"\1", r)
            r = re.sub(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+(\d+\s)", r"\1", r)
            r = re.sub(r"(coins each) coins?", r"\1", r)
            # a quantity word of its own before the game's number ("some [THINGS]" -> "some 2 healing herbs", "a few 3
            # iron ore", "a certain 2 herbs", "for a 5 coins each": judged stiff in s2): the number alone
            r = re.sub(r"\b(?:some|a few|a certain|a couple of|several|a|an)\s+(?=\d)", "", r, flags=re.I)
            # a sentence said twice running (the terms' own "Will you sell it?" and the model's after it): once
            r = self.tidy(r)
            if "[" in r:
                return None
            if re.search(r"\b(?:%s)\b" % "|".join(map(re.escape, blanks)), r):  # a blank's name written as a word ("GOT one herb")
                return None
            rest = digits(r.lower())
            for v in blanks.values():
                rest = rest.replace(digits(v.lower()), " ")
            # its own words for a fact are fine when every number is the game's and the way round is the game's
            if set(re.findall(r"\d+", rest)) - allowed or (way and re.search(way, rest)) \
                    or (self.v.world.item_in(rest)[0] and not any(self.v.world.item_in(v)[0] for v in blanks.values())) \
                    or ("NEWS" not in blanks and any(n in rest for n in names) and not "WHO" in blanks):
                return None
            # every check, the price check too: the replies with the most numbers had been getting the fewest checks
            if self.check_truth(r) or self.check_voice(r, self.system) or self.check_who(r) or self.check_state(r) or self.check_price(r):
                return None
            if getattr(self, "_cover", False) and self.uncovered(r):  # a part of their line left unanswered: try again
                return None
            return r

        m = msgs[:-1] + [{"role": "user", "content": ask}]
        for k in range(2):
            self._cover = k == 0  # the first try must answer every part; the second needn't, rather than fall back
            raw = self.generate(m)
            r = fill(raw)
            if r:
                self._cover = False
                self.blank_pair = (self.gens[-1][0], raw, r)  # the model's own words, blanks unfilled: what it wrote
                return r
        self._cover = False
        # once more, with the facts as plain sentences to say in its own words (checked the same way), before the
        # game's own plain sentences: those read as a ledger (round 11: "As I have it: ...", "Of you, I know: ...")
        plain = " ".join(t for t, _ in self.facts)
        raw = self.generate(msgs[:-1] + [{"role": "user", "content": said + "\n(Say this to them in your own words and "
                                          "manner, one or two sentences, keeping every fact exactly and adding nothing: \"%s\")" % plain}])
        r = fill(raw)
        if r:
            self.blank_pair = (self.gens[-1][0], raw, r)  # its own words for the facts, before the game's small fixes
        return r or None  # the ordinary reply instead: facts in the note, every check

    def vary(self, t):
        """The plain fact sentence, said one of a few ways (so a fallback doesn't come out the same every time)."""
        k = self.pick(3)
        m = re.match(r"That's (\d+ coins) for (.+)\. Will you take it\?$", t)
        if m:
            return ["That's %s for %s. Will you take it?", "%s for %s, then.", "It comes to %s for %s."][k] % (
                (m.group(1), m.group(2)) if k != 1 else (m.group(1).capitalize(), m.group(2)))
        m = re.match(r"I'd give you (\d+ coins) for (.+)\.$", t)
        if m:
            return ["I'd give you %s for %s.", "%s for %s is what I'd pay.", "I can do %s for %s."][k] % (
                (m.group(1), m.group(2)) if k != 1 else (m.group(1).capitalize(), m.group(2)))
        return t

    def flavour(self, msgs, said):
        """One short sentence of the villager's own around a fact the game states: no numbers, things or reports."""
        ask = (said + "\n(The game says this part for you, word for word: \"%s\". Write ONLY one short sentence of your "
               "own to go before it: a reaction, a feeling or a question back, in your manner. No numbers, prices, coins, "
               "things handed over, or what anyone else said.)" % self.fact)
        f = self.generate(msgs[:-1] + [{"role": "user", "content": ask}])
        f = re.split(r"(?<=[.!?])\s+", f.strip())[0] if f.strip() else ""
        names = [o.name.split()[-1].lower() for o in self.v.villagers.values() if o is not self]
        if (re.search(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twenty|fifteen|coins?|price)\b", f, re.I)
                or self.v.world.item_in(f)[0] or any(n in f.lower() for n in names)
                or self.check_truth(f) or self.check_voice(f, "") or self.check_who(f)
                or words(f)[:3] == words(self.fact)[:3]):
            return ""
        return f

    def check_claims(self, reply, msgs, said):
        """Read the reply back into its claims (tools/claims.py) and check them against the records: one retry with the
        corrections, then any sentence still false is dropped. Returns (reply, what was wrong)."""
        # what changed hands and prices, read back in any wording (the full set only with claims=True: on the 9B
        # its other kinds raised false alarms that made replies stiff, replays 2026-11-27)
        kinds = claims_mod.KINDS if self.v.claims else ("moved", "prices")
        every = "|".join(re.escape(a) for i, it in self.cat.items() for a in set(it.get("aliases", []) + [it["name"]]))
        if not re.search(r"\b(?:%s)\b|\b(?:here|take|yours|hand|handed|have it|got it|paid|pay)\b" % every, reply.lower()):
            return reply, []
        others = [o.name for k, o in self.v.villagers.items() if k != self.vid]
        read = lambda r: claims_mod.check(claims_mod.read(r, self.name, others, post, self.v.model), self, kinds)
        bad = read(reply)
        if not bad:
            return reply, []
        fix = "; ".join('"%s": %s' % (q, c) for q, c in bad)
        retry = self.generate(msgs[:-1] + [{"role": "user", "content": said + "\n(that is not true: %s. Say it again, true to this)" % fix}])
        bad2 = read(retry) if not self.check(retry) else [("", "")]
        if not bad2:
            return retry, bad
        best, faults = (retry, bad2) if bad2 != [("", "")] else (reply, bad)
        quotes = [q.lower() for q, _ in faults if q]
        kept = [x for x in re.split(r"(?<=[.!?])\s+", best) if not any(q[:40] in x.lower() for q in quotes)]
        return (" ".join(kept) if kept else best), bad

    def moved_text(self):
        """What changed hands this line, as the game shows it under the reply."""
        if not self.moved:
            return ""
        name = lambda i: "coins" if i == "coin" else self.cat[i]["name"]
        got = ", ".join(name(i) for i in self.gave)  # what the villager gave, the player got
        gave = ", ".join(name(i) for i in self.received)
        return "you gave %s%s" % (gave or "nothing", "; you got %s" % got if got else "")

    def end_conversation(self):
        if self.st["offer"]:
            self.st["offer"] = None  # walking away is not a yes
        self.history = []
        self.st["recalled"] = []  # a new conversation may ask again


class Village:
    def __init__(self, model, understand_model, fresh, claims=False, facts=True, drafts=False, diet=True, records=False, think=False, plans=True,
                 full_memory=False, open_reading=None):
        self.model, self.understand_model, self.claims, self.facts, self.drafts = model, understand_model, claims, facts, drafts
        # open_reading (2026-11-30, docs/DIALOGUE_STATE.md): the line is read against the numbered open items
        # (dialogue_state.read_acts) and each act decided by the game's own handlers, in place of the pattern routing
        # in decide; off by default until paired blind rounds say otherwise. VILLAGE_OPEN_READING=1 turns it on.
        # on by default since 2026-11-30 with the trained reader (village-reader2): blind rounds mean 4.9 -> 6.4, wrong
        # 12.7% -> 7.3%; VILLAGE_OPEN_READING=0 for the old pattern routing
        self.open_reading = open_reading if open_reading is not None else os.environ.get("VILLAGE_OPEN_READING", "1") == "1"
        # button_deals (2026-11-30, owner: "whatever you think is best ... if it doesn't break the immersion too much"):
        # goods and coins move only on a button (Accept / Give, a handshake); typed words propose, haggle, agree and
        # ask, and the villager answers them, but a misread can never move the wrong thing. Deals going wrong capped
        # every 11-29 blind round at 4. VILLAGE_BUTTON_DEALS=1 turns it on.
        self.button_deals = os.environ.get("VILLAGE_BUTTON_DEALS", "1") == "1"  # on by default since 2026-11-30 (paired blind rounds)
        # full_memory (owner, 2026-11-29, to measure): everything between you and this player is in the prompt every turn
        # (no diet, no scope filter), so remembering doesn't hang on the game seeing that a line asks about the past
        self.full_memory = full_memory
        # diet: the prompt carries only the places and player facts the line touches. Measured on all 15 rounds
        # (2026-11-28) with the cleaned fact store: 11.7% -> 9.8% wrong, ok 43% -> 44%; on by default
        self.diet = diet
        self.think = think  # the reply model thinks before it answers (slower; for hybrid models)
        self.plans = plans  # a line asking several things gets a reply plan, each part with the game's answer or theirs
        self.records = records  # the shared past told in the game's own sentence ([RECORD]); see with_blanks
        load = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
        self.life, self.personas, self.voices = load("data/life.json"), load("tools/personas.json"), load("data/voices.json")
        self.tasks, self.items = load("data/tasks.json"), load("data/items.json")
        self.schedules = load("data/schedules.json")["schedules"]
        self.world = World()
        self.state = {"day": 1, "period": 1, "inv": dict(self.items["start_inventory"].get("player", {})), "villagers": {}}
        if not fresh and os.path.exists(STATE):
            self.state = json.load(open(STATE, encoding="utf-8"))
        named = [(pl["names"][0], pl["x"], pl["y"]) for pl in self.life["places"].values() if pl.get("names")]
        spots, self.gather_spots = {}, []
        for g in load("data/gather.json")["spots"]:
            near = min(named, key=lambda n: (n[1] - g["x"]) ** 2 + (n[2] - g["y"]) ** 2)[0]
            spots.setdefault(self.items["items"][g["item"]]["name"], []).append("%s near %s" % (g.get("label", "some"), near))
            self.gather_spots.append((g["item"], g.get("label", "some"), near))
        self.gathering = "; ".join("%s: %s" % (k, " and ".join(v)) for k, v in spots.items())
        Memory.village_people = set(self.world.people) | self.world.here | self.world.titles
        # what talk of trade sounds like here: the general words, and this game's trades and workplaces ("forge", "smith")
        self.trade_words = TRADE_WORDS | self.world.work_words | {r for r in self.world.role_phrases if " " not in r}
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
                pr["done_day"] = self.day
                rest = pr["what"]
                m = re.match(r"the traveller's name is (\w+)(?:\s*;\s*(.*))?$", rest, re.I)
                if m:  # the name is a record itself; anything else the message said is passed on as well
                    rest = (m.group(2) or "").strip()
                    known = b.mem.person()["name"]
                    if known and known["value"].lower() == m.group(1).lower():
                        pr["state"] = "moot" if not rest else "kept"
                        out.append("%s went to tell %s %s's name, but %s already knew it" % (a.name, b.name, a.mem.display(), b.name))
                    else:
                        b.mem.set_name(m.group(1).capitalize(), self.day, source=a.name)
                        pr["state"] = "kept"
                        out.append("%s told %s %s's name" % (a.name, b.name, m.group(1).capitalize()))
                if rest:
                    text = a.mem.plain(rest) if a.mem.person()["name"] else rest  # by the name the teller knows them by
                    an = a.mem.person()["name"]
                    if an and not b.mem.person()["name"] and an["value"].lower() in text.lower():
                        b.mem.set_name(an["value"], self.day, source=a.name)  # "Sam asked me to tell you...": now you know it
                    b.mem.s.setdefault("heard", []).append({"from": a.name, "about": "player", "day": self.day, "said_day": pr["day"],
                                                             "kind": "message", "text": text})
                    pr["state"] = "kept"
                    out.append("%s told %s: %s" % (a.name, b.name, text))
        self.save()
        return out

    def next_day(self):
        """Night passes; in the morning the villagers meet (so what they pass on is this morning's news)."""
        self.state["day"] += 1
        self.state["period"] = 1
        for vil in self.villagers.values():
            vil.mem.overnight(self.day)
        out = self.meet()
        self.save()
        return out


HELP = """/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/wares     the trade menu's lists     /buy <thing> [n], /sell <thing> [n]   trade (fixed prices; then /accept)
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit"""


def main():
    ap = argparse.ArgumentParser()
    in_game = [k for k, v in json.load(open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8"))["villagers"].items()
               if v.get("in_game", True)]  # whoever this game's data puts in it
    ap.add_argument("villager", choices=in_game)
    ap.add_argument("--tier", choices=["16gb", "8gb"], default="16gb", help="16gb: Nemotron 3.5 Bolt E4B, 8gb: Qwen3 4B Instruct 2507 (model screen, 2026-11-29)")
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
        if cmd == "/wares":
            sell, buy = cur.wares()
            print("   %s sells: %s" % (cur.name, "; ".join(sell) or "nothing"))
            print("   %s buys: %s" % (cur.name, "; ".join(buy) or "nothing")); continue
        if cmd in ("/buy", "/sell"):
            rest = line.split()[1:]
            qty = int(rest[-1]) if rest and rest[-1].isdigit() else 1
            thing = " ".join(rest[:-1] if rest and rest[-1].isdigit() else rest)
            print("%s> %s" % (cur.name, cur.menu_trade(cmd[1:], thing, qty)))
            if cur.st.get("menu_quote"):
                print("   [Accept] [Decline]")
            print(); continue
        if cmd in ("/accept", "/decline") and cur.st.get("menu_quote"):
            print("%s> %s" % (cur.name, cur.menu_trade(cmd[1:])))
            print(); continue
        button = {"/give": "give", "/accept": "accept", "/decline": "decline"}.get(cmd)
        if button:
            line = {"give": "Here, take these.", "accept": "Yes, it's a deal.", "decline": "No thanks, not now."}[button]
            print("   (button: %s)" % button)
        reply = cur.say(line, button)
        print("%s> %s" % (cur.name, reply))
        if cur.last.get("moved_text"):
            print("   (%s)" % cur.last["moved_text"])
        if v.button_deals and cur.ui_hint():
            print("   %s" % cur.ui_hint())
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
