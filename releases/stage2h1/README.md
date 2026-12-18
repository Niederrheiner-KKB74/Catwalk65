# Catwalk65 - Stage 2h1 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the matching PRG
and all six SEQ files together. The disk contains L1GFX, L1MAP,
ACTORS, AMIRRB, L1COL and the new L1BACK file.

Use joystick port 2. Fire 1 starts, swats or restarts. Up or fire 2
jumps. **X** returns to BASIC. Release X before entering `RUN` again.

Run past the first opening and reverse. Watch the spires move at half
the speed of the houses while the stars stay in place. Climb the
awnings and jump from the roof to check vertical motion. See the
[replay and hardware checklist](../../docs/stage2h1.md).

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with [SHA256SUMS](SHA256SUMS).
The CPU tests also require py65.

Physical MEGA65 confirmation is pending.
