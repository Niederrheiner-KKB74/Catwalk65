# Catwalk65 – Stage 3d test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3D - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the
complete disk. The PRG requires all twelve matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Jump the first puddle, then duck under the crow by holding down on
the pavement. In street 2 sneak past the dog in front of the flower
shop by holding diagonally down. Try running instead and then jumping
over the charge. Fire 1 swats, fire 2 jumps and X returns to BASIC.

[Hardware checklist and replay](../../docs/stage3d.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, install Python 3.10 or later with
Pillow, Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to
the jar's absolute path or place it in `tools/bin`. From the
repository root run `python3 tools/build.py`. Compare the files
in `build` with SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
