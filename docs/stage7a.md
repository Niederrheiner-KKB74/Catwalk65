# Stage 7a · Catwalk65 1.0 RC2

[PAL disk](../releases/stage7a/CW65-7A.D81) · [Player ZIP with manual](../releases/stage7a/CATWALK65-1.0-RC2.ZIP) · [Build](../releases/stage7a/) · [Memory map](memory_map.md)

**Confirmed on a physical MEGA65.** [Stage 7a](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage7a-stable)
supersedes [RC1](stage7.md) and is the hardware-confirmed baseline.
[1.0 RC2 tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/4b694686a7f4cb16c1d543db57a037b6840b96a4)

## Garden apples

The old warning alternated the upright and diagonal fall poses every four
game ticks. The stem and highlight appeared to rotate on the ledge. RC2
moves one transparent upright apple sideways, with no change in height
or angle. The warning starts and ends centred. It still lasts 30 game
ticks (0.75 seconds). Each step is at most one pixel, with two pixels
of travel either side of centre.

The three automatic apples and the three that Ami can knock down stay
upright in the air until they break. Trigger range, fall timing, damage,
points and camera behaviour are unchanged. Courtyard and street pots
keep their existing movements.

## Check on a PAL MEGA65

1. Mount **CW65-7A.D81** in drive 8. Check for **CATWALK65 1.0RC2**,
   ID **R2**. Enter `LOAD "CATWALK",8` and then `RUN`. Use joystick port 2.
2. Press **4** at the armchair. Walk below the first apple near the
   swing. Watch the leaf and highlight as the apple moves. The shape
   should remain intact without a second outline or flashes.
3. At the greenhouse, approach from the lawn. Repeat by dropping from
   above with down + fire 1 on a new run. Check the apple below the HUD.
   Watch for the same short warning at the last automatic apple.
4. Dodge one apple and stay under another. The latter should cost one
   heart. A deliberate paw strike should still give ten points.
5. Check the flowerpots in chapter **2** or **3**. Press **M** to return
   to the title, then **X** for BASIC. Check that `RUN` restarts the game.

## Verification

- Two independent builds produced identical PRG, symbol and disk files.
  The package check allows changes only to the apple artwork in EXTRAS
  and TRICKS. The 40 other compressed data members match RC1 exactly.
- All 46 gameplay, rendering and audio checks passed. The separate
  loader suite rejected 342 simulated faults.
- The assembled code passed the checks for all 25 trail objects. Tests
  read the actual RRB coordinates, compare the image strips, exercise
  both edges of the screen and check all eight vertical scroll phases.
- Xemu PAL with ROM 920395 captured **113 unobstructed warning frames**
  over the three sites (38, 37 and 38). RC1 used the diagonal drawing
  in 60 of them. All 113 RC2 frames matched the 192 opaque pixels of the
  upright apple. The 30 falling frames sampled across four routes also
  stayed upright.
- The complete story from fire 1 reached the armchair with 10,760
  points, nine hearts and three lives. Of 515 captures aligned to title
  entry, 512 matched RC1 byte for byte. The remaining three differed
  only at the apples. Both help pages, M, X and a BASIC restart passed.
