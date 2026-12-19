# Stage 3e1 — Transparent collectibles

**Stable.** On 2026-12-19 the owner confirmed
[build 3970424](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/3970424d0a7f9859922efd485b20e7dff4a9cf4e)
in Xemu and on a physical MEGA65. The background around the
collectibles is transparent as intended. The owner also noticed
a gap between the platforms and the fish and balls of yarn.

[Disk](../releases/stage3e1/CATWALK65.D81) · [Checksums](../releases/stage3e1/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

The biscuit, fish and yarn now follow their silhouettes. Each pickup
uses the street pixels at its position, including the openings through
which the sky shows. The dark insets behind the fish are gone from
all eight streets. Positions, hit areas, sounds and counters are the
same as in Stage 3e.

## Xemu comparison

These are unedited PAL screenshots. Look at the bakery window in the
first pair, then at the blue yarn to the right of the trellis.

| Stage 3e | Stage 3e1 |
|---|---|
| ![Dark rectangles around biscuit and fish](img/stage3e1-before-bakery.png) | ![Bakery and sign visible around the shapes](img/stage3e1-after-bakery.png) |
| ![Dark box around the yarn](img/stage3e1-before-sky.png) | ![Sky visible around the ball and loose thread](img/stage3e1-after-sky.png) |

[Watch the three jumps](img/stage3e1.gif). The replay uses the assembled
program, a CPU and display model and 235 PAL frames of joystick input.

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 3E1 - ATTIC OK`
   and `DMA AND CHECKSUMS OK`. Leave fire 2 released and start with
   fire 1 on joystick port 2.
2. Check the window around the biscuit and the sign around the fish.
   The fish should retain its dark eye. Jump right twice using fire 2.
   No dark patch should remain where either item was collected.
3. Before collecting the yarn, move on the second awning or climb
   the trellis. Check the sky around the loose thread while scrolling.
   Watch for a steady top HUD row and pick up the yarn. Each counter
   should show 1/8.
4. Drop back to the pavement and turn around. The empty shop front
   should look continuous. Try a later street, restart to restore all
   items, then press X to return to BASIC.

## Verification

- A clean build reproduced the 9,208-byte PRG and the whole disk.
  The thirteen SEQs occupy 90,103 packed bytes. LOOT takes 1,870 bytes.
  Disk use rose from 395 to 398 blocks, leaving 2,762 free.
- The pixel check verified all 2,064 masked pixels in all 24 locations,
  including 684 that reveal the parallax layer. Restoring the eight
  old fish insets in a test copy reproduced every street cell in
  Stage 3e. The game tests reached home with three hearts both with
  all 24 items and with none.
- All 30 Windows Xemu tests passed in PAL mode. The 26 comparable
  in-game HUDs match Stage 3e. The highest measured span was 31
  logical PAL lines. All four exits reached BASIC. Both wall routes
  still match Stage 3a across 18,000 PAL samples.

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
sha256sum -c ../releases/stage3e1/SHA256SUMS
```

For just the bakery replay, run `python3 ../tools/verify.py --pickup-preview`
from the build directory. For Windows Xemu follow the
[isolated SD procedure](stage2a.md#windows-xemu) and try
`--restart --wait 20`, `--trellis-top --wait 20` and `--collect --wait 20`
in separate runs. Increase the wait if loading takes longer.
The collection test checks the three street 1 flags, the remaining 21 flags,
the HUD, visible tiles and resident graphics.
