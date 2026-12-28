#!/bin/bash
# Rebuild the quarter from the survey files, then copy it where the games read it. city.sh hd: only the Mac game's facades and ground wear.
cd "$(dirname "$0")/.."; P=Tools/.venv/bin/python; [ "$1" = hd ] || { [ "$1" = kit ] || { [ "$1" = build ] || $P Tools/geo_ground.py; $P Tools/geo_build.py; }; $P Tools/geo_kit.py; }
$P Tools/geo_kit_hd.py; $P Tools/geo_build_hd.py; $P Tools/geo_ground_hd.py
D=Assets/StreamingAssets/City; mkdir -p $D; cp Geo/{ground,build,walls,kit,build_hd,kit_hd,sol_hd,ground_hd}.bin Geo/out/{furniture,facades,edges,facades_hd,sol_hd}.bytes $D/
