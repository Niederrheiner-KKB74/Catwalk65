# Stage 2i1 - Jump when fire 2 is pressed

**Stable.** On 2026-12-19 the owner confirmed
[build 9e3abb6](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/9e3abb6743a4a124e427d3211772529b1a4d931b)
in Xemu and on a physical MEGA65. Fire 2 triggers the jump on press.
The clean build, CPU tests and six Xemu runs passed. Both binaries
match the SHA-256 manifest. The release directory retains its original
test notes.

**Display observation.** The owner occasionally saw a single line of
pixels at the top of the screen when jumping to a higher ledge. Its
colour appeared to match a nearby awning.

[Disk](../releases/stage2i1/CATWALK65.D81) | [Checksums](../releases/stage2i1/SHA256SUMS) | [Input design](design.md) | [Memory](memory_map.md)

## Physical MEGA65 checklist

1. Mount the complete Stage 2i1 disk in drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The loader displays
   `CATWALK65 2I1 - ATTIC OK`.
2. Connect the joystick to port 2. **Leave fire 2 released when you
   start with fire 1.** The title screen samples the resting level
   of fire 2. Starting with both buttons down can reverse the input.
   Return to BASIC with X and enter `RUN` to sample it again.
3. Stand still on the pavement and press fire 2. Ami should jump
   immediately. Keep holding it until after she lands. She should
   stay on the ground, including when you release the button.
4. Press fire 2 again for a second jump. Try a short tap while running
   towards the first awning. Check up for jumping, fire 1 for swatting
   and X for returning to BASIC.

## What changed

The owner reported a jump on release with Stage 2i. The old code
assumed that the pressed signal at $D419 was below $40. The new
code learns which side of that threshold means released on the title
screen. The 50 Hz input latch now receives the same press transition
for either signal direction. A restart after a win or loss keeps the
setting. Movement, camera, parallax and level data remain unchanged.

## Verification

- With synthetic POTX readings of $00 at rest and $FF on press, the
  original PRG kept Ami on the ground until release. In Stage 2i1 her
  feet moved from y = 744 to y = 733 on the first jump tick and stayed
  at y = 744 after landing and releasing. The reverse signal direction
  passed as well. These values are test inputs, not joystick measurements.
- The CPU tests covered holding through landing, releasing, pressing
  again, one-frame taps in all five PAL phases and a round restart
  with fire 2 held. A separate input sweep covered all 256 POTX readings
  with all 32 digital joystick combinations and both idle levels.
- The clean rebuild reproduced both release files. All nine SEQ files
  and the 850-frame ascent's preview match Stage 2i byte for byte.
  Loader, exit, camera, terrain, parallax and full-game checks passed.
- Xemu win64 20260129235930 ran the default title test, `--play`,
  `--climb`, `--finish`, `--exit-play` and `--rerun` in PAL mode with
  sound disabled and `--wait 65`. The keypad uses up to jump. These
  checks verify idle fire 2 and normal play. Only the CPU tests drive
  both POTX transitions automatically.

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
sha256sum -c ../releases/stage2i1/SHA256SUMS
```

The preview keeps the Stage 2i filename for comparison. For Windows
Xemu use the [isolated SD procedure](stage2a.md#windows-xemu).
