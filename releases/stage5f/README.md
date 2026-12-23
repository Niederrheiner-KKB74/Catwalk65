# Catwalk65 – Stage 5f PAL hardware test

[CW65-5F.D81](CW65-5F.D81) | [Stereo recording](../../docs/audio/Catwalk65-5F.wav) | [Listening guide](../../docs/stage5f.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 of a PAL MEGA65 with Attic RAM.
The directory shows **CATWALK65 5F** and disk ID **5F**. Enter
`LOAD "CATWALK",8` followed by `RUN`. The loader displays
`CATWALK65 5F - ATTIC OK`. Keep the PRG with its matching CORE and LEVEL1.

Press **1** at the armchair or let Ami walk through the glowing cat flap.
Stay at the forest entrance for 40 seconds to hear *Blattlicht* loop.
Listen for the quiet echo halfway through. Press **S** during a long
note and jump. Press **S** again to resume. Use **M** to return to the
title and **X** to exit to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to
the absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The measurements and game cues in assets/audio support an offline build.

Stage 5e remains the hardware baseline pending confirmation of 5f.
