# Stage 2h - Balconies, bins and a collision map

**Stable.** On 2026-12-18 the owner confirmed [build 4c03436](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/4c03436bf7fd15260076fa415e3182fe93f35746)
in Xemu and on a physical MEGA65. Landings and encounters with rats
worked as intended. The repeat build, disk read-back, CPU checks and
all 19 Xemu runs passed. The PRG and D81 match the SHA-256 manifest.
The release directory retains its original test notes.

[Disk](../releases/stage2h/CATWALK65.D81) | [Checksums](../releases/stage2h/SHA256SUMS) | [Design](design.md) | [Memory](memory_map.md)

## A route through street 3

![Ami jumps the puddle, walks under the rat, turns at the bin and swats on the way up](img/stage2h.gif)

This seven-second replay starts at the entrance to street 3. It shows
every other PAL frame from the assembled game running in the CPU test.
Ami stops at the bin, jumps back to the balcony with a swat, then
walks off the edge and lands on the lid.

Ami can jump up through a balcony or striped awning and land on top
as she comes down. A bin is solid. It stops her from the side and
supports her paws at the edge. A rat overhead cannot hurt Ami on
the pavement. She can hit it as she jumps up to its level.

## Physical MEGA65 checklist

1. Mount the complete Stage 2h disk as drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check the 2H message
   and all five loads. L1COL is the new fifth file.
2. Use joystick port 2. Fire 1 starts and swats. In street 1, watch the
   rat turn at both ends of the iron balcony. Walk under it without
   losing a heart. Jump with fire 2 or up and swat with fire 1. Return
   to the street and check that a defeated rat stays gone.
3. In street 3, approach the green bin from the pavement. If the
   puddle jump puts Ami on the balcony, approach from the other side.
   Against the bin, the walking animation should stop and the camera
   should hold. Jump towards the bin, then release the direction
   above the lid. Walk off in either direction. Repeat in street 6.
4. Climb the striped awnings. Drop from the roof and look for missed
   landings, camera jumps or stray pixels. Check the fish counter and
   the heart lost when Ami lands in a puddle.
5. Reach the door in street 8. Restart with fire 1 and check that
   the rats and fish return. Press **X**, release it and try
   `PRINT 12345` in BASIC. `RUN` should start a fresh game.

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
python3 ../tools/verify_collision.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2h/SHA256SUMS
```

The preview option writes `stage2h.gif` to the build directory.
For Windows Xemu follow the [isolated SD procedure](stage2a.md#windows-xemu)
using the current `tools/xemu_smoke.py`. Run each mode separately.
The recorded runs used Xemu win64 20260129235930, PAL, a local 128 KiB
ROM, keypad input, sound disabled and `--wait 27`.

## Recorded checks

- A clean build reproduced the PRG, disk and preview byte for byte.
  The loader rejected 13 injected faults, including a missing, short
  or damaged L1COL. X and x returned through SYS in all four states.
- The CPU tests checked both corners of all 10,560 terrain squares,
  all 32 one-way spans, both sides of both bins and all eight puddles.
  Synthetic checks covered stacked ledges, a solid ceiling and a
  single-pixel side contact at a 256-pixel boundary.
- The camera route covered 475 PAL frames. The balcony replay covered
  another 350. A complete run reached the door with eight fish and
  three hearts. All 84 poses passed at all eight vertical offsets.
- Outside the four balconies and two bins every background pixel
  matched Stage 2g. The ACTORS and AMIRRB files are unchanged.

| Xemu modes | Observed result |
|---|---|
| Default, `--rerun` | Title with the raised rat on its balcony, including after X and RUN |
| `--play`, `--climb`, `--summit`, `--vertical`, `--fall` | Pavement jump, roof landing, both apexes and long fall |
| `--scroll`, `--reverse`, `--turn`, `--settle` | Tracking in both directions, reversals and short turn without drift |
| `--bin`, `--bin-jump` | Stopped at X = 896, feet at 240. Landed at X = 918, feet at 216 |
| `--finish`, `--restart` | Door reached with three hearts, restart in street 1 |
| `--exit-title`, `--exit-play`, `--exit-win`, `--exit-loss` | BASIC printed 12345 and returned to READY |

Both bin checks intentionally walk through the third puddle and
finish with two hearts. The eight-fish run is a separate CPU test.
The Xemu keypad runs use up for jump. The CPU tests exercise short
fire 2 pulses. Use a real joystick to check fire 2 on this build.
