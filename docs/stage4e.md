# Stage 4e – The glowing cat flap

[PAL test disk](../releases/stage4e/CATWALK65.D81) · [Controls](../releases/stage4e/README.md) · [Memory map](memory_map.md)

**Awaiting a physical MEGA65 test.** [Stage 4d15](stage4d15.md) remains the confirmed version.

![Ami wakes and approaches the glowing cat flap](img/stage4e-prologue.gif)

Ami is asleep in her armchair when the cat flap begins to sparkle.
She wakes, jumps down and walks over for a closer look. A flash of
light leaves her deep in the forest. The journey home begins there.

The preview above uses the game's own room cells, poses and PAL timing.
The stills below are captures from Xemu. See also the
[title](img/stage4e-title.png) and [glowing flap](img/stage4e-intro.png).

## The route

Each new world has four sections. The street retains all sixteen.
The three shorter routes are a first playable pass for testing the
jumps, signs and pacing before extending them. Each has one basket,
ten fish, two biscuits, five plastic coils and eight patrols. Biscuits
on these routes are visible. The street keeps its hidden biscuits.

| Key | World | Width | What to look for |
|---|---|---:|---|
| 1 | Forest | 2,048 px | Mossy branches, vines, a narrow gap between trunks and three streams |
| 2 | Courtyards | 2,048 px | Wooden platforms, ladders, rats and a longer wall climb |
| 3 | Street | 8,192 px | Toffi, the bakery, tea stalls, alleys, cellar and roadworks |
| 4 | Gardens | 2,048 px | Rose trellises, water lilies, hedgehogs and the way home |

### 1 · Forest

![Forest entrance with a hedgehog](img/stage4e-forest.png)

Use the low branch to cross the first stream. At the two trunks
marked with paw prints, jump against a wall and jump again on contact.
On the final stretch, a climb leads to an upper crossing. The hedgehog
has sixteen walking poses and shares the ground patrol behaviour.

![Ami reaches the upper branch](img/stage4e-forest-shaft.png)

### 2 · Courtyards

![Courtyard entrance at sunset](img/stage4e-courtyard.png)

Move from the crate to the ladder. The next shaft takes four wall
jumps on the replay route. Stop at the basket near the middle to
check the restart point. Cross the last stretch above the water.

### 3 · Street

![Ami reaches the bakery after the courtyards, with 2300 points](img/stage4e-yard-end.png)

Toffi waits above the bakery. Follow him to the first alley or
explore the [existing street routes](stage4d15.md). This capture
shows the points carried over from a direct courtyard start.
The ground exit beyond the last shops now leads to the gardens.

### 4 · Gardens

![Garden path, first trellis and greenhouse](img/stage4e-gardens.png)

Climb the first trellis and reach the upper walkways above the pond.
Watch the hedgehogs on the return to ground level. At the far end
Ami is home again. A red heart lights up on the flap and the final
score stays visible until fire 1.

![Home with the score for a direct start in the gardens](img/stage4e-home.png)

## Hardware checklist

1. Mount the matching D81 on a PAL MEGA65 with Attic RAM. Enter
   `LOAD "CATWALK",8` and `RUN`. Check the 4E banner, CORE and LEVEL1.
   The cold load is larger than in 4d15. The drive should then stay idle.
2. Watch Ami sleeping. Tap fire 1 once. Check the sparkles, wake-up,
   jump, walk and disappearance. The clock starts at 6:30 in the forest.
   On another run, tap fire 1 again during the sequence to skip it.
3. At the marked trunks and courtyard walls, check reach and visibility
   below Ami. Try both jump buttons and a deliberate drop. Nap in a
   basket and lose a life to check its position.
4. Walk through each exit on the ground. Points, remaining hearts and
   lives continue. The clock resets to 6:30 and the old basket clears.
   Check the forest colours, brickwork, shop signs and garden greens.
5. Check the final room and heart. Fire returns to a fresh title.
   Try **M** during play, then **1–4** from the room. Visit the street
   cellar after a world change. Check the way back to the pavement.
6. Exit with **X**. With the disk mounted, enter only `RUN` and check
   the two loads and the armchair again.

## Implementation and checks

The game reads 27 compressed members before play. The existing
`LEVEL1` file is the street's CWLV v6 container. It matches 4d15 byte
for byte. The original CORE bytes remain at the start of the new CORE.
The three additional routes and the room fit on the same D81 with
1,888 blocks left. All world changes use RAM.

Run the following checks from `build/` after `python tools/build.py`
at the repository root.

- `python ../tools/verify_trails.py` drives the assembled game at PAL
  pace from the chair through all four worlds. The replay finishes with
  three lives, nine hearts and 10,360 points. All 89 descents have a
  visible landing before takeoff. Additional checks cover all three
  baskets, timeout retries, 51 pickups and 204 animation frames.
- `python ../tools/verify.py --quick --home` checks the six room
  states, 249 departure frames and three palette changes.
  `python ../tools/preview_home.py` renders the playfield animation.
- `python ../tools/verify_storage.py` compares all 73,728 new map cells
  and all 98,304 street cells with the source graphics. Run
  `verify_loader.py` and `verify_exit.py` for loading and BASIC return.
  The loader rejected 290 simulated failures, including 153 invalid headers.
- Separate PAL Xemu runs covered the room, intro, skip, direct starts,
  each world boundary, the forest shaft, bakery, alley, tea stall,
  cellar, return home, restart, M, X and RUN. The uninterrupted
  four-world replay above uses CPU emulation with simulated DMA.
