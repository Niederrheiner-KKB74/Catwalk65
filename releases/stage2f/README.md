# Catwalk65 – Stage 2f test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and then `RUN`. Use the complete
disk. The PRG expects L1GFX, L1MAP, ACTORS and AMIRRB from this build.

Use joystick port 2. Fire 1 starts, swats or restarts. Left/right moves.
Up or fire 2 jumps. Press **X** and release to return to BASIC. Enter
`RUN` to play again with the same disk mounted.

Check Ami's blue eyes and brown muzzle, her paws on the ground, the
ears at the highest jump and the street to her right. Try X during
play and at the title. See the [full checklist](../../docs/stage2f.md).

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with [SHA256SUMS](SHA256SUMS).
Physical MEGA65 confirmation is pending.
