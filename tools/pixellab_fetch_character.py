"""
End-to-end fetch for a PixelLab character that has already been created (create_character):

  1. wait until the character is completed
  2. queue the 'walking-6-frames' template for south/north/east/west, one direction at a time
     (the plan allows a single generation at a time), all in one animation group
  3. wait for the jobs, then download rotations + walk frames into <out>/rot_<dir>.png and <out>/walk/<dir>_<i>.png

    python tools/pixellab_fetch_character.py <character_id> <out_dir> [template_animation_id] [frames]
"""
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import pixellab_client as pc

DIRS = ["south", "north", "east", "west"]


def text(r):
    return "".join(x.get("text", "") for x in r["result"]["content"] if x.get("type") == "text")


def status_line(t):
    return next((l for l in t.splitlines() if l.lower().startswith("status")), "status: ?").lower()


def curl(url, dest):
    r = subprocess.run(["curl", "-s", "--fail", "-o", dest, url])
    return r.returncode == 0


def main():
    cid, out = sys.argv[1], sys.argv[2]
    template = sys.argv[3] if len(sys.argv) > 3 else "walking-6-frames"
    frames = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    os.makedirs(os.path.join(out, "walk"), exist_ok=True)
    c = pc.Client()
    c.start()

    # 1. wait for the character
    while True:
        t = text(c.call("get_character", {"character_id": cid}))
        st = status_line(t)
        print("character:", st, flush=True)
        if st.startswith("status: completed"):
            break
        if st.startswith("status: failed"):
            print(t[:1500]); sys.exit(1)
        time.sleep(25)

    # 2. queue the four walk directions
    group = None
    for d in DIRS:
        while True:
            args = {"character_id": cid, "template_animation_id": template, "animation_name": "walk", "directions": [d]}
            if group:
                args["animation_group_id"] = group
            r = text(c.call("animate_character", args))
            if "job slots" in r or "parallel" in r:
                time.sleep(20); continue
            if r.startswith("error"):
                print("animate error:", r[:400]); sys.exit(1)
            m = re.search(r"^group: (\S+)", r, re.M)
            if m and not group:
                group = m.group(1)
            print("queued", d, "group", group, flush=True)
            break

    # 3. wait for the jobs
    while True:
        t = text(c.call("get_character", {"character_id": cid}))
        print("jobs:", "pending" if "pending jobs" in t else "done", flush=True)
        if "pending jobs" not in t:
            break
        time.sleep(25)

    # download rotations + frames
    for d in DIRS:
        m = re.search(r"^\s+%s: (https://\S+/rotations/%s\.png\S*)" % (d, d), t, re.M)
        if m and curl(m.group(1), os.path.join(out, "rot_%s.png" % d)):
            print("rotation", d, "ok", flush=True)
    n = 0
    for m in re.finditer(r"^\s+(west|east|north|south): (\S+\{i\}\.png\S*)", t, re.M):
        d, url = m.group(1), m.group(2)
        for i in range(frames):
            if curl(url.replace("{i}", str(i)), os.path.join(out, "walk", "%s_%d.png" % (d, i))):
                n += 1
    print("DONE frames downloaded:", n, flush=True)


if __name__ == "__main__":
    main()
