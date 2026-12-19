# Catwalk65 — Stage 3j test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Use `LOAD "CATWALK",8` and `RUN`. The loader displays
`CATWALK65 3J - ATTIC OK`, reads CORE and LEVEL1, and finishes with
`DMA AND CHECKSUMS OK`. These two SEQ files must match the PRG.

Use joystick port 2. Start with fire 1 while leaving fire 2 released.
Fire 2 jumps. Fire 1 swats, retries or starts a new game. X returns to
BASIC. Hold down in the basket in front of EIS for 0.8 seconds to save.

Ami has three lives, nine hearts and five minutes. Fish award 100,
yarn 200 and paw biscuits 300 points. Each biscuit restores one missing
heart. Swatting a rat removes it. Dogs and crows show stars for three
seconds and return home. Each new stun earns 50 points.

[Hardware checklist and screenshots](../../docs/stage3j.md) · [SHA256SUMS](SHA256SUMS)

To reproduce the PRG and D81, install Python 3.10 or later with Pillow,
Java and KickAssembler 65CE02 5.25. Set `KICKASS_JAR` to the jar's
absolute path or place it in `tools/bin`. From the repository root run
`python3 tools/build.py`. Compare the files in `build` with SHA256SUMS.
CPU tests also require py65.

Physical MEGA65 confirmation is pending for Stage 3j.
