# Catwalk65 · Stage 2b test build

Mount CATWALK65.D81 in drive 8 on a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`. Keep the four SEQ files with the PRG.
Use joystick port 2, fire 1 to start or swat and up or fire 2 to jump.
Find the heart door in section 8.

Build from the repository root with `python3 tools/build.py` using
KickAssembler 65CE02 5.25, Java and Python with Pillow. See the
[checks and test instructions](../../docs/stage2b.md) for py65 tests
and SHA-256 verification. Xemu and hardware confirmation are pending.
