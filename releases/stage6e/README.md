# Catwalk65 – Stage 6e PAL hardware test

[CW65-6E.D81](CW65-6E.D81) | [Hardware checklist](../../docs/stage6e.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 on a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`. Press **1** for the forest.
*Pfoten im Moos* loops after 96 seconds. **S** pauses and resumes
the music, **M** returns to the armchair and **X** exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to the
absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The PRG needs CORE and LEVEL1 from this disk.
