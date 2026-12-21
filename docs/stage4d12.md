# Stage 4d12 - Toy coils and crow perches

Confirmed on a physical MEGA65 on 2026-12-21 at `4a6e95022280c89995e6990243d60e77613a95fd`.

[Stable PAL disk](../releases/stage4d12/CATWALK65.D81) | [Build and controls](../releases/stage4d12/README.md) | [Memory map](memory_map.md)

Mount the complete
4d12 disk in drive 8. The program and the two data files belong together.

## Moving rewards

![Four gameplay frames of a fish, a plastic coil and a biscuit](img/stage4d12-loot.gif)

The 16 toy coils replace the yarn balls at the same locations. A turn
of the plastic helix brings the lighter windings to the front. The 20
fish have a bright blue flank, a white highlight and a coral tail.
A paw biscuit turns on its edge after its covering pot breaks. The
ten biscuits still restore one heart each, up to nine.

| Reward | Points |
|---|---:|
| Blue fish | 100 |
| Plastic coil | 200 |
| Paw biscuit | 300 |
| Golden cellar fish | 250 |

The four poses change every eight simulation ticks. The program
updates only visible, uncollected items whose pose has changed.
Each street pose carries its own masked background, including gaps
that reveal the parallax scene. A pickup still has the same contact
area when seen edge-on. The three gold fish share eight cells in
the cellar atlas. The disk still loads only CORE and LEVEL1 at startup.

## A window at pavement height

![Ami at the high entrance to the cellar](img/stage4d12-cellar.png)

A small vent sits in one panel of the first cafe's plinth. Look for a
thin strip of warm light near the single spring bin. Stand in front of
the opening and tap down alone. Ami enters at the upper right, facing
the shelves. Step down towards the left to reach the two shelf fish
and the third on the floor. Jump back up to the same window and tap
down again. A press on the floor cannot take Ami outside. The clock
runs during the visit. Collected fish stay collected after a retry.

![Small opening at the foot of the stationer's timber upright](img/stage4d12-mousehole.png)

The four rat holes are 14 by 8 pixels. The reveal takes its colour
from the adjacent timber. The patrols still wait for Ami to clear
the opening before they emerge.

## Where the crows wait

![Shop awning, TV aerial and upstairs sill](img/stage4d12-perches.png)

All twelve crows have raised starting points. Four on shop awnings
watch the pavement. Four on TV aerials guard the roof below them.
Four sit at upper windows and attack near the sill one floor below.
The laundry line still leads to a landing at the left of the upper sill.

The warning lasts 12 ticks. The bottom of each dive passes 18 pixels
above the target surface, leaving room to duck. A bird hit beyond
the edge of the lower sill drifts back above it before settling.
A stunned bird returns to its own perch. Flight and recovery track
both bytes of the Y position across the 256 and 512 pixel boundaries.

![A crow resting on a TV aerial over the first roof](img/stage4d12-roof.png)

## Verification

Two builds produced identical PRG and D81 files. The program leaves
1,724 bytes before the collision dictionary. The 17 streams occupy
812,672 bytes of Attic RAM. The disk has 2,460 free data blocks.
The loader rejected 250 simulated faults, including 153 invalid level
headers, and handled the full 16 KiB decompression window.

The CPU tests compared 184 masked poses, checked all 46 pickup slots
through a complete cycle, verified removal without camera movement
and tested the return to frame zero. The room tests cover a full
round trip, 750 points, re-entry and a timeout. The perch tests
compared the actual display pixels of all 12 crows before and after
a dive. The collection run finished with 46 street pickups, nine
hearts and 8,850 points.

Fourteen PAL Xemu scenarios passed. They covered the title, a second
RUN, BASIC exit, the approach to the cafe, the cellar in both directions,
the roof, the rat hole, the laundry line, ducking under a crow, a swat,
the return to the perch, the midpoint nap and the far door. The finish
showed 3:11 remaining and nine hearts. The large screenshots are from
Xemu. The animation and the three perch details use the assembled game's
screen data decoded by the display tests.

## Physical MEGA65 checklist

1. Use `LOAD "CATWALK",8` and `RUN`. Check the 4D12 banner and start
   with fire 1 on joystick port 2.
2. Watch one blue fish and one coil while standing still, then while
   scrolling. Check for stray pixels between the windings. Knock a pot
   off a ledge and watch the uncovered biscuit turn.
3. At the first roof, check the crow's feet on the aerial. Try ducking
   under a dive and stunning another bird near the lower window.
4. Enter the small opening by the first cafe. Check all three fish,
   the climb back to the upper window and the restored street view.
5. Check the smaller rat hole beside the paired bins. Save at the
   basket, retry and finish. Press M for the title and X for BASIC.
