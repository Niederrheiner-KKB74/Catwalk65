# Catwalk65 - Stage 4d15 hardware test

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL MEGA65
with Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Use the matching
CATWALK, CORE and LEVEL1 on the image. All data loads before play.
The 4d15 program requires the new CORE artwork and CWLV v6 LEVEL1.
Check for CATWALK65 4D15 during loading. After playing, exit with X and
enter RUN again without reloading the PRG. Check the timer and both cats.
Watch the red cardigan when a neighbour waves behind bright or dark glass.

- Use joystick port 2. Fire 1 starts or swats. Up or fire 2 jumps.
- Approach Toffi by the bakery, climb to his awning and follow him
  to the sill. The stall route leads to a balcony. He waits for Ami.
- The timer starts at 6:30. Watch Ami on a trellis and near the solid
  roof end. The view centres on her there. Walk back to the grate
  to bring the lower landing into view.
- At EIS, stand still on the lower sill to see the warning above.
  Hold down during the dive. Check that the bird passes overhead.
- Hold down and tap fire 1 to drop through a platform. Hold down
  alone for half a second on a high ledge to look below.
- Jump from a bin marked with gold chevrons to reach a high ledge.
  At the bookshop, jump again before the top box folds. The tea
  stall has a walkable striped canopy and gives a normal jump.
- Hold up to catch a trellis or a drainpipe. Jump diagonally to leave it.
  Climb the pipe by the tree, cross the line for 50 points and jump
  right near the far end to land on a windowsill.
- After the first roof, stand on the pavement at the small window
  beside the single bin at the first cafe. Tap down alone to enter.
  Enter on the upper right, then descend to collect the three golden
  fish for 250 points each. Jump back up to the same window and tap
  down again to leave. The clock keeps running.
- Watch for a small opening in the plinth beside the paired bins.
  The rat can hide there.
- Collect blue fish and plastic toy coils for 100 and 200 points.
- Watch the bicycle racks, rooftop aerials and upper windows for crows.
  Duck under a dive or use a well-timed swat.
- Pause on the platform between the alley walls. Watch Toffi jump
  right and left. Hold right and tap jump at each wall contact.
  The low roofs take two kicks and the high roofs take four.
- Swat the red knot to lower a fire escape.
- Swat a pot for ten points. A shaking window pot is safe to swat
  until it falls. Look for biscuits on the lower platforms.
- Hold down in the basket outside the florist at the midpoint.
  The crescent confirms the checkpoint.
- M returns to the title. X exits to BASIC.

[Play notes and hardware checklist](../../docs/stage4d15.md)

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4d15/SHA256SUMS
python3 ../tools/verify_memory.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_facades.py
python3 ../tools/verify.py --quick --residents
python3 ../tools/verify_street_play.py
python3 ../tools/verify_mousehole.py
python3 ../tools/verify.py --quick --cellar
python3 ../tools/verify.py --quick --loot
python3 ../tools/verify_camera.py
python3 ../tools/verify.py --quick --toffi
python3 ../tools/verify.py --quick --guide
python3 ../tools/verify.py --quick --perches
python3 ../tools/verify.py --quick --props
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
