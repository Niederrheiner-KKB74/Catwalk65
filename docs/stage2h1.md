# Stage 2h1 - Parallax across the rooftops

**Stable.** On 2026-12-19 the owner confirmed
[build af25e7a](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/af25e7a5ca1bdf389d1bffba640085c963982a91)
on a physical MEGA65. All 19 Xemu runs passed. Stage 2h1 adds parallax
and preserves Ami's speed, jumps, poses and collision rules from
[Stage 2h](stage2h.md). The PRG and D81 match the SHA-256 manifest.
The release directory retains its original test notes.

[Disk](../releases/stage2h1/CATWALK65.D81) | [Checksums](../releases/stage2h1/SHA256SUMS) | [Design](design.md) | [Memory](memory_map.md)

![Ami climbs the first roof, jumps to street two and returns as the skyline moves behind the houses](img/stage2h1.gif)

Watch the stars and the gap between the houses. The sun and stars
stay still, the spires move at half speed and the houses follow the
camera one for one, horizontally and vertically. A roof can hide a
star. It comes back in the same spot when the roof moves away.

This 9.5-second replay uses the assembled program in the CPU test.
It shows the first of every two PAL frames and the last frame.

## Physical MEGA65 checklist

1. Mount the complete Stage 2h1 disk as drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check for 2H1 and
   six SEQ files. L1BACK loads after L1COL.
2. Use joystick port 2 and fire 1 to start. Run right until the first
   opening moves, then reverse. Watch a star and the twin spires.
   The spires should move half as far as the nearest chimney. Check
   that the town stops as soon as the camera stops.
3. Jump with fire 2 or up. Climb the first low awning, collect the
   fish and jump from the right edge to the roof awning. Jump high,
   then drop to the pavement. Watch the HUD, the line just underneath
   it and the skyline. Check for trails, flashing gaps and judder.
4. Continue past street 4, then turn back. Look for any jump when
   the town strip repeats. Try the rat above the balcony and the
   green bin in street 3. Check both landings and swats.
5. Check the right edge in street 8 and restart with fire 1 after
   reaching the door. Press **X**, release it and enter `PRINT 12345`
   in BASIC. `RUN` should return to a fresh title screen.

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
python3 ../tools/verify_parallax.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2h1/SHA256SUMS
```

The preview option creates `stage2h1.gif` in the build directory.
For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu)
and the current `tools/xemu_smoke.py`. Run each mode separately.
The tests used Xemu win64 20260129235930, PAL, a local 128 KiB ROM,
keypad input, sound disabled and `--wait 32`.

## Recorded checks

- A clean build reproduced the PRG, disk and preview byte for byte.
  The loader rejected 17 simulated faults, including a missing,
  truncated or corrupt L1BACK and a damaged copy in chip RAM.
- The CPU test compared all 2,493 directory entries to unpacked art,
  swept all 2,241 horizontal positions in both directions and checked
  all 65 vertical positions. The renderer test covered all 64 fine
  offset pairs, all eight directions and all 84 poses.
- The 475-frame roof trip and 350-frame balcony trip passed. A separate
  run collected eight fish and reached the door with three hearts.
  ACTORS, AMIRRB and L1COL match Stage 2h byte for byte.
- Xemu screenshots and RAM dumps were checked against the fixed sky,
  half-speed town, foreground, HUD and Ami strips. A previous test
  build left aerial pixels just below the HUD. The solid sky guards
  clear that band, including during the long fall.

| Xemu modes | Checks |
|---|---|
| Default, `--rerun` | Title on first boot and after BASIC RUN |
| `--play`, `--climb`, `--summit`, `--vertical`, `--fall` | Jump, roof landing, apexes and long fall |
| `--scroll`, `--reverse`, `--turn`, `--settle` | Camera follow, direction changes and stopping |
| `--bin`, `--bin-jump` | Solid side and lid of the bin in street 3 |
| `--finish`, `--restart` | Camera at 2240, door with three hearts and return to street 1 |
| `--exit-title`, `--exit-play`, `--exit-win`, `--exit-loss` | X returns to BASIC and PRINT 12345 works |

The Xemu runs used up to jump. The CPU tests also exercised fire 2.
