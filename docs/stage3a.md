# Stage 3a — Wall jumps

**Stable.** On 2026-12-19 the owner confirmed
[build 098d8d3](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/098d8d30cc071a9490dd49372920446cfe6c1c3d)
in Xemu and on a physical MEGA65. The wall jumps work as intended and
the input window feels right. The owner requested a more natural
animation, particularly when sliding. The original release files and
their test notes remain unchanged.

[Disk](../releases/stage3a/CATWALK65.D81) · [Checksums](../releases/stage3a/SHA256SUMS) · [Roadmap](roadmap.md) · [Design](design.md) · [Memory map](memory_map.md)

![Ami springs from the paw-marked bakery wall to the higher green awning](img/stage3a.gif)

## Physical MEGA65 checklist

1. Mount the Stage 3a D81 as drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Look for `CATWALK65 3A - ATTIC OK`,
   the nine file names and `DMA AND CHECKSUMS OK`. Start with fire 1
   on joystick port 2, leaving fire 2 released on the title screen.
2. **Street 1, bakery.** Jump right onto the first low red awning.
   Stand near its left end. Jump left towards the paw prints, then
   release fire 2 and keep holding left. Ami should slow to a slide.
   Press fire 2 again as she reaches the wall or starts to slide.
   Centre the stick or steer right during the rebound. Aim for the
   green and cream awning above the bakery sign.
3. Repeat with up instead of fire 2. Holding jump on the way in
   should give only the first jump. Releasing alone should do nothing.
   Check whether the time to press again feels comfortable. After
   the initial push, steering back towards the wall should work.
4. **Street 2, flower shop.** Near the end of the second street,
   jump onto the iron balcony to the right of the puddle. From its
   right half, jump right at the paw prints and spring left onto the
   green awning. Check for stray pixels and a steady top HUD line.
5. The original route remains open. Jump under the bakery wall from
   the pavement, collect a fish on the usual route, cross the bins in
   streets 3 and 6 and try a long fall. Bins and awnings should never
   give a wall jump. Check the door in street 8 and restart with fire 1.
6. Press X to return to BASIC. To compare the peak raster span with a
   previous run, enter the following commands before the next `RUN`.

```basic
BANK 0
PRINT PEEK(46592)+256*PEEK(46593)
```

The counter measures logical PAL lines modulo 312. Record the route
along with the value. The [Stage 2j reading of 92](stage2j.md#physical-mega65-result)
came from a separate game on hardware.

## Disk space

| Measure | Stage 2j | Stage 3a |
|---|---:|---:|
| Program bytes | 8,083 | 8,083 |
| Nine packed SEQs, bytes | 73,084 | 74,167 |
| Used data blocks including program | 324 | 327 |
| Free data blocks | 2,836 | 2,833 |

The disk contains one level. The same Stage 3a assets without packing
would use 1,526 blocks including the program. Trial disks still hold
ten copies of the packed assets, or eleven if both actor files are
shared. Actual capacity depends on the artwork and future audio.

## Verification

- A clean build reproduced both release binaries. The loader expanded
  74,167 bytes to 378,240 bytes, verified all destinations and rejected
  all 48 simulated failures, including 13 malformed WZ streams.
- The CPU tests covered both walls, a fresh press on the first contact,
  a one-frame PAL tap, the four-tick grace period, fourteen outward
  steps, steering, the same-side lock, an opposing test wall and reset.
  A 150-frame PAL replay with fire 2 generated the animation above.
  The second route reached the green awning at X=932, feet Y=584 from
  the starting point with all three hearts.
- The collision tests checked 49,152 cells, 98 one-way spans, both bins,
  all eight puddles and all eight roof routes. The camera, parallax,
  both POTX polarities and BASIC return from all four states passed.
- All 21 Windows Xemu modes passed on the release disk. The keypad
  up route landed at X=108, feet Y=584 with three hearts, zero fish
  and cleared wall state. The peak was 22 logical PAL lines on this
  route, 29 during the long fall and 30 at the summit. These are
  emulator readings. The HUD matched Stage 2j in all 16 comparable
  scenes. All four exits reached BASIC and accepted `PRINT 12345`.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or place the jar in
`tools/bin`.

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_wall.py
python3 ../tools/verify_collision.py
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_camera.py
python3 ../tools/verify_parallax.py
python3 ../tools/verify.py --perf
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage3a/SHA256SUMS
```

For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu).
Add `--wall --wait 20` to play the bakery route using keypad up for
jump. Increase the wait if startup takes longer. The test checks the
landing, health, cleared wall state, screen, camera and collision data.
The other twenty modes are listed in the [Stage 2j instructions](stage2j.md#reproduce).
