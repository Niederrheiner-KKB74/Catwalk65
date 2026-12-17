# Catwalk65 — Stage 2c test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The PRG requires the four
SEQ files on the disk. Use joystick port 2. Fire 1 starts, swats or
restarts. Left/right moves. Up or fire 2 jumps.

Walk right into the next section and then turn back. Check that the
status line stays fixed while the street scrolls. Reach the heart door
at pavement height in section 8 to win.

Build from the repository root with Java, Python 3, Pillow and
KickAssembler 65CE02 5.25. Set `KICKASS_JAR` or put the pinned jar in
`tools/bin`, then run `python3 tools/build.py`. Check both files in
`build` against [SHA256SUMS](SHA256SUMS). See the [full checklist and
py65 tests](../../docs/stage2c.md). Xemu passed. Physical MEGA65
confirmation is pending.
