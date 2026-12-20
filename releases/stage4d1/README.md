# Catwalk65 – Stage 4d1 hardware test

Mount the complete [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL
MEGA65 with Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the
disk mounted. The PRG requires the matching CORE, LEVEL1 and LEVEL2.

Use port 2. Fire 1 starts or swats. Up or fire 2 jumps. Press up alone
at a vine to climb. At the narrow alley with the paw signs, walk
right onto the metal deck. Hold right, jump, then release and press
jump again once for each of the four wall contacts. Follow the
landings to the right. Swat the high window pot at the first shop
and drop to the balcony underneath to collect its biscuit.

Face the red knot on the next shop canopy and swat. Wait for the
iron deck to settle. On high ledges away from the vines hold down to
look below. Release to return. M returns to the title. X exits to BASIC.

[Route, screenshots and hardware checklist](../../docs/stage4d1.md)

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4d1/SHA256SUMS
python3 ../tools/verify_route.py
python3 ../tools/verify_wall.py
python3 ../tools/verify_pickups.py
python3 ../tools/verify_collision.py
python3 ../tools/verify.py --preview
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify_progression.py
```
