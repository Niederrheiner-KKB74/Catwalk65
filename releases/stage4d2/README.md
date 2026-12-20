# Catwalk65 – Stage 4d2 hardware test

Mount the complete [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL
MEGA65 with Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the
disk mounted. The PRG requires the matching CORE, LEVEL1 and LEVEL2.

Use port 2. Fire 1 starts or swats. Up or fire 2 jumps. Press up alone
at a vine to climb. Jump from a wooden bench to the striped awning.
At the alley, hold right on the metal deck, jump, then release and
tap jump at each paw-marked wall. The low roof takes two wall kicks.
After the basket the taller roof takes four. Follow the stairs down.

For an optional biscuit, climb the first vine to the suspended work
platform. Jump onto the sill above it and swat the pot. Let it break,
then drop back to the work platform to collect the biscuit.

Face the red knot on the next shop canopy and swat. Wait for the
iron deck to settle. On high ledges away from the vines hold down to
look below. Release to return. M returns to the title. X exits to BASIC.

[Route, screenshots and hardware checklist](../../docs/stage4d2.md)

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4d2/SHA256SUMS
python3 ../tools/verify_facades.py
python3 ../tools/verify_route.py
python3 ../tools/verify_wall.py
python3 ../tools/verify_pickups.py
python3 ../tools/verify_collision.py
python3 ../tools/verify.py --preview
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify_progression.py
```
