# Catwalk65 – Stage 5e PAL hardware test

[CW65-5E.D81](CW65-5E.D81) | [Stereo recording](../../docs/audio/Catwalk65-5E.wav) | [Listening guide](../../docs/stage5e.md) | [SHA256SUMS](SHA256SUMS)

Mount either D81 in drive 8 of a PAL MEGA65 with Attic RAM. Both disk
images contain the same files. Check the directory for **CATWALK65 5E**
and disk ID **5E**. Run `LOAD "CATWALK",8` followed by `RUN`. The loader
shows `CATWALK65 5E - ATTIC OK`. The PRG requires the matching CORE and LEVEL1.

Press **3** at the armchair for *Grüne Welle*. Leave Ami at the
entrance for 35 seconds to hear the return to the opening beat.
Use **S** to pause and resume the music while jumping. Listen for
the crow and moving platform further along the street. Use **M** to
return to the armchair, **2** to compare the courtyard and **X**
to exit to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to
the absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The measurements and game cues in assets/audio support an offline build.

Stage 5d remains the hardware baseline pending confirmation of 5e.
