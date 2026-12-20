# Catwalk65 – Stage 4d7 hardware test

Mount the complete [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL
MEGA65 with Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the
disk mounted. The PRG requires the matching CORE, LEVEL1 and LEVEL2.

Use port 2. Fire 1 starts or swats. Up or fire 2 jumps.

- At the bakery, look above the cup and at the roadworks lamps.
  Approach the bench outside the bookshop from the first awning.
  Watch two pigeons take off in succession. Double back to check
  the empty seat. Watch for a loose newspaper along the pavement.
- Climb through the alley and look for the rooftop dishes and the
  small framed posters beside the iron stairs. At the florist watch
  the butterfly. Near the cafe, look up at the washing line and wait
  for a neighbour to wave. Watch for a leaf beside the small tree.
- Select Level 2 with 2 at the title. Look for steam and butterflies
  at the corresponding shops. Check both halves of each level.
- Stay at the start and watch the rat pass the bakery chairs in both
  directions. Check that the paws stay on one paving slab during each
  contact. Approach to check the turn, then swat as usual.
- Climb onto the awning
  above the door and stop at its left edge. The pot rocks three times
  and falls. Let it miss, then check the broken pieces on the awning.
  On a fresh start walk under it and check that it costs one heart.
- Press straight down and tap fire 1 to drop one platform. A survey
  starts after half a second of down alone on a high ledge.
- Look for the red and white barriers. Jump from the table or cart
  onto the striped canopy. Jump the puddle by the drain between the
  bicycle and the bookshop sign. The sign leads to the next canopy.
- Walk from the top of the alley to the taller house, then return to
  the arrow. Stand on the metal grating, hold down and tap fire 1.
  Release fire before the next drop. Stone and pavement stay solid.
- To catch a trellis in flight, hold up towards it. Release the stick
  to hang, then move up or down. To jump off while climbing up, add
  left or right. From rest push diagonally up. Fire 2 also jumps.
- Jump from the first café table or flower cart to the trellis. Climb and
  jump left onto the sill. Swat the pot. Let the biscuit appear and
  drop to the suspended work platform. The pieces stay after collection.
- At the alley hold right, jump from the deck and tap jump at each
  contact. Make two wall kicks before the basket and four after it.

Face the red knot on the next shop canopy and swat. Wait for the
iron deck to settle. On high ledges away from the vines hold down to
look below. Release to return. M returns to the title. X exits to BASIC.

[Route, screenshots and hardware checklist](../../docs/stage4d7.md)

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4d7/SHA256SUMS
python3 ../tools/verify_facades.py
python3 ../tools/verify_mobility.py
python3 ../tools/verify_lives.py
python3 ../tools/verify_naps.py
python3 ../tools/verify_climb.py
python3 ../tools/verify_route.py
python3 ../tools/verify_wall.py
python3 ../tools/verify_pickups.py
python3 ../tools/verify_collision.py
python3 ../tools/verify_enemies.py
python3 ../tools/verify.py --ambience
python3 ../tools/verify.py --preview
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify_progression.py
```
