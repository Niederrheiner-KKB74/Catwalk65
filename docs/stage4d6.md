# Stage 4d6 - Rat patrol

[Hardware test disk](../releases/stage4d6/CATWALK65.D81) · [Controls and build instructions](../releases/stage4d6/README.md)

Stand at the start of Level 1 and watch the rat pass the chairs.
Follow a planted paw against a joint in the paving. Each diagonal
pair supports the body in turn. The other pair swings forward.

![First patrol at PAL speed](img/stage4d6-rats.gif)

## Change

In 4d5 the rat moved two pixels every other simulation tick. Its pose
changed only every fourth tick. A planted paw slid along the ground
before the next pose could move it back.

The renderer now selects one of eight poses from the horizontal
position in two-pixel units. Leftward travel reverses the phase and
uses mirrored art. A paw retracts two pixels relative to the body
on each step of the stance. The stride still spans 16 pixels.
The rat has the same patrol limits, speed, hit box and swat behaviour.

Only the rat cels changed in the FOES bank. The five flowerpot poses
follow them eight slots later. The scenery, gameplay records and
[4d5 controls](stage4d5.md) are unchanged. Only the CORE identifier
and header checksum differ in the two level files. Keep them with
the matching CORE and PRG on the disk.

## Verification

Run `python ../tools/verify.py --preview` from build. The GIF samples
the assembled game through the CPU and display model at 50 Hz.
Over 180 PAL frames the test checks all 16 poses, facing, held frames
and the two paw colours in the composed display. Across consecutive
steps with the same pair planted the world positions must be identical.
The test exercises 28 such steps heading right and 25 heading left.

A separate sweep of both directions checked 748 position and facing
combinations per level. All eight Xemu stops passed, including a full
two-level run with nine hearts and three lives. The loader rejected
182 simulated errors. The clean build matched both release hashes.

## Physical MEGA65 checklist

- [ ] Check the 4D6 banner and the first patrol in both directions.
- [ ] Watch for sliding at the chairs and the turn by the trellis.
- [ ] Walk alongside a rat with the camera moving, then swat it.
- [ ] Check both pots, including the warning and debris, and select Level 2.
