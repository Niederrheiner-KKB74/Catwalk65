# Catwalk65 - Stage 5h PAL hardware test

[CW65-5H.D81](CW65-5H.D81) | [Memory changes](../../docs/stage5h.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 of a PAL MEGA65 with Attic RAM.
The directory shows **CATWALK65 5H** and disk ID **5H**. Enter
`LOAD "CATWALK",8` followed by `RUN`. Check for
`CATWALK65 5H - ATTIC OK` and the loads of CORE and LEVEL1.

1. Press **3** at the armchair. Watch Toffi near the bakery and
   the first alley. Hold toward the left wall to slide, then jump
   up to the terrace. Check Ami, Toffi and the enemies for stray tiles.
2. Use **M** and try **1**, **2** and **4**. Watch the scrolling
   while riding the lily pad, the courtyard platform and the swing.
   Check the sound while several actors are moving.
3. Press **X** during play. At the BASIC prompt enter `RUN` again
   without reloading the PRG. Check the armchair and start another world.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to
the absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The two disk names refer to the same image. Keep the PRG with its data files.

Stage 5g remains the hardware baseline pending confirmation of 5h.
