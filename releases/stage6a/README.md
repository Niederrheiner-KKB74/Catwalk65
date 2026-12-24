# Catwalk65 – Stage 6a PAL hardware test

[CW65-6A.D81](CW65-6A.D81) | [Screenshots and test route](../../docs/stage6a.md) | [SHA256SUMS](SHA256SUMS)

Mount either D81 in drive 8 on a PAL MEGA65 with Attic RAM. The two
disk images are identical. Check the directory for **CATWALK65 6A**
and disk ID **6A**. Enter `LOAD "CATWALK",8` followed by `RUN`.
Look for **CATWALK65 6A - ATTIC OK** and the loads of CORE and LEVEL1.

1. With the joystick in port 2, press **fire 1** on **Geschichte**.
   The sign disappears and Ami wakes up. Release fire 2 before
   starting or skipping the intro so the game can read its idle level.
2. Press **M** to return. Tap right twice for **2 Hinterhöfe**.
   Open help with up, down or **H**. Turn the page with left or right.
   Press fire 1 once to go back and again to start in the courtyards.
3. Check **1** to **4** for direct starts, **S** for music and **X**
   to exit to BASIC. Enter `RUN` again to check the title after a restart.
4. After the last life, check that Ami stays visible. Press fire 1
   to return to the title. Release it before starting again.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to
the absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The standalone PRG requires the two data files on the disk.
