# Stage 3e2 — Fish and yarn on the ledge

**Stable.** On 2026-12-19 the owner confirmed
[build 121021b](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/121021b869df13a0ecae186de45e3261015e18d0)
in Xemu and on a physical MEGA65. The fish and balls of yarn rest
on the awnings and balconies as intended.

[Disk](../releases/stage3e2/CATWALK65.D81) · [Checksums](../releases/stage3e2/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

The fish now rest on the second awning. The blue balls and their loose
threads touch the awnings and balconies. In street 1 the ball moved
24 pixels to the right on the same awning to keep it clear of the HUD
at the start. All other horizontal positions are unchanged. The biscuits
and the three HUD symbols match the approved build.

## Xemu comparison

Look at the gold fish to the left of the trellis and the blue yarn
by the lamp. Both screenshots show Ami partway up the first trellis.

| Stage 3e1 | Stage 3e2 |
|---|---|
| ![Gaps below the fish and yarn](img/stage3e2-before.png) | ![Fish and wool resting on the two awnings](img/stage3e2-after.png) |

[Watch the three jumps](img/stage3e2.gif). This separate replay uses
the assembled game, a CPU and display model and 235 PAL frames of
joystick input.

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 3E2 - ATTIC OK`
   and `DMA AND CHECKSUMS OK`. Leave fire 2 released and start with
   fire 1 on joystick port 2.
2. Check the fish on the second awning. Its tail and fin should touch
   the cream edge. The first ball should be out of view at the start.
3. Approach the trellis from street level and climb until the ball
   comes into view. Check the thread and the bottom of the ball
   while the camera moves. Look for an uninterrupted background
   around the outlines and a steady top HUD row.
4. Collect all three items. The counters should each show 1/8.
   Check the yarn on the fourth ledge of street 2, where it rests
   on a brass balcony edge. Press X to return to BASIC.

## Verification

- A clean build reproduced the 9,208-byte PRG and the whole disk.
  The thirteen SEQs occupy 90,158 packed bytes. LOOT takes 1,925
  bytes, up by 55. The disk still uses 398 blocks with 2,762 free.
- The PRG differs from Stage 3e1 in 22 bytes, all in the banner,
  pickup coordinates and LOOT descriptor. All twelve other unpacked
  streams are identical to the approved version.
- The pixel check verified contact with the ledge for all eight fish
  and all eight balls, including their loose threads. It also checked
  2,064 masked pixels across all 24 items. Both continuous joystick
  routes reached home with three hearts, once with all items and
  once with none.
- All 30 Windows Xemu tests passed in PAL mode. All 26 comparable
  in-game HUDs match Stage 3e1 pixel for pixel. The peak measured
  span was 31 logical PAL lines. All four exits reached BASIC, and
  restart and `RUN` both passed.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` to its absolute
path for both builds. Use a fresh checkout with the Stage 3a tag.

```sh
python3 tools/build.py
git archive --format=zip -o build/ref3a.zip stage3a-stable
python3 -m zipfile -e build/ref3a.zip build/ref3a
(cd build/ref3a && python3 tools/build.py)
cd build
python3 ../tools/verify_pickups.py
python3 ../tools/verify_enemies.py
python3 ../tools/verify_sneak.py
python3 ../tools/verify_climb.py
python3 ../tools/verify_wall_timing.py ref3a/build
python3 ../tools/verify_wall.py
python3 ../tools/verify_collision.py
python3 ../tools/verify_camera.py
python3 ../tools/verify_parallax.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify.py --perf
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage3e2/SHA256SUMS
```

For just the bakery replay, run `python3 ../tools/verify.py --pickup-preview`
from the build directory. For Windows Xemu follow the
[isolated SD procedure](stage2a.md#windows-xemu) and try
`--restart --wait 20`, `--trellis-top --wait 20` and `--collect --wait 20`
in separate runs. Increase the wait if loading takes longer.
