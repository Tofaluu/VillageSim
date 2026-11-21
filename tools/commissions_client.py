"""Python interface to the go-between core (FVillageCommissions) in the native life runner.

docs/GO_BETWEEN.md §8.1 defines the commands. The commission state belongs to one life session (village_life_client.Sim).
"""


class Commissions:
    def __init__(self, sim):
        self.sim = sim

    def _cmd(self, cmd, **fields):
        return self.sim._client.send("commission", id=self.sim._id, cmd=cmd, **fields)

    def world(self, **state):
        return self._cmd("world", **state)

    def consider(self, villager):
        return self._cmd("consider", villager=villager)

    def offer(self, villager):
        return self._cmd("offer", villager=villager)

    def accept(self, cid):
        return self._cmd("accept", cid=cid)

    def decline(self, cid):
        return self._cmd("decline", cid=cid)

    def deliver(self, cid, relay, heard, sentiment="neutral", act="news", about="nothing", judgement="neither"):
        return self._cmd("deliver", cid=cid, relay=relay, heard=heard, sentiment=sentiment, act=act, about=about,
                         judgement=judgement)

    def pass_on(self, cid):
        return self._cmd("pass_on", cid=cid)

    def player_meets(self, villager):
        return self._cmd("player_meets", villager=villager)

    def meet(self, a, b, force=False):
        return self._cmd("meet", a=a, b=b, force=force)

    def tick(self):
        return self._cmd("tick")

    def list(self):
        return self._cmd("list")

    # --- orders (part 2: docs/INN_AND_FARM.md §3.3, GO_BETWEEN §8.1 "Orders") ---------------------------------------------
    def give(self, villager, items):
        """The player hands items ({item: n}) to a villager: completes an order, or sends its goods astray."""
        return self._cmd("give", villager=villager, items=items)

    def ledger(self):
        """{coins: {owner: n}, stock: {owner: {item: n}}} for every villager and "player"."""
        return self._cmd("ledger")

    def set_shortage(self, villager, item, severity, supplier):
        """The game tells the life a villager is short (spec NV8, SetShortage beside SetTopic)."""
        return self.sim._call("set_shortage", villager, item, severity, supplier)
