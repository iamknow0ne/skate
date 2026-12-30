# Where the movement comes from

**The body (since 28 December 2026) plays back real skaters' recorded movement.** Hips, spine, head, arms and legs come from
31 clips of the [RoMo-SMPL](https://huggingface.co/datasets/RoMoDataset/RoMo-SMPL) dataset: 3D body motion that its authors
recovered from ordinary public videos with a method called GVHMR, at 30 frames a second. It is not studio motion capture, and
the dataset does not name the skaters.

Licence of that data: **Creative Commons BY-NC 4.0**. The game may be shared for free with this credit. It may not be sold, or
otherwise used commercially, with these clips in it. `Assets/Pave/Resources/moves.bytes` is adapted from the dataset:
`Tools/moves.py` picks the clips, smooths them, turns them all to a regular stance in the board's axes and marks the pop and the landing.

| Used for | Clips (dataset row) |
|---|---|
| Kickflips, varials | kick1 18174, kick2 52159, kick3 39230 |
| Heelflips | heel1 3162, heel2 9519 |
| 360 flips | tre1 32279, tre2 5987 |
| Double flips | dbl1 22455 |
| Backside flips | bk2, bk3: the take-off of half5 / half1 joined to the folded turn of 24836 |
| Nollies and fakies | nol1 12301 |
| Half turns: ollies | half1 39218, half5 37793 (backside); half2 39280, half3 10920, half4 16114 (frontside) |
| Half turns: kickflips | khalf1 52159, khalf2 6677 (frontside) |
| Ollies, spins, late flips | ollie1 39225, ollie2 39236, ollie4 31023; ollie3 28956 for long flights |
| Shove-its | shuv1 47257, shuv2 17944 |
| Grinds, slides, powerslide | grind1 41572, grind2 34127 |
| Rolling, standing, turning, manuals | ride1 15262, ride2 2278, bal 45155 |
| Pushing and the foot brake | push 17891, push2 10775, push3 6678 |

What still comes from the game, on top of the clips:

- the board: real physics and, for each trick, the path measured from slow-motion footage (below);
- the feet when they are on the board, the pushing foot while it is on the ground, and a hand holding the board;
- the lean in turns, shoulders winding up before a spin, a deeper dip after a big drop, looking where he is going.

Limits: a trick without its own clip borrows the nearest one (a hardflip uses a kickflip clip, for example). Goofy, switch and nollie are
mirrored. Hands and fingers are not in the data. Clips are stretched to fit the flight time. Grabs, no complies, bonelesses and
impossibles are a clip plus a hand or foot placed by code.

The rest of this page is the earlier study of footage. It still sets the board's motion, the foot timing and the numbers in the
tables; the poses of the upper body described in it have been replaced by the clips.

## The five styles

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
| Kickflip starts / rotates for | 0.03 s / about 65 % of the flight | 0.055 s / up to 0.43 s | 0.035 s / 65 % of the flight |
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

## Pushing, rolling and turning

Watched frame by frame (12 to 15 frames a second, angles and heights by eye from the picture, so within roughly 10 degrees and 5 cm):
Paul Rodriguez in "Forecast" (pushes at 0:31 and 2:34, rolling at 2:05), "How to PUSH Like A Pro Skater" by Never Stop Improving (side view at 1:41, a run of pushes from the front at 1:42) and "Proper pushing form" by Ogden Sikel (1:43). Kickflip timing: Kelly Hart at 1000 frames a second (Adam Shomsky), assuming the usual 30 frames a second playback.

| | source | before | now |
|---|---|---|---|
| Time between pushes | 0.94 s in the clip; a treadmill study plots about 30 to 75 foot strikes a minute at 8 to 14 km/h | 0.65 s | 0.95 s |
| Foot on the ground | 0.15 to 0.2 s | 0.17 s | 0.12 to 0.32 s, by speed |
| From toe-off back onto the board | 0.4 to 0.55 s | 0.32 s | 0.50 s |
| Trailing foot | swings back about 0.7 to 1 m behind the standing foot, 0.3 to 0.55 m up | 0.6 m, 0.15 m | 0.85 m, 0.34 m |
| Trunk lean | about 20 degrees at the plant, 35 to 45 after toe-off, upright between pushes | constant | 17, 37, 11 |
| Standing leg | nearly straight between pushes | knee bent about 60 degrees | nearly straight |
| Rolling | upright, legs almost straight, arms hanging | knees bent about 60 degrees, arms out | as in the footage |
| Kickflip | one turn in about 0.26 s of a 0.40 s flight (65 %) | 50 % of the flight, then level | 65 % |
| Turning | radius = wheelbase / (2 tan(steer)), tan(steer) = tan(axis angle) sin(tilt); the body must lean by atan(v^2 / g R) | up to 0.72 g, body upright, 178 degrees a second at walking pace | at most 0.42 g with the whole body leaning 23 degrees, radius never under 1.7 m, pivots at 83 degrees a second |

The 0.42 g limit is a choice for comfortable carving, not a measurement. A lab study of 23 skaters gives average flights of 0.36 s for an ollie and 0.41 s for a kickflip; a full-power pop here lasts 0.51 s, which is a very good skater's.

Knees point where the feet point, spread a little to the nose and tail.

Rough ground (paving stones, courtyard slabs) now shakes him slightly, more at speed. The wheels keep spinning in the air and slow down on a grind.

## Still approximate

Shove-its (69 % of the flight), spins and nollies reuse the kickflip and ollie study. The balance drift is random noise, not a measured rhythm.

Sources for the numbers: [skateboard propulsion study, 2007 abstract](https://www.academia.edu/67964356/Kinematic_analysis_and_muscular_activity_of_skateboard_propulsion_in_experienced_participants), [airtime lab study, 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13119854/), [truck geometry](https://blog.skate.ch/en/wiki/achsenhoehen-geometrie).

## Every flip trick has its own movement

Before, all the flips borrowed the kickflip. Each family now has its own nose-angle curve (`pV` in `Skate.cs`), its own
foot paths (`Fx`...`Bz` in `Style.cs`) and its own catch time (`pC`). They were read by eye, frame by frame, from Adam
Shomsky's "Skateology" films, shot at 1000 frames a second. Expect errors of about 10 degrees, 5 cm and 5 % of a flight.

| Trick | What the film shows | Caught at |
|---|---|---|
| Kickflip | nose 45 degrees, level by 60 % of the flight; front foot kicks far out in front | 66 % |
| [Heelflip](https://www.youtube.com/watch?v=ggvnTbBPh-E) | nose stays near 40 degrees until half way | 76 % |
| [Pop shove-it](https://www.youtube.com/watch?v=xvaNfjEY2hc), [frontside](https://www.youtube.com/watch?v=HBDCAhZnS4I) | board nearly upright at first, turning in front of the shins; both feet close together above it | 72 % |
| [Varial kickflip](https://www.youtube.com/watch?v=X0dxKbJ08d4) | board stays 60 to 70 degrees steep until half way, legs wide apart | 77 % |
| [Hardflip](https://www.youtube.com/watch?v=aMCuW4PdoDQ) | board stands upright between the legs, front foot swings out and round it | 77 % |
| [360 flip](https://www.youtube.com/watch?v=QuOcEBS8Qfk) | back leg hangs straight for half the flight, front foot waits high in front | 80 % |
| [Double kickflip](https://www.youtube.com/watch?v=-cjh0INfn0M) | nose dips below level before the catch | 82 % |
| [Impossible](https://www.youtube.com/watch?v=tT5dlPf4tVs) | board goes end over end round the back foot, which never leaves it | 80 % |
| [No comply 180](https://www.youtube.com/watch?v=N07q3OJTt7E) | front foot stands on the ground for about 0.22 s, the board stands up against the back leg | - |
| [Backside bigspin](https://www.youtube.com/watch?v=fBig3TDFDJ4) | shoulders wind up before the pop and lead the turn | 72 % |
| [Noseblunt slide](https://www.youtube.com/watch?v=MUzGlVUmb7w) | board 45 to 60 degrees, back wheels up on the edge, body upright over the lower foot | - |

In the shove-it family the board turns about the vertical while its nose is still up, so the end that was up in front
finishes up behind him. The game used to turn it flat inside the tilt, which looked wrong.

The boneless, wallride, grabs and the smith, feeble, salad, suski, willy and overcrook grinds follow the usual
definitions of those tricks. They were not measured from film.

## One body, not a string of clips (29 December)

A swipe on a phone looked rigid. `FluidTest` plays that swipe and writes every joint down 60 times a second;
`Tools/fluid.py <name>` turns it into how hard each joint is jerked, in m/s2. What it showed, and what was changed:

- **No crouch.** The swipe went from standing to the pop in 0.165 s. The wind-up (`Skate.Wind`) now lasts 0.285 s from
  standing and 0.20 s when he is already down. His hips sink about 8 cm, which is as much as gravity allows in that time.
- **Stops at every cut.** One recording handed over to the next at a new speed. `RiderGlide.cs` carries the pose *and the
  speed* of every joint across, and lets the difference die away like a damped spring. The arms and head follow later
  than the trunk.
- **The pop hung for 50 ms.** The board stood on its tail while the body left. It now leaves at the body's speed, the nose
  goes on rising to 41 to 50 degrees, and the back heel lifts as the tail strikes, so the leg is long enough.
- **A slam before every landing.** `Touch()` took the last step of the fall for an obstacle and folded the legs again.

| Ollie from a quick swipe, worst jerk | before | after |
|---|---|---|
| hips, around the pop | 156 | 64 |
| hands, around the pop | 440 | 113 |
| hips, landing | 115 | 31 |
| hands, landing | 226 | 72 |

On a phone the flips used to be solved at the moment of the pop, which stopped the picture. `Flights.Bake` solves them
beforehand on the Mac into `Resources/flights.bytes`. Run it again (`Flights.Bake` in play mode) after any change to
`BoardBody.cs`, `Height` or `Flips`.

## Turns, heelflip, 360 flip and push, from new clips (29 December)

**Turns.** Seven recorded half turns and [this frontside 180](https://www.youtube.com/watch?v=4iMhCIjQCoQ) agree: when the tail hits the
ground the shoulders have already turned 40 to 80 degrees and the hips 20 to 50, while the board has hardly turned. The board catches up in
the air, and the body finishes unwinding about a third of a second after landing. The game used to turn everything together, like a
turntable. Now `RiderTurn.Swing` plays a recorded half turn (two of them end to end for a 360) and `SkateAir.Turned` turns the board late.

**Heelflip.** In the footage the front foot leaves about 40 cm out over the toe side, sole flat and knee high, and the back foot hangs toes
down. Two recorded heelflips replace the borrowed kickflip, and the foot path in `BoardBody` follows that kick.

**360 flip.** The board stands near vertical while it turns, and the legs scissor: front foot far forward and high, back foot behind.
Two recorded 360 flips are now used, and the front foot leaves at .066 s.

**Push.** From "Proper pushing form" (bvXAHL_oaY8, 1:40 to 1:42) and three clips: the trunk goes down to about 50 degrees, the
standing knee bends as the pushing foot plants, the trailing leg rises behind, the arms swing against the legs. Three different strides
alternate. From standing the strides are short and quick (11 km/h after 1.2 s), then long and easy (.98 s swing at speed).

## Impossible, doubles, laser flip, FS/BS flips, nollie and fakie (29 December, afternoon)

All of it read frame by frame off Adam Shomsky's "Skateology" films (1000 pictures a second).

| Trick | Film | What it shows | What was wrong in the game |
|---|---|---|---|
| Impossible | [tT5dlPf4tVs](https://www.youtube.com/watch?v=tT5dlPf4tVs) | The board passes in front of the shin, its underside turned to the toe side from 160 to 300 degrees, and slides along the foot from the tail to the middle and back; the front knee is pulled up high | It turned about one fixed axis |
| Double flips | [-cjh0INfn0M](https://www.youtube.com/watch?v=-cjh0INfn0M) | The front leg shoots out nearly straight, far past the nose, and stays there while the board goes round | The front foot came back at once |
| Laser flip | [1epuQUED8qs](https://www.youtube.com/watch?v=1epuQUED8qs) | Both knees come up high and the feet meet over the board | A wide stiff squat |
| Backside flip | [K3COQZFh5EQ](https://www.youtube.com/watch?v=K3COQZFh5EQ) | Board and body turn together, the chest folds over tucked knees | An ollie's upright body |
| Frontside flip | [CDkotkkZ154](https://www.youtube.com/watch?v=CDkotkkZ154) | The board stands on end and comes round first; the body follows | Board and body turned as one |
| Nollie, nollie flip | [vnDYgqe66Fk](https://www.youtube.com/watch?v=vnDYgqe66Fk), [qAcVEFfHhuo](https://www.youtube.com/watch?v=qAcVEFfHhuo) | Hips almost over the popping foot, eyes on the nose | He leaned back and looked behind him |
| Fakie flip | [UrWtzysZtyo](https://www.youtube.com/watch?v=UrWtzysZtyo) | As off the tail, eyes on the board, hips over the popping foot | Hips too far back |

In the code: `BoardBody.Wrap` is the impossible, from tables read off the film (a guided path, not free physics). `BoardBody.Unturn`: a
flip with a half turn is solved in the street's frame (a frontside flip is a hardflip, a backside one a varial kickflip) and then written
down in the skater's own turning frame. `BoardBody.Clear` lifts a steep board that would dip into the ground just after the pop.

## Hardflip, inward heelflip, shove-its, no comply and boneless (29 December, evening)

| Trick | Film | What it shows | What changed |
|---|---|---|---|
| Hardflip | [aMCuW4PdoDQ](https://www.youtube.com/watch?v=aMCuW4PdoDQ) | The board stands on end between the legs; the front foot is pulled up high, above the nose, the back leg hangs | Front foot path; the double flip's body (front leg thrown forward) |
| Inward heelflip | [baNXlQpNFyY](https://www.youtube.com/watch?v=baNXlQpNFyY) | The front knee comes up to the chest, the back leg swings out behind him, then both feet meet over the board | Both foot paths; the heelflip's body |
| Backside shove-it | [xvaNfjEY2hc](https://www.youtube.com/watch?v=xvaNfjEY2hc) | Both knees come up together, the feet wait side by side | Both foot paths; a tucked jump for the body |
| No comply | [HrN17OWEJBQ](https://www.youtube.com/watch?v=HrN17OWEJBQ), [N07q3OJTt7E](https://www.youtube.com/watch?v=N07q3OJTt7E) | The tail rides on the back foot against the shin of the standing leg, nose up to about 65 degrees, underside to the front; the foot slides from the tail to the middle and levels it | `BoardBody.Step_`: board and back foot move as one |
| Boneless | [8Qk-M0sFlIs](https://www.youtube.com/watch?v=8Qk-M0sFlIs) | The hand holds the toe edge and brings the board up to the hip, tilted, back foot on it; he jumps off the front leg and puts it under him | `BoardBody.Step_`, and he no longer folds flat |

The no comply and the boneless follow paths read off the film, like the impossible: they are guided, not free physics. With a flip or a shove-it
on top they still use the older script. `kick2` was taken out of the double flips and never given to the hardflip: it is a frontside half turn, and left him twisted.

There is no recorded clip of a real hardflip, inward heelflip, no comply or boneless in the set: their bodies are the nearest real clips, steered by the feet.

## 30 December: weight (how the big games do it, and what Pavé does now)

What was learnt:
- *skate.* (EA Black Box). Scott Blackwood explains that the captured movement is only a target: every joint is a motor whose strength can be set between limp and exact, and the pop comes from forces on the board. https://www.gamedeveloper.com/design/new-tricks-scott-blackwood-talks-i-skate-i-and-i-skate-2-i-
- *Skater XL* (Easy Day). The board is simulated; hundreds of short pieces of motion capture are blended around it as the player moves. https://store.steampowered.com/news/posts/?appids=962730
- *Session* (Crea-ture). They gave up mirroring for switch, scaled the landing with the height, and reworked camera and posture. https://www.kickstarter.com/projects/100195109/session-skateboarding-simulation-game-by-crea-ture/posts/2403455 (read only as a search summary)

What Pavé does:
1. `RiderMuscle.cs`: pelvis, chest, head, upper arms and forearms each have a turning speed of their own and are driven towards the recording by a spring with a limited push. The hips' acceleration acts on them: arms float in the fall, chest and arms are pressed down on landing. Knees are hinges with human limits and a limited speed.
2. `RiderArc.cs`: his centre of mass (15 body parts, Winter's shares) flies the arc of the jump. The wind-up ends at the take-off speed. Before, he touched down at about 0.7 m/s after a 27 cm jump; now about 2, as a falling body does.
3. `RiderGlide.cs`, `About`: when he lands backwards the board's axes turn round, and the remembered pose now turns with them. Before, his whole body faced the wrong way for one frame after every 180.
4. The trunk may only bend as far as his knees do; arms hang instead of turning with the chest; in a push they swing against the legs.
5. On a tall screen the camera stands a third further back and higher.

`AsSeen.cs` checks it: `Go` films a string of tricks through the game's own camera, `Soak` plays at random and lists every movement a body cannot make (shoulders, hips and head over 1500 deg/s, hands over 9 m/s, bows on straight legs, crossed knees, jolts).
