# Stage 3h1 — More room for the engine

[Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage3h1/releases/stage3h1/CATWALK65.D81) · [Checksums](../releases/stage3h1/SHA256SUMS) · [Memory map](memory_map.md)

This test build adopts layout A from the [memory study](stage3h-memory.md).
[Stage 3h](stage3h.md) remains the hardware-confirmed baseline. This disk
isolates the memory change before the checkpoint trial in 3i. All eight
baskets, the graphics, scoring and movement rules remain as in 3h.

| Measure | 3h | 3h1 |
|---|---:|---:|
| Collision map in RAM | 12,288 bytes | 4,144 bytes |
| Distinct rows stored | 48 rows including duplicates | 16 rows plus 48 page numbers |
| Packed L1COL | 396 bytes | 371 bytes |
| PRG including load address | 9,208 bytes | 9,207 bytes |
| Contiguous room for engine growth | 2 bytes before fixed loader | 5,642 bytes before screen |
| D81 data blocks used / free | 405 / 2,755 | 405 / 2,755 |

The 8,144-byte saving includes the space used for the relocated background
page. Another 2,512 bytes remain between the collision index and that
page. The material routine preserves X and the quadrant carry. The loader
finishes all thirteen WZ streams before it installs resident copies.
Twelve streams are byte-identical to 3h. The two-file proposal is for 4a.

## Verification

- A clean build reproduced both release files byte for byte. All thirteen
  data streams match the isolated layout A experiment.
- The CPU tests checked both corners of 49,152 collision cells against
  3h, compared 18,000 PAL frames of wall movement with 3a and exercised
  all eight checkpoints. Loader tests rejected 60 simulated failures.
- Ten isolated Xemu runs covered title, wall, vertical scroll, fall,
  awning, checkpoint, nap with pickups, finish with points, exit during
  play and warm RUN. The checkpoint retry and the finish retained 0350.
- Physical MEGA65 confirmation is pending.

## Hardware checklist

1. Mount the complete D81 on drive 8 of a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Look for
   `CATWALK65 3H1 - ATTIC OK` and `DMA AND CHECKSUMS OK`.
2. Use joystick port 2. Start with fire 1, keeping fire 2 released.
   Jump with fire 2, climb and slide. Check the top HUD row and the sky
   during a long fall and cross a street boundary in both directions.
3. Collect the first three items for 0350. Hold down on a basket until
   Ami sleeps. Lose a life and retry. The basket, points and moon should
   survive. Street 2 still has a basket on this disk.
4. Press X, try `PRINT 1+1` in BASIC and run again. Check for 0000,
   nine lives, three hearts and no active moon.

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
sha256sum -c ../releases/stage3h1/SHA256SUMS
```

For Xemu use the [isolated SD procedure](stage2a.md#windows-xemu).
Test `--checkpoint`, `--nap-collect`, `--score-finish`, `--exit-play`
and `--rerun` in separate runs with `--wait 20`.
