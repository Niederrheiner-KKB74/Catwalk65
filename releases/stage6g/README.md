# Catwalk65 – Stage 6g PAL hardware test

[CW65-6G.D81](CW65-6G.D81) | [Test route](../../docs/stage6g.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 on a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`. Use a joystick in port 2.

Press **4** at the armchair to hear *Sommerwind* in the gardens.
The melody changes instruments at 30.72 and 61.44 seconds. The
first loop lasts 76.8 seconds. **S** pauses and resumes the music,
**M** returns to the title and **X** exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to the
absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root. Compare the PRG and D81 in `build/` with
[SHA256SUMS](SHA256SUMS). The PRG needs CORE and LEVEL1 from this disk.
