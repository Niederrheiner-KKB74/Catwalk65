# Catwalk65 — Stage 2e test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the PRG with the four
SEQ files on the disk. Use joystick port 2. Fire 1 starts, swats or
restarts. Left/right moves. Up or fire 2 jumps.

The cache streams graphics from Attic RAM while the camera moves.
Turn back several times between the first two streets and jump off the
roof. Check both edges for glitches or pauses. After reaching the heart
door in 8/8, restart with fire 1 and check the first street again.

Use Java, Python 3.10 or later, Pillow and KickAssembler 65CE02 5.25.
Set `KICKASS_JAR` or place the pinned jar in `tools/bin`. Run
`python3 tools/build.py` from the repository root. Check both files in
`build` against [SHA256SUMS](SHA256SUMS). See the [full checklist and
py65 tests](../../docs/stage2e.md). Xemu passed. Physical MEGA65
confirmation is pending.
