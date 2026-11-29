"""
Did the village do what the villager said? (Claude, 2026-11-29.) A free check of every reply against the game's own
records, for replays and tests: no model, no judge. Three of the handoff bar's faults:

  transaction  the reply says a deal or a hand-over happened just now ("I've sold you...", "here's your 15 coins",
               "it's yours now"), and the game moved nothing this line
  commitment   the reply commits the villager to something ("I'll meet you...", "we will walk to the gate", "I'll tell
               her when I see her"), and the game holds no promise, plan, job or deal it could be
  message      a message stored to pass on says something the player never said (a word of its own beyond the
               player's line, the names and the game's own words for the player)

Each finding is a short string; none is a verdict (the judge reads meaning), but each points at a record the reply
and the game disagree on.
"""
import copy
import re

DONE_NOW = re.compile(r"\b(?:i'?ve sold you|you'?ve sold me|i'?ve bought|here'?s your \d+|here are your \d+|it'?s yours now|"
                      r"they'?re yours now|take (?:it|them|these|your) (?:coins|herbs?|ore|bread|loaf|loaves)|i'?ll take (?:it|them) "
                      r"(?:then|now)|that'?s (?:the|our) deal done)\b", re.I)
COMMIT = re.compile(r"\b(?:i'?ll|i will|i shall|we'?ll|we will|we shall|let'?s|let us)\s+(?:\w+\s+){0,2}?"
                    r"(?:meet|walk|go|come|bring|tell|pass|give|keep|hold|save|send|ask|show|take you|wait|find|look)\b", re.I)
# a commitment that is only a way of talking, or the game's own sentence about a message it agreed to take
LOOSE = re.compile(r"\b(?:i'?ll (?:tell you|give you that|take that as|keep (?:that|it) in mind|see you|let you know if)|"
                   r"let'?s see|we'?ll see)\b", re.I)
PAST_SAID = re.compile(r"\b(?:yesterday|earlier today|days? ago|the other day|you (?:bought|sold|gave|brought|paid|told|asked)|"
                       r"i (?:sold|paid|gave|bought|told|passed)|we (?:agreed|planned|traded)|as we agreed|like we said)\b", re.I)
LOOKS_BACK = re.compile(r"\b(?:remember|recall|forget|forgot|yesterday|earlier|before|last time|ago|again|already|still|"
                        r"did (?:you|we|i|he|she)|have (?:you|we|i)|what (?:did|have)|agreed|planned|told|said|asked|message|"
                        r"news|word|owe|paid|bought|sold|gave|brought|deal|trade|price)\b", re.I)
STOP = {"the", "a", "an", "and", "or", "to", "of", "for", "is", "are", "was", "be", "that", "this", "it", "in", "on",
        "at", "with", "his", "her", "him", "he", "she", "they", "them", "their", "you", "your", "traveller", "traveller's",
        "s", "will", "would", "has", "have", "had", "not", "do", "does", "did", "so", "if", "about", "please", "tell",
        "let", "know", "ask", "say", "says", "said", "just", "also", "can", "could", "me", "my", "i", "i'm", "we", "our"}


def snapshot(vil):
    return {"promises": copy.deepcopy(vil.mem.s.get("promises", [])), "offer": copy.deepcopy(vil.st.get("offer")),
            "job": copy.deepcopy(vil.st.get("job"))}


def words(t):
    return re.findall(r"[a-z][a-z']*", (t or "").lower())


def audit(vil, line, reply, before):
    out = []
    moved = bool(getattr(vil, "moved", None))
    if DONE_NOW.search(reply or "") and not moved:
        out.append("transaction: says it happened, the game moved nothing (%s)" % DONE_NOW.search(reply).group(0))
    after = vil.mem.s.get("promises", [])
    new = [p for p in after if p not in before["promises"]]
    open_ = [p for p in after if p.get("state") == "open"]
    m = COMMIT.search(reply or "")
    if m and not LOOSE.search(reply) and not (new or open_ or vil.st.get("offer") or vil.st.get("job") or moved):
        out.append("commitment: nothing in the game holds it (%s)" % m.group(0))
    # what the player said in this talk, not this line alone ("tell Garrick about my sister", after describing her)
    said = set(words(line)) | set(STOP) | {w for who, t in getattr(vil, "history", []) if who == "player" for w in words(t)}
    for n_ in vil.v.world.people:
        said |= set(words(n_))
    pn = (vil.mem.person().get("name") or {}).get("value")
    said |= set(words(pn))
    # recital: the shared past brought up unasked (what's in the prompt becomes a topic: the measure against full memory)
    if PAST_SAID.search(reply or "") and not LOOKS_BACK.search(line or "") and not moved:
        out.append("recital: the past brought up unasked (%s)" % PAST_SAID.search(reply).group(0))
    for p in new:
        if p.get("kind") != "pass_message":
            continue
        extra = [w for w in words(p.get("what")) if w not in said and len(w) > 2
                 and not any(w.startswith(s_[:5]) for s_ in said if len(s_) > 4)]
        if extra:
            out.append("message: stored with words the player never said (%s): %s" % (", ".join(extra[:4]), p.get("what")))
    return out
