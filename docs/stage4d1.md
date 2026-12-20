# Stage 4d1 - The alley and the flowerpots

**Hardware test.** [Disk](../releases/stage4d1/CATWALK65.D81) |
[Start and rebuild](../releases/stage4d1/README.md) |
[Memory](memory_map.md) | [Stable Stage 4d](stage4d.md)

## Where to go

From the first shop, jump onto the wooden bench and the striped
awning. The lower pot shakes for 36 ticks. Move aside or jump onto
the sill. Once it falls, the window stays empty for this level,
including after a miss or a lost life. The two halves are independent.

For the optional biscuit, climb the first flowering trellis. Jump
left to the balcony with the double doors, then up to the white
sill. Face the pot and tap fire 1. It breaks 48 pixels lower. Wait
on the sill to see the biscuit, then step off the left edge and
return along the balcony. It awards 300 points and one heart up to
nine. A retry preserves the pending reward and any collected items.

![Biscuit below the empty sill](img/stage4d1-reward.png)

Follow the bench and awning to the metal deck over the roadworks.
Stand against the right brick edge marked with paws. Hold right,
jump, release and press jump again on each contact. Fire 2 makes it
easy to tap without changing direction. The sequence of pushes is
left, right, left, right. The first jump from the deck is separate.
The grip lasts up to 26 ticks (0.65 seconds) before the slide.
A held button cannot trigger a second jump.

![Metal deck at the alley entrance](img/stage4d1-alley.png)

![Ami holding the left corner](img/stage4d1-grip.png)

![Arrival on the eastern terrace](img/stage4d1-kick.png)

Walk right down the iron landings. At the next gap, face the red
knot from the shop awning and swat it. Wait for the fire escape to
finish folding before jumping onto it. Level 2 has one extra
construction barrier per half. Hold down away from a trellis on an
elevated platform to inspect the street. The timer continues.

## Checks on the release disk

The CPU replay drives the assembled PRG with joystick samples and
checks the entire landing strip against the last displayed viewport
before each descent. The lowest landing starts at screen Y=176.
These measurements cover the direct route. Optional jumps are not
exhaustively enumerated.

| Direct route | Level 1 | Level 2 |
|---|---:|---:|
| Ticks at 40 Hz | 2190 | 2195 |
| Wall kicks | 8 | 8 |
| Visible descents | 30 | 36 |
| Hearts remaining | 9 | 9 |

The separate collection replay reaches each door with all 23 items,
4,100 points, nine hearts and three lives. Collision checks cover
49,152 cells and 74 one-way spans in Level 1. The PAL display tests
include the alternating jumps at two speeds, every pot and folding
phase, HUD, cache and RRB poses. The two-level Xemu campaign finished
with 2,700 points, nine hearts and three lives. The images here are
Xemu captures. For the [Windows Xemu tests](stage2a.md#windows-xemu),
run one mode at a time with `--wait 20`. Use `--alley`, `--grip`,
`--kick`, `--pot`, `--sill`, `--reward`, `--biscuit`, `--look`,
`--knot`, `--escape` or `--campaign`.

## Physical MEGA65 checklist

- [ ] Check the 4D1 banner, title selection and both shop fronts.
- [ ] Pass the first falling pot, return and retry after losing a life.
      The pot must stay gone. Check the second half independently.
- [ ] Hit the high pot from either side. Wait for the shards and biscuit
      on the lower balcony. Collect it once and verify the points.
- [ ] Try the alley with up and fire 2. Check the grip timing, roof exit
      and visibility of each lower landing on the way down.
- [ ] Cut the knot, use the basket and finish both levels. Check the
      automatic loader, M for the title and X for BASIC.
