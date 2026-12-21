# Stage 4d15 - Room for more game code and a stop for tea

[PAL test disk](../releases/stage4d15/CATWALK65.D81) | [Build and controls](../releases/stage4d15/README.md) | [Memory map](memory_map.md)

Pending physical MEGA65 confirmation. [Stage 4d14](stage4d14.md)
remains the hardware-confirmed baseline.

## The street

![Ami on the canopy at the tea shop](img/stage4d15-tea.png)

Each of the four tea shops now has a market stand with a striped
awning, teapot, cups and tea tins. The canopy preserves the old
landing line and normal jump. Toffi can still lead Ami from here to
the balcony. No collision, route or timing changes are required.

![Both cats at the bakery](img/stage4d15-bakery.png)

The VIC-IV screen still has 320 by 200 logical pixels. A full-colour
cell stores an independent colour for each of its 64 pixels. The
new drawings use single-pixel edges, smaller shapes and light on
glass, cloth, metal and baked goods. Display shelves align to 8-pixel
boundaries so the same details can be shared across different shops.

![Geraniums, balcony ironwork and curtains](img/stage4d15-garden.png)

Window frames, curtain folds and tiebacks, flower boxes, balcony
ironwork, doors, roof tiles, brick courses, awnings and kerbstones
have finer details. The cream or brass line on each platform still
marks the surface Ami can land on.

![Two neighbours wave in a lit and a dark window](img/stage4d15-windows.gif)

A dark outline, red cardigan and pale shirt keep the torso visible
down to the sill. The preview synchronises two windows for comparison.
Their delays still vary in the street. The stills are PAL Xemu captures.
The animation comes from the game's display lists.

## Memory and disk

| Measure | Stage 4d14 | Stage 4d15 |
|---|---:|---:|
| Contiguous room for resident code | 247 B | 2,295 B |
| Attic payload for 17 members | 833,892 B | 832,740 B |
| Attic copy for RUN | 0 B | 2,174 B |
| Total free Attic RAM | 7,554,716 B | 7,553,694 B |

The additional 2,048 bytes are for code in bank zero. The PRG still
contains its own disk loader. During loading the code runs in the
space later used by actors. Its backup costs 1,022 bytes of extra
Attic RAM after the smaller art is taken into account. Returning to
BASIC restores the loader before RUN. See [design](design.md).

The build stores 2,896 common street cells once. It places 31 more
district-specific cells in the shared banks to balance the five
banks at 997, 997, 997, 994 and 997 cells including the HUD.
There is room for at least 26 more cells in every bank. The disk
contains CATWALK (18,056 bytes), CORE (83,996 bytes) and LEVEL1
(86,847 bytes), with 2,415 free blocks. Use all three from this disk.

## Checks

- A clean build reproduced the PRG and disk byte for byte. The map
  decoder checked all 98,304 cells. The window test checked ten poses
  at 24 sites and two full cycles against the projected display.
- The complete route finished with nine hearts, 12 wall jumps and
  52 visible descents. The checkpoint, retry, cellar, crow, camera,
  countdown, controls, pickups, pots and Toffi checks passed.
- All 19 PAL Xemu checks passed on the release disk. They covered
  the title, bakery, tea stall, trellis, alley, wall grip, home,
  EIS, garden, hatch, both roof heights, ducking, cellar entry and
  return, nap, exit, RUN and the manual look down.
- A separate build padded the resident code to the last byte before
  $6700, pushing the loader image into the collision and header area.
  PAL Xemu loaded CORE and LEVEL1 twice across X and RUN. The CPU
  checks covered a late checksum failure, a final-byte disk error,
  a missing Attic and 153 invalid headers. The padded build is
  excluded from the release.
- To regenerate the window preview, run
  `python3 ../tools/verify.py --quick --residents` from build/.
  The existing Xemu route `--van` lands on the canopy.

## Physical MEGA65 checklist

1. Mount the matching D81 in drive 8. Enter `LOAD "CATWALK",8` and
   `RUN`. Check the 4D15 banner, CORE and LEVEL1, then the 6:30 clock.
2. Follow Toffi past the bakery. Inspect the shop displays and window
   reflections during fine scrolling. Pause near a lit window and a
   dark one until the neighbours wave. Check for a visible shirt and
   jacket down to the sill, then for a clean pane when they leave.
3. At the tea shop jump onto the striped canopy. Walk to both edges,
   follow Toffi to the balcony, then drop back down. Check the
   landing height and watch for stray pixels along the awning.
4. Save at the basket and cross the midpoint. Visit the cellar or
   retry once. Check that the street still scrolls without disk reads.
5. Press X during play. At the BASIC prompt enter only `RUN` with
   the disk still mounted. Verify both loads and a fresh game.
