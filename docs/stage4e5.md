# Stage 4e5 - Rides on the way home

[CW65-4E5.D81](../releases/stage4e5/CW65-4E5.D81) | [Hardware checklist](../releases/stage4e5/README.md) | [Memory map](memory_map.md)

PAL hardware test. Stage 4e4 is the last confirmed build.

## Route lengths

| World | 4e4 width | 4e5 width | Direct route at 40 ticks/s | Descents checked |
|---|---:|---:|---:|---:|
| Forest | 2,048 px | 3,072 px | 41.1 s | 16 |
| Courtyards | 2,048 px | 3,072 px | 43.0 s | 20 |
| Street | 8,192 px | 6,144 px | 85.6 s | 37 |
| Gardens | 2,048 px | 3,072 px | 42.2 s | 20 |

The street still takes about twice as long on the scripted route.
These times include waits for platforms and exclude exploration, naps,
retries and bonus rooms. A human playthrough may give different results.
Each world has one basket near the midpoint and a 6:30 clock.

## Crossing the water

| Forest | Courtyards |
|---|---|
| ![Ami crosses a pond on a flowering lily](img/stage4e5-lily.png) | ![Ami rides a hanging wooden platform](img/stage4e5-yard-rail.png) |

The first lily introduces the moving landing. The second crosses a wider
pond after the basket. Both ponds and the flooded courtyard have clear
banks with no continuous route overhead. Jump as the platform comes
near, release the stick and jump off towards the far bank. A missed jump
into the water returns Ami to dry ground and costs one heart unless hit
protection is active. The banks give her room to wait for another pass.

A full trip out and back takes 3.2 seconds. With the tested approach
positions, the first pond allows 1.0 seconds to board, the second 0.9,
the rail 1.0 and the street cradle 0.7. The courtyard wall shaft can be
climbed from the bottom after missing the high approach. Hold right and
tap jump at each wall. The test covers 18 intervals from 14 to 31 ticks.

## Through the shopping street

| Bookshop | Market |
|---|---|
| ![The striped work cradle clears the scaffold](img/stage4e5-cradle.png) | ![Separate ice cream and tea awnings frame a doorway](img/stage4e5-market.png) |

The cradle carries Ami over the scaffold and onto the route to the next
alley. A short canopy catches an early jump and lets her climb back to the
sill. On the far side, down and the paw button drop through a ledge.
The market has individual shop awnings, clear entrances and supports
aligned with the masonry. Flowered trellises support the fixed landings.

## Back to the gardens

![Ami on the garden swing](img/stage4e5-garden-swing.png)

The longer sections add a brook with branches and a vine, drying racks
over a courtyard wall and rose beds with trellises in the gardens.
Patrols stay clear of the waiting areas. During the tested route the
full eight-pixel landing strip was in view before each of 93 descents.

## PAL movement

The camera and Ami now start each interpolation step before the platform
carries her. Walking and collision still start after transport. Horizontal
platforms draw 80 poses each way, using a tile dictionary per ride. The
garden swing keeps its 64-pose arc and selects the pose closest to the
displayed time. The 40 Hz simulation and 50 Hz input rate are unchanged.

With the joystick centred, Ami's screen X stayed fixed for all 160 PAL
frames on each ride. The displayed support differed from her position by
at most one horizontal pixel on the four straight paths. The swing was
within two pixels horizontally and one vertically. Physical MEGA65
testing is still needed to judge the scrolling in motion.

## Verification

- The assembled game completed all four worlds from the chair to the
  homecoming with 8,170 points, three lives and nine hearts. The route
  and its branches reached all 51 items outside the street. A separate
  run collected all 35 playable street items in one life.
- Tested both directions on the four straight rides, turns, missed jumps,
  bank recovery, the swing, checkpoint retries, enemies, camera, facade
  geometry and the scaffold. The current wall test passed at three tempos.
  The historical `verify_wall_timing.py` comparison against Stage 3a
  stops at its original map equality check. The redesigned maps differ.
- Xemu booted the release disk. Separate joystick runs covered the five
  types of scene shown here, the forest den, the street basket, all three
  world transitions, the garden gate, homecoming and restart.
- Cold load expanded 437,933 bytes to 2,129,380 across 38 members. Both
  header checks rejected 153 malformed inputs. The disk contains
  CATWALK, CORE and LEVEL1. See the [checksums](../releases/stage4e5/SHA256SUMS).

Build with `python tools/build.py` from the repository root. From
`build/`, run `python ../tools/verify_trails.py`, `verify_route.py`,
`verify_pickups.py`, `verify_floats.py`, `verify_swing.py`,
`verify_facades.py`, `verify_wall.py`, `verify_storage.py` and
`python ../tools/verify.py --quick --cradle`.
