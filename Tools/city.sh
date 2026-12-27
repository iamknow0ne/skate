#!/bin/bash
# Rebuild the quarter from the survey files, then copy it where the game reads it.
cd "$(dirname "$0")/.."; P=Tools/.venv/bin/python; [ "$1" = kit ] || { [ "$1" = build ] || $P Tools/geo_ground.py; $P Tools/geo_build.py; }; $P Tools/geo_kit.py
D=Assets/StreamingAssets/City; mkdir -p $D; cp Geo/{ground,build,walls,kit}.bin Geo/out/{furniture,facades,edges}.bytes $D/
