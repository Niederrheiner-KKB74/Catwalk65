# Stage 3b — Climbing

**Stable.** On 2026-12-19 the owner confirmed
[build c46f8ea](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/c46f8ea07cb96f1f8e257a7a72fdc9e80bbcef49)
in Xemu and on a physical MEGA65. Climbing and the transitions to
jumping work as intended.

[Disk](../releases/stage3b/CATWALK65.D81) · [Checksums](../releases/stage3b/SHA256SUMS) · [Design](design.md) · [Memory map](memory_map.md)

![Ami climbs past the bakery awning, stops, reaches the balcony and returns for the fish](img/stage3b.gif)

This replay uses the assembled program with a CPU and display model.
It shows every other PAL frame at game speed. The first trellis is
beside the bakery door. Seven others connect awnings and balconies
further along the street. All previous paths remain open.

## Joystick port 2

| Input | Effect |
|---|---|
| Straight up or down | Catch a trellis, even in flight, if there is room in that direction |
| Hold up or down | Climb at 80 pixels per second through intermediate platforms |
| Centre the stick | Keep the current grip and height |
| Left or right | Step onto a platform at paw height or let go in mid-air |
| Fire 2 | Jump, with optional steering, including from a stationary grip |
| Fresh diagonal up | Jump from a platform or off a trellis |
| Fire 1 | Start, swat or restart |
| X | Return to BASIC |

On a platform away from a trellis, straight up still jumps. At the
top, release up before pressing again to jump. If Ami is already
holding up while passing a trellis, briefly centre the stick and
press up again to grab it. Her centre must be inside the two edges.

## Physical MEGA65 checklist

1. Mount the complete Stage 3b D81 as drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check for
   `CATWALK65 3B - ATTIC OK`, ten names ending in `AMIWALL` and
   `DMA AND CHECKSUMS OK`. Leave fire 2 released and press fire 1
   to start.
2. **Grip and rest.** Walk right and swat the rat. Stop under the
   flowering trellis beside the bakery door. Push straight up, then
   centre the joystick below the first striped awning. Ami should
   hang still. Swat, then reverse direction a few times.
3. **Both ends.** Keep climbing past the fish to the iron balcony.
   Check the top HUD line, scrolling and transition to standing.
   Press down, pass through the awning and return to the pavement.
   Holding the direction at an end should leave Ami standing.
4. **Exit and jump.** Climb again and steer left as Ami's back paws
   reach the fish awning. Walk left to collect the fish. Try a jump
   away with fire 2 and a direction, then a fresh diagonal up from
   a resting grip. Try catching the trellis during a fall.
5. **Other streets.** Jump from the first low red awning towards
   the bakery paw marks and check the usual wall slide and rebound.
   On street 3, start climbing from the awning with the fish and
   check that Ami crosses the upper storey without a jump or flicker.
6. Press X during a climb. Check the BASIC prompt and try `RUN`
   again. To record the peak raster span before restarting, enter
   `PRINT PEEK(46592)+256*PEEK(46593)`.

## Build and verification

- The clean rebuild reproduced both binaries. The ten WZ streams
  expand from 81,777 to 429,184 bytes. The entire disk uses 359 of
  3,160 data blocks, up from 344 in Stage 3a1. The loader verified
  all ten files and rejected 51 simulated errors.
- [Climbing checks](../tools/verify_climb.py) cover all eight
  trellises in both directions, odd entry heights, the grip boundary,
  both ends, held and one-frame inputs, a mid-air pickup, stepping
  onto a ledge, jumping, swatting and reset. The port 2 replay
  reaches the balcony and comes down for the first fish in 420
  PAL frames.
- All 116 prior poses, rats, colours, collision cells and parallax
  layers match Stage 3a1. The only foreground changes are inside the
  eight trellises. The two-wall comparison with Stage 3a matched all
  18,000 PAL samples. The pixel test covers 132 poses at each of
  eight vertical offsets, including the 16 new poses in AMIWALL.
- All 24 Windows Xemu tests passed in PAL mode. With the stick
  centred at X=208, Ami held pose 118 at Y=680. On the balcony she
  stood at Y=528 with the camera at Y=440. The emulator recorded
  peaks of 17 and 26 logical raster lines on those two routes and
  29 across the suite. Comparable HUDs matched Stage 3a1. All four
  exits returned to BASIC and accepted `PRINT 12345`. The raster
  measurements come from Xemu.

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
sha256sum -c ../releases/stage3b/SHA256SUMS
```

For just the bakery trellis replay run
`python3 ../tools/verify.py --trellis-preview` from the build
directory. For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu).
Use `--trellis --wait 20` to check a resting grip and
`--trellis-top --wait 20` for the landing. The older `--climb`
route still uses jumps. Increase the wait if loading takes longer.
