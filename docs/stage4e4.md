# Stage 4e4 – Toffi and the new crossings

[CW65-4E4.D81](../releases/stage4e4/CW65-4E4.D81) · [Hardware checklist](../releases/stage4e4/README.md) · [Memory map](memory_map.md)

Confirmed on a physical PAL MEGA65. Rides work, with noticeable judder while carrying Ami.

## What Toffi sees

| At the armchair | Just before the flash |
|---|---|
| ![Toffi asleep on the chair back while Ami sleeps on the cushion](img/stage4e4-title.png) | ![Toffi raises his head and watches Ami at the glowing flap](img/stage4e4-watch.png) |

Toffi sleeps through the first sparks and Ami's leap off the chair.
Ami stops at the flap. Toffi stirs, opens his green eyes and looks
down towards her. He stays awake when the flash takes her away.

## Four new rides

Jump onto the moving surface as it approaches. Let go of the joystick
to ride, then jump towards the landing. The garden swing keeps its
original arc. The new platforms have horizontal paths with a gentle
turn at either end. Their routes are optional.

| Forest | Courtyards |
|---|---|
| ![Ami on the first flowering lily pad](img/stage4e4-lily.png) | ![Ami on a suspended wooden platform](img/stage4e4-yard-rail.png) |

The two water lilies cross the first and last ponds. The high paths
remain open. In the courtyards, drop down just beyond the first wall
to find the narrow bank and a suspended maintenance platform.

## East of the basket

| Bookshop | Market |
|---|---|
| ![The striped work cradle carries Ami to a high fish](img/stage4e4-cradle.png) | ![The covered market by the ice cream and tea shops](img/stage4e4-market.png) |

From the high sill at the bookshop, catch the striped cradle. Jump from
its right end to collect the fish above the window. Farther along,
balconies lead to the laundry line. The covered market has a clock
above its entrance. The next building site has a taller barrier with
a second step. A green arcade leads towards the garden gate.

Each half now has its own collision data. Probing a surface on the
other side of the basket swaps seven pages from Attic RAM. This works
in either direction without a disk read. The new art shares the
existing tile banks. To keep all the residents visible, the cradle
borrows the ten western fish slots while they are off screen.

## Home again

![Ami and Toffi curled up together on the cushion](img/stage4e4-home.png)

The chair back is empty. The two cats sleep side by side on the cushion.
Fire 1 returns to the title.

## Verification

Run the scripts from `build/` after running `python tools/build.py` from
the repository root.

- `verify.py --quick --home` checks the eight room images and all 249
  departure frames against the indexed source art. `verify_trails.py`
  checks that Toffi stays asleep until Ami reaches the flap.
- `verify_floats.py` compares 128 poses and 512 viewport positions
  with the assembled drawing code and plays each crossing in both
  directions. `verify_swing.py` covers the original swing and recovery.
- `verify_pickups.py` takes all 46 street rewards by joystick on one
  life. The run enters the gardens with nine hearts and 8,650 points.
  `verify_route.py` checks the two-way transition at the basket, all
  four guide encounters and 51 visible street descents.
- The separate full-story replay in `verify_trails.py` returns home
  with three lives, nine hearts and 9,030 points. It checks all 89
  descents from the last grounded view. This test runs the assembled
  code on an emulated CPU with simulated DMA.
- `verify_storage.py` checks both streets and all three trail maps.
  The cold loader test read 416,773 bytes from CORE and LEVEL1. The
  metadata checks rejected 153 invalid headers. Additional fault tests
  covered missing Attic RAM, disk faults and damaged new members.
- The pictures above are individual PAL Xemu captures of the release disk.
  The corresponding modes of `tools/xemu_smoke.py` are `--title`,
  `--watch`, `--lily`, `--yard-rail`, `--cradle`, `--market` and `--home`.
  The transition tests also cover the forest, courtyards and street
  exits, the original swing and a second RUN after returning to BASIC.
