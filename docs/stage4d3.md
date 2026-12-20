# Stage 4d3 - Rooftops, drops and trellis jumps

[PAL test disk](../releases/stage4d3/CATWALK65.D81) |
[Start and rebuild](../releases/stage4d3/README.md) |
[Memory](memory_map.md) | [Hardware baseline](stage4d.md)

## A short practice route

Jump onto the first wooden bench and run towards the flowering trellis.
Jump diagonally up and right. Keep the stick there to catch the rungs.
Let go to hang, then climb until Ami is just below the suspended platform.
While still holding up, push diagonally left to leap onto the white sill.
Hold down and tap fire 1 to land on the platform below. For the biscuit,
face right and swat the pot before dropping.

![PAL replay of the approach, catch, jump and drop](img/stage4d3-trellis.gif)

The animation is a replay from the assembled game using the PAL test
renderer. The following stills are Xemu captures.

| Action | Joystick on port 2 |
|---|---|
| Catch a trellis | Hold up as Ami approaches it in the air. A fresh up press in reach also works. |
| Hang or climb | Centre the stick to pause. Use up and down along the vine. |
| Jump from a grip | Press fire 2, optionally with a direction. On a one-button stick push diagonally up from rest, or add left/right while climbing up. If the approach diagonal is still held, centre it first. |
| Leave without jumping | Push sideways from the grip. |
| Drop through one platform | Hold straight down and tap fire 1. Release fire before another drop. Down and fire 1 also release a grip. |
| Look below | Hold down alone on a high ledge away from a trellis. A drop requested during a scan waits for the camera to return. |
| Swat | Fire 1 without down. A crouched swat on solid pavement still works. |

## Across the roofs

The low alley takes two wall kicks, the high one four. Both roofs extend
all the way to a taller neighbour. The drainpipe marks its edge. Walk
back to the down arrow. The railing and gold studs mark the grating over
the fire escape. Stand under the arrow to drop through it. The stone
roof and the wall stay solid.

![The low roof ends against the next house](img/stage4d3-roof.png)

![The grating and the two landings below it](img/stage4d3-hatch.png)

The stair starts to the right of the arrow. Directly below it the next
landing is 112 pixels down. On the roofs the camera aims for screen Y=72
at Ami's feet. The full landing strip then fits at Y=184 through 191.

![Exit on the higher roof after the basket](img/stage4d3-tower.png)

## Verification

The [mobility checks](../tools/verify_mobility.py) drive the assembled
PRG and both disk levels. They cover the two roofs, solid lips, the
folding deck, four stacked drops with separate presses, a drop after a
camera scan, a single PAL-frame input and the complete route from the
bench to the biscuit. They also check catching all eight trellises
from either direction during ascent and descent.

The [display test](../tools/verify.py) follows 280 PAL frames of the
trellis sequence. The [route test](../tools/verify_route.py) checks
26 descents in Level 1 and 32 in Level 2. Both direct runs reach the
door in 2,168 ticks with nine hearts. The separate collection runs
reach each door with 23 items and 4,100 points. Other jump
paths remain possible and have not all been tested.

For the [Windows Xemu tests](stage2a.md#windows-xemu) use one mode
per run. The new stops are `--catch`, `--launch`, `--drop`, `--hatch`
and `--roof`. Use `--tower` for the second roof and `--campaign` for
a continuous two-level run.

## Physical MEGA65 checklist

- [ ] Check the 4D3 banner, both level starts and the automatic transition.
- [ ] Try a short diagonal jump past a vine and a sustained one towards it.
      Check hanging, climbing and jumping off with each control scheme.
- [ ] Swat the upper pot and drop onto the reward. Hold fire through
      landing and check that a second drop requires a new press.
- [ ] Walk to the drainpipe on each roof. Turn back, check the landing
      under the arrow, then drop. Try it once after looking down.
- [ ] Check that ordinary swats, the red knot, crouching and naps
      on the pavement still work.
