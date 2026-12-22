# Catwalk65 - Stage 4f PAL hardware test

[CW65-4F.D81](CW65-4F.D81) | [Test notes](../../docs/stage4f.md) | [SHA256SUMS](SHA256SUMS)

Mount the disk in drive 8 of a PAL MEGA65 with Attic RAM. Check the
directory for **CATWALK65 4F** and disk ID **4F**. Enter
`LOAD "CATWALK",8` followed by `RUN`. The loader displays
`CATWALK65 4F - ATTIC OK` and verifies CORE and LEVEL1. Both D81
images are identical. Use the PRG with the matching files on this disk.

Joystick port 2 controls Ami. Fire 1 starts the story. At the armchair,
use **1** to **4** to test a specific world. **M** returns to the
armchair. **X** exits to BASIC. Enter `RUN` again to test a warm restart.

Check the two street climbs with Toffi, both sides of each moving
platform, the paths released with a paw strike, the hidden rooms and
the landing after a fall. Try the basket and one retry. Check the
transition from the courtyards into the street and on into the gardens.
Finish at the armchair. Physical MEGA65 confirmation is pending.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set KICKASS_JAR to
the path of KickAss65CE02-5.25.jar. The build checks its SHA-256.
From the repository root run `python3 tools/build.py`. Compare
`build/CATWALK.PRG` and `build/CATWALK65.D81` to SHA256SUMS.
See the [comparison instructions](../../docs/stage4f.md) to replay
the four routes against a separate checkout of stage4e6-stable.
