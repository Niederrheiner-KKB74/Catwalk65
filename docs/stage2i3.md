# Stage 2i3 - Keep the first HUD line steady during vertical scrolling

**Stable.** On 2026-12-19 the owner confirmed
[build 4351a82](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/4351a82f25b9b3adb7a7cf33d88178c13c4a5306)
in Xemu and on a physical MEGA65. The top line of the HUD no longer
flickers during vertical scrolling. In [Stage 2i2](stage2i2.md) that
line sometimes turned black when the camera moved.

Both binaries match the SHA-256 manifest. The release directory
retains its original test notes.

[Disk](../releases/stage2i3/CATWALK65.D81) | [Checksums](../releases/stage2i3/SHA256SUMS) | [Timing model](design.md) | [Registers](memory_map.md)

## Physical MEGA65 checklist

1. Mount the Stage 2i3 disk in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 2I3 - ATTIC OK`.
   Use port 2 and start with fire 1 while leaving fire 2 released.
2. Watch the tops of the letters and digits as Ami jumps up the bakery
   awnings. Pause between jumps, then reverse direction. The first
   pixel row should stay as steady as the one below it.
3. In street 3, climb above the café. From the pavement, jump right
   to the first awning, right to the fish, twice left, three times
   right and three times left. Repeat the last leftward jumps and
   watch for either a black line or an awning colour along the top.
4. Drop from the roof to the pavement. Check both edges of the screen
   and the join between the HUD and the moving street. Check that
   fire 2 jumps on press and X returns to BASIC.

![In street 3, jump left from this awning towards the birds](img/stage2i2-awning.png)

The screenshot from Stage 2i2 shows the test location. If the flicker
returns, note whether it changes when the camera stops on a
ledge and whether the same thing happens on the way down.

## What changed

The visible area still runs from physical raster 88 through 487.
The character generator starts one physical raster earlier. The
VIC-IV now explicitly updates the double buffer on every raster.
The [Stage 2i2 font guard](stage2i2.md#diagnosis) remains in place.
Three bytes on the disk changed, including the loader version.
All nine SEQ files are identical to Stage 2i2.

## Verification

- **Timing model.** Using both assembled programs at the same street 3
  test position, the model reproduced a blank first line in Stage 2i2
  at fine offsets 1 through 7. The second line contained 71 foreground
  pixels. In Stage 2i3 both lines contained the same 71 foreground
  pixels at all eight offsets. The owner confirmed the visible result.
- **Regression tests.** The clean build reproduced the PRG and disk.
  The CPU test checked all 400 physical rasters at each offset for
  the title, game, win and loss screens. The 1,127-frame climb passed
  with the awning next to the font on 119 shifted frames. The loader,
  camera, collision, parallax, fire 2 and BASIC return tests passed.
  The 850-frame first climb matched the Stage 2i preview byte for
  byte. The full-height fall and restart with reused RAM passed.
- **Xemu.** All eight Win64 PAL runs passed with `--wait 65` on
  the release disk. The title, `--climb`, `--summit`, `--vertical`,
  `--fall`, `--awning`, `--finish` and `--rerun` screenshots matched
  the Stage 2i2 HUD pixel for pixel in the 639 by 16 visible crop.
  Xemu copies odd rasters in this mode. This comparison checks
  compatibility and cannot rule out flicker on the physical machine.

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
sha256sum -c ../releases/stage2i3/SHA256SUMS
```

For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu)
with the current `tools/xemu_smoke.py`. Append `--awning --wait 65`
for the climb in street 3. The test stops on the return to the left
and checks that the awning is in the last cache slot. The emulator
uses timed keypad input, so it can miss a jump on a busy host.
