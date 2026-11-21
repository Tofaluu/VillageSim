"""Python test interface for the native FVillageLife runner."""
import atexit
from collections.abc import MutableMapping
import json
import math
import os
from queue import Empty, SimpleQueue
import subprocess
from threading import Lock
import weakref

from build_life_runner import ROOT, build, engine_root


API = 1
LIFE = json.loads((ROOT / "data/life.json").read_text(encoding="utf-8"))
PLACES = LIFE["places"]
OBSERVATIONS = (
    "minute", "sources", "v.pos", "v.needs", "v.activity", "v.place",
    "v.asleep", "v.mood_label", "v.night", "v.sit",
)


class LifeApiError(RuntimeError):
    """A rejected request or incompatible runner."""


class Client:
    def __init__(self, exe=None):
        self._lock = Lock()
        self._retired = SimpleQueue()
        env = dict(os.environ)
        env["PATH"] = str(engine_root() / "Binaries/Win64") + os.pathsep + env.get("PATH", "")
        self._process = subprocess.Popen(
            [str(exe or build()), str(ROOT / "VillageSimHD2D.uproject")],
            cwd=ROOT, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, encoding="utf-8", bufsize=1,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )

    def send(self, op, **fields):
        return self.exchange({"api": API, "op": op, **fields})

    def exchange(self, request):
        with self._lock:
            while True:
                try:
                    retired_id = self._retired.get_nowait()
                except Empty:
                    break
                self._exchange({"api": API, "op": "free", "id": retired_id})
            return self._exchange(request)

    def _exchange(self, request):
        if self._process.poll() is not None:
            raise LifeApiError(f"Life runner exited with status {self._process.returncode}")
        try:
            self._process.stdin.write(json.dumps(request, ensure_ascii=False, allow_nan=False) + "\n")
            self._process.stdin.flush()
            line = self._process.stdout.readline()
        except (BrokenPipeError, OSError) as error:
            raise LifeApiError("Lost connection to the life runner") from error
        if not line:
            raise LifeApiError(f"Life runner stopped responding (status {self._process.poll()})")
        try:
            response = json.loads(line)
        except ValueError as error:
            raise LifeApiError("Life runner returned invalid JSON") from error
        if not isinstance(response, dict) or response.get("api") != API:
            raise LifeApiError(f"Incompatible life runner response. Expected API {API}, got {response!r}")
        if "error" in response:
            raise LifeApiError(response["error"])
        if "result" not in response:
            raise LifeApiError("Life runner response is missing result")
        return response["result"]

    def close(self):
        with self._lock:
            process = self._process
            if not process.stdin.closed:
                process.stdin.close()
            try:
                process.wait(timeout=4)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
            process.stdout.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


_default = None
_default_lock = Lock()


def client():
    global _default
    with _default_lock:
        if _default is None:
            _default = Client()
            atexit.register(_default.close)
        return _default


class _Fields(MutableMapping):
    def __init__(self, villager, field, other=None):
        self.villager = villager
        self.field = field
        self.other = other

    def _snapshot(self):
        values = self.villager._get(self.field)
        return values[self.other] if self.other is not None else values

    def __getitem__(self, key):
        return self._snapshot()[key]

    def __iter__(self):
        return iter(self._snapshot())

    def __len__(self):
        return len(self._snapshot())

    def __repr__(self):
        return repr(self._snapshot())

    def __setitem__(self, key, value):
        fields = {"key": key}
        if self.other is not None:
            fields["other"] = self.other
        self.villager._set(self.field, value, **fields)

    def __delitem__(self, key):
        raise TypeError("Life state fields cannot be deleted")


class Villager:
    def __init__(self, sim, name):
        self._sim = sim
        self.name = name
        self.d = LIFE["villagers"][name]

    def _get(self, field):
        return self._sim._get(field, self.name)

    def _set(self, field, value, **fields):
        self._sim._set(field, value, self.name, **fields)

    def __getattr__(self, field):
        if field in ("emo", "needs"):
            return _Fields(self, field)
        if field.startswith("_"):
            raise AttributeError(field)
        return self._get(field)

    def __setattr__(self, field, value):
        if field in ("_sim", "name", "d"):
            object.__setattr__(self, field, value)
        else:
            self._set(field, value)

    def r(self, other):
        self._sim._call("relation", self.name, other)
        return _Fields(self, "rel", other)


class Sim:
    def __init__(self, seed=1, villagers=None, start_day=1, *, connection=None, scenario=None, days=1):
        self._client = connection if connection is not None else client()
        options = {"seed": seed, "villagers": villagers, "start_day": start_day}
        if scenario is not None:
            options.update(scenario=scenario, days=days)
        self._id = self._client.send("new", **options)
        # GC may run during JSON decoding. Defer IPC until the next request.
        self._cleanup = weakref.finalize(self, self._client._retired.put, self._id)
        self._snapshot = None
        self._names = self._get("villagers")
        self._index = {name: i for i, name in enumerate(self._names)}
        self.v = {name: Villager(self, name) for name in self._names}
        self.seed = seed
        self.stats = {}
        self._log = []
        self._cursor = 0

    def close(self):
        if self._cleanup.detach() is not None:
            self._client.send("free", id=self._id)

    def _get(self, field, villager=None):
        if self._snapshot is not None:
            key = "v." + field if villager is not None else field
            if key in self._snapshot:
                value = self._snapshot[key]
                return value[self._index[villager]] if villager is not None else value
            if villager is None and field in ("day", "hour"):
                minute = self._snapshot["minute"]
                return minute // 1440 + 1 if field == "day" else minute % 1440 / 60.0
            if villager is None and field == "seed":
                return self.seed
            if villager is not None and field in ("home", "work", "traits"):
                return self.v[villager].d[field]
            raise LifeApiError(f"Observer must request {key!r} explicitly")
        fields = {"villager": villager} if villager is not None else {}
        return self._client.send("get", id=self._id, field=field, **fields)

    def _set(self, field, value, villager=None, **fields):
        if self._snapshot is not None:
            raise LifeApiError("A replayed observer can only read the simulation")
        if villager is not None:
            fields["villager"] = villager
        self._client.send("set", id=self._id, field=field, value=value, **fields)

    def _call(self, name, *args):
        if self._snapshot is not None:
            raise LifeApiError(f"{name} needs an explicit observation of the current tick")
        return self._client.send("call", id=self._id, name=name, args=args)

    @property
    def minute(self):
        return self._get("minute")

    @minute.setter
    def minute(self, value):
        self._set("minute", value)

    @property
    def day(self):
        return self.minute // 1440 + 1

    @property
    def hour(self):
        return self.minute % 1440 / 60.0

    @property
    def sources(self):
        return self._get("sources")

    @property
    def log(self):
        update = self._client.send("log", id=self._id, since=self._cursor)
        self._log.extend((minute, who, kind, fields) for minute, who, kind, fields in update["events"])
        self._cursor = update["cursor"]
        return self._log

    def canonical(self):
        return self._client.send("canonical", id=self._id)

    def run(self, minutes, on_minute=None):
        if self._snapshot is not None:
            raise LifeApiError("Cannot step a simulation during observer replay")
        if on_minute is None:
            self._client.send("run", id=self._id, minutes=int(minutes))
            return
        fields = tuple(dict.fromkeys(("minute", *getattr(on_minute, "life_fields", OBSERVATIONS))))
        # Bound the native JSON tree and Python's decoded snapshots to one village day.
        remaining = int(minutes)
        if not 0 <= remaining <= 365 * 1440:
            raise LifeApiError("Run duration is out of range")
        if remaining == 0:
            self._client.send("run", id=self._id, minutes=0, observe=fields)
            return
        try:
            while remaining:
                batch = min(remaining, 1440)
                columns = self._client.send("run", id=self._id, minutes=batch, observe=fields)["columns"]
                for row in zip(*(columns[field] for field in fields), strict=True):
                    self._snapshot = dict(zip(fields, row))
                    on_minute(self)
                remaining -= batch
        finally:
            self._snapshot = None

    def run_until(self, day, hour, on_minute=None):
        self.run(max(0, (day - 1) * 1440 + round(hour * 60) - self.minute), on_minute)

    def step(self):
        self._client.send("step", id=self._id)

    def pos_of(self, name):
        if self._snapshot is not None:
            return self._get("pos", name) if name in self.v else self.sources.get(name)
        return self._call("pos_of", name)

    def place_pos(self, place):
        if self._snapshot is not None:
            point = PLACES.get(place)
            return [float(point["x"]), float(point["y"])] if point else [0.0, 0.0]
        return self._call("place_pos", place)

    def set_source(self, name, pos):
        return self._call("set_source", name, pos)

    def set_talking(self, name, other):
        return self._call("set_talking", name, other or "")

    def set_topic(self, name, weight, text=""):
        return self._call("set_topic", name, weight, text)

    def teleport(self, name, pos):
        return self._call("teleport", name, pos)

    def event(self, source, target, desirability=0.0, threat=0.0, what=""):
        return self._call("event", source, target, desirability, threat, what)

    def line_event(self, source, target, sentiment, act, about, judgement):
        return self._call("line_event", source, target, sentiment, act, about, judgement)

    def request(self, name, line):
        return self._call("request", name, line)

    def request_known(self, name, kind, place, said=""):
        return self._call("request_known", name, kind, place, said)

    def apply_reflection(self, name, raw, memories, names=None, at=None):
        return self._call("apply_reflection", name, raw, memories, names, at)

    def share_choice(self, teller, listener, fact, asked=False):
        return self._call("share_choice", teller, listener, fact, asked)

    def pick_news(self, teller, listener, facts):
        return tuple(self._call("pick_news", teller, listener, facts))

    def sit_score(self, who, activity):
        if self._snapshot is not None and self._get("activity", who) == activity:
            return self._get("sit", who)
        return self._call("sit_score", who, activity)

    def wants_to_leave(self, vil, turns):
        return tuple(self._call("wants_to_leave", vil.name, turns))

    def _compat(self, a, b):
        return self._call("compat", a.name, b.name)

    def _night(self, vil):
        return self._get("night", vil.name)

    def now(self, name):
        return self._call("now", name)

    def emit_now(self, name):
        return self._call("emit_now", name)

    def spoke_with_player(self, name):
        return self._call("spoke_with_player", name)


def _fn(name, *args):
    return client().send("fn", name=name, args=args)


def memory_importance(judged, moved):
    return _fn("memory_importance", judged, moved)


def reflection_proposal(readings, memories, intention=None, mem_days=None, night=None):
    return _fn("reflection_proposal", readings, memories, intention, mem_days, night)


def now_text(sim, now, names):
    return sim._client.send("fn", name="now_text", args=(now, names))


def places_here(pos):
    return set(_fn("places_here", pos))


def place_display(place):
    return _fn("place_display", place)


def recognise_request(line):
    return tuple(_fn("recognise_request", line))


def dist(a, b):
    dx, dy = a[0] - b[0], a[1] - b[1]
    return math.sqrt(dx * dx + dy * dy)


def canonical(log):
    lines = []
    for minute, who, kind, fields in log:
        ordered = [str(minute), who, kind]
        for key, value in fields.items():
            text = f"{value:.4f}" if isinstance(value, (float, int)) and not isinstance(value, bool) else value
            ordered.append(f"{key}={text}")
        lines.append(" ".join(ordered))
    return "".join(line + "\n" for line in lines)
