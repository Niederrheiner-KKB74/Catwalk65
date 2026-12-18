# Catwalk65 - Stage 2h test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the matching PRG
and all five SEQ files together. Stage 2h loads L1GFX, L1MAP, ACTORS,
AMIRRB and the new collision map L1COL.

Use joystick port 2. Fire 1 starts, swats or restarts. Up or fire 2
jumps. **X** returns to BASIC. Release X before entering `RUN` again.

Try the balcony in street 1 and the bins at the ends of streets 3
and 6. See the [replay and hardware checklist](../../docs/stage2h.md).

To rebuild, use Python 3.10 or later with Pillow, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with [SHA256SUMS](SHA256SUMS).
The CPU tests also require py65.

Physical MEGA65 confirmation is pending.
