# Stage 4d2 - A street Ami can read

**MEGA65 hardware test** | [Disk](../releases/stage4d2/CATWALK65.D81) |
[Controls and rebuild](../releases/stage4d2/README.md) |
[Last hardware-confirmed version](stage4d.md)

## Design study

A player approaching a building should be able to answer three questions.
Where can I stand? What move will get me past the obstruction? Where
will I land if I step off? Here is how the research informed this street.

| Design principle and source | Decision for Ami |
|---|---|
| Give a level a central idea. [Koichi Hayashida interview](https://www.gamedeveloper.com/design/the-secret-to-i-mario-i-level-design) | Getting past roadworks by climbing the buildings ties together the bench, awning, gable and roof. The basket marks a break between climbs. |
| Introduce a move, develop it, vary it and give the player a finish. [Game Maker’s Toolkit via MCV](https://mcvuk.com/business-news/publishing/video-nintendos-level-design-secrets-in-four-steps/) | Practise jumps at street level, try two kicks in the first alley, cross a folding escape, then climb an extra storey after the basket. Use the terrace to stop and plan the descent. |
| Let the architecture explain the space. [The Level Design Book on environment art](https://book.leveldesignbook.com/process/env-art) and [wayfinding](https://book.leveldesignbook.com/process/blockout/wayfinding) | Give each opening a fixed bay. Reserve stripes for canopies, paw signs for jump walls and a red bow for the rope. A metal stair joins small rests between real exits. |
| Measure jumps against the character's movement. [Louis-Nicolas Dozois on level metrics](https://www.gamedeveloper.com/design/lessons-from-suzy-cube-measuring-up) | The 48px passage leaves Ami 24px of travel. A kick crosses that gap within the 14 forced movement ticks. The grip offers up to 26 ticks to press jump again. |
| Frame the player's next decision. [Itay Keren on side-scrolling cameras](https://www.gdcvault.com/play/1022244/Scroll-Back-The-Theory-and) | At the garden trellis, hold Ami's feet near screen Y=48 to 52. This leaves space for the landing 136px below, even on a 200px display. Check the last frame before each drop. |

These distances and timings are Catwalk65 design choices. Both levels
share the street for comparison. Level 2 changes the shop sequence,
collectibles and barriers. It adds a construction obstacle in each half.

## A walk through the street

1. **Find the first foothold.** Jump from bench to striped awning.
   The same bay sets the width of the glass or door surround and
   the walking surface. Braces fit on the two outer eight-pixel piers.
   The flowerpot above the shop shakes before it falls. A spent pot
   stays gone for the rest of the level, including retries.

![Shop entrance and the two awnings in Xemu](img/stage4d2-shop.png)

2. **Try the paw.** For the optional reward, climb the first trellis
   and jump from the suspended platform onto the sill. Face the pot
   and press fire 1. The biscuit appears on impact 48px below.
   Step off the sill and return along the platform to collect it.

![A biscuit waiting on the suspended platform](img/stage4d2-reward.png)

3. **Climb the alley.** Hold right on the metal deck, jump, release,
   then tap jump on each wall contact. Two kicks take Ami to the
   first terrace. The takeoff from the deck is separate. Follow
   the iron stairs down. At the next gap, face the red knot from
   the awning and swat. Wait for the escape to unfold.

![Entry to the first alley above the roadworks](img/stage4d2-alley.png)

4. **Explore above the main path.** The garden has two matching
   balconies with full-height doors. Windows stay in their own
   columns. Both floors fit in view at the top of the trellis.
   Away from a vine, hold down on an elevated platform for a deeper
   look. Release to return. The clock keeps running.

![Both garden landings in the same frame](img/stage4d2-garden.png)

5. **Repeat with a higher roof.** After the basket, make four
   alternating wall kicks. The stairs have intermediate rests.
   Only the actual residential floors have fire doors.

![The taller terrace and stairway](img/stage4d2-tower.png)

## Verification and physical playtest

The screenshots above are Xemu captures. All 17 selected Xemu tests
passed, including a continuous two-level run with 2,700 points,
nine hearts and three lives. The loader rejected 182 simulated errors.

| Assembled game replay | Level 1 | Level 2 |
|---|---:|---:|
| Direct route, ticks at 40 Hz | 2,156 | 2,156 |
| Visible descents on that route | 26 | 32 |
| Lowest landing in screen pixels | 180 | 180 |
| Items on separate collection route | 23 | 23 |
| Collection route score | 4,100 | 4,100 |

[Facade checks](../tools/verify_facades.py) read the disk tiles and
terrain. They sample awning edges, brackets, door hardware, glazing
and landings for 22 canopies, six residential balconies, three fire
exits and two terraces per level. Replays cover specific routes.
They cannot say whether a first-time player understands a sign or
finds the timing comfortable.

- [ ] On PAL hardware, check the 4D2 banner and select each level.
      Check the door surrounds, canopy supports and stair landings.
- [ ] Approach the alley without stopping. Are the marked faces easy
      to see? Try both up and fire 2 for the two climbs.
- [ ] At the upper garden balcony, inspect the lower landing before
      moving. Check the stairs after the higher terrace as well.
- [ ] Return after losing a life. Check the spent danger pot and the
      uncollected biscuit. Collect the reward only once.
- [ ] Check the rope, basket, automatic level change, M and X.
