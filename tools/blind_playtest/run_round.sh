#!/bin/bash
# One blind round, hands-off: bash tools/blind_playtest/run_round.sh <round name> <brief file> [blacksmith|elder]
# Copies the play bridge to its own folder outside the repo (the player sees only the game), starts the game from
# here (a sandboxed player can't), runs Gemini (agy) on the brief, and files the report as tools/feel_scripts/gemini_<name>.md.
set -u
R="$(cd "$(dirname "$0")/../.." && pwd)"
NAME="$1"; BRIEF="$2"; WHO="${3:-blacksmith}"
D="${BLIND_DIR:-$TEMP/village_blind}/$NAME"
rm -rf "$D"; mkdir -p "$D"
cp "$R/tools/blind_playtest/play.py" "$D/"; cp "$BRIEF" "$D/prompt.txt"
cd "$D"
export VILLAGE_TOOLS="$R/tools"
python play.py start "$WHO" > /dev/null && touch "prestarted_$WHO"
MSYS_NO_PATHCONV=1 timeout 5400 agy -p "$(cat prompt.txt)" --model "Gemini 4 Hydrogen (High)" > agy_log.txt 2>&1
python play.py stop > /dev/null 2>&1
for m in $(ollama ps | awk 'NR>1{print $1}'); do ollama stop $m >/dev/null 2>&1; done
if [ -s report.md ]; then
  cp report.md "$R/tools/feel_scripts/gemini_$NAME.md"
  echo "round $NAME done: $(grep -m1 -iE '[0-9](\.[0-9])?/10|score' report.md | cut -c1-160)"
else
  echo "round $NAME: no report (see $D/agy_log.txt)"
fi
