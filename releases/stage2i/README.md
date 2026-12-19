# Catwalk65 - Stage 2i test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The loader needs all
nine matching SEQ files on the disk. They are L1GFX, L1GFX2, L1GFX3,
L1MAP, L1LOW, ACTORS, AMIRRB, L1COL and L1BACK.

Use joystick port 2. Fire 1 starts, swats or restarts. Fire 2 or up
jumps. **X** returns to BASIC. Release X before entering `RUN` again.

Climb the bakery by jumping right three times, then turning left.
Try a long fall from the far right of the second roof. The heart door
is at street level in street 8. See the [replay and hardware checklist](../../docs/stage2i.md).

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with [SHA256SUMS](SHA256SUMS).
The CPU tests also require py65.

All 19 Xemu checks passed. Physical MEGA65 confirmation is pending.
