# Stage 4d – Above the street

**Stable.** The owner confirmed build `7511023` on a physical MEGA65 on 2026-12-20.

 [Disk](../releases/stage4d/CATWALK65.D81) ·
[Start and rebuild](../releases/stage4d/README.md) ·
[Memory map](memory_map.md) · [Previous hardware baseline](stage4c.md)

The street is still one continuous 4,096-pixel level with one basket
halfway along it. Each half introduces three climbs. Level 2 closes
two more passages under the last shop awnings. The piers physically
stop Ami even when crouching or invulnerable. The glass inset marks
a barrier. It costs no health. Puddles still cost a heart.

## Finding the route

1. **The window.** Jump onto the first two awnings. A pot with a
   warning mark wobbles for 36 ticks and drops to the awning. Wait to
   the side or get onto the white sill. A hit from below the sill costs
   one heart. Walk away to rearm it. The flowering trellis also leads up.
2. **The treat.** Climb the first trellis all the way up. Walk a few
   pixels left, jump left to the striped awning and then onto the white
   sill. Face the flowerpot and tap fire 1. Its harmless fall exposes
   a paw biscuit. Step into it for 300 points and one heart, capped at
   nine. Each level has two such pots among the five biscuit sites.
3. **The arrow.** From the second awning beside the tall pier, hold
   right and jump. Release the jump button and press again against the
   wall near the apex. Ami kicks left onto the balcony. Walk right and
   jump once more to clear the cap. Fire 2 makes it easier to keep
   holding right. With a one-button stick, use two distinct up presses.
4. **The rope.** At the next shop, face the red knot near the right
   edge of the awning. Tap fire 1 to lower the fire escape. It becomes
   a one-way platform after ten ticks. Jump onto it, then onto the pier.
   Open escapes and revealed or collected treats survive a lost life.
5. **The view.** The short descents have intermediate steps. To inspect
   a deeper drop, hold down alone for about 0.4 seconds on a high
   ledge away from a vine. The camera pans to street level. Release
   to return to Ami. Movement and encounters wait during the scan.
   The five-minute timer continues. Down on a vine still climbs down,
   and down on the basket still saves.

![Ami below a flowerpot on the upper window sill](img/stage4d-sill.png)

![Balcony reached with a wall kick](img/stage4d-kick.png)

![Red knot at the canopy edge](img/stage4d-knot.png)

![The lowered fire escape across the alley](img/stage4d-escape.png)

## Hardware checklist

- [ ] Check the 4D startup banner and both title selections. Change
      levels back and forth. Watch for BASIC showing through the load.
- [ ] Wait under the wobbling pot, then avoid it on another attempt.
      Check the warning, single damage and clean background after impact.
- [ ] Swat the upper pot from either side. Check the biscuit, the score,
      healing and the absence of duplicate awards after a retry.
- [ ] Try the kick with up and with fire 2. Check that the balcony is
      easy to spot during the approach and the wall contact is readable.
- [ ] Cut the rope and watch the entire swing. Walk across, go back
      and retry. The other half must still have its own unopened escape.
- [ ] Check the route from the upper terraces, in both directions.
      Hold down and release on a high ledge. Watch for stale glyphs,
      jumping camera movement or input that could carry Ami over an edge.
- [ ] Save at the middle basket, lose a life and finish from there.
      Check the level transition, retained totals, new clock and closed
      escapes. Check both additional barriers in Level 2.
- [ ] After losing every life press fire for the title. Check M during
      play and X to BASIC. Try a second RUN.

## Implementation and verification

CWLV v2 still has five level members. The 22 collision pages and their
48-byte index occupy 5,680 bytes per level. CORE adds three pot poses.
The ladder uses the eight spare pickup glyphs. Both halves share the
same action coordinates relative to the midpoint. These coordinates
are fixed in the PRG for this stage. Future worlds must supply matching
sites or introduce level records for them.

| File in the D81 directory | Bytes |
|---|---:|
| CATWALK | 12,764 |
| CORE | 64,962 |
| LEVEL1 | 31,238 |
| LEVEL2 | 31,519 |

The D81 uses 555 data blocks and leaves 2,605 free. The PRG ends at
$51DA. The old disk and individual members are incompatible with this
build. Start with the complete image.

Run the [rebuild checks](../releases/stage4d/README.md) from a clean
checkout. The PAL input replay in verify_route.py drives both levels
from the origin to the door without moving the player in test code.
It measures each landing against the last displayed camera position
before the feet leave the platform, including horizontal position and
the full eight-pixel landing strip. On this route the lowest landing
starts at screen Y=176. Optional jumps are not exhaustively enumerated.

| CPU replay | Level 1 | Level 2 |
|---|---:|---:|
| Simulation ticks to the door at 40 Hz | 2,134 | 2,139 |
| Mandatory street barriers | 6 | 8 |
| Wall kicks on the direct route | 2 | 2 |
| Descents with the full landing strip visible | 25 | 31 |
| Hearts remaining on a fresh direct start | 8 | 7 |
| Pickups on the separate collection route | 23 | 23 |

The collection replay reaches each door on one life with 4,100 points
and nine hearts. The camera, wall, climbing, sneak, parallax, enemies,
lives, naps and BASIC exit tests are separate scripts in tools. The
current verify.py preview exercises pot hits and misses, the biscuit,
the moving deck, RRB poses, HUD offsets and both POTX polarities.
Historic named routes for older streets require their matching checkout.

For [Windows Xemu](stage2a.md#windows-xemu) use the current build and
`--wait 20`. Run one mode per invocation. The new stops are `--pot`,
`--sill`, `--biscuit`, `--look`, `--kick`, `--knot` and `--escape`.
The screenshots above are Xemu captures. Use `--campaign` for the
two-level run through the automatic disk change and `--level-back`
to check manual switching. On the release image those nine modes and
`--collect`, `--collect2`, `--nap` and `--exit-level2` passed. The full
run ended with 2,700 points, six hearts and three lives. The emulator
results still require a test on the owner's MEGA65.
