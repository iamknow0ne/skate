# Where the movement comes from

The skater is animated by code, not by motion capture. The timings and poses were read off public slow-motion
footage, watched frame by frame, partly with Apple's body-pose detector (`Tools/pose.swift`) and partly by eye.
It is a close study of how these skaters move, not a copy of their exact motion.

| Style in the menu | Shaped on | Clip | How it was read |
|---|---|---|---|
| smooth | Paul Rodriguez | "Trick Breakdown: Kickflips" (his channel) | by eye |
| compact | Aimu Yamazuki | "PERFECT Kickflip by Aimu" (short) | by eye; the detector followed bystanders, so its numbers were dropped |
| technical | Sewa Kroetkov | The Berrics, BATB X and BATB 8 slow-mo reels | detector, two camera angles |
| loose | PJ Ladd | Kyle Camarillo, "Swordsman" | by eye (often cropped at the waist) |
| power | Aurélien Giraud | backside kickflip gap (short) | by eye |

Timing reference: Adam Shomsky, "Skateology" ollie and kickflip, filmed at 1000 frames a second.

## What the footage shows, and what the game now does

| | footage | before | now |
|---|---|---|---|
| Time in the air for a ~60 cm pop | 0.40 to 0.5 s | 0.72 s | 0.51 s |
| What rises | body about 30 cm, the legs fold the rest | board thrown 60 cm | body 30 cm + legs 35 cm |
| Legs and arms drive before the tail hits | about 0.2 s | 0 | 0.115 s (shorter, so the controls stay quick) |
| Nose at the pop | 45 to 55 degrees | 32 | 46 (ollie), 54 (flips) |
| Board level again | about 0.23 s | 0.30 s | 0.24 s |
| Nose poke on the way down | up to 25 to 28 degrees | 3 | 4 to 18 by style, 27 if you hold the flick |
| Kickflip starts / rotates for | 0.03 s / about 0.25 s | 0.055 s / up to 0.43 s | 0.035 s / about 0.25 s |
| Feet at their widest | about 80 cm apart | about 50 cm | 64 to 90 cm by style |
| Landing | nearly straight legs, then sinks for about 0.25 s | already bent | same as footage |

Check on the method: fitting gravity to the hips in the 1000 fps clips gives a slowdown of 29x and 38x; the true value is 33x.
So single measurements carry an error of roughly 15 %.

## Ledges, manuals and standing still

Watched in half-second steps, by eye, in "Paul Rodriguez Ledge Fundamentals" (noseslide, 5-0, crooked grind, tailslide); a slow-motion manual was seen in overview only. No angles were measured.

| | before | now |
|---|---|---|
| Height on a ledge | crouched the whole way | a quick dip on contact, then nearly tall with soft knees |
| Arms | same as rolling | lead arm out at shoulder height, back arm a little higher, both correcting a slow drift of balance |
| Slides | shoulders square to the board | shoulders open towards the direction of travel |
| 5-0, nosegrind | whole body in the pre-pop crouch | upright, weight over the grinding truck |
| Manual | fixed pose | upper body leans against the tilt, arms trade height as he corrects |
| Powerslide | small lean | deep knees, weight back, arms wide |
| Standing | always on the board | after half a second the back foot steps down and the arms hang |
| Falling | limp from the first moment | arms go out and knees fold, then the muscles let go over about 1.5 s |

## Pushing and knees

The first version slid the pushing foot back at a fixed 2.5 m/s and put it back on the board after every push. Now the foot plants on one spot of the ground and stays there while the board rolls past, drives until it leaves from the toes, swings through beside the board, and plants again. It steps back on when he stops pushing or reaches cruising speed (5.9 m/s; he starts again below 4.7). The hips turn forward and swing with the leg, and the arms swing against it. This was built from how a push works, not measured from a clip.

Knees now point where the feet point, spread a little to the nose and tail, instead of both leaning to the toe side.

Rough ground (paving stones, courtyard slabs) now shakes him slightly, more at speed. The wheels keep spinning in the air and slow down on a grind.

## Still approximate

Shove-its, spins and nollies reuse the kickflip and ollie study. The balance drift is random noise, not a measured rhythm.
