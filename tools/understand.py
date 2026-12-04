"""
Understand one player line (step 3b of docs/CONVERSATION_FEEL.md; Claude, 2026-11-26).

Before anything is decided, remembered or said, the line is turned into what it MEANS, using the last few turns:
"Could you also let the blacksmith know?" after "you can call me thomas" becomes
  {kind: request, meaning: "The traveller asks Maren to tell Garrick that the traveller's name is Thomas.",
   request: {type: pass_message, target: Garrick, content: "the traveller's name is Thomas"}}

Two readers, each doing what it is good at:
  - code: what has a sure sign in the words (a farewell, "my name's X", the game's own job and trade words while an
    offer is open, item names, who "him" is when one person was just named)
  - the model (one short call, fixed fields, temperature 0): the meaning in context, facts, requests, how the line
    treats the villager
then code checks every model field against the line itself, so a small model cannot slip in a name, a deal or a fact
that was never said. What fails a check is dropped, never guessed.

    from understand import World, understand
    w = World()                                    # people and items from data/*.json
    u = understand(line, ctx, "elder", w, player_name="Thomas", offer="bring you 2 healing herbs for 20 coins")
"""
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLLAMA = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen3:4b-instruct-2507-q4_K_M"
KINDS = ["greeting", "farewell", "question", "request", "statement", "answer", "reaction", "confused"]
REQUESTS = ["none", "work", "buy", "sell", "price", "give", "pass_message", "accompany", "keep_secret", "other"]
SLOTS = ["from", "family", "looking_for", "occupation", "plans", "likes", "other"]
TOWARD = ["none", "insult", "compliment", "apology", "thanks"]
# what a line asks the villager to recall or confirm about what already passed between them: the game answers these
# from its records (the model, asked "who paid who?", answers from its priors and flips about half the time;
# tools/eval_recall.py, 2026-11-27)
RECALL = ["deals", "message", "traveller", "plan", "job"]

SCHEMA = {
    "type": "object",
    "properties": {
        "meaning": {"type": "string"},
        "kind": {"type": "string", "enum": KINDS},
        "name": {"type": "string"},
        "facts": {"type": "array", "items": {"type": "object", "properties": {
            "slot": {"type": "string", "enum": SLOTS}, "value": {"type": "string"}}, "required": ["slot", "value"]}},
        "request": {"type": "object", "properties": {
            "type": {"type": "string", "enum": REQUESTS}, "target": {"type": "string"}, "content": {"type": "string"}},
            "required": ["type", "target", "content"]},
        "agrees": {"type": "string", "enum": ["none", "yes", "no"]},
        "toward": {"type": "string", "enum": TOWARD},
        "recall": {"type": "array", "items": {"type": "string", "enum": RECALL}},
    },
    "required": ["meaning", "kind", "name", "facts", "request", "agrees", "toward", "recall"],
}

GUIDE = """You read one line a traveller says to {villager} in a village game, and write down what it means.
The people in the village: {others}.

Fields:
- meaning: one sentence in the third person ("The traveller ..."), standing on its own: replace "he", "him", "it",
  "them", "that", "two" and "my name" with what they refer to in the talk so far.
- kind:
  greeting | farewell (any goodbye, even misspelt: "cya", "gobai") | question (asks about anything, including about
  {villager} or what was said) | request (asks {villager} to do or give something) | statement (tells something,
  including insults and praise) | answer (replies to what {villager} just asked or offered) | reaction (only a short
  "ok", "lol", "hmm", "cool", "good") | confused (ONLY when they say they didn't follow {villager}'s last line:
  "what?", "huh?", "yes to what", "what do you mean", "what are you talking about").
- name: the traveller's own name, only if they give it in THIS line ("my name's X", "call me X", "I'm X"); else "".
- facts: what the line tells about the traveller themselves. slot: from (where they come from) | family (a relative,
  with their name) | looking_for (what or who they are looking for, and if they found it) | occupation (their trade) |
  plans (what they say they will do) | likes | other. Only what THIS line says (not earlier lines), with "he",
  "him" etc. replaced by who they are; "I found him" updates looking_for. A question tells no facts. [] if none.
- request: what they ask {villager} to DO (a question that only wants an answer is not a request; "where can I
  sleep" asks for an answer). type: work (asks for a job, chores or if {villager} needs help) | buy |
  sell (buy = the traveller buys from {villager}; sell = the traveller sells to {villager}, "would you buy my X") |
  price (asks what something costs) | give (the traveller hands or offers {villager} something) | pass_message
  (tell someone else something: target = who, by name; content = the whole message as it should be passed on,
  with "my name", "him", "her" filled in: "keep an eye out for the traveller's brother Elric, tall with red hair") |
  accompany (go somewhere with them or meet them, now or later, "shall we meet at the well tomorrow?": target = where; content = what for and when, "to look at the
  glowing mushroom, tomorrow morning") | keep_secret (asks {villager} not to tell: content = the
  secret) | other (anything else, like asking {villager} to pretend or play a role) | none.
  For buy, sell, price and give, content = the thing, with how many ("2 horseshoes"). "" when not needed.
- agrees: yes or no only when the line answers an offer or a yes/no question {villager} just made; else none.
- toward: how the line treats {villager}: insult | compliment | apology | thanks | none.
- recall: what the line asks {villager} to remember, confirm or settle about what ALREADY happened or was agreed
  between them (a challenge or complaint counts: "you owe me", "that was me yesterday"): deals (past trades: what
  was bought or sold, who paid whom, what is owed) | message (whether a message was passed on, what another
  villager said or passed on) | traveller (what {villager} knows about the traveller: their name, home, work,
  family, what they told before) | plan (a meeting or plan agreed EARLIER that they ask about or bring up:
  "here as we planned", "remember what we said for today?"; making a new plan, "see you tomorrow", is not) | job (a job between them, what was
  agreed for it). [] when the line asks none of these (a new offer, a price today, {villager}'s own life).

Examples:
{villager}: "Ah, Thomas. A fine name."
Traveller: "could you let the farmer know too?"
-> {{"meaning": "The traveller asks {villager} to tell the farmer that the traveller's name is Thomas.", "kind": "request", "name": "", "facts": [], "request": {{"type": "pass_message", "target": "the farmer", "content": "the traveller's name is Thomas"}}, "agrees": "none", "toward": "none", "recall": []}}

{villager}: "I need four planks. Ten coins. Will you do it?"
Traveller: "sure thing"
-> {{"meaning": "The traveller agrees to bring {villager} four planks for ten coins.", "kind": "answer", "name": "", "facts": [], "request": {{"type": "none", "target": "", "content": ""}}, "agrees": "yes", "toward": "none", "recall": []}}

{villager}: "What brings you here?"
Traveller: "im a fisher from the south, looking for work. i'll head north after"
-> {{"meaning": "The traveller says they are a fisher from the south, looking for work, and will head north afterwards.", "kind": "answer", "name": "", "facts": [{{"slot": "occupation", "value": "fisher"}}, {{"slot": "from", "value": "the south"}}, {{"slot": "looking_for", "value": "work"}}, {{"slot": "plans", "value": "head north after"}}], "request": {{"type": "work", "target": "", "content": ""}}, "agrees": "none", "toward": "none", "recall": []}}

{villager}: "You look tired."
Traveller: "keep this quiet, but i lost my sister's ring. my sister mira, she lives in the city"
-> {{"meaning": "The traveller asks {villager} to keep it secret that they lost their sister Mira's ring; Mira lives in the city.", "kind": "request", "name": "", "facts": [{{"slot": "family", "value": "sister Mira, lives in the city"}}, {{"slot": "other", "value": "lost their sister's ring"}}], "request": {{"type": "keep_secret", "target": "", "content": "they lost their sister's ring"}}, "agrees": "none", "toward": "none", "recall": []}}

{villager}: "The weather's turning."
Traveller: "huh?"
-> {{"meaning": "The traveller did not follow what {villager} said about the weather.", "kind": "confused", "name": "", "facts": [], "request": {{"type": "none", "target": "", "content": ""}}, "agrees": "none", "toward": "none", "recall": []}}

{villager}: "Good morning."
Traveller: "morning. did Maren pass on my message? and who paid who for that ore yesterday?"
-> {{"meaning": "The traveller asks {villager} whether Maren passed on their message, and who paid whom for the ore yesterday.", "kind": "question", "name": "", "facts": [], "request": {{"type": "none", "target": "", "content": ""}}, "agrees": "none", "toward": "none", "recall": ["message", "deals"]}}

{villager}: "The weather's turning."
Traveller: "are you a ghost"
-> {{"meaning": "The traveller asks whether {villager} is a ghost.", "kind": "question", "name": "", "facts": [], "request": {{"type": "none", "target": "", "content": ""}}, "agrees": "none", "toward": "none", "recall": []}}

Answer with JSON only, in this shape:
{schema}"""


def post(body, timeout=120):
    if str(body.get("model", "")).startswith("gemini"):  # a cloud model (tools/cloud.py), same body and answer shape
        import cloud
        return cloud.chat(body, timeout)
    req = urllib.request.Request(OLLAMA + "/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.loads(r.read())
    dump_call(body, out)
    return out


def dump_call(body, out):
    """Every call to the reading model, with its answer (VILLAGE_DUMP_CALLS=<file>, VILLAGE_DUMP_MODEL=<model>): the
    step-1 half of one adapter that reads and writes (12-01), so a trained writer keeps reading as well as the untrained
    model does (village-teach doing step 1 had dropped stored facts)."""
    path = os.environ.get("VILLAGE_DUMP_CALLS")
    if not path or body.get("model") != os.environ.get("VILLAGE_DUMP_MODEL", "nemotron-lean"):
        return
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"messages": body.get("messages"), "format": body.get("format"),
                                 "reply": (out.get("message") or {}).get("content", "")}, ensure_ascii=False) + "\n")
    except OSError:
        pass


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


# words that may follow a thing's name without being a thing it describes ("iron for you", "iron, please")
AFTER_THING = {"for", "and", "or", "to", "at", "is", "are", "was", "from", "in", "of", "please", "you", "u", "i", "it",
               "that", "this", "then", "too", "now", "each", "a", "an", "the", "coins", "coin", "here", "there", "if",
               "but", "so", "with", "on", "please", "thanks", "today", "please", "my", "me", "left", "back", "yet", "again",
               "right", "instead", "as", "would", "will", "can", "could", "do", "did", "does", "have", "has", "sell", "buy",
               # chat fillers and function words: "u want some bread tho?" had read 'bread' as describing a 'tho' (nsa_p18)
               "tho", "though", "pls", "plz", "lol", "haha", "anyway", "maybe", "also", "still", "ever", "either", "really",
               "mate", "friend", "bro", "man", "ok", "okay", "yeah", "yes", "no", "not", "cuz", "because", "since", "when",
               "while", "before", "after", "tomorrow", "tonight", "later", "first", "all", "any", "some", "just", "only",
               "plus", "apiece", "total", "want", "need", "got", "give", "take", "should", "might", "must", "we", "they",
               "he", "she", "him", "her", "them", "your", "ur", "his", "their", "our", "its", "which", "who", "what",
               "where", "why", "how", "by", "into", "about", "over", "under", "off", "out", "up", "down", "than", "very",
               "x", "s", "be", "been", "being", "were", "am", "make", "made", "bring", "brought", "too", "more", "less"}


def describes(alias, t, m, raw=""):
    """A one-word name followed straight by another word that is not a small word is that word's description
    ("iron hammer", "bread knife"), not the thing itself. Straight: not across a comma or a stop in the line itself
    ("i got a horseshoe, want it?" had read as a 'horseshoe want' and the gift as a thing of their own: nsb_p18)."""
    if " " in alias:
        return False
    if raw and re.search(r"(?<![a-z])%s\s*[,.;:!?)]" % re.escape(alias), raw.lower()):
        return False
    nxt = re.match(r"\s*([a-z']+)", t[m.end():])
    return bool(nxt) and nxt.group(1) not in AFTER_THING and not nxt.group(1).isdigit()


# count words, one table for every reader of a count ("twelve charcoal" had been read as one: s3 records)
COUNT_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
               "eleven": 11, "twelve": 12, "dozen": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
               "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50}
COUNT_ALT = "|".join(sorted(COUNT_WORDS, key=len, reverse=True))


def norm(text):
    """Words, spaced, for finding things: "loaves of my bread" is "loaves of bread" (round 11: a possessive in the
    middle of a thing's name hid it)."""
    t = " " + " ".join(words(text)) + " "
    return re.sub(r" of (?:my|your|his|her|our|their|the|some|these|those|that|this|fresh|good) ", " of ", t)


# ---------------------------------------------------------------- sure signs, read by code
NAME_PATTERNS = [r"^\W*names\s+([a-z][a-z'-]+)\W*$", r"\bmy name(?:'s| is)\s+([a-z][a-z'-]+)", r"\bname's\s+([a-z][a-z'-]+)", r"\bcall me\s+([a-z][a-z'-]+)",
                 r"\bit's\s+([a-z][a-z'-]+)$", r"\b[Ii](?:'m| am)\s+([A-Z][a-z-]+)\b(?!'s)"]
NAME_CUES = re.compile(r"\b(?:name|call me|i'm|i am|im|it's|its)\b", re.I)
NOT_NAMES = {"not", "just", "the", "a", "an", "so", "very", "really", "here", "back", "fine", "good", "ok", "okay",
             "sorry", "tired", "sure", "traveller", "traveler", "stranger", "from", "looking", "going", "running"}
FAREWELL = re.compile(r"\b(?:bye|goodbye|gobai|g'bye|cya|farewell|goodnight)\b|^\W*(?:see (?:ya|you)|later|take care)\W*$|"
                      r"\b(?:gotta|got to|have to|must|need to) go\b|\bi'm off\b", re.I)
CONFUSED = re.compile(r"^\s*(?:what+|wha+t|huh+|eh|who|sorry|come again|pardon)\W*$|\bwhat do you mean\b|\byes to what\b|"
                      r"\bwhat are you (?:talking|on) about\b|\bi don'?t (?:get|understand|follow)\b|\bmeaning what\b", re.I)
QUESTION = re.compile(r"\?\s*$|^\s*(?:what|whats|what's|qhat|wat|who|whos|who's|where|wheres|where's|when|why|how|do|does|"
                      r"did|are|is|aren't|isn't|can|could|would|will|have|has|was|were)\b", re.I)
YESNO_START = re.compile(r"^\s*(?:are|aren't|is|isn't|do|does|did|can|could|will|would|have|has|was|were)\s+(?:you|i|we|he|she|it|they|there)\b", re.I)
GREETINGS = {"hi", "hello", "hey", "heya", "hiya", "yo", "morning", "evening", "afternoon", "greetings", "howdy", "sup",
             "hallo", "hullo", "mornin", "g'day", "ello", "oi"}
WORK_WORDS = {"work", "job", "jobs", "help", "chore", "chores", "task", "tasks", "errand", "errands", "hand", "quest", "quests"}
APOLOGY = re.compile(r"\b(?:sorry (?:about|for|man|mate|dude|bro)|(?:i'?m|im|so|really|very) sorry|sorry,? i\b|my bad|didn'?t mean (?:it|that|to)|forgive me|i apologi[sz]e|i was (?:rude|wrong|out of line|mean))\b", re.I)
INSULT_AT_YOU = re.compile(r"\b(?:you'?re|ur|you are|you)\b.*\b(?:idiot|stupid|useless|fool|junk|worthless|ugly|dumb|annoying|liar|pathetic)", re.I)
PRONOUNS = {"him", "her", "them", "he", "she", "they", "someone", "the other villager", "other villager", "everyone"}


ASKED_ABOUT_TOLD = re.compile(r"\b(?:did|have|has|had)\s+(?:you|she|he|they|\w+)\b[^?.!]{0,60}?\b(?:tell|told|pass|passed|"
                              r"mention|mentioned|say|said|give|gave|deliver|delivered)\b", re.I)
ASK_TO_TELL = re.compile(r"\b(?:can|could|would|will|pls|please|plz)\s+(?:you\s+)?(?:\w+\s+)?(?:tell|let|pass|say|mention|give)\b|^\s*(?:tell|let|pass)\b", re.I)
FIRST_PERSON = [(r"\bi'm\b|\bim\b|\bi am\b", "the traveller is"), (r"\bi'll\b|\bi will\b", "the traveller will"),
                (r"\bi've\b|\bi have\b", "the traveller has"), (r"\bi'd\b", "the traveller would"),
                (r"\bmyself\b", "the traveller"), (r"\bmy\b", "the traveller's"), (r"\bmine\b", "the traveller's"),
                (r"\bme\b", "the traveller"), (r"\bi\b", "the traveller")]
THIRD_S = {"owe": "owes", "have": "has", "want": "wants", "need": "needs", "like": "likes", "love": "loves", "hate": "hates",
           "know": "knows", "think": "thinks", "miss": "misses", "live": "lives", "go": "goes", "come": "comes", "say": "says",
           "hope": "hopes", "wish": "wishes", "mean": "means", "do": "does", "am": "is", "was": "was", "can": "can"}
NOT_A_THING = r"(?:a|an|the|to|that|and|about|for|if|when|i|we|you|they|he|she|it|some|this|again|soon|now|today|tomorrow|later|so|too|know|is|was)"


ROLE_ALT = ""  # every way to name a villager by their role ("the smith|the elder|..."), set from the data by World


def resolve_message(content, target, line="", pron=None):
    """A message as it should arrive, with no one's pronouns left in it: the sender's "I/my" becomes the traveller
    (the game puts in their name on delivery), and the player's own "him/her/his" in a message for someone is that
    someone ("tell Garrick i owe him a loaf": "the traveller owes Garrick a loaf"). Only pronouns the player said are
    read this way: one the model wrote may mean the player."""
    c = content
    # an instruction to the one it is for becomes what it says ("warn Maren about a bold fox" -> "watch out for a bold
    # fox"; "tell her the gate's fixed" -> "the gate's fixed"): delivered, it had read "Garrick told me warn me about"
    if target:
        who = r"(?:%s|%s|her|him|them%s)" % (re.escape(target), re.escape(target.split()[-1]), ("|" + ROLE_ALT) if ROLE_ALT else "")
        # an "I/my" the player never said is the model's own voice, not the player's ("tell Garrick his jokes are
        # terrible" had come back "my jokes are terrible" and been delivered as the player's jokes, s2_p20): the
        # player's own words after "tell <them> (that)" are the message
        first = {"i", "i'm", "im", "my", "me", "mine", "myself", "i'll", "i've", "i'd"}
        # (the model may write the player as "the traveller" itself: the same, when the player said no I/my at all)
        if line and ((set(words(c)) & first) - set(words(line))
                     or (re.search(r"\bthe traveller\b", c, re.I) and not set(words(line)) & (first | {"traveller"}))):
            m = re.search(r"\b(?:tell|let)\s+%s\s+(?:know\s+)?(?:that\s+)?(.+)$" % who, line.strip(), re.I)
            # the player's own words must say something ("let the blacksmith know?" leaves "know": the message stays)
            if m and set(words(m.group(1))) - {"know", "that", "it", "this", "too", "also", "as", "well", "so", "about",
                                               "him", "her", "them", "please", "now", "then", "for", "me"}:
                c = m.group(1).strip(" .!?")
        # the asking around it goes first ("please tell her that ...", "could you let him know ..."): left in, it
        # arrived as "please tell me that you fixed my gate" (round 8, all 15 rounds)
        c = re.sub(r"^\s*(?:(?:please|pls|plz|just|kindly|could you|can you|would you|will you|maybe)\s+)+(?=(?:to\s+)?(?:tell|let|warn|remind|ask)\b)",
                   "", c, flags=re.I)
        c = re.sub(r"^\s*(?:to\s+)?ask\s+%s\s+(?:if|whether)\s+" % who, "do you know if ", c, flags=re.I)
        c = re.sub(r"^\s*(?:to\s+)?warn\s+%s\s+(?:about|of)\s+" % who, "watch out for ", c, flags=re.I)
        c = re.sub(r"^\s*(?:to\s+)?remind\s+%s\s+(?:about|of)\s+" % who, "don't forget ", c, flags=re.I)
        c = re.sub(r"^\s*(?:to\s+)?remind\s+%s\s+(?:that\s+|to\s+)" % who, "", c, flags=re.I)
        c = re.sub(r"^\s*(?:to\s+)?(?:tell|let)\s+%s\s+(?:know\s+)?(?:that\s+)?" % who, "", c, flags=re.I)
    said = set(words(line)) if line else {"him", "her", "his", "he", "she", "he's", "she's"}
    for pat, rep in FIRST_PERSON:
        c = re.sub(pat, rep, c, flags=re.I)
    c = re.sub(r"\bthe traveller (\w+)\b", lambda m: "the traveller " + THIRD_S.get(m.group(1).lower(), m.group(1)), c)
    if target:
        short = target.split()[-1]
        # only the target's own pronouns mean the target: "tell Maren Sir Blorp says she owes him turnips": she is Maren
        if pron == "she":
            said -= {"him", "his", "he", "he's"}
        elif pron == "he":
            said -= {"her", "she", "she's"}
        sub = lambda pat, rep, c, w: re.sub(pat, rep, c, flags=re.I) if said & w else c
        c = sub(r"\bhis\b", short + "'s", c, {"his"})
        c = sub(r"\bher\b(?=\s+(?!%s\b)[a-z])" % NOT_A_THING, short + "'s", c, {"her"})
        c = sub(r"\bhim\b", short, c, {"him"})
        c = sub(r"\bher\b", short, c, {"her"})
        if not re.search(r"\b(?:brother|sister|mother|father|son|daughter|wife|husband|friend|uncle|aunt|cousin|man|woman)\b", c, re.I):
            c = sub(r"\b(?:he|she)'s\b", short + " is", c, {"he's", "she's"})
            c = sub(r"\b(?:he|she)\b", short, c, {"he", "she"})
    # no part of a message ends on a word that joins it to the next ("i said hi and that my name is thomas": the name
    # is its own part, and the rest came "the traveller said hi and that", delivered "you said hi and"; owner's UE5
    # playtest 12-04)
    joiner = r"(?:\s*,)?\s+(?:and|but|or|which|because|plus)(?:\s+that)?\s*$"  # never a message's last word ("so", "then" can be)
    parts = []
    for p_ in c.split(";"):
        p_ = p_.strip()
        while re.search(joiner, p_, re.I):
            p_ = re.sub(joiner, "", p_, flags=re.I)
        parts.append(p_)
    return "; ".join(x for x in parts if x) or c


# introductions the patterns above missed (blind round nsb_p20, 11-30: "Pip Wobblesworth, professional cheese taster",
# "Greetings from Pip Wobblesworth", "name is Pip": the villager said "I don't know your name" three times); written
# with capitals, so read case-sensitively
NAME_INTROS = [r"\b[Nn]ame(?:'s| is)\s+([A-Z][a-z'-]+)", r"\b(?:[Gg]reetings|[Hh]ello|[Rr]egards|[Ww]ord) from\s+([A-Z][a-z'-]+)\b(?!'s)",
               r"(?:^|[.!?]\s+)([A-Z][a-z'-]+)\s+[A-Z][a-z'-]+,\s+(?:a|an|the|your|professional|apprentice|trader|merchant|traveller|traveler|"
               r"cooper|carpenter|weaver|farmer|baker|hunter|scholar|pedlar|peddler|student|newcomer|new)\b"]
VILLAGE_NAMES = {"garrick", "maren", "elder", "blacksmith", "smith"}


NEVER_NAMES = {"i", "im", "i'm", "me", "myself", "you", "back", "here", "heading", "just", "the", "a", "not", "so"}


def name_ok(n):
    """Whatever proposes a name (the code's patterns or the model), one rule: a word of letters, never a contraction
    or a word of the speaker's own ('Hello Elder Maren. I'm Pip...' had stored the name "I'm" through the code's
    own pattern, which skipped the model's check: 'Goodbye, I'.', tcb_p19)."""
    return bool(n) and "'" not in n and "’" not in n and n.lower() not in NEVER_NAMES and n.isalpha()


def find_name(line):
    for p in NAME_INTROS:
        m = re.search(p, line)
        # whose name it is: someone else's ("his name is Pippin!", of the player's cat, made the player Pippin for the
        # rest of the round, every message and record with it; blind batch F)
        if m and re.search(r"\b(?:his|her|its|their|our|your|\w+'s)\s+$", line[:m.start()], re.I):
            continue
        if m and m.group(1).lower() not in NOT_NAMES | VILLAGE_NAMES and name_ok(m.group(1)):
            return m.group(1).capitalize()
    for i, p in enumerate(NAME_PATTERNS):
        m = re.search(p, line if i == 5 else line.lower().strip(" .!"))
        if m and m.group(1).lower() not in NOT_NAMES and name_ok(m.group(1)):
            # "it's X" names them only written as a name ("It's Nora!") or said as a correction ("no, it's pip"):
            # "better it gets eaten while it's fresh!" had made the player "Fresh" (round 15)
            if i == 4 and not re.search(r"\b[Ii]t'?s\s+%s\b" % re.escape(m.group(1).capitalize()), line) \
                    and not re.search(r"\b(?:not|no|nah|wrong|actually|name|me)\b", line.lower()):
                continue
            return m.group(1).capitalize()
    return None


class World:
    """What code knows for sure: people (with every way to name them) and items, from data/*.json."""

    def __init__(self):
        life = json.load(open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8"))
        items = json.load(open(os.path.join(ROOT, "data", "items.json"), encoding="utf-8"))
        tasks = json.load(open(os.path.join(ROOT, "data", "tasks.json"), encoding="utf-8"))
        self.villagers = {k: v for k, v in life["villagers"].items() if v.get("in_game", True)}
        # every word for this game's own people and places comes from its data, so another game's data is all it
        # takes (the code had named Thornwick, Maren, Garrick, "the smith" and "elder" itself)
        self.village_name = life.get("village", {}).get("name", "")
        self.people = {}  # "garrick", "the blacksmith", "blacksmith", "smith" -> villager id
        self.titles = set()  # words before a name ("elder" of "Elder Maren")
        self.role_phrases = set()  # "the blacksmith", "the smith", "the elder", ...
        for k, v in self.villagers.items():
            role = v["role"].lower()
            parts = v["name"].lower().split()
            self.titles |= set(parts[:-1])
            words_ = [role.replace("the ", "")] + [w.lower() for w in v.get("role_words", [])]
            self.role_phrases |= {"the " + w for w in words_} | set(words_)
            for n in [v["name"].lower(), role] + words_ + parts:
                self.people[n] = k
        global ROLE_ALT
        ROLE_ALT = "|".join(re.escape(r) for r in sorted(self.role_phrases, key=len, reverse=True))
        not_place = {"above", "below", "back", "front", "east", "west", "north", "south", "side", "outside", "inside",
                     "near", "behind", "upper", "lower", "village", "middle"} | set(self.people) | self.titles
        self.place_words = {w for pl in life.get("places", {}).values() for n in pl.get("names", [])
                            for w in re.findall(r"[a-z]+", n.lower()) if len(w) > 3} - not_place
        self.work_words = {w for v in self.villagers.values()
                           for n in life.get("places", {}).get(v.get("work", ""), {}).get("names", [])
                           for w in re.findall(r"[a-z]+", n.lower()) if len(w) > 3}
        self.items = {}  # alias -> item id (longest aliases first when matching)
        for i, it in items["items"].items():
            for a in [it["name"]] + it.get("aliases", []):
                self.items[a.lower()] = i
        self.item_names = {i: it["name"] for i, it in items["items"].items()}
        self.intents = tasks["intents"]
        # this village: where the player is now, never where they come from ("I came to Thornwick" is not "from")
        self.here = {self.village_name.lower(), "here"} - {""}

    def name(self, vid):
        return self.villagers[vid]["name"]

    def others(self, vid):
        return ["%s (%s, %s)" % (v["name"], v["role"].replace("the ", ""), v.get("pronouns", "they/them"))
                for k, v in self.villagers.items() if k != vid]

    def pron(self, name):
        """'she' or 'he' for a villager named in the text (data/life.json pronouns), else None."""
        k = self.person_in(name or "")
        return (self.villagers[k].get("pronouns", "") or "").split("/")[0] or None if k else None

    def person_in(self, text, exclude=None):
        t = norm(text)
        found = [k for n, k in sorted(self.people.items(), key=lambda x: -len(x[0])) if " %s " % n in t and k != exclude]
        return found[0] if found else None

    def item_in(self, text):
        """The thing a line is about, and how many: (item id, count word or ""). With several things named, the one
        after the last buy/sell/give word ("I bought nails before; now I'd like one horseshoe": the horseshoe), else
        the last named. The count is the number standing with it ("two bundles of nails"), or one said after it
        about it ("three loaves ... would you like one": one), never a number for something else ("for two coins")."""
        t = norm(text)
        taken, found = [], []  # (start, end, item, count)
        for a, i in sorted(self.items.items(), key=lambda x: -len(x[0])):
            if i == "coin":
                continue
            for m in re.finditer(r"(?<= )%s(?= )" % re.escape(a), t):
                if describes(a, t, m, text):
                    continue  # "iron hammer": "iron" says what the hammer is made of; it isn't the ore
                if any(s < m.end() and m.start() < e for s, e in taken):
                    continue
                taken.append((m.start(), m.end()))
                c = re.search(r"\b(\d+|%s|a|an|some)" % COUNT_ALT + r"\s+$", t[:m.start()])
                # a measure between ("two chunks of iron ore", "a bundle of nails"): the count still stands with it
                c = re.search(r"\b(\d+|%s|a|an|some)" % COUNT_ALT + r"\s+(?:\w+\s+)?(?:of\s+)?$", t[:m.start()]) if not c else c
                found.append((m.start(), m.end(), i, c.group(1) if c else ""))
        if not found:
            return None, ""
        found.sort()
        verbs = [m.end() for m in re.finditer(r"\b(?:buy|sell|take|like|want|give|trade|order|need|have one|get)\b", t)]
        after = [f for f in found if verbs and f[0] >= verbs[-1]]
        s, e, item, count = after[0] if after else found[-1]
        if not count:  # "want any bread? i got 3 loaves": the count stands with another mention of the same thing
            count = next((f[3] for f in found if f[2] == item and f[3] not in ("", "a", "an", "some")), "")
        later = re.search(r"\b(?:like|want|take|have|spare|give you|offer you)\s+(one|two|three|a couple|some)\b(?!\s+(?:of\s+)?[a-z]+s\b)", t[e:])
        if later and not after:
            count = later.group(1)
        return item, count

    def items_named(self, text):
        """Every distinct thing named, each mention read once ("iron dagger" is the dagger, not also iron ore)."""
        t = norm(text)
        taken, found = [], set()
        for a, i in sorted(self.items.items(), key=lambda x: -len(x[0])):
            for m in re.finditer(r"(?<= )%s(?= )" % re.escape(a), t):
                if describes(a, t, m, text):
                    continue  # "iron hammer": "iron" says what the hammer is made of; it isn't the ore
                if any(s < m.end() and m.start() < e for s, e in taken):
                    continue
                taken.append((m.start(), m.end()))
                if i != "coin":
                    found.add(i)
        return sorted(found)

    def intent(self, line, kind):
        t = norm(line)
        it = self.intents.get(kind, {})
        return any(" %s " % w in t for w in it.get("words", [])) or any(" %s " % p in t for p in it.get("phrases", []))


def work_asked(line, world):
    """Does the line ask for work, as the game hears it? The game's own job words always do. Otherwise some work word
    in it must not be the traveller's own work ("do you remember what trade I used to work?", "I'll keep showing up and
    doing good work" were both asked for work, blind batch G: work they did or do is theirs to tell). Work offered or
    sought in any words still is ("I can work for it", "could I help", "or work that pays"), and a line with no work
    word at all keeps a reader's 'work' ("got anything for me to do?"). Used by both readers (understand.check and
    dialogue_state.check)."""
    if world.intent(line, "ask_work"):
        return True
    low = line.lower()
    found = list(re.finditer(r"\b(?:%s)\b" % "|".join(sorted(WORK_WORDS)), low))
    if not found:
        return True
    for m_ in found:
        before = low[:m_.start()]
        if re.search(r"\b(?:my|our|his|her|their|used to)\s+(?:old\s+|own\s+|former\s+|usual\s+|first\s+)?$", before):
            continue  # their own work, or someone's ("my old work", "the trade I used to work")
        # work done, said of how or by whom ("I work as a cooper", "doing good work", "some farm work"), in a sentence
        # that offers and asks nothing ("I'm not shy of hard work if you ever want to test me out" offers it, abD)
        sent = re.split(r"(?<=[.!?])\s+", low[:m_.start()])[-1] + re.split(r"(?<=[.!?])\s+", low[m_.start():])[0]
        offers = "?" in sent or QUESTION.search(sent) or re.search(
            r"\b(?:if|whenever|when) (?:you|u)\b|\b(?:can|could|happy to|glad to|willing to|ready to|looking for|after|need|want)\b", sent)
        if m_.group(0) in ("work", "job", "jobs") and not offers and re.search(
                r"\b(?:i|we|they|he|she)\s+$|\b(?:good|hard|honest|steady|fine|farm|field|day's|done|careful|quick|neat)\s+$", before):
            continue
        return True
    return False


# ---------------------------------------------------------------- the model reads the meaning; code checks it
def check(u, line, ctx, vid, world, player_name, offer):
    """Every model field must hold against the line itself; what doesn't is dropped (never guessed)."""
    low, lw = line.lower(), set(words(line))
    notes = []
    # the name: code's reading wins; the model's only if it is in this line, cued as theirs, not a possessive
    n = (u.get("name") or "").strip().strip(".!,")
    sure = find_name(line)
    if sure:
        n = sure
    elif n:
        # never a contraction or a word of their own ("I'm back like I said" had stored the name "I'm": nsf_p19)
        if not (n.lower() in lw and NAME_CUES.search(line) and n.lower() not in NOT_NAMES and "'" not in n
                and n.lower() not in {"i", "im", "me", "myself", "back", "here", "heading", "just", "the", "a", "not", "so"}
                and not re.search(r"\b%s's\b" % re.escape(n.lower()), low) and world.person_in(n) is None
                # someone else's name ("his name is Pippin", the cat's; blind batch F)
                and not re.search(r"\b(?:his|her|its|their|our|your|\w+'s)\s+name(?:'s| is| was)\s+%s\b" % re.escape(n.lower()), low)):
            notes.append("name %r dropped" % n)
            n = ""
    u["name"] = n.capitalize() if n else ""
    # facts: the value must share a word with the line; a question tells only what it states outright
    facts = []
    stop = {"i", "my", "the", "a", "to", "is", "and", "you", "me", "of", "for", "in", "at", "he", "his", "was", "it"}
    if u.get("kind") in ("question", "request", "greeting", "farewell", "confused", "reaction") and not re.search(r"[,.;!]\s*\S|\b(?:and|but|so)\b", line.strip()):
        if u.get("facts"):
            notes.append("facts from a bare %s dropped" % u.get("kind"))
        u["facts"] = []
    for f in u.get("facts") or []:
        val = (f.get("value") or "").strip()
        if not val or f.get("slot") not in SLOTS:
            continue
        if f.get("slot") == "family" and not re.search(
                r"\b(?:my|our|i have an?|i've got an?|i got an?)\s+(?:\w+\s+){0,2}(?:family|wife|husband|son|daughter|kids?|children|"
                r"brother|sister|mother|mum|mom|father|dad|cousin|uncle|aunt|grand\w+|niece|nephew|parents?|sibling|partner)"
                r"|\b(?:i'?m|i am|im)\s+(?:\w+'s|their|his|her)\s+(?:\w+\s+)?(?:wife|husband|son|daughter|child|brother|sister|"
                r"mother|father|cousin|uncle|aunt|niece|nephew|twin|sibling|partner)", low):
            # their family only when they speak of their own: "At least Bess isn't too far off in Harrowfield" (Maren's
            # daughter, from her own life) was stored as the player's daughter (ghw_p17)
            notes.append("fact family=%r dropped (not their own family)" % val)
            continue
        if f.get("slot") == "occupation" and not re.search(
                r"\b(?:i'?m an? |i am an? |i work(?:ed)? (?:as|at|in|for)|my (?:job|trade|work|craft|line of work)|by trade|"
                r"for a living|i (?:make|build|bake|brew|fix|mend|sell|carve|weave|teach|farm|fish)\b|i used to (?:be|work|make)|"
                r"apprentice|i'?m the )", low):
            # their work only when they say what they do: "made it back to the forge" had stored "works at the forge"
            # and both villagers told it back for days (glc_p15)
            notes.append("fact occupation=%r dropped (no word of what they do)" % val)
            continue
        if u["name"] and (u["name"].lower() in val.lower() or NAME_CUES.search(val)):
            notes.append("fact %s=%r dropped (it is the name)" % (f["slot"], val))
            continue
        # a fact about them is a lasting thing about them, said as a fact: not a question or a half-sentence of
        # theirs ("do you even remember my cat's name"), not what another villager said, saw or asked (that is news
        # or a message, kept as such), not what is in their bag (the game counts that); stored, these were read
        # back as their facts and pinned on the wrong person ("Tessa: Maren saw you earlier", 2026-11-28)
        others_here = [n_ for n_ in world.people if n_ and n_.lower() not in ("i", "me")]
        why = ("a question" if "?" in val or re.match(r"(?:do|did|does|can|could|would|will|what|where|when|why|how)\b", val, re.I) or
               re.search(r"\b(?:do|did) you\b|\bremember\b", val, re.I)
               else "their own words, not a fact" if re.search(r"\b(?:i|me|i'm|i've|you|your|u|ur)\b", val, re.I) and f["slot"] != "family"
               else "another's news or doing" if any(re.search(r"\b%s\b" % re.escape(n_), val, re.I) for n_ in others_here)
               and re.search(r"\b(?:said|says|told|tells|asked|asks|saw|sees|mentioned|feeling|feels|wants|thinks|knows)\b", val, re.I)
               else "what is in their bag" if re.search(r"\b(?:in (?:their|the|my) (?:bag|pack|pocket|purse)|left in|still has|has (?:\w+ ){0,2}(?:coins?|chunks?|pieces?|loaves|lumps?))\b", val, re.I)
               else "not a place" if f["slot"] == "from" and (re.match(r"\w+ing\b", val) or re.search(r"\b\w+ing\b", val) and not re.search(r"[A-Z]", val[1:]))
               else "too long to be one fact" if len(val.split()) > 12
               else None)
        if why:
            notes.append("fact %s=%r dropped (%s)" % (f["slot"], val, why))
            continue
        val = re.sub(r"\bmy\b", "their", val, flags=re.I)  # "my grandfather's farm" is theirs
        # a like read off a line that says the opposite of the same thing ("i'm deathly allergic to hazelnut pie"
        # stored as "likes hazelnut pie", round 4): kept the way the line says it
        if f["slot"] == "likes":
            for sent in re.split(r"(?<=[.!?])\s+|\s+(?:but|and|also)\s+", line):
                av = re.search(r"\b(allergic|hate|hates|can'?t stand|cannot stand|don'?t like|do not like|dislike|can'?t eat|"
                               r"can'?t have|sick of)\b", sent, re.I)
                if av and set(w for w in words(val) if len(w) > 3) & set(words(sent)):
                    f = dict(f, slot="other")
                    val = ("is allergic to %s" if av.group(1).lower() == "allergic" else "doesn't like %s") % \
                        re.sub(r"^(?:likes?|loves?|enjoys?)\s+", "", val, flags=re.I)
                    notes.append("fact likes turned round (%s)" % av.group(1))
                    break
        if not (set(words(val)) - stop) & (lw - stop):
            notes.append("fact %s=%r dropped (not in the line)" % (f["slot"], val))
            continue
        # a value of only who and how-it-was-said, no thing in it ("the traveller said the traveller came from", read
        # off "do you remember where I said I came from?", Sonnet round s1): the question's frame, not a fact
        frame = {"the", "a", "an", "traveller", "traveler", "they", "them", "their", "he", "she", "said", "says", "told",
                 "tells", "mentioned", "came", "come", "comes", "from", "is", "was", "are", "were", "that", "where", "lives",
                 "lived", "live", "to", "of", "in", "at"} | {w for w in words(player_name or "")}
        empty = not set(words(val)) - frame
        if empty or re.search(r"\bunknown\b|\(.*\)|^(?:somewhere|nowhere|here|there)$", val, re.I):
            notes.append("fact %s=%r dropped (says nothing)" % (f["slot"], val))
            continue
        if f["slot"] == "from" and re.fullmatch(r"(?:back )?home|away|far away|abroad|elsewhere|somewhere|the road|out there|around", val.lower().strip(" .")):
            notes.append("fact from=%r dropped (no place)" % val)
            continue
        if f["slot"] == "from" and (set(words(val)) & world.here):
            notes.append("fact from=%r dropped (that is here: they are a traveller)" % val)
            continue
        # where they come from is a land beyond the village, not a house or a spot in it ("my cottage by the
        # millpond", "by the well": stored as their home town, then said back as one, rounds 12-13)
        # A spot of this village stays one with a direction on it ("the east side of the square"); a road is the way
        # they came ("the south forest road", round 14, of a player from Redwater). A named place (a capital) is kept.
        named_place = re.search(r"[A-Z][a-z]+", val.replace(val[:1], val[:1].lower(), 1))
        spot = re.search(r"\b(?:cottage|house|hut|shed|cabin|room|loft|barn|door|garden|yard|porch|millpond)\b", val, re.I) or \
            (set(words(val)) & world.place_words)  # a dwelling, or a spot this game's data names
        road = re.search(r"\b(?:road|path|track|lane|trail|way here|bridge)\b", val, re.I)
        beyond = re.search(r"\b(?:hills?|coast|sea|river|mountains?|valley|lands?|isles?|islands?|forest|woods|marsh|"
                           r"plains?|kingdom|city|town)\b", val, re.I)  # "a farm in the hills"; "the east side of the square" is still here
        if f["slot"] == "from" and not named_place and (road or (spot and not beyond)):
            notes.append("fact from=%r dropped (%s, not where they come from)" % (val, "the way they came" if road and not spot else "a place in the village"))
            continue
        if not re.search(r"\b(?:brother|sister|mother|father|son|daughter|wife|husband|friend|uncle|aunt|cousin|man|woman|boy|girl)\b", low):
            # a fact is about the traveller: the model's "his/her" is theirs ("his goat Barnaby" -> "their goat Barnaby")
            val = re.sub(r"\b(?:his|her)\b", "their", val, flags=re.I)
            val = re.sub(r"\b(?:he|she)\b", "they", val, flags=re.I)
        else:
            val = re.sub(r"\bhis\b(?=\s+(?:cousin|brother|sister|mother|father|son|daughter|wife|husband|friend|uncle|aunt|goat|dog|cat|hat|house|cottage)\b)", "their", val, flags=re.I)
        facts.append({"slot": f["slot"], "value": val})
    if not any(f["slot"] == "occupation" for f in facts) and u.get("kind") != "question":
        # the model often drops the work beside a name or a place ("I'm Clara. I kept ledgers in Oakhaven"): one
        # plain form of saying what you do or did, taken as said
        m = re.search(r"\bi (?:was an?|am an?|'m an?|used to be an?|work(?:ed)? as an?|kept|ran|made a living as an?) "
                      r"([a-z]+(?: [a-z]+){0,4}?)(?=\s+(?:in|at|before|until|back|for years|by trade)\b|[.,;!?]|$)", low)
        bad = r"^(?:a |an )?(?:new|here|just|looking|going|from|sorry|fine|good|ok|okay|tired|lost|glad|happy|not|so|very|the|your|traveller|traveler|stranger)\b"
        if m and not re.match(bad, m.group(1)) and not (u["name"] and u["name"].lower() in m.group(1)) \
                and not line[m.start(1):m.start(1) + 1].isupper():  # "I'm Clara": a name, not work
            facts.append({"slot": "occupation", "value": m.group(1).strip()})
    u["facts"] = facts
    # the request
    r = u.get("request") or {}
    rt = r.get("type") if r.get("type") in REQUESTS else "none"
    r = {"type": rt, "target": (r.get("target") or "").strip(), "content": (r.get("content") or "").strip()}
    if rt == "none" and world.intent(line, "ask_work") and not offer:
        r["type"] = rt = "work"  # the game's own job words ("need any help", "any chores")
    if rt == "work" and not work_asked(line, world):
        notes.append("work named only as the traveller's own, or not asked for")
        r = {"type": "none", "target": "", "content": ""}
        rt = "none"
    if rt == "none" and not QUESTION.search(line):
        # "I'd love to leave this little oak fox with you": giving, whatever the model made of it (a sure sign)
        m = re.search(r"\b(?:i'?d (?:love|like) to|let me|i want to|i'?m going to|i'?ll|i wanna)\s+(?:leave|give)\s+(?:you\s+|u\s+)?((?:this|that|a|an|my|the|some)\s+(?:[a-z']+\s+){0,2}[a-z']+)", low)
        if m:
            r = {"type": "give", "target": "", "content": m.group(1)}
            rt = "give"
            notes.append("giving, said outright")
    if rt == "none" and re.search(r"\bi'?ll (?:take|have|buy) (?:a|an|one|two|three|the|\d+)\b", low) and world.item_in(line)[0]:
        # "anyway, i'll take a horseshoe": buying, whatever else the line asks (a sure sign)
        r["type"] = rt = "buy"
        if not r["content"]:
            r["content"] = world.item_names[world.item_in(line)[0]]
    if rt == "give" and re.search(r"\b(?:gimme|give me|lemme have|let me have|hand me|i'?ll (?:take|have|get)|i will (?:take|have)|i'?d like)\b", low):
        r["type"] = rt = "buy"
    if rt in ("buy", "none") and re.search(r"\b(?:do you |d'?you |you |u )?(?:want|wanna|would you like|need) to buy (?:a|an|one|some|my|this|these|two|three|\d)\b|\bwanna buy (?:a|an|one|some|my)\b", low):
        r["type"] = rt = "sell"  # asked whether THEY want to buy: the traveller is selling
    if rt in ("buy", "none") and world.intent(line, "sell"):
        r["type"] = rt = "sell"  # "would you buy my ore": the traveller sells (the game's own words)
    if rt != "none" and u["name"] and rt != "pass_message" and u["name"].lower() in r["content"].lower():
        notes.append("a name is not a thing to %s: dropped" % rt)  # "names jake" read as giving "the name Jake"
        r = {"type": "none", "target": "", "content": ""}
        rt = "none"
        if u.get("kind") == "request":
            u["kind"] = "statement"
    if rt in ("buy", "sell", "price", "give"):
        item, qty = world.item_in(line)
        own = re.search(r"\b(?:a|an|one|the|some|two|three|\d+)\s+(?:(?:good|small|big|little|sturdy|fine|new|old|iron|wooden|steel|nice)\s+)*([a-z]{3,})\b", low)
        unknown = own and own.group(1) not in world.items and own.group(1) not in AFTER_THING and not re.match(r"(?:coin|coins|price|deal|job|bit|lot|while|way|day|time|same|other|others|rest|usual|more|few|cheapest|best|first|last|next|thing|things|kind|sort|stuff|ones?|lot|pair|bunch|bundle|piece|pieces|chunk|chunks|lump|lumps|loaf|loaves|again|now|offer|trade|sale|work|thanks|please)$", own.group(1))
        if not item and unknown:
            # "one good iron hammer for three coins": the line names its own thing, one the game doesn't carry; not a
            # thing from earlier talk (it had quoted a horseshoe nobody asked for)
            notes.append("%s of %r: not something the game carries" % (rt, own.group(1)))
            r["content"] = own.group(1)
        elif not item:  # "I'll take two": the thing was named just before
            for who, t in sorted(reversed(ctx[-4:]), key=lambda x: x[0] != "player"):
                item, _ = world.item_in(t)
                if item:
                    break
        if item:
            num = qty if qty not in ("a", "an", "some") else ("1" if qty != "some" else "")
            if not num and not world.item_in(line)[0]:  # "I'll take two": the count is in this line, the thing before it
                m = re.search(r"\b(\d+|one|two|three|four|five|six)\b(?!\s+coins?)", low)
                num = m.group(1) if m else ""
            r["content"] = ("%s %s" % (num, world.item_names[item])).strip() if num else world.item_names[item]
        elif rt in ("buy", "sell", "give") and not (set(words(r["content"])) & lw):
            notes.append("%s of %r: not in the talk, dropped" % (rt, r["content"]))
            r = {"type": "none", "target": "", "content": ""}
    if r["type"] in ("pass_message", "accompany", "none", "other"):
        m = re.search(r"\b(\w+)\s+(?:asked|wanted|told|said for)\s+me\s+to\s+(?:tell|let)\s+you\b|\b(\w+)\s+says\s+to\s+tell\s+you\b", line, re.I)
        sender = world.person_in((m.group(1) or m.group(2)) if m else "", exclude=vid) if m else None
        if sender is not None:
            notes.append("word from %s for %s, carried by the traveller: not a message to pass" % (world.name(sender), world.name(vid)))
            u["carried_from"] = world.name(sender)
            r = {"type": "none", "target": "", "content": ""}
            u["kind"] = "statement"
    if r["type"] in ("none", "buy", "sell", "price", "give", "work", "accompany") and not ASKED_ABOUT_TOLD.search(line):
        # "tell garrick hold 5 nails for me", "if you see Garrick tonight, could you tell him I'd like ...?": asked
        # outright to tell the other villager something is a message, whatever else the model made of it (a sure
        # sign, like a name said outright; it had read the second as buying a horseshoe)
        m = re.search(r"(?:^\W*|\b(?:can|could|would|will|pls|please|plz)\s+(?:you\s+)?(?:please\s+)?)(?:tell|let)\s+(.+?)\W*$", line, re.I)
        ws = m.group(1).split() if m else []
        who, n = None, 1
        if len(ws) > 1:
            who = world.person_in(ws[0], exclude=vid)
            if who is None and ws[0].lower() in ("him", "her", "them"):
                # "tell him": the one named before in the line, or the only other villager
                who = world.person_in(line[:m.start()], exclude=vid)
                if who is None and len(world.villagers) == 2:
                    who = next(k for k in world.villagers if k != vid)
        if who is not None:  # "garrick hold 5 nails", "elder maren that...": the name, one word or two
            n = 2 if len(ws) > 2 and world.person_in(ws[1], exclude=vid) == who else 1
            content = re.sub(r"^(?:know\s+)?(?:that\s+)?", "", " ".join(ws[n:]), flags=re.I)
            content = resolve_message(content, world.name(who), line, world.pron(world.name(who)))
            notes.append("asked outright to tell %s: a message" % world.name(who))
            r = {"type": "pass_message", "target": world.name(who), "content": content}
            u["kind"] = "request"
    if r["type"] == "pass_message" and re.search(r"\b(?:anything|something|any word|a message)\b[^.?!]{0,25}\b(?:you want|you'?d like|for me to|i should)\b[^.?!]{0,20}\b(?:tell|pass|say|bring|take)\b", low):
        # "anything you want me to tell Elder Maren?": an offer to carry word, not word to carry
        notes.append("an offer to carry word: a question, not a message")
        r = {"type": "none", "target": "", "content": ""}
        u["kind"] = "question"
    if r["type"] == "keep_secret" and not r["content"]:
        m = re.search(r"(?:that|:)\s+(.+?)\.?$", u.get("meaning") or "")
        r["content"] = m.group(1) if m else (u.get("meaning") or line)
    if r["type"] == "pass_message" and (ASKED_ABOUT_TOLD.search(line) or (QUESTION.search(line) and re.search(r"\bmessage\b", low)))             and not ASK_TO_TELL.search(line):
        notes.append("asks whether a message was passed: a question, not a new message")  # "did you tell him?"
        r = {"type": "none", "target": "", "content": ""}
        u["kind"] = "question"
    if r["type"] == "pass_message":
        # the target is a person: "him" means the one just named; the content must exist; "my name" is filled in
        who = world.person_in(r["target"], exclude=vid) if r["target"] else None
        if who is None and (r["target"].lower() in PRONOUNS or not r["target"]):
            for _, t in reversed(ctx[-3:]):
                who = world.person_in(t, exclude=vid)
                if who:
                    break
        if who is None:
            who = world.person_in(line, exclude=vid)
        if who is None and len(world.villagers) == 2:
            who = next(k for k in world.villagers if k != vid)  # "the other villager": there is only one
        r["target"] = world.name(who) if who else ""
        if not r["content"]:  # the model often says it in the meaning: "... to tell Elder Maren that the traveller is here"
            m = re.search(r"\btell\s+[^.]*?\bthat\s+(.+?)\.?$", u.get("meaning") or "")
            if m:
                r["content"] = m.group(1)
        just_told = next((t for who, t in reversed(ctx[-3:]) if who == "player"), "")
        # a message of only filler ("know", from "let the blacksmith know?", Nemotron) says nothing: it is the one above
        if r["content"] and not set(words(r["content"])) - {"know", "that", "it", "this", "too", "also", "as", "well", "so",
                                                            "about", "him", "her", "them", "the", "a", "let", "tell", "it's"}:
            r["content"] = ""
        if not r["content"] and re.search(r"\b(?:know|too|also|as well)\b", low) and just_told:
            if find_name(just_told):  # "call me thomas" ... "let the blacksmith know?"
                r["content"] = "the traveller's name is %s" % find_name(just_told)
            else:
                r["content"] = 'the traveller said: "%s"' % just_told
        if re.search(r"\b(?:him|her|them|it)\b", r["content"].lower()):
            m = re.search(r"\btell\s+(?:the\s+)?[A-Za-z ]+?\s+(?:to|that)\s+(.+?)\.?$", u.get("meaning") or "")
            if m and not re.search(r"\b(?:him|her|them|it)\b", m.group(1).lower()):
                r["content"] = m.group(1)
        name = player_name or u["name"]
        if name and ("name" in r["content"].lower() or (not r["content"] and "name" in lw)) and \
                (name.lower() in r["content"].lower() or re.search(r"\b(?:my|their|his|her|the traveller's) name\b", r["content"].lower() + " " + low)):
            # "tell him my name": one form, so the game can act on it; whatever else the message says is kept too
            # ("tell her my name is Pip and I brought bread")
            rest = re.sub(r"\b(?:the traveller's|their|my|his|her)\s+name\s*(?:is|'s)\s+\w+\s*(?:[,;]|\band\b)?\s*", "",
                          r["content"], flags=re.I).strip(" ,;.")
            rest = re.sub(r"^(?:that\s+)?(?:they|i|he|she)\b", "the traveller", rest, flags=re.I)  # the one just named
            stopw = {name.lower(), "the", "traveller", "traveller's", "is", "and", "that", "name", "called", "their", "my"}
            extra = set(words(rest)) - stopw
            tail = re.search(r"\bname(?:'s| is)\s+\w+,?\s+and\s+(?:that\s+)?(.+?)\W*$", low)
            if not (extra & lw) and tail:  # the model kept only the name: the rest is in the line itself
                rest = re.sub(r"^(?:they|i)\b", "the traveller", tail.group(1))
                extra = set(words(rest)) - stopw
            r["content"] = "the traveller's name is %s" % name
            if extra and (extra & lw):
                r["content"] += "; " + resolve_message(rest, r["target"], line, world.pron(r["target"]))
        elif r["content"] and not r["content"].startswith("the traveller said:"):  # it must come from what was said
            filler = {"tell", "him", "her", "them", "what", "know", "let", "say", "said", "that", "the", "a", "to", "you",
                      "they", "are", "is", "called", "i", "me", "my", "could", "can", "would", "also", "please", "he", "she",
                      # a placeholder is not a message ("the traveller's message", "pass the word"): ask what it is
                      "traveller", "traveller's", "message", "messages", "word", "something", "news", "it", "this", "pass", "on"}
            filler |= set(words(r["target"]))
            said = lw | {w for who, t in ctx[-4:] if who == "player" for w in words(t)}
            if not (set(words(r["content"])) - filler) & (said - filler):
                notes.append("message %r is not in what was said" % r["content"])
                r["content"] = ""
            else:
                r["content"] = resolve_message(r["content"], r["target"], line, world.pron(r["target"]))
        if r["target"] and not r["content"] and u.get("kind") not in ("question", "confused") and not QUESTION.search(line)                 and not CONFUSED.search(line):
            notes.append("message without content: asking again (the game looks up what was asked before)")
        elif not r["content"] or not r["target"]:
            notes.append("message without %s: unclear" % ("content" if not r["content"] else "a person"))
            r = {"type": "none", "target": "", "content": ""}
            u["kind"] = "question" if QUESTION.search(line) else "confused"
    u["request"] = r
    # kind: sure signs first
    k = u.get("kind") if u.get("kind") in KINDS else "statement"
    if FAREWELL.search(line) and not QUESTION.search(line):
        k = "farewell"
    if CONFUSED.search(line):
        k = "confused"
    if k == "statement" and YESNO_START.match(line):  # "aren't you just an npc": a question without its '?'
        k = "question"
    if k == "request" and r["type"] == "none" and QUESTION.search(line):
        k = "question"  # "have you seen him?" asks for an answer, not a deed
    u["kind"] = k
    # agrees: only to an open offer; the game's own yes/no words decide when the model is unsure
    a = u.get("agrees") if u.get("agrees") in ("yes", "no") else "none"
    if offer:
        yes, no = world.intent(line, "accept"), world.intent(line, "decline")
        if QUESTION.search(line) and a == "none":
            pass
        elif a == "none" and yes != no:
            a = "yes" if yes else "no"
    else:
        a = "none" if k not in ("answer",) else a
    u["agrees"] = a
    if u.get("toward") not in TOWARD:
        u["toward"] = "none"
    u["recall"] = [x for x in dict.fromkeys(u.get("recall") or []) if x in RECALL]
    to_name = re.search(r"sorry,? (\w+)", low)  # "sorry maren": sorry, said to someone by name
    if (APOLOGY.search(line) or (to_name and to_name.group(1) in world.people)) and not INSULT_AT_YOU.search(line)             and not QUESTION.search(line):
        u["toward"] = "apology"  # "sorry man, i was rude": owning up to rudeness is not rudeness
    u["notes"] = notes
    return u


def understand(line, ctx, vid, world, player_name=None, offer=None, model=DEFAULT_MODEL):
    """ctx: the last turns, [("player"|"npc", text)], oldest first (at most 4 are used). offer: the job or deal the
    villager has open right now, in words, or None."""
    villager = world.name(vid)
    known = ("\nThe traveller's name is %s." % player_name) if player_name else ""
    off = ("\n%s has just offered the traveller: %s; they haven't answered yet." % (villager, offer)) if offer else ""
    system = GUIDE.format(villager=villager, others=", ".join(world.others(vid)), schema=json.dumps(SCHEMA))
    talk = "\n".join('%s: "%s"' % (villager if who == "npc" else "Traveller", t) for who, t in ctx[-4:])
    user = "%s\nTraveller: \"%s\"\n->" % (talk, line) if talk else "Traveller: \"%s\"\n->" % line
    if known or off:
        user = (known + off).strip() + "\n\n" + user
    out = post({"model": model, "stream": False, "think": False, "keep_alive": "30m", "format": SCHEMA,
                "options": {"temperature": 0, "num_predict": 600, "num_ctx": 4096},  # long lines need room: cut JSON is lost
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
    try:
        u = json.loads(out["message"]["content"])
    except ValueError:  # still cut or broken: say so in the notes, never pass silently as "confused"
        u = {"meaning": "", "kind": "confused", "name": "", "facts": [], "request": {}, "agrees": "none", "toward": "none"}
        u = check(u, line, ctx, vid, world, player_name, offer)
        u["notes"].append("the model's reading was not whole JSON: nothing read from it")
        return u
    u = check(u, line, ctx, vid, world, player_name, offer)
    if u["toward"] in ("insult", "compliment") and not APOLOGY.search(line):
        # the tone of the talk bleeds into the reading ("got any work for me" after an insult read as one): the line
        # itself is asked about once more, alone, with nothing around it
        q = {"insult": "rude to the listener or an insult to them", "compliment": "praise or a compliment to the listener"}[u["toward"]]
        out = post({"model": model, "stream": False, "think": False, "keep_alive": "30m",
                    "options": {"temperature": 0, "num_predict": 3},
                    "messages": [{"role": "user", "content": 'Someone says to a villager: "%s"\nIs this line itself %s? '
                                  'Answer only yes or no.' % (line, q)}]})
        if not out["message"]["content"].strip().lower().startswith("yes"):
            u["notes"].append("toward %s not in the line itself: dropped" % u["toward"])
            u["toward"] = "none"
    return u
