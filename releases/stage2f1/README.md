# Catwalk65 - Stage 2f1 test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and then `RUN`. The PRG requires
L1GFX, L1MAP, ACTORS and AMIRRB from this disk. The new PRG contains
the strip tables for the new AMIRRB.

Use joystick port 2. Fire 1 starts, swats or restarts. Left/right moves.
Up or fire 2 jumps. Press **X** and release to return to BASIC. Enter
`RUN` to play again with the same disk mounted.

Compare Ami's new face, run, jump straight up, jump with a run-up
and walk off an awning. Check the paws and tail through landing.
See the [previews and hardware checklist](../../docs/stage2f1.md).

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with [SHA256SUMS](SHA256SUMS).
The CPU tests also require py65.

Build, disk read-back, CPU and Xemu checks passed. Physical MEGA65
confirmation is pending.
