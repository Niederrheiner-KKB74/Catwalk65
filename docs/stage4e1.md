# Stage 4e1 – Ducking under a crow

[CW65-4E1.D81](../releases/stage4e1/CW65-4E1.D81) · [Hardware checklist](../releases/stage4e1/README.md) · [Stage 4e](stage4e.md)

Confirmed on a physical MEGA65 at `d64ed723c6f77c230528b9bb9e719ceadafac12d`
with `CW65-4E1.D81`. The camera worked as intended during the hardware test.
Press **3** at the armchair to go straight to the street.

![Roof crow crossing over Ami, returning and landing before she stands](img/stage4e1-dodge.gif)

## Holding down

Ami crouches immediately. Previously, a long press took the camera down
to the pavement and skipped the rest of the movement and enemy update.
The bird stopped in mid-air. Releasing the stick resumed its attack as
Ami stood up.

The camera now follows the updated game state. A roof crow keeps Ami's
paws at row 116 during a stationary dodge. At EIS the view shifts up to
include the higher perch, with the paws at row 160. The bird continues to
fly. The view stays steady through the short rest between consecutive
attacks. The highest part of the window bird's return can briefly pass
above the screen after it has cleared Ami.

![Roof dive in PAL Xemu](img/stage4e1-roof-dodge.png)

![Diving from the upper window at EIS](img/stage4e1-eis.png)

## Checking the landing

Away from a dive, holding down alone on a high platform for 20 ticks
(half a second) eases the view towards the next landing. Ami's paws
usually stop at row 64. That leaves 32 pixels above even her standing
pose, clear of the HUD. A steep drop which already shows the landing
can retain its existing row 56 framing. The camera moves at most six
pixels per tick during a stationary look and return. Releasing the stick,
moving or using down with fire 1 takes effect immediately.

![Holding down on a sill with the next landing in view](img/stage4e1-scan.png)

## Checks

From `build/`, run the following after building the disk.

- `python ../tools/verify_dodge.py` checks the delay and a 300-tick
  hold in every world. It follows eight elevated crows over 3,770 PAL
  frames, including both approach directions, late ducks, repeated
  dives and standing up after the bird has passed.
- `python ../tools/verify.py --quick --dodge` reconstructs the roof
  animation above from the assembled renderer for 130 PAL frames.
- `verify_mobility.py` checks all five PAL input phases and a drop
  after a long hold. `verify_route.py` checks movement while the camera
  returns. `verify_trails.py` replays the full journey.
- The PAL Xemu test modes `--roof-dodge`, `--roof-safe`, `--eis`,
  `--eis-return`, `--scan` and `--look` cover the two attacks, the
  release and the short survey. All three stills on this page are
  captures from the test disk.

The PRG uses nine fewer resident bytes than Stage 4e. CORE and LEVEL1
are unchanged. There are 878 free bytes below $6700.
