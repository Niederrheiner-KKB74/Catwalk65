# Catwalk65 - Stage 5b PAL hardware test

[CW65-5B.D81](CW65-5B.D81) | [Stereo preview](../../docs/audio/Catwalk65-5B.wav) | [Listening guide](../../docs/stage5b.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 of a PAL MEGA65 with Attic RAM.
Check the directory for **CATWALK65 5B** and disk ID **5B**. Use
`LOAD "CATWALK",8` followed by `RUN`. The loader displays
`CATWALK65 5B - ATTIC OK`. Keep the PRG with its matching CORE and LEVEL1.

Press **S** to pause or resume the SID music. At the armchair,
**A** and **F** play Ami's meow and hiss. Tap **V** repeatedly for
the five birds and **G** for wood, metal, wind and wheels.

Press fire 1 on joystick port 2 for the story. Keys 1-4 start the
corresponding world. M returns to the armchair and X exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to an
absolute path to KickAss65CE02-5.25.jar. The build verifies its SHA-256.
Run `python3 tools/build.py` from the repository root and compare the
PRG and D81 in build/ with SHA256SUMS. The CSV and .s8 files in
assets/audio provide all music and samples for an offline build.

Stage 5a remains the hardware baseline until Stage 5b is confirmed.
