# Stage 4d13 - Toffi shows the way

[PAL test disk](../releases/stage4d13/CATWALK65.D81) | [Build and controls](../releases/stage4d13/README.md) | [Memory map](memory_map.md)

Stage 4d12 is the hardware-confirmed baseline. This test combines Toffi
and the two crow changes on one disk.

## Following Toffi

![Toffi leads Ami up from the bakery table](img/stage4d13-toffi.gif)

Toffi sits on the table by the first bakery. Look for his green eyes,
dark mask, pale chest and bushy tail. He watches Ami, turns towards the
awning and crouches before jumping. If Ami stays on the pavement, he
waits above her. Jump onto the table and then the awning. Toffi leads
on to the sill, looks back and slips inside, tail last.

The same pair of climbs appears on either side of the midpoint.
Toffi starts at the table outside the bakery or florist and on the
roof of the tea van before the second works in each district. The
van route leads up to a balcony. Follow as far as the outdoor landing.
The window and balcony door are for Toffi alone. The small cellar
opening at the first cafe still takes Ami to the bonus room.

Toffi has no hit box. He cannot take a reward, trigger a pot, block a
jump or change the score. Approaching, leaving and returning during a
life preserves his progress at each stop. A fresh spawn resets him.

## More time to duck

![Crow on the bicycle rack, rooftop aerial and upper window](img/stage4d13-perches.png)

The four pavement crows start from the bicycle racks again, at local
X 416 with feet at Y 696. Each rack and roof attack crosses a 48-pixel
height difference. The four EIS birds still start at Y 448, one floor
above the walkable sill. Their attack now gives Ami substantially more
time on that sill.

| At 40 simulation ticks per second | Bicycle rack or aerial | EIS window |
|---|---:|---:|
| Warning | 12 ticks, 0.30 s | 28 ticks, 0.70 s |
| Lowest point from trigger | 27 ticks, 0.675 s | 58 ticks, 1.45 s |
| Clearance above the attacked surface | 18 px | 18 px |

When Ami stops on the lower EIS sill, the view rises to show the
attacker. Walking brings the normal landing view back. Holding DOWN
keeps her tucked during the swoop and postpones the usual look-down
until the bird has passed. DOWN plus fire 1 still drops straight through
the sill. In the stationary test 30 pixels left of the bird, the first
possible hit is on tick 50. Ducking on that tick saves the heart.

![Ami ducks under the EIS crow in PAL Xemu](img/stage4d13-eis.png)

## Checks

The display tests decode the assembled game's screen data for the
animation and perch details above. They compare Toffi's pixels on
both sides of the glyph bank boundary, both jumps and the two frames
after the landing, his wait and his exit. The tests also check a fresh
spawn, all twelve crow perches, two attack directions and recovery
after a swat. The full route takes 4,360 simulation ticks with nine
hearts and 52 visible descents. The separate collection route takes
all 46 street rewards. The scoring rules are unchanged.

## Physical MEGA65 checklist

1. Mount the matching disk and enter `LOAD "CATWALK",8` and `RUN`.
   Confirm the 4D13 banner. On the title screen compare Toffi's green
   eyes with Ami's blue ones. Check the tail against the shop window.
2. Walk towards the bakery. Wait below the awning, then follow Toffi.
   Check the jump, the pause and the last glimpse of his tail.
3. At the bicycle rack, try ducking under the crow and swatting it.
   Watch it settle back on the rack. Check an aerial on the roof too.
4. Climb the pipe by the laundry line, cross it and jump right to the
   upper EIS window. Drop to the lower sill. Pause, watch the warning
   and hold DOWN through the dive. Check that all hearts remain and
   that the camera shows the landing again when walking away.
5. Find the tea van before the next major roadworks. Check the balcony
   route and watch for stray pixels along both screen edges. Save at
   the basket, retry, finish the street and return to BASIC with X.
