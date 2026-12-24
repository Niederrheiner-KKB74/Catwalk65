# Catwalk65 - Stage 6b PAL hardware test

[CW65-6B.D81](CW65-6B.D81) | [Screenshots and test route](../../docs/stage6b.md) | [SHA256SUMS](SHA256SUMS)

Mount either D81 in drive 8 on a PAL MEGA65 with Attic RAM. The images
are identical. Check the directory for **CATWALK65 6B** and ID **6B**.
Enter `LOAD "CATWALK",8` followed by `RUN`. Look for
**CATWALK65 6B - ATTIC OK** and the loads of CORE and LEVEL1.

1. Plug the joystick into port 2. Release fire 2 before starting.
   Use **1** to **4** for a direct start, or press fire 1 on **Geschichte**.
2. Finish a chapter. Watch the paw prints and the clock. The next level
   starts after two seconds or a new press of fire 1.
3. Lose a life before and after a nap at the basket. Look for
   **WEITER AM START** or **WEITER AM KORB**. Press fire 1 to continue.
4. Check **SPIEL VORBEI** after the last life and **WIEDER ZU HAUSE**
   after the gardens. Fire 1 returns to the title in either case.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to the
absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The standalone PRG requires both data files from the same disk.
