# Stage 2g - A camera that gives Ami room to turn

**Stable.** On 2026-12-18 the owner confirmed [build 603008c](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/603008c43c81b6048b0b0c55526bf8b4bffd6b85)
in Xemu and on a physical MEGA65. The camera and second fire button
worked as intended. Build, disk read-back, CPU and all 17 Xemu checks
passed. The PRG and D81 match the SHA-256 manifest. The release
directory retains its original test notes.

[Disk](../releases/stage2g/CATWALK65.D81) | [Checksums](../releases/stage2g/SHA256SUMS) | [Design](design.md) | [Memory](memory_map.md)

## What to look for

A short turn leaves the street in place. Keep moving and the camera
shifts to show more of the route ahead. The first jump from the
pavement stays within the vertical tracking band. Climbing the awnings
moves the camera up, while the fall from the roof brings the pavement
back into view. The heart and fish counters remain fixed.

![Climb, rooftop jump, street crossing and return on the assembled CPU code](img/stage2g.gif)

The 9.5-second CPU replay shows every other PAL frame. Watch the
background as Ami turns in the second street. For the first 32 pixels
of her return the camera waits. The simulation still runs at 40 Hz.
Ami's position and the camera are interpolated at 50 Hz.

The map remains 2560 x 264 pixels. All four SEQ files are byte-identical
to Stage 2f2. The PRG now handles positions in continuous 16-bit world
pixels. The larger map in the design plan is a future artwork step.

## Physical MEGA65 checklist

1. Mount the matching D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check the 2G loader message
   and four successful loads. Start with fire 1 on joystick port 2.
2. Run right until the street is scrolling steadily. Tap left for
   about a quarter second, then release. Ami should turn while the
   background holds still. Watch a window or lamp for drift.
3. Hold left until the camera follows back. Cross the boundary between
   streets 1 and 2 several times. Watch for sudden jumps, gaps in
   the street, rat fragments or a moving HUD. Check both map ends.
4. Jump from the pavement with up or fire 2. Climb to the fish and
   the high striped awning. Jump straight up and then jump right off
   the roof. Check the ears, paws, landing and lower screen edge.
5. Collect fish, swat rats and check a puddle. Reach the door in
   street 8 and restart with fire 1. Press **X** during play. Check
   that BASIC accepts `PRINT 12345` and `RUN` starts a fresh game.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. From the repository root run

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_camera.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2g/SHA256SUMS
```

The preview option writes `stage2g.gif` into the build directory.
For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu)
with the current `tools/xemu_smoke.py`. Run each mode separately.
The recorded runs used Xemu win64 20260129235930, PAL, a local 128 KiB
ROM, keypad input, sound disabled and `--wait 26`.

## Recorded checks

- Repeated builds produced identical files. The loader caught ten
  injected faults. The exit tests covered X and x in all four states.
- The camera tests checked the exact threshold pixels, direction
  changes, both map ends, tracking speed and vertical lead. Synthetic
  4096 x 768 bounds tested only the coordinate arithmetic.
- The CPU replay matched 380 simulation ticks over 475 PAL frames.
  Other checks covered all eight scroll directions, all 84 poses at
  eight vertical offsets, 64 fine-scroll combinations, all eight
  rooftops and a win with eight fish and three hearts.
- A separate comparison against the Stage 2f2 PRG matched gameplay
  across 11,476 scripted and seeded inputs, including street crossings,
  swats, drops, restarts and the final door.

| Xemu modes | Observed result |
|---|---|
| Default, `--play` | Complete idle pose and street jump with camera at (0, 64) |
| `--scroll`, `--reverse` | Ami's centre at X = 144 moving right and 176 moving left |
| `--settle` | Centre at X = 124 after a short turn, no extra cache refills |
| `--turn` | Four longer reversals, then stationary with centre at X = 144 |
| `--climb`, `--vertical`, `--summit`, `--fall` | Roof reached, both apexes and long descent |
| `--finish`, `--restart` | Door at world X = 2512 with three hearts, then street 1 |
| `--exit-title`, `--exit-play`, `--exit-win`, `--exit-loss` | BASIC printed 12345 and returned to READY |
| `--rerun` | X from play followed by RUN returned to the title with a cold cache |

The stationary checks inspect the five digital joystick bits. Xemu
reported POTX active even when the keypad was released. The separate
CPU tests cover short POTX presses. The owner confirmed that fire 2
triggers a jump on the physical MEGA65.
