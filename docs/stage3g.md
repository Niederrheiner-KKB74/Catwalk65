# Stage 3g - A nap before the puddle

**Stable.** On 2026-12-19 the owner confirmed
[build 374a1b0](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/374a1b041aef2c4e5bd8204fdb0e4cca0875277e)
on a physical MEGA65 and approved Ami's sleeping animation.
The owner found the checkpoints too frequent. Stage 3i will revisit
their number and spacing.

[Disk](../releases/stage3g/CATWALK65.D81) · [Checksums](../releases/stage3g/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

Each street has a basket with a gold crescent just before the puddle.
Stand in the middle and hold **down** for 0.8 seconds. When Ami curls
up, a matching crescent appears beside the street number. The first
nap in each street plays a short chime. Releasing the stick wakes Ami.
A nap saves a return point and leaves her current hearts and lives alone.

## Xemu screenshots

| Saving the basket | Returning after losing a life |
|---|---|
| ![Ami asleep with two hearts and a crescent in the HUD](img/stage3g-nap.png) | ![Ami back in the same basket with eight lives and three hearts](img/stage3g-checkpoint.png) |

[See the basket outside the flower shop in street 2](img/stage3g-nap-collect.png).
In this run Ami collected a biscuit, a fish and a ball of yarn in
street 1. The three counters still read 1/8 after her return.

[Watch the continuous replay](img/stage3g.gif) to see the timing.
It uses the assembled program with a CPU and display model. The replay
covers 689 PAL frames from the first jump through the nap, the loss
of a life in the puddle and the restart.

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Look for `CATWALK65 3G - ATTIC OK`
   and `DMA AND CHECKSUMS OK`. Use joystick port 2. Leave fire 2 released
   and start with fire 1.
2. Walk past the bakery trellis to the basket. Tap down briefly and
   sneak across it. Ami should crouch or sneak without saving.
3. Stop in the middle and hold straight down. Look for closed eyes,
   a rising Z and the gold crescent in the HUD. Listen for one chime.
   Try facing the other way and taking another nap. The crescent
   should remain, with no second chime or extra heart.
4. Release the stick, walk into the puddle and wait. At
   `WEITER MIT FEUER`, check the crescent and press fire 1. Ami should
   return to the basket with three hearts, a brief protective blink
   and the same collection totals.
5. Cross into street 2. The crescent should disappear until Ami sleeps
   in that street. Try a loss before saving there. Ami should return
   to the street entrance. Going back to street 1 should restore its
   crescent. A new game clears every basket.
6. Press X during a nap. Check that BASIC accepts input. Enter `RUN`
   and confirm that the first basket is inactive again.

## Verification

- A clean build reproduced the 9,208-byte PRG and the complete D81.
  The thirteen SEQs occupy 91,650 packed bytes, up by 1,398. The
  disk uses 405 blocks, leaving 2,755 free.
- The previous 168 poses, collision map, enemies and pickups match
  Stage 3f. The eight new poses share the existing low-pose DMA
  buffer. The pixel test compares the street outside the eight
  48 by 16 pixel basket areas to the approved disk.
- CPU tests cover all eight checkpoints, both edges of the activation
  area, interrupted holds, the awning above a basket, one-frame PAL
  inputs, all sleeping poses, both new-game paths and the fallback
  to a street entrance. The loader verified 496,320 unpacked bytes
  and rejected all 60 simulated failures.
- One joystick run activated every basket on a single life and
  reached home with all three hearts. A separate PAL replay verified
  the crescent disappearing on entry to street 2, returning on the
  walk back to street 1 and clearing on a warm RUN.
- All 41 scenarios passed in Windows Xemu, including a short hold,
  sleep, waking, a retry, both checkpoint routes and an exit during
  a nap. All six exit tests reached BASIC and accepted `PRINT 12345`.
  The highest observed raster count was 31 logical lines. Xemu ran
  with audio disabled. Check the activation chime on hardware.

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
sha256sum -c ../releases/stage3g/SHA256SUMS
```

For just the new replay, run `python3 ../tools/verify.py --nap-preview`
from the build directory. For Windows Xemu follow the
[isolated SD procedure](stage2a.md#windows-xemu). Try `--short-nap`,
`--nap`, `--wake`, `--nap-retry`, `--checkpoint`, `--nap-collect` and
`--exit-nap` in separate runs with `--wait 20`.
