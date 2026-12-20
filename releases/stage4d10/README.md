# Catwalk65 - Stage 4d10 hardware test

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL MEGA65
with Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Use the matching
CATWALK, CORE and LEVEL1 on the image. All data loads before play.
The new collision format requires the matching 4d10 program and LEVEL1.
Check for CATWALK65 4D10 during loading.

- Use joystick port 2. Fire 1 starts or swats. Up or fire 2 jumps.
- Hold down and tap fire 1 to drop through a platform. Hold down
  alone for half a second on a high ledge to look below.
- Hold up to catch a trellis. Jump diagonally to leave it.
- Hold right in an alley and tap jump at each wall contact.
- Swat the red knot to lower a fire escape.
- Swat a pot for ten points. A shaking window pot is safe to swat
  until it falls. Look for biscuits on the lower platforms.
- Hold down in the basket outside the florist at the midpoint.
  The crescent confirms the checkpoint.
- M returns to the title. X exits to BASIC.

[Play notes and hardware checklist](../../docs/stage4d10.md)

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4d10/SHA256SUMS
python3 ../tools/verify_memory.py
python3 ../tools/verify_sneak.py
python3 ../tools/verify_parallax.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_facades.py
python3 ../tools/verify_mobility.py
python3 ../tools/verify_lives.py
python3 ../tools/verify_naps.py
python3 ../tools/verify_climb.py
python3 ../tools/verify_route.py
python3 ../tools/verify_wall.py
python3 ../tools/verify_pots.py
python3 ../tools/verify_pickups.py
python3 ../tools/verify_collision.py
python3 ../tools/verify_enemies.py
python3 ../tools/verify.py --ambience
python3 ../tools/verify.py --pots
python3 ../tools/verify.py --preview
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify_progression.py
```
