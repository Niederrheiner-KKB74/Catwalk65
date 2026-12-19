# Stage 3c — Crouching and sneaking

**Stable.** On 2026-12-19 the owner confirmed
[build 7de70fd](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/7de70fdf9b69243f7d23a0d9a0737a064ffa8b2b)
in Xemu and on a physical MEGA65. Crouching, sneaking and the
transitions to running and jumping work as intended.

[Disk](../releases/stage3c/CATWALK65.D81) · [Checksums](../releases/stage3c/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

![Ami stops at the flower stand, ducks underneath, swats and jumps back on top](img/stage3c.gif)

The replay begins on the pavement in street 3. It shows a crop of
the assembled game's output at game speed using a CPU and display
model. After placing Ami near the stand, the test uses port 2 inputs.

## Joystick port 2

| Input | Effect |
|---|---|
| Hold down on the ground | Crouch and lower Ami from 24 to 16 pixels |
| Hold diagonally down | Sneak left or right at 40 pixels per second, half normal speed |
| Release down | Stand as soon as the space above is clear |
| Move sideways under the stand | Stay low while moving towards either exit |
| Fire 1 | Swat, including while crouched or sneaking |
| Fire 2 | Jump when there is room to stand |
| Fresh straight down at a trellis | Descend if there is room below |
| X | Return to BASIC |

On open ground Ami can jump directly from a crouch. A press under
the flower stand is consumed. Release and press again after leaving
the passage. Straight up still grabs a trellis when in range.
Active rats and puddles are dangerous at either speed. Changes to
enemy behaviour belong to [Stage 3d](roadmap.md).

## Physical MEGA65 checklist

1. Mount the complete Stage 3c D81 as drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
   `CATWALK65 3C - ATTIC OK`, eleven names ending with `AMISNEAK`
   and `DMA AND CHECKSUMS OK`. Leave fire 2 released and start
   with fire 1.
2. **At the bakery**, hold down, then add right. Check that the
   paws alternate slowly, the tail stays low and the camera follows
   without shuddering. Reverse direction and try a swat. Release
   down and check the transition to normal speed. Jump from rest
   and while sneaking.
3. **At the trellis**, climb to the balcony, centre the stick and
   press straight down to descend. Repeat with a downward diagonal
   from the balcony. Ami should sneak across it. Check the familiar
   wall slide and jump from the first red awning as well.
4. **In street 3**, pass the puddle and stop at the green flower
   stand below the window. Try walking straight into it, then hold
   diagonally down to enter. Release the stick halfway through.
   Check the ears, feet and tabletop as Ami swats. Press and hold
   fire 2 while moving out. She should stay low until clear and
   stand without jumping. Try both directions.
5. **Jump back on top** with a fresh press. Continue to street 6
   and check that the green bin still requires a jump. Test a
   rat and a puddle while crouching. Neither should become harmless.
6. Press X while crouched. Check the BASIC prompt and try `RUN`
   again. To read the peak raster span before restarting, enter
   `PRINT PEEK(46592)+256*PEEK(46593)`.

## Verification

- The clean rebuild reproduced both binaries. Eleven packed WZ streams
  expand from 86,005 to 466,752 bytes. AMISNEAK uses 3,838 bytes on
  disk. The complete disk takes 377 of 3,160 data blocks, up from 359
  in Stage 3b. The loader verified all files and rejected 54 simulated
  failures.
- [Movement tests](../tools/verify_sneak.py) check each of the 47
  overlapping positions from both sides of the stand, standing and
  jumping at its edges, held fire, one-frame PAL taps, odd positions,
  trellises, landing, swats, rats, puddles and reset. The 210-frame
  PAL replay checks both the passage and the landing on top.
- The 132 earlier poses are unchanged. The pixel test covers all
  168 poses at eight vertical offsets. The foreground changes are
  confined to the planter and the collision map opens exactly six
  squares underneath. All eight trellises and the previous roof
  routes remain usable. The two-wall comparison with Stage 3a
  matched all 18,000 PAL samples.
- All 26 Windows Xemu tests passed in PAL mode. With the joystick
  centred under the stand at X=1472, Y=744, Ami held pose 132.
  Standing movement stopped at X=1448. Jumping onto the planter
  reached Y=720. The emulator recorded 12 logical PAL lines on
  the crouch route, 25 on the passage route and a peak of 29 across
  the suite. All 20 comparable HUDs matched Stage 3b. All four exits
  returned to BASIC and accepted `PRINT 12345`. The raster
  measurements come from Xemu.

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
sha256sum -c ../releases/stage3c/SHA256SUMS
```

To generate only the planter replay use
`python3 ../tools/verify.py --sneak-preview` from the build directory.
For Windows Xemu follow the [isolated SD procedure](stage2a.md#windows-xemu).
Use `--duck --wait 20` at the bakery and `--sneak --wait 20` for the
passage. The existing `--bin` and `--bin-jump` routes still test the
same standing collision and landing in street 3. Increase the wait
if the disk takes longer to load.
