#!/bin/bash
# Copies the game's code and art into the browser project. The Mac project stays the only place where they are edited.
# Needs /tmp/pave_deps.txt, written by Deps.Go in the Mac project's editor.
cd "$(dirname "$0")/.."; W=Web/Assets/Pave; mkdir -p $W/Scripts
for f in TagManager DynamicsManager TimeManager AudioManager; do cp ProjectSettings/$f.asset Web/ProjectSettings/; done; [ -f Web/ProjectSettings/ProjectSettings.asset ] || cp ProjectSettings/ProjectSettings.asset Web/ProjectSettings/; cp ProjectSettings/ProjectVersion.txt Web/ProjectSettings/
for f in Boot City Park Moves Skate BoardBody Flights SkateFly SkateVert RiderFeet RiderPants RiderLife RiderBody RiderTurn RiderGlide RiderMuscle RiderArc SkateRoll SkateAir SkateGrind Rider Style Inp Sfx Cam Replay Game Props Hud Vfx Tissu Traces; do cmp -s Assets/Pave/Scripts/$f.cs $W/Scripts/$f.cs || cp Assets/Pave/Scripts/$f.cs $W/Scripts/$f.cs; cp -n Assets/Pave/Scripts/$f.cs.meta $W/Scripts/ 2>/dev/null; done
cp Assets/Pave/Resources/moves.bytes* Assets/Pave/Resources/flights.bytes* Web/Assets/Pave/Resources/ 2>/dev/null
[ "$1" = code ] && exit
while read -r f; do for x in "$f" "$f.meta"; do [ -f "$x" ] || continue; t="Web/$x"; mkdir -p "$(dirname "$t")"; if [ "${f##*.}" = mat ] || ! cmp -s "$x" "$t"; then [ "${x##*.}" = meta ] && [ -f "$t" ] && continue; cp -c "$x" "$t" 2>/dev/null || cp "$x" "$t"; fi; done; done < /tmp/pave_deps.txt
Tools/.venv/bin/python Tools/web_city.py; Tools/.venv/bin/python Tools/web_light.py
