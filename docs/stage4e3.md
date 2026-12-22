# Stage 4e3 – Across the garden pool

[CW65-4E3.D81](../releases/stage4e3/CW65-4E3.D81) · [Hardware checklist](../releases/stage4e3/README.md) · [Memory map](memory_map.md)

Confirmed on a physical MEGA65 at `1cbf499117ffef0de54212d294678f5fe422e731`.

## The swing

![Ami riding the seat midway across the garden pool](img/stage4e3-garden-swing.png)

Wait close to the left edge. Jump right as the seat approaches, then
release the stick to ride. Jump right again near the far end of the arc.
The deck on the far side is low enough to see the landing below it.
Missing the seat returns Ami to the left bank and costs one heart
unless she already has temporary protection.

The seat is 48 pixels wide. Its centre travels from X=760 to X=920
over the pool at X=728–951. One cycle takes 128 simulation ticks,
or 3.2 seconds. A single set of samples drives both the drawn seat and
the landing test. Ami can wait for another swing or drop through the
seat with down and fire 1. The simulation pauses during a room visit.

## Two ways to open a path

| Forest | Garden |
|---|---|
| ![Web in the fork of the branch](img/stage4e3-forest-web.png) | ![Tied rose trellis](img/stage4e3-garden-cord.png) |

Swat the thread by the fork to release the branch. In the garden,
climb to the red bow on the trellis and swat it. Both paths lower in
ten steps and remain open. The courtyards keep their folding walkway.

## Hunters and hidden biscuits

| World | Two encounters | Three objects to swat |
|---|---|---|
| Forest | Red fox | Chestnuts |
| Courtyards | Watchdog | Flowerpots |
| Gardens | Stone marten | Apples |

A hunter replaces a ground patrol in each of two sections per world.
The warning, charge, quiet approach and recovery follow the street dog's
rules. The fox and marten each have 24 poses.

A successful strike earns ten points. Watch the object tumble to the
ledge below. Two of the three objects in each world have a gold glint
and reveal a biscuit on impact. The third leaves only fragments.
Objects stay broken after a detour or a lost life.

## The orangery

The stationary room page retains all of its original scenery. Each
animated fish is drawn over its own background on the display page.
Taking it exposes the glass, wood or baseboard on the next frame.

| On entry | After collecting all three fish |
|---|---|
| ![Three fish in the orangery](img/stage4e3-garden-den.png) | ![The same shelves after collection](img/stage4e3-garden-clear.png) |

## Verification

Run the scripts from `build/` after running `python tools/build.py` from
the repository root.

- `verify_trails.py` takes the intro through all four worlds, the
  homecoming and a fresh title using simulated joystick input. It
  finishes with 8,910 points, three lives and nine hearts. The visible
  landing test covers 90 descents.
- `verify_swing.py` checks the DMA output of all 64 poses, both edges,
  a complete ride, moving landings, dropping, misses and recovery.
- `verify_hunters.py` checks both directions, 24 poses per species,
  warning, contact, swats, recovery and the release of each route.
- `verify_fruit.py` checks all nine falls, 99 poses, vertical drops,
  hidden rewards, debris and persistence. `verify_hideouts.py` checks
  the clean and displayed pages, collection, exit and re-entry.
- `verify_trail_actions.py`, `verify_route.py`, `verify_pace.py`,
  `verify_dodge.py`, `verify_mobility.py`, `verify_enemies.py` and
  `verify_exit.py` cover existing controls, enemies and BASIC return.
- `verify_storage.py` checks the disk and Attic layout. The CPU loader
  test read 383,745 bytes from CORE and LEVEL1. The header test rejected
  153 malformed variants. Separate checks covered missing Attic RAM,
  disk and checksum errors, and damaged TRICKS and SWING data.

The screenshots above are separate PAL Xemu runs with the release
disk. Use `--garden-swing`, `--forest-web`, `--garden-cord`, `--garden-den`
and `--garden-clear` with `tools/xemu_smoke.py`. The continuous four-world
test runs the assembled game on an emulated CPU with simulated DMA.
