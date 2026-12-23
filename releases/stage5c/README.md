# Catwalk65 - Stage 5c PAL hardware test

[CW65-5C.D81](CW65-5C.D81) | [Stereo preview](../../docs/audio/Catwalk65-5C.wav) | [Test guide](../../docs/stage5c.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 of a PAL MEGA65 with Attic RAM.
The directory shows **CATWALK65 5C** and disk ID **5C**.
Use `LOAD "CATWALK",8` followed by `RUN`. Check the loader banner
`CATWALK65 5C - ATTIC OK`. Keep the PRG with its matching CORE and LEVEL1.

At the armchair, **S** pauses and resumes the SID music. **A** and
**F** play Ami's meow and hiss. Tap **T** five times to hear the dog,
fox, marten, rat and hedgehog. **V** and **G** cycle through birds
and scenery sounds as before.

Fire 1 on joystick port 2 starts the story. Press **1** to try the
forest immediately. Jump onto the first branch and watch the chestnut
above Ami. The one resting on the branch only moves after a paw strike.
**M** returns to the title. **X** exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to an
absolute path to KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the PRG and D81 in build/ with
SHA256SUMS. The CSV and signed 8-bit samples in assets/audio support
a fully offline build.

Stage 5b remains the hardware baseline pending confirmation of 5c.
