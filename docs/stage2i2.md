# Stage 2i2 - A clean top edge on upward jumps

**Superseded test build.** The owner saw the first raster alternate
between black and the correct HUD line during vertical movement.
[Stage 2i3](stage2i3.md) tests a change to the raster timing.

[Stage 2i1](stage2i1.md) is the last version confirmed
on a physical MEGA65. The owner reported an intermittent stripe at the
very top of the display when jumping to a higher ledge. Its colour
appeared to match an awning.

[Disk](../releases/stage2i2/CATWALK65.D81) | [Checksums](../releases/stage2i2/SHA256SUMS) | [Design](design.md) | [Memory](memory_map.md)

## Physical MEGA65 checklist

1. Mount the Stage 2i2 D81 as drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. The loader displays
   `CATWALK65 2I2 - ATTIC OK`. Use joystick port 2 and start with
   fire 1 while leaving fire 2 released.
2. Repeat a few jumps above the bakery. Watch the topmost pixel row,
   especially the spaces on either side of the hearts and fish count.
   Check the line immediately below the status bar as well.
3. **Street 3.** Climb above the café. From the pavement, jump right
   to the first awning and right again to the fish. Continue with two
   jumps to the left, three to the right, then three to the left.
   Watch the top edge during the last leftward jumps. Try stopping,
   reversing and repeating the climb.
4. Check that the hearts, fish counter and street number stay legible
   and that the awnings appear normally below the bar. Drop to the
   pavement, check fire 2 on press and return to BASIC with X.

![Ami on the orange awning, about to jump left towards the two birds above the roof in street 3](img/stage2i2-awning.png)

The Xemu screenshot shows the test location. From here, jump left
towards the awning above the two birds.

If a stripe remains, the street number and whether it appears only
in spaces, across letters, or below the bar will help distinguish
the remaining possibilities.

## Diagnosis

The top row of text stays fixed by reading up to seven pixel rows
backwards during vertical scrolling. With Stage 2i1 a space was the
first character in the font. Reading backwards from a space could
therefore reach the final tile in the street cache. Its contents
change with position. On the street 3 climb that tile contains the
edge of an awning.

Stage 2i2 uses a second solid background character for each space.
Every row fetched for the status bar now comes from its own font
area. The game uses the same nine SEQ files and the same memory
addresses as Stage 2i1. No extra graphics transfers are needed.

## Verification

- A clean build reproduced the PRG and D81. The nine SEQ files match
  Stage 2i1 byte for byte. The first roof replay still matches the
  Stage 2i preview. The loader, controls, BASIC return, collision,
  parallax, camera and complete playthrough tests passed.
- The CPU checks covered title, play, win and loss at all eight fine
  vertical offsets. They inspect every row fetched for all 40 columns,
  including the part normally outside the visible area.
- On the same 1,127-frame PAL route, both programs reached the high
  ledge in street 3 with three hearts. In Stage 2i1, 119 frames exposed
  the final awning line to the font fetch. The first was frame 1,009
  at camera (1149,206). All 18 spaces could read the eight pixels at
  $57FF8-$57FFF. In Stage 2i2 that count was zero. This compares
  memory addresses only. The reported flicker occurred even with
  the memory guard in place.
- Eight Xemu runs passed on the release disk. The default title,
  `--climb`, `--summit`, `--vertical`, `--fall`, `--awning`,
  `--finish` and `--rerun` tests used Win64 build 20260129235930,
  PAL, keypad input, sound disabled and `--wait 65`. The first
  awning script jumped at the very edges and sometimes missed a
  ledge. The revised route takes off farther inside each ledge.
- In the paired Xemu runs, both disks reached the same ledge at
  camera Y = 206. The Stage 2i1 memory dump showed awning colour 24
  before 18 spaces. In Stage 2i2 all 40 characters had a solid
  background before them. The screenshots matched on both physical
  scanlines of every HUD row. Xemu did not show the visible stripe
  in either build.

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
sha256sum -c ../releases/stage2i2/SHA256SUMS
```

For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu)
with the current `tools/xemu_smoke.py`. Append `--awning --wait 65`
for the climb in street 3. The test stops on the return to the left
and checks that the awning is in the last cache slot. The emulator
uses timed keypad input, so it can miss a jump on a busy host.
