#!/bin/bash
# One blind round, hands-off: bash tools/blind_playtest/run_round.sh <round name> <brief file> [blacksmith|elder]
# Copies the play bridge to its own folder outside the repo (the player sees only the game), starts the game from
# here (a sandboxed player can't), runs the player (Claude Sonnet headless; PLAYER=gemini for agy) on the brief, and files the report as
# tools/feel_scripts/<player>_<name>.md.
set -u
R="$(cd "$(dirname "$0")/../.." && pwd)"
NAME="$1"; BRIEF="$2"
# the villager the brief tells the player to start next to (round 16 was started next to another, and failed)
WHO="$(grep -o 'play.py start [a-z]*' "$BRIEF" | head -1 | awk '{print $3}')"; WHO="${WHO:-${3:-blacksmith}}"
D="${BLIND_DIR:-$TEMP/village_blind}/$NAME"
rm -rf "$D"; mkdir -p "$D"
cp "$R/tools/blind_playtest/play.py" "$D/"; cp "$BRIEF" "$D/prompt.txt"
cd "$D"
export VILLAGE_TOOLS="$R/tools"
export VILLAGE_MODEL="${VILLAGE_MODEL:-nemotron-lean}"  # pinned, and filed with the report
echo "$VILLAGE_MODEL" > model.txt
python play.py start "$WHO" > /dev/null || { sleep 15; python play.py start "$WHO" > /dev/null; } || { echo "round $NAME: the game did not start"; exit 1; }
touch "prestarted_$WHO"
# the player: Claude headless (PLAYER=claude, the default since 2026-11-29; PLAYER_MODEL=sonnet), started in this folder
# outside the repo with only the game's command and its own notes allowed; PLAYER=gemini is the older player (agy)
PLAYER="${PLAYER:-claude}"
if [ "$PLAYER" = gemini ]; then
  MSYS_NO_PATHCONV=1 timeout 5400 agy -p "$(cat prompt.txt)" --model "${PLAYER_MODEL:-gemini-4-hydrogen-medium}" > agy_log.txt 2>&1
else
  MSYS_NO_PATHCONV=1 timeout 5400 claude -p "$(cat prompt.txt)" --model "${PLAYER_MODEL:-sonnet}"     --allowedTools "Bash(python play.py:*)" "Read(./**)" "Write(./**)" "Edit(./**)"     --disallowedTools "WebFetch" "WebSearch" "Agent" < /dev/null > player_log.txt 2>&1
fi
python play.py stop > /dev/null 2>&1
for m in $(ollama ps | awk 'NR>1{print $1}'); do ollama stop $m >/dev/null 2>&1; done
if [ -s report.md ]; then
  P_="${PLAYER}"; [ "$P_" = claude ] && P_="${PLAYER_MODEL:-sonnet}"; [ "$P_" = gemini ] && P_="gemini"
  { cat report.md; echo; echo; echo "(model: $VILLAGE_MODEL; player: $P_)"; } > "$R/tools/feel_scripts/${P_}_$NAME.md"
  echo "round $NAME done: $(grep -m1 -iE '[0-9](\.[0-9])?/10|score' report.md | cut -c1-160)"
else
  echo "round $NAME: no report (see the player's log in $D)"
fi
