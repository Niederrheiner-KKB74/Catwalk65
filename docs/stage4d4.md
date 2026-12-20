# Stage 4d4 - Street furniture, roadworks and camera timing

[PAL test disk](../releases/stage4d4/CATWALK65.D81) |
[Controls and rebuild](../releases/stage4d4/README.md) |
[Memory](memory_map.md) | [Hardware baseline](stage4d.md)

## Short press or long look

On a high platform away from a trellis, hold straight down and tap
fire 1 to fall through the current ledge. Ami crouches immediately.
The camera keeps its ordinary framing during the first 19 simulation
ticks. On tick 20 (about half a second at 40 Hz), holding down alone
starts the deliberate survey. Fire 1 on that tick takes priority.
Releasing down before the threshold resets the timer.

When already surveying the street, a drop waits for the camera to
return to Ami. At a trellis, down still means climb down. The street
and the stone roof remain solid. See [Stage 4d3](stage4d3.md) for the
trellis and roof controls.

## Walking the street

In Level 1, use the chairs and checked table at the bakery to reach
the awning. Level 2 opens with a flower cart. Both support Ami at the
same height. Jump diagonally towards the first trellis to catch it.

![Outdoor seating at the bakery](img/stage4d4-bakery.png)

The red and white barriers mark excavations in the pavement. Lamps,
cross-bracing and an exposed pipe make the cuts visible at different
heights. The tall sites have a deck above the barrier. A shorter one
stands in the narrow alley between the two jump walls.

![First excavation and the overhead deck](img/stage4d4-works.png)

Look for the puddle beside the drain between the bicycle and the
bookshop sign. Jump across it and use the sign to reach the next
canopy. In each half the puddle that was in front of the door at
X=832 has moved here, to X=528. It is still 24 pixels wide.

![Bicycle, drain and bookshop sign](img/stage4d4-books.png)

After the low roof, backtrack on the pavement to the entrance beside
the alley. The door is dry. Walk right past the cart and bin to the café.

![Dry entrance and florist cart](img/stage4d4-door.png)

![Wheeled bin and café seating](img/stage4d4-flowers.png)

The furniture and patrol routes stop short of the entrances. After
each roof the camera shows more pavement on the last storey so that
the newly clear landing areas are visible. Before the roof it keeps
the falling pot warning in view.

## Checks

All stills above are Xemu captures. The [facade checks](../tools/verify_facades.py)
read the packed tiles and collision data of each disk level. They
check all door bays, eight puddles, 18 furniture spans and the
barriers at four sites in Level 1 and six in Level 2.

The [movement tests](../tools/verify_mobility.py) check all five PAL
frame phases, release before the threshold, the drop on tick 20 and
the delayed survey. The [direct routes](../tools/verify_route.py)
take 2,168 ticks each and retain nine hearts. The full landing strip
is visible before all 24 and 28 descents on those routes. The separate
collection runs reach each door with all 23 items and 4,100 points.

For [Windows Xemu tests](stage2a.md#windows-xemu), the new stops are
`--bakery`, `--works`, `--books`, `--door` and `--flowers`. The door
replay checks Ami's position and energy after turning back. Use
`--drop`, `--look`, `--pot` and `--campaign` to test the camera and route.

## Physical MEGA65 checklist

- [ ] Check the 4D4 banner and select both levels.
- [ ] On a high sill, compare a quick down + fire 1 with a sustained
      down. Check a drop while returning from a survey.
- [ ] Check the first pot warning and the red and white barriers.
- [ ] Jump onto the sign and the bike rack. Backtrack after the first
      roof and check the entrance and the size of the dry landing.
- [ ] Check the canopy descent by the ice cream shop, the basket,
      the high roof and both doors at the ends of the levels.
