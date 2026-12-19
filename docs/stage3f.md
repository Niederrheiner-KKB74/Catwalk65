# Stage 3f - Nine lives

**Stable.** On 2026-12-19 the owner confirmed
[build fcb77e6](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/fcb77e69af1b86d2bb73ac898de69efc5cb5b8ae)
in Xemu and on a physical MEGA65. Paw biscuits restore a missing
heart and Ami resumes at the start of the current street after
losing a life.

[Disk](../releases/stage3f/CATWALK65.D81) · [Checksums](../releases/stage3f/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

The number beside Ami's face includes her current life. Each life
starts with three hearts. A rat, a dog, a diving crow or a puddle can
cost one heart. Ami blinks for 2.25 seconds after a hit. During that
time further contacts are harmless. Falling onto dry pavement is safe.

A paw biscuit restores one missing heart. It still counts at full
energy. Fish and yarn remain optional. All three collection totals
survive a lost life.

## Continuing in Xemu

| Waiting for fire in street 1 | Back on the pavement in street 2 |
|---|---|
| ![Eight lives and WEITER MIT FEUER after a hit in the puddle](img/stage3f-retry.png) | ![Eight lives, three hearts and all three totals at 1/8](img/stage3f-respawn.png) |

These are separate runs. In the second one Ami collected all three
items above the bakery before losing a life in the next street.
[Watch one continuous run through the first puddle](img/stage3f.gif).
The replay uses the assembled program with a CPU and display model.

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 3F - ATTIC OK`
   and `DMA AND CHECKSUMS OK`. Use joystick port 2. Leave fire 2 released
   and start with fire 1. Check for nine lives and three hearts.
2. Let the first rat touch Ami. Stop under the paw biscuit in front
   of the bakery and jump straight up. The missing heart should return
   and the biscuit counter should read 1/8. Jump again in the same spot.
   The biscuit should stay gone.
3. Stand in the puddle by the bookshop until the last heart goes.
   Try holding fire 1 through that hit. The scene should stay still at
   `WEITER MIT FEUER` with eight lives remaining. Release fire 1 and
   press it again. Look for three hearts, a brief protective blink
   and the same biscuit total.
4. Repeat in a later street. Ami should resume on the pavement at
   the start of that street, with enemies back at their starting
   positions. Check the HUD during a high jump and a long fall.
5. On the ninth loss, check for `OH NEIN!` and start again. Look for
   nine lives, three hearts and empty collection totals. X should
   also return to BASIC while the continue prompt is visible.

## Verification

- A clean build reproduced the 9,208-byte PRG and the complete D81.
  The thirteen SEQs occupy 90,252 packed bytes, up by 94 bytes.
  Disk usage stays at 398 blocks with 2,762 free. Only ACTORS and
  LOOT changed among the packed streams. The existing masked tiles
  and all three original HUD icons match Stage 3e2 byte for byte.
- The CPU tests cover all eight street starts, all 24 persistent
  pickups, simultaneous damage sources, 90 protected ticks after a
  hit and 64 after a retry. A continuous input replay uses all nine
  lives and tests a held fire button at each prompt.
- A jump into the third street's puddle checks that the camera
  completes the landing before the scene freezes. The HUD test
  exercises all five messages at every vertical pixel offset.
- The full loader test verified 486,016 unpacked bytes and rejected
  all 60 simulated failures. Both X and x work in all five states.
- All 34 PAL scenarios passed in Windows Xemu. The nine-life run
  reached game over through joystick input alone. Exiting from the
  title, play, retry, home and loss screens returned to BASIC and
  accepted `PRINT 12345`. The largest observed raster count was
  31 logical lines.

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
python3 ../tools/verify_lives.py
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
sha256sum -c ../releases/stage3f/SHA256SUMS
```

For just the new replay, run `python3 ../tools/verify.py --life-preview`
from the build directory. For Windows Xemu follow the
[isolated SD procedure](stage2a.md#windows-xemu). Try `--heal`, `--retry`,
`--respawn`, `--exit-retry` and `--exit-loss` in separate runs with
`--wait 20`. Allow at least 90 seconds of play for the last route.
