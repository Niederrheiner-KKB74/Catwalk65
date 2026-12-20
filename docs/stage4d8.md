# Stage 4d8 - Window hazards and hidden biscuits

[Hardware test disk](../releases/stage4d8/CATWALK65.D81) · [Controls and build instructions](../releases/stage4d8/README.md)

Each street now has eight automatic hazards and twelve pots within
paw reach. Three pots stand on each walkable roof. The other six
sit on window sills. Every biscuit starts hidden. Five of the twelve
pots reveal one each, while seven leave only shards. The two streets
use different reward assignments.

![Ami on the first roof](img/stage4d8-roof.gif)

## Play

Approach an automatic hazard along the lower awning. The pot shakes
for 36 ticks and falls. Move aside to avoid losing a heart. Each
released hazard stays broken, even after a retry.

Stand by a pot on the roof or a sill, face it and swat with fire 1.
The fall ends on the first supporting surface, between 48 and 248
pixels below. A biscuit can be collected only after the impact. It
remains on the lower surface until collected. Each biscuit is worth
300 points and restores one heart up to the nine-heart limit.

Walk back to the grating, look down and drop through one ledge at a
time. A lost life preserves shards and unclaimed rewards. A new game
or level resets the pots. There is one automatic and one paw-driven
fall animation available at a time. Let a pot shatter before swatting
the next one.

![Two landings after two swats on the first roof in Xemu](img/stage4d8-hatch.png)

## Implementation and verification

- The build checks that every impact fits the first lower platform.
  Slot order binds the two level tables to the same twelve sites.
- The eight hazards share one guarded RRB pair. The twelve swattable
  pots use transparent tiles from the existing clay artwork. The
  build bounds all simultaneous composites at 58 of 64 cells.
- `verify_pots.py` checks both directions, misses, impact timing,
  hidden pickups, empty pots, healing, retries and all eight hazards.
- `verify_pickups.py` reaches home with all 23 items and 4,100 points
  on a single life in each level. The ordinary route in
  `verify_route.py` triggers six hazards in Level 1 and eight in
  Level 2. Both runs reach the door with all nine hearts.
- `verify.py --pots` checks the pixels in flight and after impact
  against the original clay artwork, including the 248-pixel fall.
- All 20 Xemu scenarios passed across the final disk runs. The
  advance test takes the first rooftop biscuit and enters Level 2
  with 1,600 points. The carry test avoids that biscuit and starts
  Level 2 with 1,300 points, two lives and eight hearts. The loader
  rejected 182 simulated errors.
- The roof preview uses joystick input and the CPU display model.
  The screenshot below the instructions comes from Xemu. A clean
  build matches both release hashes.

## Physical MEGA65 checklist

- [ ] Check the 4D8 banner and the warning before each fall.
- [ ] Try all three pots on each roof, then inspect the lower landings.
- [ ] Swat from either side. Look for an empty pot and a biscuit.
- [ ] Return after losing a life. Check shards and remaining rewards.
- [ ] Switch levels and confirm the biscuit locations change.
