# Stage 3d1 — The crow's flight path

**Stable.** On 2026-12-19 the owner confirmed
[build 084e9c8](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/084e9c810cbfdc87398cc845454f7a08f02cede5)
on a physical MEGA65 and approved the crow's revised flight path.

[Disk](../releases/stage3d1/CATWALK65.D81) · [Checksums](../releases/stage3d1/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

![Ami ducks in street 1 and sneaks past from the other direction in street 5](img/stage3d1.gif)

These two approaches show the assembled game's output at game speed
using a CPU and display model. After placing Ami near the balcony, the
replay uses port 2 inputs. The camera stays still to show the full arc.

## Changes

The crow flies through the lowest point of its dive, climbs past Ami
and banks. Three new poses show the turn from the front and both sides.
It returns above its outbound path and eases onto the original perch.

The warning still lasts 0.3 seconds. On the pavement, the vertical
danger window still spans ticks 21–33. The crow can hit a standing
Ami during that interval if they overlap horizontally. Ducking or
sneaking clears the bird by two pixels at the closest point.

The bird finishes its arc even after a hit. It rests for 0.8 seconds
on landing. The longer flight gives Ami more time before the next
attack. A successful swat still removes the crow for the round.

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 3D1 - ATTIC OK`
   and `DMA AND CHECKSUMS OK`. Leave fire 2 released and start with
   fire 1 on joystick port 2.
2. In street 1, use fire 2 to jump the puddle. Release fire 1 so the
   crow survives. When it raises its wings, hold down on the pavement.
   Watch for a continuous pass over Ami and a wide turn beyond her.
3. Walk back from the right. Try sneaking under the dive. The bird
   should turn the other way and settle on the same balcony. Repeat
   in street 5. Check the transition from flight to sitting.
4. Try running through without ducking and then using a timed swat
   on another approach. Check that the warning feels familiar and
   the dog at the flower shop still sleeps through a quiet approach.
5. Press X and check the BASIC prompt. To read the peak raster span
   before another `RUN`, enter `PRINT PEEK(46592)+256*PEEK(46593)`.

## Verification

- A clean build reproduced both binaries. The PRG remains 9,193 bytes.
  The three additional poses cost 393 packed bytes. The disk uses 393
  of 3,160 data blocks, two more than Stage 3d. The loader verified all
  twelve streams and rejected 57 simulated faults.
- [Encounter tests](../tools/verify_enemies.py) cover both crows and
  both directions, including each tick of the danger window, a hit,
  a miss, removal, off-screen movement, reset and another attack.
  The two PAL replays cover 280 frames through both turns and landings.
- The original 28 enemy poses and all eleven other unpacked streams
  match Stage 3d. The two-wall comparison with Stage 3a still matches
  across 18,000 PAL samples.
- All 29 Windows Xemu tests passed in PAL mode. In the new replay
  Ami remained crouched at X=382 with three hearts. The crow was
  back on the balcony at X=416, Y=696 in phase 99. The test recorded
  22 logical PAL lines and the suite peaked at 31 during the climb.
  All 24 comparable HUDs matched Stage 3d. The four exits returned
  to BASIC and accepted `PRINT 12345`. Restart and `RUN` also passed.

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
sha256sum -c ../releases/stage3d1/SHA256SUMS
```

For just the flight replay, run `python3 ../tools/verify.py --crow-preview`
from the build directory. For Windows Xemu follow the
[isolated SD procedure](stage2a.md#windows-xemu). Use
`--duck-crow --wait 20` to jump the puddle, crouch and wait for the
return. The test checks the resting timer to distinguish a completed
attack from a bird that never took off. Increase the wait if loading
takes longer.
