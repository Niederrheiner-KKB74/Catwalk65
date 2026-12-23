# Catwalk65 - Stage 5a PAL hardware test

[CW65-5A.D81](CW65-5A.D81) | [Stereo preview](../../docs/audio/Catwalk65-5A.wav) | [Hardware checklist](../../docs/stage5a.md) | [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 of a PAL MEGA65 with Attic RAM.
Check the directory for **CATWALK65 5A** and disk ID **5A**.
Use `LOAD "CATWALK",8` followed by `RUN`. The loader displays
`CATWALK65 5A - ATTIC OK`. Use the PRG with the matching CORE and
LEVEL1 files. Mixing versions will fail the startup checks.

The four SIDs play *Homeward* and the gameplay sounds. Two signed
samples supply Ami's calls. Press **S** to pause or resume just the
music. At the armchair use **A** to audition the meow and **F** to
audition the hiss. Press fire 1 on joystick port 2 for the story.
Keys 1–4 select a world, M returns to the armchair and X exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to an
absolute path to KickAss65CE02-5.25.jar. The build verifies its SHA-256.
Run `python3 tools/build.py` from the repository root and compare the
PRG and D81 in build/ with SHA256SUMS. The CSV and both .s8 files in
assets/audio are the complete audio input. No external audio tools,
recordings, network service or ROM are needed for assembly.

Stage 4f remains the hardware baseline until Stage 5a is confirmed.
