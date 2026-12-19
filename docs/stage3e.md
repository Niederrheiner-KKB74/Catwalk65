# Stage 3e — Biscuits, fish and yarn

**Stable.** On 2026-12-19 the owner confirmed
[build b108c58](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/b108c58fe6a2100aa5061f8363ebcdd18c8b80d3)
on a physical MEGA65. The owner also reported visible dark rectangles
around the collectibles in this build.

[Disk](../releases/stage3e/CATWALK65.D81) · [Checksums](../releases/stage3e/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

![Ami jumps from the bakery to the blue ball of yarn](img/stage3e.gif)

This replay uses the assembled program, a CPU and display model and
235 PAL frames of joystick input. It starts at the beginning of a
normal game. The last jump goes to the right of the trellis.

## Where to look

| HUD symbol | Location in each street | Sound |
|---|---|---|
| Gold fish | Second awning, in its original position | Low |
| Paw biscuit | First awning | Middle |
| Blue yarn | Third ledge in street 1, fourth in street 2, up to the tenth in street 8 | High |

Each pickup disappears once and stays collected if Ami comes back.
A new game restores all 24. Collecting items does not change Ami's
hearts or the conditions for reaching home. Energy, checkpoints and
points are separate stages on the [roadmap](roadmap.md).

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 3E - ATTIC OK`
   and `DMA AND CHECKSUMS OK`. Leave fire 2 released and start with
   fire 1 on joystick port 2.
2. Run right and jump with fire 2 onto the low awning above the rat.
   Take the biscuit. Check that only the middle counter changes.
   Jump right to the fish, then right again to the yarn. Listen for
   three distinct pitches and check that all counters now read 1/8.
3. Drop down and revisit the awnings. Check that the items stay gone,
   the background is restored and the top row stays steady. Cross to
   street 2 and turn back. Each counter should still read 1/8.
4. Climb to the fourth ledge in street 2 and try for the blue yarn.
   In another game, follow the pavement to the heart door. Check that
   the door opens even with three empty counters.
5. Restart with fire 1 after finishing or losing the last heart.
   Check for three hearts, three zeroes and the biscuit above the rat.
   Press X to return to BASIC. To read the peak raster span before
   another `RUN`, enter `PRINT PEEK(46592)+256*PEEK(46593)`.

## Verification

- A clean build reproduced the 9,208-byte PRG and the whole disk.
  The thirteen SEQs occupy 89,283 packed bytes. The new LOOT file
  takes 443 bytes. Total disk use rose from 393 to 395 blocks, leaving
  2,765 free. The loader rejected all 60 simulated errors.
- [Pickup tests](../tools/verify_pickups.py) cover all 24 positions,
  contact limits, high bytes, SID pitches, one-time awards, totals
  and reset. Two continuous joystick runs with active enemies reached
  home with all three hearts, once with all 24 and once with none.
- The display tests check each pickup near the screen edges, across
  the HUD seam and after removal with the camera still. All eleven
  unchanged streams match Stage 3d1 after unpacking. Only the 40-byte
  play message changed in ACTORS. Both wall routes still match
  Stage 3a across 18,000 PAL samples.
- All 30 Windows Xemu tests passed in PAL mode. The three jumps left
  Ami with three hearts and 1/8 for each kind. The pavement run ended
  at home with three hearts and 0/8 for each. The highest measured
  span was 31 logical PAL lines during collection and at the summit.
  Restart and `RUN` passed. All four exits reached BASIC and accepted
  `PRINT 12345`.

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
python3 ../tools/verify_pickups.py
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
sha256sum -c ../releases/stage3e/SHA256SUMS
```

For just the bakery replay, run `python3 ../tools/verify.py --pickup-preview`
from the build directory. For Windows Xemu follow the
[isolated SD procedure](stage2a.md#windows-xemu) and use
`--collect --wait 20`. Increase the wait if loading takes longer.
The test checks the three street 1 flags, the remaining 21 flags,
the HUD, visible tiles and resident graphics.
