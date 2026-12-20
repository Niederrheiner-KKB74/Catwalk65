# Catwalk65 Stage 4a test build

Mount CATWALK65.D81 on drive 8 of a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`. Keep the disk mounted. The PRG
needs the three SEQ files. Select 1 or 2 at the title, then press
fire 1 on joystick port 2. X returns to BASIC.

To rebuild from the repository root, set KICKASS_JAR to the pinned
KickAssembler 65CE02 5.25 jar and run `python3 tools/build.py` with
Python 3.10+ and Pillow. Compare both outputs in build/ with SHA256SUMS.
See the [hardware checklist and test instructions](../../docs/stage4a.md).
