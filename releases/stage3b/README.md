# Catwalk65 – Stage 3b test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3B - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the
complete disk. The PRG requires all ten matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Walk right past the first rat and stop at the flowers by the bakery
door. Push straight up to climb. Let go to hold on, push down to
descend or move sideways to leave the trellis. Fire 2 jumps, fire 1
swats and X returns to BASIC.

[Hardware checklist and replay](../../docs/stage3b.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, install Python 3.10 or later with
Pillow, Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to
the jar's absolute path or place it in `tools/bin`. From the
repository root run `python3 tools/build.py`. Compare the files
in `build` with SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
