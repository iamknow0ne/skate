# The board in the air

Until 28 December 2026 the kickflip was a curve: roll, nose height and yaw were read from tables. Now the board is a rigid body
(`BoardBody.cs`). Nothing turns it except contact: the tail on the ground, the shoes, and the catch. Between the flick and the catch
its motion follows from Newton's and Euler's equations alone.

**Measured** means someone measured it, **derived** that it follows from measured numbers and mechanics, **assumed** that it is a choice.

## The board

| | Value | |
|---|---|---|
| Mass with trucks and wheels | 2.8 kg | given by the brief; a published ollie model uses 2.38 kg |
| Deck and grip / trucks and bolts / wheels and bearings | 1.42 / 2 x 0.46 / 4 x 0.115 kg | assumed, typical parts |
| Centre of mass | 71 mm above the ground | derived from the parts and the real shape |
| Moment of inertia, nose up and down | 0.121 kg m² | derived; the published model has 0.122 for its board |
| about the vertical | 0.127 kg m² | derived |
| about its length | 0.0141 kg m² | derived; eight times easier to roll than to turn, which is why it flips so readily |
| Tail on the ground, back wheels still down | nose up 35.5 degrees | derived from the shape. The old animation popped at 20 degrees, when the tail had not reached the ground |

## What is known about the pop and the flick

- The board turns at up to 1080 degrees a second just before the tail hits, and the bounce keeps 80 % of the speed (model, [Maximizing ollie height, TU Delft 2023](https://pure.tudelft.nl/ws/portalfiles/portal/181017935/s12283-023-00448-y.pdf)). Here the snap takes 66 ms and ends at about the same rate.
- **Measured:** 0.41 s in the air for a kickflip (12 skaters), 0.36 s for an ollie (23); board heights 35 and 41 cm ([validity study, 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13119854/)). A full pop here flies 0.49 s and can lift the middle of the board 45 cm at most, the limit asked for; flips stay a few centimetres lower.
- **Measured by eye** in films at 1000 frames a second (`motion.md`): a kickflip turns once in about 0.26 s and is caught after 65 % of the flight, a heelflip after 76 %. That is about 1250 and 1100 degrees a second (here 1240 and 1170), inside the 2000 of the sensors used on boards ([Groh and others, 2015](https://www5.informatik.uni-erlangen.de/Forschung/Publikationen/2015/Groh15-ITC.pdf)).
- **Kickflip:** the front foot drags over the grip towards the nose and slides off across its corner; the board turns once the toes leave it ([skatedeluxe](https://skatedeluxe.com/blog/en/trick-tips/skateboard/flat/how-to-kickflip/)). It goes diagonally forward and to the heel side ([Wikipedia](https://en.wikipedia.org/wiki/Kickflip)). **Heelflip:** the toes hang over the edge and the heel flicks the board ([Red Bull](https://www.redbull.com/us-en/how-to-heelflip)).
- A force study of the kickflip exists (Determan, Frederick and others, "Kinetics of the skateboarding kick flip"). Its text could not be opened, so nothing here rests on it. No published force between shoe and board during the flick was found.

## How a flight is worked out

Seen from a frame that falls with the skater's body there is no gravity, so between contacts the board's centre of mass goes straight at
constant speed. Its attitude is integrated 1200 times a second with its three moments of inertia and kept at 240.

**Kickflip, heelflip, double flips, late flips.** Two shoe contacts act:
1. *Drag*, the first 36 ms (heelflip 46): the shoe slides from behind the front bolts to the nose, pressing about 58 N into the grip and pulling along it with 0.75 of that (**assumed**).
2. *Flick*, about 35 ms: one push at the pocket, 98 mm out from the middle and 30 cm forward, on the heel side for a kickflip, on the toe side for a heelflip.

A push through one point cannot turn the board about the line from its centre to that point. That share must already be there as nose-up spin
from the pop. So there are three unknowns, two components of the flick and that spin, and three conditions: roll, pitch and yaw at
the catch. The game solves them with Newton's method and then picks the starting velocity that brings the board to his feet.

What comes out without being put in:
- the push is mostly down on the edge, about 240 N at its peak for a kickflip and 185 N for a heelflip. The same push that rolls the board brings the nose down: a good flick levels the board;
- the nose tops out at 50 to 52 degrees, 55 to 65 ms after the pop, then stands at about 46, 29 and 11 degrees after a quarter, half and three quarters of the way;
- the board first goes back under him a few centimetres and the front foot pulls it forward again;
- the spin stays constant until the feet stop it.

**Shove-its, varials, 360 flips, hardflips, triple flips.** Both feet guide the board for the first 0.09 s (0.14 s for a full turn), then let
go. The free flight is solved for the spin at the release, and the couple from the feet is worked back from it. The attitude at the
release is **assumed**, from the films. This explains something seen in them: a pop shove-it stands up at nearly 60 degrees and comes round in
front of the shins, because the nose of a free board that does not roll can only travel on a great circle.

**The catch.** The front shoe meets the grip while the deck still has 24 to 34 degrees to go (more when it spins faster), the back shoe 29 ms
later. From the first touch the soles act on the roll like a damped spring (62 radians a second, damping 0.6, **assumed**): the deck is level
after about 30 ms, goes 3 to 4 degrees too far at 50 ms and is quiet at 75 ms. Yaw and pitch settle without overshoot. He counts as standing
on it only then. A second flick is ignored during the catch.

**Variation.** Stick speed, power and a number drawn per trick change the timing of the flick, the drag (15 %) and the attitude at the catch (2 to 3 degrees).

## The shoes

The front shoe follows the contact point, rolled onto its outer edge as it drags; toes down as it leaves on a kickflip, toes up on a heelflip.
It swings out past the nose, comes back over the front bolts, waits, and lands. A turning board sweeps a circle of 134 mm to the outer corners of its
wheels, so both shoes wait 150 mm above its centre and stay at least 15 mm (measured along the vertical) from deck, trucks and wheels at every angle. They come
down in the last 60 ms, following the falling edge. The back shoe leaves the tail 12 ms after the strike. Both are
checked at 240 steps a second against about 440 points on the board's surface and moved clear of whatever passes under them. Skate publishes them
as `FootP`, `FootT`, `FootN`, `FootW`; the skater's legs reach for them.

## Landing

More than 15 degrees between board and feet when the wheels touch, or no catch, and he falls.

## Limits

- The frame turns with the skater in a 180 or 360; the small extra forces on the board are left out. So is air drag on the board.
- The deck does not bend in the air.
- Impossible, no comply and boneless keep their older, scripted board paths.
- Where and for how long the flick pushes is assumed; only its strength and direction are solved.
- The shoe in the check is a plain sole 28 cm long. The skater's own shoe is fitted to the deck separately.

## Names

A flick to the heel side is a kickflip, to the toe side a heelflip, whatever the stance. On screen, up and left is a kickflip for a regular
skater, up and right for a goofy one or in switch. Nollies keep the side and swap up for down.

`Skate.LastFlight` holds the numbers of the last flight: solver error, forces, spin, deepest overlap and largest contact gap of shoe and board. `Skate.Goofy 1` (or 0) changes his stance for a test without saving it.
