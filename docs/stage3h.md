# Stage 3h - The gold star

**Stable.** On 2026-12-19 the owner confirmed
[build ba62436](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/ba6243693577ef5acafe811e5af2a12a4b6b4320)
on a physical MEGA65. Stage 3h is the new baseline.

[Disk](../releases/stage3h/CATWALK65.D81) · [Checksums](../releases/stage3h/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

The gold star marks Ami's score. The top row still shows lives, hearts,
all three item counts, the active checkpoint and the current street.
The shorter street label `STR` makes room for four digits.

![Three jumps above the bakery take the score from 0000 to 0350](img/stage3h.gif)

This replay uses 235 PAL frames of joystick input with the assembled
game in the CPU and display model. The first street is a quick way
to try all three point values.

| First street route | Points | Running total |
|---|---:|---:|
| Start with nine lives | 0 | 0000 |
| First awning, paw biscuit | 50 | 0050 |
| Second awning, fish | 100 | 0150 |
| Third ledge, ball of yarn | 200 | 0350 |

A biscuit counts even when all three hearts are full. Each item pays
once per game. Returning to a street or a saved basket preserves the
collection. With all eight sets the score reaches **2,800**. You can
also get home with zero points. The values are provisional for Stage 3i.

## Xemu screenshots

| All three items in street 1 | Back at the street 2 basket |
|---|---|
| ![Ami on the third ledge with 0350 points](img/stage3h-collect.png) | ![Eight lives, three hearts, 0350 points and the checkpoint moon](img/stage3h-nap-collect.png) |

| At the heart door | After the last life |
|---|---|
| ![ZU HAUSE with 0350 points](img/stage3h-score-finish.png) | ![OH NEIN with 0050 points](img/stage3h-loss.png) |

The [retry prompt](img/stage3h-retry.png) shows the lives left and
the points Ami keeps. Both endings wait for a fresh press of fire 1.

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 3H - ATTIC OK`
   and `DMA AND CHECKSUMS OK`. Use joystick port 2. Leave fire 2 released
   and start with fire 1. Check for nine lives, three hearts and 0000.
2. Run right and jump with fire 2 onto the first three ledges. Look
   for 0050, 0150 and 0350. Check that the corresponding counter rises
   each time. Jump back down and revisit a ledge. The points should
   stay the same. Watch the top pixel row during the climb and fall.
3. Save a basket by holding down for 0.8 seconds. Check the crescent
   next to `STR`. Lose a life in a puddle. Check the points at
   `WEITER MIT FEUER` and after returning with fire 1. The crescent
   and points should remain. Check the score across a street boundary.
4. Reach the heart door or lose the last life. Read the final score,
   release fire 1, then press it to restart. All three counters and the
   score should return to zero. Press X to return to BASIC and check
   that a fresh `RUN` starts with a clean score.

## Verification

- Independent builds reproduced the 9,208-byte PRG and 819,200-byte D81.
  The thirteen SEQs occupy 91,728 packed bytes, 53 more than Stage 3g1.
  The disk still uses 405 blocks, leaving 2,755 free.
- The assembled formatter passed all 729 combinations of fish,
  biscuits and yarn in each of four message rows. The CPU tests
  reached home with all 24 items and again with no items.
- The loader rejected all 60 simulated failures. Outside the HUD
  header and one font glyph, all unpacked assets match Stage 3g1.
  The street, actor poses, pickups, collision data and checkpoint
  locations are unchanged.
- The PAL replay checked the four score digits at all eight vertical
  offsets in play, retry and both endings. Movement still matches
  Stage 3a across 18,000 PAL frames of wall jumps and landings.
- All 43 Windows Xemu scenarios passed. The two new routes finished
  at home with 0350 and after the last life with 0050. All six exits
  with X returned to BASIC and accepted `PRINT 12345`. The peak observed
  raster span was 31 logical lines modulo one PAL frame.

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
python3 ../tools/verify_naps.py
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
sha256sum -c ../releases/stage3h/SHA256SUMS
```

For just the scoring replay run `python3 ../tools/verify.py --score-preview`
from the build directory. For Windows Xemu follow the
[isolated SD procedure](stage2a.md#windows-xemu). Try `--collect`,
`--retry`, `--nap-collect`, `--score-finish`, `--loss` and `--restart`
in separate runs with `--wait 20`.
