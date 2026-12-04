"""tools/golden_notes.py (Claude, 2026-12-03): an exact, model-free check that the conversation game behaves the same
after a change that must not change it (the chat_proto refactor into reading / records / decisions / writing).

Record once, with the models: every model and embedding call of every turn is kept (request and answer), with each
turn's decision note, reply, what moved, and the whole village state after it. Check, without any model: the same
inputs are played again, each model call answered from the record; every turn's note, reply, moved goods and state must
be identical. A request the record doesn't hold (a prompt that changed) is itself a difference and is shown as a diff.

    python tools/golden_notes.py record --set blind     # tools/golden_scripts/*.md, trading in the menu (shipping)
    python tools/golden_notes.py record --set feel      # every scenario in tools/feel_*.json, typed trade on (suites)
    python tools/golden_notes.py check                  # both sets, seconds, no Ollama; exit 1 on any difference
    python tools/golden_notes.py check --set feel --only feel_cases

The feel suites check replies with patterns over replies that vary run to run; this checks identity, so it can guard a
change meant to change nothing. A change that MEANS to change behaviour is re-recorded after its own measurement
(compare_fix, suites), never to make this pass. Records live in Saved/golden/<set>/ (not in git; re-record if lost).
"""
import argparse
import difflib
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
OUT = os.path.join(ROOT, "Saved", "golden")
MODEL = "village-one"  # one model reads and writes (the shipping setup); the record holds its answers
SETS = {"blind": "0", "feel": "1"}  # VILLAGE_TYPED_TRADE per set: the blind rounds ran with the menu, the suites typed


def relaunch(args_list, typed):
    """Each set in its own process: string hashing (set order) pinned, the trade switch and the village switches fixed
    at import, nothing from the caller's environment."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("VILLAGE_")}
    env.update(PYTHONHASHSEED="0", VILLAGE_TYPED_TRADE=typed, VILLAGE_TURN_LOG="0", GOLDEN_CHILD="1")
    return subprocess.call([sys.executable, os.path.abspath(__file__)] + args_list, env=env)


# ---- the model calls, recorded or answered from the record ------------------------------------------------------------
class Cache:
    def __init__(self, path, mode, keep=False):
        self.path, self.mode, self.data, self.used = path, mode, {}, []
        # a record of some scripts only (--only) keeps the others' calls: it had dropped them, and those scripts could
        # no longer be checked (12-04)
        if mode == "check" or (keep and os.path.exists(path)):
            with gzip.open(path, "rt", encoding="utf-8") as f:
                self.data = json.load(f)
        self.miss = None

    @staticmethod
    def canon(url, data):
        body = json.loads(data.decode("utf-8")) if data else {}
        body.pop("keep_alive", None)
        return url.split("/api/")[-1] + "\n" + json.dumps(body, sort_keys=True, ensure_ascii=False)

    def urlopen(self, req, timeout=None, **_):
        url, data = (req.full_url, req.data) if isinstance(req, urllib.request.Request) else (req, None)
        c = self.canon(url, data)
        key = hashlib.sha256(c.encode("utf-8")).hexdigest()[:24]
        self.used.append(key)
        if key not in self.data:
            if self.mode == "check":
                self.miss = (len(self.used) - 1, c)
                raise PromptChanged(key)
            with REAL_URLOPEN(req, timeout=timeout) as r:
                self.data[key] = {"req": c, "resp": r.read().decode("utf-8")}
        return Resp(self.data[key]["resp"].encode("utf-8"))

    def save(self):
        with gzip.open(self.path, "wt", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False)


class PromptChanged(Exception):
    pass


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


REAL_URLOPEN = urllib.request.urlopen


# ---- the inputs -------------------------------------------------------------------------------------------------------
def scripts(set_name):
    """(name, start villager, lines) for every script of the set."""
    if set_name == "blind":
        import replay_session
        d = os.path.join(TOOLS, "golden_scripts")
        for f in sorted(os.listdir(d)):
            if f.endswith(".md"):
                start, lines = replay_session.player_lines(os.path.join(d, f))
                yield f[:-3], start, lines
        return
    for f in sorted(os.listdir(TOOLS)):
        if f.startswith("feel_") and f.endswith(".json"):
            for n, sc in enumerate(json.load(open(os.path.join(TOOLS, f), encoding="utf-8"))["scenarios"]):
                yield "%s#%d" % (f[:-5], n), sc["start"], [s if isinstance(s, str) else s["line"] for s in sc["steps"]]


def compact(o):
    """The state as compared: embeddings (long float lists) by their hash, everything else as it is."""
    if isinstance(o, dict):
        return {k: compact(v) for k, v in o.items()}
    if isinstance(o, list):
        if len(o) > 8 and all(isinstance(x, float) for x in o):
            return "emb:" + hashlib.sha256(json.dumps(o).encode()).hexdigest()[:12]
        return [compact(x) for x in o]
    return o


def play(cp, cache, start, lines):
    """The script through the game as the terminal plays it (chat_proto.main); one record per step."""
    v = cp.Village(MODEL, MODEL, fresh=True)
    cur = v.villagers[start]
    out = []
    for n, line in enumerate(lines):
        cache.used = []
        rec = {"n": n, "line": line, "who": cur.vid}
        cmd = line.split()[0] if line.split() else ""
        try:
            if cmd == "/talk":
                cur.end_conversation(); cur = v.villagers[re.sub(r"\W+$", "", line.split()[1].lower())]
            elif cmd == "/bye":
                cur.end_conversation()
            elif cmd == "/meet":
                cur.end_conversation(); rec["said"] = v.meet()
            elif cmd == "/day":
                cur.end_conversation(); rec["said"] = v.next_day()
            elif cmd == "/time":
                v.state["period"] = (v.period + 1) % len(cp.PERIODS)
            elif cmd in ("/inv", "/mem", "/prompt", "/help", "/wares"):
                pass
            elif cmd in ("/buy", "/sell"):
                rest = line.split()[1:]
                qty = int(rest[-1]) if rest and rest[-1].isdigit() else 1
                rec["reply"] = cur.menu_trade(cmd[1:], " ".join(rest[:-1] if rest and rest[-1].isdigit() else rest), qty)
            elif cmd in ("/accept", "/decline") and cur.st.get("menu_quote"):
                rec["reply"] = cur.menu_trade(cmd[1:])
            else:
                button = {"/give": "give", "/accept": "accept", "/decline": "decline"}.get(cmd)
                said = {"give": "Here, take these.", "accept": "Yes, it's a deal.", "decline": "No thanks, not now."}[button] \
                    if button else line
                rec["reply"] = cur.say(said, button)
                L = cur.last
                rec["note"], rec["moved"], rec["hint"] = L.get("note", ""), L.get("moved_text", ""), cur.ui_hint()
        except PromptChanged:
            rec["miss_at"], rec["prompt_changed"] = cache.miss
            out.append(rec)
            return out
        except Exception as e:  # an error is behaviour too: recorded, and compared
            rec["error"] = "%s: %s" % (type(e).__name__, e)
        rec["calls"] = list(cache.used)
        rec["state"] = compact(json.loads(json.dumps(v.state)))  # as saved: a tuple is a list, as in the record
        out.append(rec)
    return out


# ---- comparing --------------------------------------------------------------------------------------------------------
def state_diff(a, b, path=""):
    if type(a) != type(b):
        return ["%s: %r -> %r" % (path or "state", str(a)[:120], str(b)[:120])]
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append("%s.%s: %s" % (path, k, "added" if k in b else "removed"))
            else:
                out += state_diff(a[k], b[k], "%s.%s" % (path, k))
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return ["%s: %d items -> %d" % (path, len(a), len(b))] + state_diff(a[:min(len(a), len(b))], b[:min(len(a), len(b))], path)
        return [d for x, y, i in zip(a, b, range(len(a))) for d in state_diff(x, y, "%s[%d]" % (path, i))]
    return [] if a == b else ["%s: %r -> %r" % (path, str(a)[:150], str(b)[:150])]


def first_difference(old, new, cache):
    for a, b in zip(old, new):
        if b.get("prompt_changed"):
            calls = a.get("calls", [])
            k = calls[b["miss_at"]] if b["miss_at"] < len(calls) else None
            was = cache.data[k]["req"] if k in cache.data else ""
            # the request is canonical JSON: its newlines are the two characters backslash and n
            split = lambda t: [x for x in re.split(r"\\n|(?<=[.;:]) ", t) if x.strip()]
            d = [x for x in difflib.unified_diff(split(was), split(b["prompt_changed"]), n=0, lineterm="")
                 if x[:1] in "+-" and not x.startswith(("+++", "---"))]
            head = b["prompt_changed"].split(chr(10))[0]
            return a, ["model request %d of this step changed (%s):" % (b["miss_at"] + 1, head)] + [x[:220] for x in d[:30]]
        diffs = ["%s: %r -> %r" % (k, (a.get(k) or "")[:200] if isinstance(a.get(k), str) else a.get(k),
                                   (b.get(k) or "")[:200] if isinstance(b.get(k), str) else b.get(k))
                 for k in ("who", "reply", "note", "moved", "hint", "said", "error") if a.get(k) != b.get(k)]
        # GOLDEN_IGNORE=met,other: state keys a change added on purpose, left out so what else changed shows (12-04)
        skip_ = [k_ for k_ in os.environ.get("GOLDEN_IGNORE", "").split(",") if k_]
        diffs += [d_ for d_ in state_diff(a.get("state"), b.get("state"))
                  if not any(d_.startswith(".%s" % k_) or ".%s:" % k_ in d_ or ".%s." % k_ in d_ for k_ in skip_)][:15]
        if diffs:
            return a, diffs
    if len(old) != len(new):
        return (old or new)[-1], ["%d steps recorded, %d now" % (len(old), len(new))]
    return None, []


def child(a):
    sys.path.insert(0, TOOLS)
    import chat_proto as cp
    d = os.path.join(OUT, a.set)
    os.makedirs(d, exist_ok=True)
    cp.STATE = os.path.join(d, "state.json")
    cache = Cache(os.path.join(d, "calls.json.gz"), a.cmd, keep=bool(a.only))
    urllib.request.urlopen = cache.urlopen
    gold_path = os.path.join(d, "golden.jsonl.gz")
    gold = {}
    if a.cmd == "check" or (a.only and os.path.exists(gold_path)):
        with gzip.open(gold_path, "rt", encoding="utf-8") as f:
            for l in f:
                r = json.loads(l)
                gold[r["script"]] = r["steps"]
    todo = [s for s in scripts(a.set) if not a.only or any(o in s[0] for o in a.only.split(","))]
    same = differ = 0
    recs = []
    for name, start, lines in todo:
        steps = play(cp, cache, start, lines)
        if a.cmd == "record":
            recs.append({"script": name, "steps": steps})
            print("recorded %-28s %3d steps, %d calls kept" % (name, len(steps), len(cache.data)), flush=True)
            continue
        if name not in gold:
            print("NEW      %s (not in the record)" % name)
            differ += 1
            continue
        at, diffs = first_difference(gold[name], steps, cache)
        if not diffs:
            same += 1
            continue
        differ += 1
        print("DIFFERS  %s, step %d: %r" % (name, at["n"], at["line"][:100]))
        for x in diffs:
            print("    " + x)
    if a.cmd == "record":
        cache.save()
        if a.only:  # the other scripts' records stay, in their order
            new = {r["script"]: r for r in recs}
            recs = [new.pop(n_, {"script": n_, "steps": st_}) for n_, st_ in gold.items()] + list(new.values())
        with gzip.open(gold_path, "wt", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print("set %s: %d scripts recorded, %d model calls kept" % (a.set, len(recs), len(cache.data)))
        return 0
    print("set %s: %d scripts identical, %d differ" % (a.set, same, differ))
    return 1 if differ else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["record", "check"])
    ap.add_argument("--set", choices=sorted(SETS), help="default: both")
    ap.add_argument("--only", help="scripts whose name contains any of these (comma-separated)")
    a = ap.parse_args()
    if os.environ.get("GOLDEN_CHILD") == "1":
        sys.exit(child(a))
    rc = 0
    for s in ([a.set] if a.set else sorted(SETS)):
        rc |= relaunch([a.cmd, "--set", s] + (["--only", a.only] if a.only else []), SETS[s])
    sys.exit(rc)


if __name__ == "__main__":
    main()
