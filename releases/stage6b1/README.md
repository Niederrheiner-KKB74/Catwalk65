# Catwalk65 - Stage 6b1 PAL hardware test

[CW65-6B1.D81](CW65-6B1.D81) | [Screenshots and test route](../../docs/stage6b1.md) | [SHA256SUMS](SHA256SUMS)

Mount either D81 in drive 8 on a PAL MEGA65 with Attic RAM. The images
are identical. Look for **CATWALK65 6B1** and disk ID **B1**.
Enter `LOAD "CATWALK",8` followed by `RUN`. Check for
**CATWALK65 6B1 - ATTIC OK**. Use a joystick in port 2.

1. Press **2** at the title. Cross the water on the first moving
   platform. Watch the pot on the balcony as Ami reaches the far
   landing. It should rock gently from side to side before falling.
   Compare the motion with a pot in **3**.
2. Finish a level. Check the lettering while the paws light up.
   Press fire 1 to skip. Check the signs after losing a life too.
3. Finish **4**. Look for Ami's blue eyes and Toffi's pale green eyes
   above the two sleeping cats. Fire 1 returns to the title.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to the
absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The standalone PRG requires CORE and LEVEL1 from this disk.
