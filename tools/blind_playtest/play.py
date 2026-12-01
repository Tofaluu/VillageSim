"""A text game you play one line at a time.

    python play.py start blacksmith     # start a new game, standing next to the blacksmith
    python play.py say "hello there"    # say something (or a /command, e.g. /help)
    python play.py stop                 # end the game
"""
import os, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get("VILLAGE_TOOLS", os.path.dirname(HERE))  # set it when this folder is copied out of the repo
STATE = os.path.join(HERE, "state.json")
PORT = 47613
PROMPT = "you> "
# the model the round runs on, pinned by the host (run_round.sh sets it), never left to a default
MODEL_ARGS = ["--model", os.environ["VILLAGE_MODEL"]] if os.environ.get("VILLAGE_MODEL") else []
# step 1 on its own model (a cloud writer and reader with a local step 1: tools/cloud.py, 2026-12-01)
MODEL_ARGS += ["--understand-model", os.environ["VILLAGE_UNDERSTAND_MODEL"]] if os.environ.get("VILLAGE_UNDERSTAND_MODEL") else []


def serve(villager):
    boot = ("import sys; sys.path.insert(0, %r); import chat_proto as c; c.STATE = %r; "
            "sys.argv = ['chat_proto', %r, '--fresh'] + %r; c.main()" % (TOOLS, STATE, villager, MODEL_ARGS))
    p = subprocess.Popen([sys.executable, "-u", "-c", boot], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, cwd=os.path.dirname(TOOLS), text=True, encoding="utf-8", bufsize=0)

    def until_prompt():
        buf = ""
        while not buf.endswith(PROMPT):
            ch = p.stdout.read(1)
            if not ch:
                break
            buf += ch
        return buf[:-len(PROMPT)] if buf.endswith(PROMPT) else buf

    intro = until_prompt()
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", PORT)); srv.listen(1)
    open(os.path.join(HERE, "intro.txt"), "w", encoding="utf-8").write(intro)
    while True:
        c, _ = srv.accept()
        line = c.recv(65536).decode("utf-8").strip()
        if line == "__stop__":
            p.kill(); c.sendall(b"(game over)"); c.close(); return
        p.stdin.write(line + "\n"); p.stdin.flush()
        out = until_prompt()
        for a, b in (("—", " - "), ("–", "-"), ("‘", "'"), ("’", "'"), ("“", '"'), ("”", '"'), ("…", "...")):
            out = out.replace(a, b)  # plain punctuation: a player's console may not be UTF-8
        c.sendall(out.encode("utf-8")); c.close()
        if p.poll() is not None:
            return


def send(msg):
    s = socket.create_connection(("127.0.0.1", PORT), timeout=300)
    s.sendall(msg.encode("utf-8"))
    data = b""
    while True:
        b = s.recv(65536)
        if not b:
            break
        data += b
    return data.decode("utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "_serve":
        serve(sys.argv[2])
    elif cmd == "start":
        who = sys.argv[2] if len(sys.argv) > 2 else "blacksmith"
        if not who.isidentifier():  # which villagers exist is the game's data; the game says so if it isn't one
            sys.exit("start <villager>, e.g. start blacksmith")
        ready = os.path.join(HERE, "prestarted_" + who)
        if os.path.exists(ready):  # a fresh game the host started already (a sandboxed player can't spawn one): once
            try:
                os.remove(ready)
            except OSError:
                pass  # a sandbox may not let the player delete it; the game is still the fresh one the host started
            print(open(os.path.join(HERE, "intro.txt"), encoding="utf-8").read())
            sys.exit(0)
        try:
            send("__stop__")
        except OSError:
            pass
        intro = os.path.join(HERE, "intro.txt")
        if os.path.exists(intro):
            os.remove(intro)
        subprocess.Popen([sys.executable, os.path.abspath(__file__), "_serve", who],
                         creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(subprocess, "DETACHED_PROCESS", 0),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        for _ in range(360):  # up to 3 minutes: right after another round the models are still being swapped
            if os.path.exists(intro):
                print(open(intro, encoding="utf-8").read()); break
            time.sleep(0.5)
        else:
            sys.exit("the game did not start")
    elif cmd == "say":
        # Git Bash turns a lone "/inv" into "C:/Program Files/Git/inv" (s3_p22n: Garrick heard a path): undone here
        import re as _re
        args = [_re.sub(r"^[A-Za-z]:[/\\](?:Program Files[/\\])?Git(?:[/\\]usr)?(?=[/\\])", "", a) for a in sys.argv[2:]]
        print(send(" ".join(args)))
    elif cmd == "stop":
        print(send("__stop__"))
    else:
        print(__doc__)
