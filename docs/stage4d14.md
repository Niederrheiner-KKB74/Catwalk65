# Stage 4d14 - Wall jumps with Toffi

[Stable PAL disk](../releases/stage4d14/CATWALK65.D81) | [Build and controls](../releases/stage4d14/README.md) | [Memory map](memory_map.md)

Confirmed on a physical MEGA65 at `64136888c9415766fbf1b20f34a715ee48959a40`.

## Follow the paws

![Toffi shows the two kicks to the first roof](img/stage4d14-guide-1.gif)

Toffi still demonstrates the four shop climbs. He now also waits on
the deck between the brick walls in each of the four alleys. Approach
from below and watch him push off the right wall, then the left.
If Ami stays on the deck, he holds on to the left wall and flicks his
tail. Jump to follow. Hold right and tap jump at each wall contact.

![Toffi waiting for Ami in PAL Xemu](img/stage4d14-alley.png)

The first and third alleys take two kicks. The second and fourth take
four. Toffi pauses again partway up the taller shafts if Ami is still
below him. At the top he lands on the stone cap, looks back and leaves.
His progress is independent at each stop. A fresh spawn resets his
demonstrations. Toffi has no collision, score or effect on the pots.

![Toffi leads Ami up the taller wall](img/stage4d14-guide-2.gif)

## Frame the next jump

The HUD takes the first eight rows. The centre of the remaining 192
rows is Y=104. With Ami's 24-pixel body, this puts her paws at Y=116.
The view settles there while climbing or standing on an ordinary
platform. Airborne tracking allows six pixels on either side before
following. A fast fall still gets extra room below.

| Same roof end in 4d13 | Same roof end in 4d14 |
|---|---|
| ![Body centre at Y=60](img/stage4d14-roof-before.png) | ![Body centre at Y=104](img/stage4d14-roof.png) |

Both PAL Xemu captures show Ami at X=1000, feet Y=472. The roof is
solid here. Walking back to the grate brings the full landing strip
112 pixels below into view before Ami can drop through.

![The grate and its landing in PAL Xemu](img/stage4d14-hatch.png)

The upper garden balconies need 136 pixels for the drop and eight
more to see the landing strip. Some awnings also need extra space.
The camera stops at the pavement limit and raises the view for the
EIS crow warning. Hold down alone for half a second on a high platform
to look below. Down plus fire 1 drops through without starting a scan.

## Clock and checks

A fresh game gives Ami 6:30. A retry preserves the remaining time
unless the clock reached zero. At 40 simulation ticks per second,
390 seconds take 15,600 ticks or 19,500 PAL frames. The clock test
covers the transition from 6:00 to 5:59, the last frame, menu pauses,
retries and restarting the game.

The same joystick replay runs for 5,449 PAL frames in both versions.
For the camera comparison, use the 3,255 frames with displayed foot
height at or above world Y=672, above the pavement and street furniture.

| Height measurement | 4d13 | 4d14 |
|---|---:|---:|
| Median body centre | 72 | 104 |
| Median distance from the middle | 32 px | 6 px |
| Frames in the upper third, Y below 72 | 1,601 | 291 |
| Frames within 16 pixels of centre | 648 | 2,511 |

The route reaches the door with nine hearts after 12 wall kicks.
All 52 descents show the landing before takeoff. A second replay
pauses for two seconds on each alley deck before jumping. The guide test
checks every phase of all four alley routes against the assembled
screen tiles, including the two different heights, wall contacts,
long waits, exit and reset. The GIFs come from the game's display
data. The stills are PAL Xemu captures.

## Physical MEGA65 checklist

1. Mount the matching disk, enter `LOAD "CATWALK",8` and `RUN`. Check
   the 4D14 banner, 6:30 on the title and the first countdown second.
2. Follow Toffi past the bakery. Climb to the first high sill and check
   the view when stopping, jumping away and catching the trellis again.
3. Stop on the first alley deck. Watch Toffi wait at the left wall.
   Follow him up, walk to the closed roof end and return to the grate.
   Check the landing, then drop through with down and fire 1.
4. Climb to the garden balcony. Check the platform below, the manual
   survey and the EIS warning. Follow Toffi up a tall alley, pausing
   midway. Watch the HUD and both cats as they cross the upper wall.
5. Save at the basket, retry and finish the street. Check that the
   clock carries over and that X still exits to BASIC.
