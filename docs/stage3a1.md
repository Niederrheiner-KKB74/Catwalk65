# Stage 3a1 — Wall animation

**Stable.** On 2026-12-19 the owner confirmed
[build bd8f0c9](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/bd8f0c94e469c499d8a16c1ee8fcc8374a0436ba)
in Xemu and on a physical MEGA65. Both the slide down the wall and
the push-off now look much more natural. The original release files
and their test notes remain unchanged.

[Disk](../releases/stage3a1/CATWALK65.D81) · [Checksums](../releases/stage3a1/SHA256SUMS) · [Full jump at game speed](img/stage3a1.gif) · [Design](design.md) · [Memory map](memory_map.md)

![Ami grips the bakery wall, slides and pushes off at one third speed](img/stage3a1-slide.gif)

The close-up shows one second of gameplay at one third speed. It
uses all 50 PAL frames from the assembled game under the CPU and
display model. The link above shows the longer route at game speed.

## What changed

On Stage 3a the slow fall at a wall left Ami tucked up as if she
were at the apex of a jump. She now braces with her front paws,
absorbs the impact and moves her paws and tail as she slips. On a
second press she turns out, extends her hind legs and returns to
the usual flight animation. An immediate press can skip the slide.

The eight new poses have versions for both directions and for swats.
The previous 84 poses, colour palette, wall locations and terrain
are identical to Stage 3a. The additional graphics occupy 3,998
packed bytes in AMIWALL. The complete disk uses 344 data blocks,
leaving 2,816 free. The earlier disk used 327 blocks.

## Physical MEGA65 checklist

1. Mount the entire Stage 3a1 D81 as drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check for
   `CATWALK65 3A1 - ATTIC OK`, ten names ending in `AMIWALL` and
   `DMA AND CHECKSUMS OK`. Start with fire 1 on joystick port 2
   while leaving fire 2 released.
2. **Long slide.** Jump onto the first red bakery awning. From its
   left end, jump left towards the paw prints. Release fire 2 and
   keep holding left. Watch the front paws touch the wall and the
   tail rise. Let Ami slide until she drops away. Check that the
   pose changes to a free fall and that no paw or tail pixels linger.
3. **Rebound.** Repeat and press fire 2 again during the slide.
   Centre the stick. Check the push from the rear paws and the
   transition to normal flight. Try both an immediate press and
   a delayed one. Use the same timing as Stage 3a.
4. **Other direction.** From the last balcony in street 2, jump
   right towards the paw marks beside the flower shop. Spring left.
   Try up for jump, then fire 1 for a swat during a slide. Watch the
   top HUD line and the edges of Ami's silhouette.
5. Press X to return to BASIC and try `RUN` again. Check the first
   wall contact after reloading. The [PAL counter](stage3a.md#physical-mega65-checklist)
   can still be read before the next run.

## Verification

- A clean build reproduced both release binaries. All nine earlier
  SEQ files match the Stage 3a disk. The loader verified all ten
  files and rejected 51 simulated failures including missing, short
  and corrupt AMIWALL files.
- [The timing comparison](../tools/verify_wall_timing.py) replayed
  180 input sequences on both the Stage 3a and Stage 3a1 binaries.
  All 18,000 PAL samples matched for movement, camera, inputs, walls,
  jump acceptance, attacks, enemies, health, score and landings.
- The pixel tests covered 116 poses at eight vertical offsets. Short
  and long slide replays reached the upper green canopy. Repeating
  a pose reused the same buffer without a second DMA transfer.
- All 22 Xemu modes passed on Windows in PAL mode. The slide
  screenshot matched pose 95 at X=56, feet Y=640 in the game world.
  The rebound test landed on the green awning with three hearts.
  All 17 comparable HUDs matched Stage 3a. All four BASIC exits
  accepted `PRINT 12345`. The peak raster spans were 20 lines for
  the slide, 22 for the rebound route and 29 across the suite.
  These readings come from the emulator.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` to its absolute
path for both builds. Run the following in a fresh checkout.

```sh
python3 tools/build.py
git archive --format=zip -o build/ref3a.zip stage3a-stable
python3 -m zipfile -e build/ref3a.zip build/ref3a
(cd build/ref3a && python3 tools/build.py)
cd build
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
sha256sum -c ../releases/stage3a1/SHA256SUMS
```

For just the two wall replays and GIFs, run
`python3 ../tools/verify.py --wall-preview` from the build directory.
For Windows Xemu follow the [isolated SD procedure](stage2a.md#windows-xemu).
Use `--slide --wait 20` to inspect the grip and `--wall --wait 20` to
check the landing. Increase the wait if loading takes longer.
