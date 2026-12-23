# Catwalk65 · Stage 5d PAL hardware test

[CW65-5D.D81](CW65-5D.D81) | [Stereo recording](../../docs/audio/Catwalk65-5D.wav) | [Listening guide](../../docs/stage5d.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 of a PAL MEGA65 with Attic RAM.
Check the directory for **CATWALK65 5D** and disk ID **5D**.
Use `LOAD "CATWALK",8` followed by `RUN`. The loader displays
`CATWALK65 5D - ATTIC OK`. Keep the PRG with its matching CORE and LEVEL1.

Press **2** at the armchair. Stay at the entrance for 30 seconds to
hear the opening bass, the melody and its return to the first beat.
**S** pauses and resumes music while gameplay sounds remain active.
Walk and jump through the courtyards. Listen for the animal calls
and the moving platform. **M** returns to the title. **X** exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to
the absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root. Compare the PRG and D81 in build/ with
SHA256SUMS. The CSV measurements and signed 8-bit clips in assets/audio
support a fully offline build.

Stage 5c remains the hardware baseline pending confirmation of 5d.
