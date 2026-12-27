# Catwalk65 – Stage 6f PAL hardware test

[CW65-6F.D81](CW65-6F.D81) | [Test route](../../docs/stage6f.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 on a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`. Use a joystick in port 2.

*Fensterlicht* starts at the armchair. Press **2** for *Dachgeflüster*
or **3** for *Ampelsprung*. **M** returns to the title. **S** pauses
and resumes the music. **X** exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to the
absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The PRG needs CORE and LEVEL1 from this disk.
