# Catwalk65 - Stage 6c PAL hardware test

[CW65-6C.D81](CW65-6C.D81) | [Portraits, music comparison and test route](../../docs/stage6c.md) | [SHA256SUMS](SHA256SUMS)

Mount either D81 in drive 8 on a PAL MEGA65 with Attic RAM. Both images
are identical. Check the directory for **CATWALK65 6C** and ID **6C**.
Enter `LOAD "CATWALK",8` followed by `RUN`. Check the **CATWALK65 6C -
ATTIC OK** banner. Use a joystick in port 2.

- Press **2** at the title. The new mix of *Auf Samtpfoten* plays first.
  Tap **B** for the 6b1 mix, then **B** again for 6c at the same position.
  Use **S** to pause or resume music. **M** returns to the title.
- Lose a life to see Ami. Finish **4** for both portraits and the sleeping
  cats. Fire 1 returns to the title. **X** exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to the
absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The standalone PRG requires CORE and LEVEL1 from this disk.
