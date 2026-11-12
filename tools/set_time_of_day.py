"""
Set the in-game time of day.  Usage (editor must be open, Play stopped):

    python tools/set_time_of_day.py 17.5       # 5:30 pm, golden hour
    python tools/set_time_of_day.py 12         # noon
    python tools/set_time_of_day.py 22         # night

Moves the one sun (HD2D_SunLight) and fades its intensity/colour and the sky light; see tools/time_of_day_core.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import run_ue_python  # noqa: E402

if len(sys.argv) != 2:
    print(__doc__)
    sys.exit(1)
hour = float(sys.argv[1])
saved = os.path.join(PROJECT, "Saved")
os.makedirs(saved, exist_ok=True)
with open(os.path.join(saved, "time_of_day.txt"), "w") as f:
    f.write(str(hour))
run_ue_python.run_in_ue(os.path.join(HERE, "time_of_day_core.py"))
