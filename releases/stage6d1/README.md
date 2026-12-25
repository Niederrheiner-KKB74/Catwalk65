# Catwalk65 - Stage 6d1 PAL hardware test

[CW65-6D1.D81](CW65-6D1.D81) | [Listen through the loop](../../docs/audio/Catwalk65-6D1-Gruene-Welle.mp3) | [Test route](../../docs/stage6d1.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 on a PAL MEGA65 with Attic RAM.
Look for **CATWALK65 6D1**, ID **D1**. Enter `LOAD "CATWALK",8` and
`RUN`. Use a joystick in port 2.

Press **3** at the armchair. Listen for the ending of *Grüne Welle*
and the next downbeat at 32 seconds. **B** switches to the 6c sound
with the old high run. **B** again returns to the revised mix.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to the
absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The PRG needs CORE and LEVEL1 from this disk.
