# Catwalk65 — Stage 2d test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The PRG requires the four
SEQ files on the disk. Use joystick port 2. Fire 1 starts, swats or
restarts. Left/right moves. Up or fire 2 jumps.

Jump onto the low striped awning in street 1 and then onto the one with
the fish. Jump right from there to the roof awning. Try a vertical jump
and a diagonal leap back to street level. Check the HUD and all four
edges as the camera moves. The heart door at street level in 8/8 is the goal.

Build from the repository root with Java, Python 3.10 or later, Pillow
and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` or put the pinned jar
in `tools/bin`, then run `python3 tools/build.py`. Check both files in
`build` against [SHA256SUMS](SHA256SUMS). See the [full checklist and
py65 tests](../../docs/stage2d.md). Xemu passed. Physical MEGA65
confirmation is pending.
