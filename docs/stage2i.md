# Stage 2i - From the bakery to the rooftops

**Stable.** On 2026-12-19 the owner confirmed
[build 12c5dc3](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/12c5dc39f737d964e7fcffc01af561f5b799615d)
in Xemu and on a physical MEGA65. Vertical scrolling during long falls
from the rooftops worked smoothly. The clean build, CPU checks and
19 Xemu runs passed. The PRG and disk match their SHA-256 manifest.
The release directory retains its original test notes.

**Known input issue.** The owner also observed that fire 2 triggers
the jump when released. Use joystick up for a jump on press in this
build. The automated Xemu runs used up.

[Disk](../releases/stage2i/CATWALK65.D81) | [Checksums](../releases/stage2i/SHA256SUMS) | [Design](design.md) | [Memory](memory_map.md)

![Ami climbs twelve ledges above the bakery and jumps past the chimney](img/stage2i.gif)

The 17-second replay shows every other PAL frame from the CPU test.
Watch where Ami changes direction after the third jump. She can now
climb three or four storeys without a screen change. Her speed, jump
height and 84 poses carry over from Stage 2h1.

## Physical MEGA65 checklist

1. Mount the complete Stage 2i D81 in drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and then `RUN`. Look for
   `CATWALK65 2I - ATTIC OK`. Allow time for nine SEQ files to load.
   L1BACK comes last. Fire 1 on joystick port 2 starts the game.
2. Run right towards BACKSTUBE. Jump with fire 2 or up just before
   the first low awning. Jump from its right edge to the fish, then
   jump right once more. Turn left on the third awning. Follow the
   zigzag all the way up. Jump straight up beside the first chimney.
   Check the HUD and the thin band just below it for stray pixels.
3. Watch the gaps between houses. The sun and stars should stay
   fixed while the spires move at half the speed of the brickwork.
   Reverse direction on the ground and again high up. Check that the
   skyline and the houses both stop when the camera stops.
4. **Long fall.** In street 2, jump right from the right edge of the
   highest awning. Release right after about three quarters of a
   second to drop into the gap just before street 3. Watch for a
   pause, torn rows or old tiles. Ami's paws should stay visible,
   and landing on dry pavement should cost no heart.
5. Check the balcony rats in streets 1, 3, 5 and 7. Walk underneath
   or jump up and use fire 1. Try both the side and the lid of the
   green bins in streets 3 and 6. Jump over the puddles.
6. Reach the door with the red heart at street level in street 8.
   Fire 1 starts a fresh game. Press **X**, release it and enter
   `PRINT 12345` in BASIC. `RUN` should return to the title.

## The eight streets

![Street views in order from top left, two per row, with the fish counter advancing in each view](img/stage2i-street.png)

These are native 320 x 200 views from the CPU renderer. The route
covers 4,096 x 768 pixels, twelve houses and nine shop windows. Each
street has a fish on the second awning, a puddle and two rats.
Collecting fish is optional. The pavement leads to the same door.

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
sha256sum -c ../releases/stage2i/SHA256SUMS
```

The preview option writes `stage2i.gif` to the build directory.
For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu)
with the current `tools/xemu_smoke.py`. Run each mode separately.
The tests used Xemu win64 20260129235930, PAL, a local 128 KiB ROM,
sound disabled, keypad input and `--wait 65`. Xemu used up to jump.
The CPU tests also exercised fire 2.

## Recorded checks

- A clean build reproduced the PRG, D81 and replay byte for byte.
  The loader checked 375,488 bytes across nine files. It rejected
  all 33 simulated errors using smaller test fixtures.
- The CPU checks decoded all 49,152 map cells, checked both corners
  of every collision square and tested all 96 one-way ledges.
  With patrols disabled the route test climbed each street. A separate
  run with rats reached the heart door with eight fish and three hearts.
- The renderer covered 64 fine-scroll combinations and all 84 poses.
  The parallax sweep checked 2,493 directory entries and all 3,777
  horizontal and 569 vertical camera positions in both directions.
  ACTORS, AMIRRB and L1BACK match Stage 2h1 byte for byte.
- The first ascent matched 680 simulation ticks over 850 PAL frames.
  A separate roof jump reached 32 pixels per tick and needed up to
  164 tile transfers in one frame. A sweep of 944 diagonal tile steps
  peaked at 65 transfers per step. These counts do not measure the
  time available on a physical VIC-IV.

| Xemu modes | Checks |
|---|---|
| Default, `--rerun` | First title and fresh title after BASIC RUN |
| `--play`, `--climb`, `--vertical`, `--summit`, `--fall` | Jump, fish, ascent, two roof apexes and a fast descent |
| `--scroll`, `--reverse`, `--turn`, `--settle` | Camera follow, direction changes and stopping |
| `--bin`, `--bin-jump` | Solid side and lid of the bin in street 3 after one puddle hit |
| `--finish`, `--restart` | Door at x = 4048, three hearts, camera at (3776,568) and return to the start |
| `--exit-title`, `--exit-play`, `--exit-win`, `--exit-loss` | X returns to BASIC and PRINT 12345 works |
