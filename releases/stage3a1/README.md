# Catwalk65 — Stage 3a1 test build

Mount [CATWALK65.D81](CATWALK65.D81) as drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The disk includes the
matching PRG and ten packed SEQ files. AMIWALL contains the new poses.
Watch for `CATWALK65 3A1 - ATTIC OK` and `DMA AND CHECKSUMS OK`.

Use joystick port 2. Start with fire 1, leaving fire 2 released.
Jump left from the first red bakery awning towards the paw prints.
Release fire 2, hold left and watch Ami slide. Press fire 2 again
to spring away. Up also jumps. Fire 1 swats and X returns to BASIC.

[Hardware checklist and replays](../../docs/stage3a1.md) · [SHA256SUMS](SHA256SUMS)

To reproduce, use Python 3.10 or later with Pillow, Java and
KickAssembler 65CE02 5.25. Set `KICKASS_JAR` or put the pinned jar
in `tools/bin`. Run `python3 tools/build.py` from the repository root.
Compare the two files in `build` with SHA256SUMS. CPU tests also
require py65.

Physical MEGA65 confirmation is pending.
