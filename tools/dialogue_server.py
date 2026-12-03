"""tools/dialogue_server.py (Claude, 2026-12-03): the conversation system (chat_proto) as a local HTTP service, so a game
(Unreal, the village now, the next game later) talks to villagers through it instead of its own dialogue code.

    python tools/dialogue_server.py [--port 8765] [--model village-one] [--fresh] [--state <file>]

One village, one player. Requests and answers are JSON; nothing in them is particular to this village (people are the
ids of data/life.json, things the ids of data/items.json), so a game only maps ids to its own:

    POST /say    {"to": "blacksmith", "line": "hello"}          -> what was said back
    POST /say    {"to": "blacksmith", "button": "accept"}       (accept | decline | give: the dialogue box's buttons)
                 either may carry the game's clock, "day": 3 and "hour": 18.5 (or "period": "evening"): the server
                 passes the nights and sets the time to match before answering
    POST /event  {"type": "bye"}                                 (the conversation ends)
    POST /event  {"type": "new_day"}                             (night passes; the villagers meet: their news back)
    POST /event  {"type": "time", "period": "evening"}           (morning | midday | afternoon | evening | night)
    POST /event  {"type": "meet"}                                (the villagers meet now)
    GET  /state                                                  (day, period, the player's things)

Every answer: {"ok": true, "reply": "...", "buttons": ["accept", "decline"], "inventory_change": {"iron_ore": -3,
"coin": 15}, "inventory": {...}, "day": 1, "period": "morning", "events": [...]}. The game applies inventory_change to
its own inventory (this side keeps the truth of what moved in talk) and shows the buttons. One request at a time.
"""
import argparse
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chat_proto as cp  # noqa: E402

BUTTON_WORDS = {"give": "Here, take these.", "accept": "Yes, it's a deal.", "decline": "No thanks, not now."}
LOCK = threading.Lock()
V = None  # the village
CUR = {"who": None}  # who the player is talking with


def state(extra=None):
    out = {"ok": True, "day": V.day, "period": cp.PERIODS[V.period], "inventory": {k: n for k, n in V.inv.items() if n}}
    out.update(extra or {})
    return out


def buttons(vil):
    hint = vil.ui_hint() if V.button_deals else ""
    return [b.lower() for b in ("Accept", "Decline", "Give") if "[%s]" % b in hint]


def period_of(hour):
    """The game's clock hour as this side's time of day."""
    h = float(hour) % 24
    for end, per in ((5, "night"), (8, "early morning"), (11, "morning"), (13, "midday"), (17, "afternoon"), (21, "evening")):
        if h < end:
            return per
    return "night"


def sync(body):
    """The game's own day and time, sent with a line ("day": 3, "hour": 18.5 or "period": "evening"): nights it has
    passed are passed here too (the villagers meet each morning), so both sides agree on when it is."""
    events = []
    day = body.get("day")
    if isinstance(day, int):
        while V.day < day:
            if CUR["who"]:
                V.villagers[CUR["who"]].end_conversation()
                CUR["who"] = None
            events += V.next_day()
    per = body.get("period") or (period_of(body["hour"]) if isinstance(body.get("hour"), (int, float)) else None)
    if per in cp.PERIODS and cp.PERIODS.index(per) != V.period:
        V.state["period"] = cp.PERIODS.index(per)
        V.save()
    return events


def say(body):
    events = sync(body)
    out = say_now(body)
    if events and out.get("ok"):
        out["events"] = events
    return out


def say_now(body):
    who = body.get("to")
    if who not in V.villagers:
        return {"ok": False, "error": "no villager %r (known: %s)" % (who, ", ".join(V.villagers))}
    if CUR["who"] and CUR["who"] != who:
        V.villagers[CUR["who"]].end_conversation()  # walked over to someone else
    CUR["who"] = who
    vil = V.villagers[who]
    button = body.get("button")
    if button and button not in BUTTON_WORDS:
        return {"ok": False, "error": "button must be one of %s" % ", ".join(BUTTON_WORDS)}
    line = BUTTON_WORDS[button] if button else (body.get("line") or "").strip()
    if not line:
        return {"ok": False, "error": "say needs a line or a button"}
    before = dict(V.inv)
    reply = vil.say(line, button)
    change = {k: V.inv.get(k, 0) - before.get(k, 0) for k in set(before) | set(V.inv)}
    return state({"reply": reply, "speaker": who, "buttons": buttons(vil),
                  "inventory_change": {k: d for k, d in change.items() if d}})


def event(body):
    kind = body.get("type")
    if CUR["who"] and kind in ("bye", "new_day", "meet"):
        V.villagers[CUR["who"]].end_conversation()
        CUR["who"] = None
    if kind == "bye":
        return state()
    if kind == "new_day":
        return state({"events": V.next_day()})
    if kind == "meet":
        return state({"events": V.meet()})
    if kind == "time":
        per = body.get("period")
        if per not in cp.PERIODS:
            return {"ok": False, "error": "period must be one of %s" % ", ".join(cp.PERIODS)}
        V.state["period"] = cp.PERIODS.index(per)
        V.save()
        return state()
    return {"ok": False, "error": "event type must be bye, new_day, meet or time"}


class Handler(BaseHTTPRequestHandler):
    def answer(self, data, code=200):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.rstrip("/") == "/state":
            with LOCK:
                return self.answer(state({"talking_to": CUR["who"]}))
        self.answer({"ok": False, "error": "unknown path"}, 404)

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError) as e:
            return self.answer({"ok": False, "error": "bad JSON: %s" % e}, 400)
        route = {"/say": say, "/event": event}.get(self.path.rstrip("/"))
        if not route:
            return self.answer({"ok": False, "error": "unknown path"}, 404)
        with LOCK:
            try:
                out = route(body)
            except Exception as e:  # the game keeps running; the error is shown, not a dropped connection
                out = {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}
        self.answer(out, 200 if out.get("ok") else 400)

    def log_message(self, fmt, *args):  # quiet: one line per request on stderr
        sys.stderr.write("%s\n" % (fmt % args))


def main():
    global V
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--model", default=os.environ.get("VILLAGE_MODEL") or "village-one")
    ap.add_argument("--understand-model", default=os.environ.get("VILLAGE_UNDERSTAND_MODEL"))
    ap.add_argument("--fresh", action="store_true", help="a new village (else the saved one carries on)")
    ap.add_argument("--state", help="the save file (default: Saved/proto/game_village.json)")
    a = ap.parse_args()
    cp.STATE = a.state or os.path.join(cp.ROOT, "Saved", "proto", "game_village.json")
    V = cp.Village(a.model, a.understand_model or a.model, a.fresh)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    print("dialogue server on http://127.0.0.1:%d (%s; villagers: %s)" % (a.port, a.model, ", ".join(V.villagers)), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
