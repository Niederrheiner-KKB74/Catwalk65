# Catwalk65 - Stage 3f test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Look for
`CATWALK65 3F - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use the complete
disk. The PRG requires all thirteen matching packed SEQ files.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
The cat counter shows nine lives. The three hearts show the energy
left in this life. A paw biscuit restores one missing heart.

Walk into the first puddle and stop. Once the last heart goes, release
fire 1 and press it again. Ami returns to the start of the street with
eight lives and three hearts. Items stay collected. Enemies return to
their starting positions. After the last life, fire 1 starts a new game.
Press X to return to BASIC, including while waiting to continue.

[Hardware checklist and replay](../../docs/stage3f.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the two binaries, use Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root
run `python3 tools/build.py`. Compare the files in `build` with
SHA256SUMS. CPU tests also require py65.

Physical MEGA65 confirmation is pending.
