# Stage 3g1 - Plain wicker baskets

**Stable.** On 2026-12-19 the owner confirmed
[build e8f42cd](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/e8f42cdc321601dc4e494f462f27124457e4d43b)
on a physical MEGA65. Stage 3g1 is the new baseline.

[Disk](../releases/stage3g1/CATWALK65.D81) · [Checksums](../releases/stage3g1/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

The moon badge and its dark backing are gone from all eight baskets.
The gold crescent in the HUD still shows when Ami has saved her spot in
the current street. The sleeping animation, timing and restart rules
are unchanged. Stage 3i will revisit the number and spacing of baskets.

## After waking up in Xemu

| Stage 3g | Stage 3g1 |
|---|---|
| ![A gold crescent covers the left rim](img/stage3g1-before.png) | ![The left rim and the shop wall behind it are visible](img/stage3g1-after.png) |

These two screenshots differ only inside the old badge on the left
of the basket. Look next to the street number to see the saved
checkpoint in both versions.

![Ami asleep in the first basket in Xemu](img/stage3g1-nap.png)

[Watch the continuous replay](img/stage3g1.gif). The CPU and display
model runs the assembled program for 689 PAL frames, from the first
jump through the nap, a lost life and the return to the basket.

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Look for `CATWALK65 3G1 - ATTIC OK`
   and `DMA AND CHECKSUMS OK`. Use joystick port 2. Leave fire 2 released
   and start with fire 1.
2. Walk past the bakery trellis. Check the teal cushion and both wicker
   ends against the shop wall. The left edge should be clear, including
   while the camera scrolls. The HUD should have no crescent yet.
3. Stand in the middle and hold straight down for 0.8 seconds. Check
   Ami's breathing and the rising Z. The crescent should appear only
   beside the street number. Listen for the first activation chime.
4. Release the stick. Walk into the puddle and wait for `WEITER MIT FEUER`.
   Press fire 1. Ami should return to the basket with three hearts.
   The HUD crescent should remain until Ami enters an unsaved street.
5. Press X during a nap. Check that BASIC accepts input. Enter `RUN`
   and check that the first basket starts inactive again.

## Verification

- Two builds produced identical 9,208-byte PRGs and 819,200-byte D81s.
  The thirteen SEQs occupy 91,675 packed bytes, 25 more than in Stage 3g.
  Disk use is unchanged at 405 blocks, leaving 2,755 free.
- The pixel test decodes all 49,152 street tiles. All 623 changed pixels
  fall within the eight old badge outlines. The complete font header,
  all 176 Ami poses, collision data and assembled game code match Stage 3g.
- The CPU tests cover all eight checkpoints on one life, interrupted
  holds, repeated naps, both directions, a lost life and the new game
  reset. The loader rejected all 60 simulated failures.
- All 41 scenarios passed in Windows Xemu. The highest observed
  raster count was 31 logical lines. All six exits with X returned
  to BASIC and accepted `PRINT 12345`. The screens after waking
  and after returning to the first two baskets match Stage 3g
  pixel for pixel outside the previous badge. Check sound on hardware.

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
sha256sum -c ../releases/stage3g1/SHA256SUMS
```

For just the new replay, run `python3 ../tools/verify.py --nap-preview`
from the build directory. For Windows Xemu follow the
[isolated SD procedure](stage2a.md#windows-xemu). Try `--short-nap`,
`--nap`, `--wake`, `--nap-retry`, `--checkpoint`, `--nap-collect` and
`--exit-nap` in separate runs with `--wait 20`.
