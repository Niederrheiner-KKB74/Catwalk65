# Catwalk65 – Stage 4d8 hardware test

Mount the complete [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL
MEGA65 with Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the
disk mounted. The PRG requires the matching CORE, LEVEL1 and LEVEL2.

Use port 2. Fire 1 starts or swats. Up or fire 2 jumps.

- Watch the pots on the first sill, near the far end of the bookshop,
  over the ice cream shop and above the last awning. Approach along
  an awning. Wait under a shaking pot for a hit or retreat to dodge it.
  Check the same spot after retracing your steps or losing a life.
- Each walkable roof has three pots. Face one and use fire 1. Try
  the others as well. Look below before dropping through the grating.
  There are also pots within paw reach on three sills per half.
- All five biscuits per level are hidden. The reward appears on the
  lower surface when the pot breaks. Seven pots contain no biscuit.
  Check both levels. The hiding places differ.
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
- Jump from the first bakery table or flower cart to the trellis. Climb and
  jump left onto the sill. Swat the pot. Let the biscuit appear and
  drop to the suspended work platform. The pieces stay after collection.
- At the alley hold right, jump from the deck and tap jump at each
  contact. Make two wall kicks before the basket and four after it.

Face the red knot on the next shop canopy and swat. Wait for the
iron deck to settle. On high ledges away from the vines hold down to
look below. Release to return. M returns to the title. X exits to BASIC.

[Route, screenshots and hardware checklist](../../docs/stage4d8.md)

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4d8/SHA256SUMS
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
