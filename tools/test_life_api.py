"""Protocol, determinism and save-split checks for the native life runner."""
import gc
import io
from queue import SimpleQueue
import time
from types import SimpleNamespace
import unittest
from threading import Lock

from build_life_runner import build
from village_life_client import Client, LifeApiError, Sim


class LifeApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        start = time.perf_counter()
        exe = build()
        print(f"Build or cache check: {time.perf_counter() - start:.2f} s")
        start = time.perf_counter()
        cls.client = Client(exe=exe)
        cls.client.send("ping")
        print(f"Startup: {time.perf_counter() - start:.2f} s")

    @classmethod
    def tearDownClass(cls):
        cls.client.close()

    def test_version_and_bad_requests_leave_process_usable(self):
        for request in (
            {"api": 99, "op": "ping"},
            {"api": 1, "op": "not_an_operation"},
            {"api": 1, "op": "new", "seed": "not a seed"},
            {"api": 1, "op": "new", "villagers": ["unknown"]},
            {"api": 1, "op": "run", "id": -1, "minutes": 30},
        ):
            with self.subTest(request=request), self.assertRaises(LifeApiError):
                self.client.exchange(request)
        self.assertIsNone(self.client.send("ping"))

    def test_client_rejects_an_incompatible_response(self):
        connection = Client.__new__(Client)
        connection._lock = Lock()
        connection._retired = SimpleQueue()
        connection._process = SimpleNamespace(
            poll=lambda: None, stdin=io.StringIO(),
            stdout=io.StringIO('{"api":2,"result":null}\n'),
        )
        with self.assertRaisesRegex(LifeApiError, "Expected API 1"):
            connection.send("ping")

    def test_observer_replays_the_post_step_state(self):
        expected, observed = [], []
        stepped = Sim(seed=2, villagers=["elder", "blacksmith"], connection=self.client)
        batched = Sim(seed=2, villagers=["elder", "blacksmith"], connection=self.client)

        def snapshot(sim):
            elder = sim.v["elder"]
            return sim.minute, elder.pos, elder.needs["energy"], sim.pos_of("player")

        try:
            for sim in (stepped, batched):
                sim.set_source("player", (120, 90))
                sim.v["elder"].needs["energy"] = 72.0
            for _ in range(60):
                stepped.step()
                expected.append(snapshot(stepped))
            batched.run(60, lambda state: observed.append(snapshot(state)))
            self.assertEqual(observed, expected)
            self.assertEqual(batched.minute, expected[-1][0])
        finally:
            stepped.close()
            batched.close()

    def test_collected_proxy_releases_its_session(self):
        sim = Sim(connection=self.client)
        session = sim._id
        del sim
        gc.collect()
        self.client.send("ping")
        with self.assertRaisesRegex(LifeApiError, "Unknown simulation id"):
            self.client.send("get", id=session, field="minute")

    def test_sessions_are_independent_and_deterministic(self):
        a = self.client.send("new", seed=7)
        b = self.client.send("new", seed=7)
        try:
            self.client.send("run", id=a, minutes=1440)
            self.assertEqual(self.client.send("canonical", id=b), "")
            self.client.send("run", id=b, minutes=1440)
            self.assertEqual(self.client.send("canonical", id=a), self.client.send("canonical", id=b))
        finally:
            for session in (a, b):
                self.client.send("free", id=session)

    def run_canonical(self, **options):
        session = self.client.send("new", **options)
        try:
            if "scenario" not in options:
                self.client.send("run", id=session, minutes=30 * 1440)
            return self.client.send("canonical", id=session)
        finally:
            self.client.send("free", id=session)

    def test_long_runs(self):
        elapsed = 0.0
        logs = []
        for seed in range(1, 6):
            with self.subTest(seed=seed):
                start = time.perf_counter()
                first = self.run_canonical(seed=seed)
                elapsed += time.perf_counter() - start
                second = self.run_canonical(seed=seed)
                self.assertTrue(first)
                self.assertEqual(first, second)
                logs.append(first)
        self.assertEqual(len(set(logs)), 5)
        print(f"Native 5 × 30 days: {elapsed:.2f} s")

    def test_save_split(self):
        total = 3 * 1440
        split = 1500
        for seed in range(1, 4):
            with self.subTest(seed=seed):
                whole = Sim(seed=seed, connection=self.client)
                part1 = Sim(seed=seed, connection=self.client)
                part2 = Sim(seed=seed, connection=self.client)
                try:
                    whole.run(total)
                    part1.run(split)
                    saved = part1.save_state()
                    self.assertTrue(saved)
                    self.assertTrue(part2.load_state(saved))
                    part2.run(total - split)
                    combined = part1.canonical() + part2.canonical()
                    self.assertEqual(combined.splitlines(), whole.canonical().splitlines())
                finally:
                    whole.close()
                    part1.close()
                    part2.close()

    def test_named_scenarios(self):
        for name, days in (("social", 4), ("values", 2), ("thoughts", 4), ("together", 2)):
            with self.subTest(scenario=name):
                first = self.run_canonical(seed=1, scenario=name, days=days)
                second = self.run_canonical(seed=1, scenario=name, days=days)
                self.assertTrue(first)
                self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
