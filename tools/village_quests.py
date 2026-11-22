"""
Native runner client alias for the retired Python quest mirror (spec EC12, T-040).
Every quest, trade, pricing, use and make rule runs in C++ (FVillageQuests) through tools/village_quests_client.py.
"""
import sys
import village_quests_client as _client

sys.modules[__name__] = _client
