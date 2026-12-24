# Catwalk65 - Stage 5g PAL hardware test

[CW65-5G.D81](CW65-5G.D81) | [Screenshots and listening guide](../../docs/stage5g.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 of a PAL MEGA65 with Attic RAM.
The directory shows **CATWALK65 5G** and disk ID **5G**. Enter
`LOAD "CATWALK",8` followed by `RUN`. Check for
`CATWALK65 5G - ATTIC OK`. Keep the PRG with its matching CORE and LEVEL1.

1. Press **1** at the armchair. Look above the first chestnut while it
   hangs, shakes and falls. Follow the upper branches past the pond.
2. Use **M** to return to the title. Press **4** and wait 40 seconds
   at the garden entrance to hear *Noch ein Zaun* repeat.
3. Jump onto the swing and listen for the wind. Press **S** to mute
   the music, jump, then resume with **S**. Use **X** to exit to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to
the absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The measurements and game cues in assets/audio support an offline build.

Stage 5f1 remains the hardware baseline pending confirmation of 5g.
