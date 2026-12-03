"""tools/turns_to_script.py (Claude, 2026-12-02): a blind round's own turn record (turns.jsonl) as a replay script, so
replays follow the round exactly (who was spoken to, the day, the time, the buttons) whatever layout the player's report
used: two of six 12-02 reports lost their /talk and /day lines to the report parser, and the lines meant for Maren went to
Garrick.

    python tools/turns_to_script.py <turns.jsonl> > script.md
    python tools/replay_session.py script.md --model village-one
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERIODS = ["morning", "midday", "afternoon", "evening", "night"]
life = json.load(open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8"))
ids = {}
for vid, v in life["villagers"].items():
    for n in {v.get("name", ""), v.get("display_name", "")} - {""}:
        ids[n] = vid
        ids[n.split()[-1]] = vid
turns = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
first = turns[0]
who, day, per = first["villager"], first["day"], first["period"]
print("> python play.py start %s" % ids.get(who, ids.get(who.split()[-1], "blacksmith")))
for t in turns:
    while t["day"] > day:
        print("> /day")
        day, per = day + 1, "morning"
    if t["villager"] != who:
        print("> /talk %s" % ids.get(t["villager"], ids.get(t["villager"].split()[-1])))
        who = t["villager"]
    while per in PERIODS and t["period"] in PERIODS and PERIODS.index(t["period"]) > PERIODS.index(per):
        print("> /time")
        per = PERIODS[PERIODS.index(per) + 1]
    if t.get("button"):
        print("> /%s" % t["button"])
    else:
        print("> %s" % t["line"].replace("â\u0080\u0094", "—").replace("â€”", "—").replace("â€™", "'"))
