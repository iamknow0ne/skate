# Pavé

Street skateboarding on the real streets of Paris: Place de la République, the boulevards around it and the Canal Saint-Martin, about 750 by 850 metres.
Unity 6000.5.1f1, HDRP 17.5, macOS on Apple silicon; a lighter URP build runs in the browser.

**Play in the browser: https://iamknow0ne.github.io/skate/**

## Play
Open `Builds/Pave.app`, or open the project in Unity, load `Assets/Pave/Scenes/Paris.unity` and press Play.

| | Pad | Keyboard and mouse |
|---|---|---|
| Push | Cross | W |
| Steer; spin in the air | Left stick | A, D |
| Ollie | Right stick down, then up | ↓ then ↑, or mouse down then flick up |
| Kickflip; heelflip | down, then up-left; up-right | ↓ then ↑←; ↑→ |
| Shove-it | down, sweep to the side, let go | ↓ then ← or → |
| 360 flip | down-right, round to the left, up | same with the arrows |
| Nollie | start up instead of down | start with ↑ |
| Bone the ollie | keep the stick pushed after the flick | keep ↑ held |
| Grind and slide | ollie onto an edge; hold the stick for 5-0, nosegrind, smith, crooked; arrive sideways to slide | same |
| Manual | hold the right stick half way | hold the mouse half way |
| Powerslide; brake | L1; Circle | Shift; S |
| Grabs | L2, R2 | Q, E |
| Marker: set; return | D-pad down; up | T; R |
| Slow motion; camera; replay | R1; R3; Create | F; C; Tab |

On a phone: the left thumb steers, pushes (up) and brakes (down). The right thumb crouches him while it rests on the screen, and the swipe names the trick: up for an ollie, up-left kickflip, up-right heelflip, sideways shove-it, down-right then up-left 360 flip. Manual, Grab and Slide are buttons. Phones run without the live cloth shirt.

## What is real and what is made
- **From the survey:** kerbs, pavements, crossings, building outlines and storeys, spot heights, the six steps of the square's terrace, tree positions and heights, bollards, benches, lamps, traffic lights, footbridges, canal, metro stairs, street-name plaques, and the kind of shop at each address.
- **Composed:** façades (to the rules of each period, on the real footprint and height), shop interiors, signs, posters, cars, the statue. No real shop names or brands are used.

## Rebuild the city
```
python3 -m venv Tools/.venv && Tools/.venv/bin/pip install numpy pillow scipy shapely mapbox_earcut OpenEXR opencv-python-headless
Tools/.venv/bin/python Tools/geo_get.py    # map data
Tools/.venv/bin/python Tools/ph_get.py     # scanned surfaces and props
Tools/.venv/bin/python Tools/props_tex.py && Tools/.venv/bin/python Tools/tex.py && Tools/.venv/bin/python Tools/sound.py
Tools/city.sh                              # streets, buildings, parts
Tools/.venv/bin/python Tools/board.py && Tools/.venv/bin/python Tools/cars.py
Blender -b -P Tools/skater.py ; Blender -b -P Tools/marianne.py
```
Then in the editor: `Mats.All`, `Mats.Props`, `Hero.Go`, `Statue.Go`, `Pipe.Go`, `Build.Mac` (all in `Pave.Ed`). To cover another part of Paris, change the four coordinates at the top of `geo_get.py` and `geo_lib.py`.

## The browser version
`Web/` is a second Unity project. It shares the physics, tricks, animation and city code with the Mac game and replaces what a browser cannot run:

| | Mac | Browser |
|---|---|---|
| Renderer | HDRP, screen-space global illumination, volumetric fog | URP, one sun, ambient light measured from a capture of the Mac game's sky |
| City data | 99 MB | 9.9 MB, 2 mm steps (`Tools/web_city.py`) |
| Façade pieces and trees | one object each, GPU-driven | drawn in groups, picked by distance and view (`Crowd`) |
| Time of day | any | 17:12 |

To rebuild it (needs Unity's Web Build Support):
1. In the Mac project's editor run `SkyShot.Go <path>/Web/Ref/sky.exr` in play mode and `Deps.Go`.
2. `Tools/web_sync.sh`
3. In the `Web` project's editor run `Pipe.Go`, `Mats.All`, `Pipe.Scene`, then `Build.Web` (add `1` for the phone build).
4. `Tools/web_pack.sh` writes `Web/Site`, which goes to the `gh-pages` branch.

## Credits and licences
- Ville de Paris open data (plan de voirie, arbres, éclairage public, volumes bâtis and others), ODbL.
- IGN BD TOPO, Licence Ouverte 2.0.
- © OpenStreetMap contributors, ODbL.
- Poly Haven textures and models, CC0.
- Body movement: adapted from [RoMo-SMPL](https://huggingface.co/datasets/RoMoDataset/RoMo-SMPL) by its authors, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). **Non-commercial use only**: to sell the game, `Assets/Pave/Resources/moves.bytes` has to be replaced.
- The skater's body is from "Adventure Character" by Maksim Bugrimov (Unity Asset Store). Its licence allows shipping it inside the game, not sharing the raw files, so `Assets/Pave/Art` and `Resources/Skater.prefab` are not in this repository. Without them the project opens but has no skater.
- Barlow Condensed, © The Barlow Project Authors, SIL Open Font License 1.1 (browser version; arrows and tick added).
- Sounds are synthesised by `Tools/sound.py`.

## How he moves

His body plays back real skaters' movement, recovered from public video (RoMo-SMPL dataset); the board's path in each trick was measured from slow-motion footage. Settings, Style picks one of five ways of handling the board: smooth, compact, technical, loose, power. [docs/motion.md](docs/motion.md) says which, and what is still approximate.

## Tricks

The full list with its controls is in the game, under Menu > Tricks.

- **Flat:** ollie, nollie, kickflip, heelflip, varials, hardflip, inward heelflip, 360 flip, laser flip, 180/360/540 shove-its, impossible, double and triple flips, nightmare flip, late flips and late shove-its, no comply, boneless. All of them switch, fakie and nollie.
- **With a turn:** 180, 360, half cab, caballerial, bigspin, bigger spin, gazelle, bigflip, body varials.
- **Edges:** 50-50, 5-0, nosegrind, smith, feeble, crooked, overcrook, salad, suski, willy, noseslide, tailslide, boardslide, lipslide, bluntslide, nosebluntslide, slappies.
- **Others:** nine grabs, manual, nose manual, powerslide, wallride.

Not in: darkslide, primo, casper, hippy jump, one-wheel manuals.
