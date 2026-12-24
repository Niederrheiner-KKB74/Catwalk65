# Catwalk65 - Stage 6d PAL hardware test

[CW65-6D.D81](CW65-6D.D81) | [Grüne Welle comparison and test route](../../docs/stage6d.md) | [SHA256SUMS](SHA256SUMS)

Mount either D81 in drive 8 on a PAL MEGA65 with Attic RAM. Both images
are identical. Check the directory for **CATWALK65 6D** and ID **6D**.
Enter `LOAD "CATWALK",8` followed by `RUN`. Check the **CATWALK65 6D -
ATTIC OK** banner. Use a joystick in port 2.

- Press **3** at the armchair. *Grüne Welle* starts in the new mix.
  Tap **B** for the 6c sound and **B** again for 6d. Listen through
  the 32-second loop. **S** pauses and resumes the music.
- **M** returns to the title. **2** still offers both versions of
  *Auf Samtpfoten*. **X** exits to BASIC.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to the
absolute path of KickAss65CE02-5.25.jar. Run `python3 tools/build.py`
from the repository root and compare the files in build/ with SHA256SUMS.
The standalone PRG requires CORE and LEVEL1 from this disk.
