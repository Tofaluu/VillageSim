"""tools/test_bridge.py (Claude, 2026-12-03): the dialogue bridge in the real game, and whether the models fit beside it.

Needs: tools/dialogue_server.py running (port 8765) and the editor started with VILLAGE_DIALOGUE_BRIDGE=http://127.0.0.1:8765.
The owner's save is backed up first and put back after (test_in_engine.backup_user_save / end_pie_and_restore).

    python tools/test_bridge.py

Checks: B1 the game reports the bridge at start; B2 a typed line is answered by the bridge (a reply in the log, under 30 s);
B3 an offer shows Accept and the button is answered by the bridge; B4 what moved in the talk is applied to the game's
inventory. Prints GPU memory (nvidia-smi) with the editor rendering PIE and the dialogue models loaded, and each reply's time."""
import re
import subprocess
import sys
import time

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import test_in_engine as te  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def gpu():
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout.strip()
    return out


def wait(mark, pattern, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        m = re.findall(pattern, te.log_text()[mark:])
        if m:
            return m, time.time() - t0
        time.sleep(0.5)
    return [], time.time() - t0


def main():
    results = []
    print("GPU before PIE (editor + whatever is loaded):", gpu())
    te.backup_user_save()
    try:
        mark = len(te.log_text())
        te.ue("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
        found, _ = wait(mark, r"dialogue bridge: (\S+)", 90)
        results.append(("B1 bridge reported at start", bool(found), found[:1]))
        time.sleep(5)
        te.console("village.Reset")
        time.sleep(3)
        print("GPU in PIE, before talking:", gpu())
        mark = len(te.log_text())
        te.console("village.Say blacksmith Morning! I'm Sam. Got any work for me?")
        replies, secs = wait(mark, r"\[blacksmith\] bridge -> (.*)", 120)
        print("reply in %.1f s: %s" % (secs, replies[:1]))
        print("GPU in PIE, models loaded:", gpu())
        results.append(("B2 typed line answered by the bridge", bool(replies), "%.1f s" % secs))
        offered = bool(replies) and "accept" in replies[0]
        results.append(("B3a the offer shows Accept", offered, replies[:1]))
        mark = len(te.log_text())
        te.console("village.Act blacksmith accept")
        replies2, secs2 = wait(mark, r"\[blacksmith\] bridge -> (.*)", 120)
        print("button reply in %.1f s: %s" % (secs2, replies2[:1]))
        results.append(("B3b Accept answered by the bridge", bool(replies2), "%.1f s" % secs2))
        mark = len(te.log_text())
        te.console("village.Act blacksmith give")
        moved, secs3 = wait(mark, r"\[blacksmith\] bridge moved: (.*)", 120)
        results.append(("B4 what moved is applied to the inventory", bool(moved), moved))
        # trading is the menu's, with a linear script (owner, 12-03): Buy gives the fixed quote, Accept the fixed line and
        # the trade, recorded on the bridge; typed trade talk gets a pointer to the menu, no deal
        mark = len(te.log_text())
        te.console("village.Act blacksmith buy nails 1")
        quote, _ = wait(mark, r"\[blacksmith\] menu trade buy \(pending [^)]*\) -> (\w*): (.*)", 30)
        results.append(("B5 Buy gives the fixed quote, no model", bool(quote) and quote[0][0] == "quoted", quote))
        mark = len(te.log_text())
        te.console("village.Act blacksmith accept")
        done, _ = wait(mark, r"\[blacksmith\] menu trade accept \(pending buy\) -> (\w*): (.*)", 30)
        moved2, _ = wait(mark, r"\[blacksmith\] menu trade moved: (.*)", 10)
        results.append(("B6 Accept on the quote trades, fixed line", bool(done) and done[0][0] == "traded" and bool(moved2), (done, moved2)))
        mark = len(te.log_text())
        te.console("village.Say blacksmith How much for two horseshoes? I'll give you ten coins.")
        typed, secs4 = wait(mark, r"\[blacksmith\] bridge -> (.*)", 120)
        results.append(("B7 typed trade talk: no Accept, no deal", bool(typed) and "accept" not in typed[0] and not re.search(r"\b10 coins\b|\bdeal\b", typed[0], re.I), typed))
        print("GPU at the end:", gpu())
    finally:
        te.end_pie_and_restore()
    print()
    for name, ok, info in results:
        print("%s  %s  %s" % ("PASS" if ok else "FAIL", name, info))
    print("%d/%d" % (sum(ok for _, ok, _ in results), len(results)))


if __name__ == "__main__":
    main()
