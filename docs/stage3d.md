# Stage 3d — Sleeping dogs and diving crows

**Stable.** On 2026-12-19 the owner confirmed
[build 992324a](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/992324a7462a6d9e1d86644c5d57a7ad5019d661)
in Xemu and on a physical MEGA65. The encounters with dogs and crows
work as intended. The warning interval and evasive movement feel right.
A follow-up will replace the crow's reversal with a continuous flyby.

[Disk](../releases/stage3d/CATWALK65.D81) · [Checksums](../releases/stage3d/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

![Ami sneaks past a sleeping dog, jumps over its charge and ducks under a crow](img/stage3d.gif)

This replay shows three short approaches at game speed. It uses
the assembled program with a CPU and display model. Each run places
Ami near the encounter, then drives her through joystick port 2.

## Play on a PAL MEGA65

Mount the complete D81 in drive 8. Enter `LOAD "CATWALK",8` and
`RUN`. Check for `CATWALK65 3D - ATTIC OK` and `DMA AND CHECKSUMS OK`.
All twelve packed SEQ files must be present. Leave fire 2 released
at startup and use fire 1 to begin.

| Where | What to try | Expected result |
|---|---|---|
| Streets 1 and 5, balcony after the puddle | Jump the water. As the crow raises its wings, hold down on the pavement. | The crow dives over Ami's ears, then returns to the balcony. |
| Street 2, flower shop | Before reaching the blue Z, hold diagonally down and keep sneaking until well past the dog. | The dog sleeps through the encounter. Ami keeps all her hearts. |
| Streets 2, 4, 6 and 8 | Run towards the dog. At the yellow exclamation mark, keep moving and jump with fire 2. | The dog charges underneath Ami and returns to its spot. |
| Either encounter | Try running straight through without jumping or swatting. | A hit costs one heart. Ducking alone cannot stop a charging dog. |
| Either approach direction | Face the attacker and swat with fire 1. Leave the street and return. | A successful swat removes that enemy until a restart. |

Both warnings last 0.3 seconds. A paw swipe near a dog can wake it
even if Ami is crouched. The other ten slots still hold rats. They
keep patrolling, including the two on balconies in streets 3 and 7.

### Hardware checklist

1. Check both approaches above. Watch the space above Ami's ears
   and try standing up under the bird. Compare the warning with
   the time it takes to jump over the dog.
2. Reverse direction during an attack. Check that the dog runs
   back to its starting point and the bird lands on its balcony.
   Move away, return and repeat after the rest period.
3. Check scrolling at the flower shop, the street 3 planter passage,
   the first trellis and wall jump, and the HUD during a long fall.
4. Restart after a loss or at the heart door. Enemies should be
   back at their starting positions. Press X and check the BASIC
   prompt. Read the peak with `PRINT PEEK(46592)+256*PEEK(46593)`
   before trying `RUN` again.

## Verification

- A clean build reproduced the PRG and disk byte for byte. The
  twelve packed streams expand from 88,440 to 481,088 bytes. FOES
  takes 2,435 bytes on disk. Including the PRG, the disk uses 391
  of 3,160 data blocks, up from 377 in Stage 3c. The loader
  rejected 57 simulated faults.
- [Encounter tests](../tools/verify_enemies.py) cover both directions,
  idle and alert states, swats, hits, resets and off-screen movement.
  A standing cat is vulnerable from tick 21 of the dive. The lowest
  point clears a crouched cat by two pixels. The three PAL runs
  above take 405 frames in total.
- The pixel test matches 28 new poses at eight offsets against the
  source data. All eleven earlier unpacked files match Stage 3c.
  The two-wall comparison with Stage 3a still matches Ami's state
  and all ten remaining rats across 18,000 PAL samples.
- All 28 PAL runs in Windows Xemu passed. The two flower shop
  routes ended at X=726, Y=744 with the same camera. Sneaking kept
  all three hearts, running left two. Both runs peaked at 22 logical
  PAL lines. The highest value in Xemu was 30 during the climb,
  vertical scroll and fall tests. All 22 comparable HUDs matched
  Stage 3c. Ami reached the heart door with full health. All four
  exits returned to BASIC and accepted `PRINT 12345`. The `RUN`
  test also passed. The owner confirmed play on hardware without reporting a raster count.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` to its absolute
path for both builds. Use a fresh checkout with the Stage 3a tag.

```sh
python3 tools/build.py
git archive --format=zip -o build/ref3a.zip stage3a-stable
python3 -m zipfile -e build/ref3a.zip build/ref3a
(cd build/ref3a && python3 tools/build.py)
cd build
python3 ../tools/verify_enemies.py
python3 ../tools/verify_sneak.py
python3 ../tools/verify_climb.py
python3 ../tools/verify_wall_timing.py ref3a/build
python3 ../tools/verify_wall.py
python3 ../tools/verify_collision.py
python3 ../tools/verify_camera.py
python3 ../tools/verify_parallax.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify.py --perf
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage3d/SHA256SUMS
```

For just the enemy replay run `python3 ../tools/verify.py --enemy-preview`
from the build directory. For Windows Xemu use the
[isolated SD procedure](stage2a.md#windows-xemu). Run the smoke test
separately with `--quiet --wait 20`, `--alarm --wait 20` and
`--settle --wait 20`. These check the two dog approaches and the
perched crow. Increase the wait if loading takes longer.
