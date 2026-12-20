# Stage 4b - The journey from BACKSTUBE to BLUMEN

[CATWALK65.D81](../releases/stage4b/CATWALK65.D81) | [Checksums](../releases/stage4b/SHA256SUMS) | [Memory map](memory_map.md)

**Stable.** The owner confirmed [8d7475a](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/8d7475ae26da2fdb541b6f9713716ba0cff5b5c6) on a physical MEGA65 on 2026-12-20.

This stage joins the two [Stage 4a1](stage4a1.md) routes into one run.
The owner observed the BASIC screen while LEVEL2 was loading.

## Playing both levels

Choose 1 on the title and start with fire 1. Reach the heart door with
any number of pickups. The first door pauses play for 125 PAL frames
(2.5 seconds) to show the score and `WEITER ZU Lvl.2`. Leave the disk
mounted. Only LEVEL2 loads. Play resumes at the florist without a
second title screen or a fire press.

| At the first door | At the florist |
|---|---|
| ![Level 1 complete with 700 points](img/stage4b-score-finish.png) | ![Level 2 after waiting at the start with 700 points](img/stage4b-advance.png) |

| Value | Automatic arrival | Direct start from title |
|---|---|---|
| Score | Keep all points | 0 |
| Lives and energy | Keep remaining lives and hearts | 3 lives and 9 hearts |
| Time | 5:00 | 5:00 |
| Basket and collectibles | Unused basket, all items available | Same |
| Player and enemies | Start positions, no pending attack | Same |

Release any control held during loading before using it again. Each
control works independently. The clock runs as soon as Level 2 begins.
The arrival screenshots show 4:41 because the test kept right pressed
past the end of the load to check that Ami stayed put.

The second heart door shows `ZU HAUSE!` with the total score. After
this or a game over, press fire 1 for the title. Release and press
again to start a fresh run in the selected level. M abandons a run,
including during the first door message. X returns to BASIC.

| After losing a life and a heart | Final score from a separate run |
|---|---|
| ![Level 2 with two lives, eight hearts and 300 points](img/stage4b-carry.png) | ![Home with 1000 points across both levels](img/stage4b-campaign.png) |

## Hardware checklist

Mount the complete disk in drive 8 of a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`. Use joystick port 2.

- [ ] Check for `CATWALK65 4B - ATTIC OK`, CORE and LEVEL1. Select
      2 and return to 1. Release fire 2 before starting.
- [ ] Start at BACKSTUBE. Earn points and take damage. Compare the
      remaining lives, hearts and points before and after the first door.
- [ ] Keep right held across the load. At BLUMEN check Lvl.2, a fresh
      five minutes and a stationary Ami. Release and press right again.
- [ ] Check that the first pickup adds to the total. Before using the
      new basket, lose a life and retry. Ami should restart at BLUMEN.
- [ ] Reach the second door. Check the combined score. Press fire 1
      for the title and start Level 2 directly with 3 lives, 9 hearts
      and 0 points. Check the same title return after the last life.
- [ ] Try M during the first door message. Expect the Level 1 title
      without loading LEVEL2. Try X and RUN again.

## Verification

Follow the [rebuild instructions](../releases/stage4b/README.md).
The PRG measures 11,100 bytes. CORE, LEVEL1 and LEVEL2 match 4a1
byte for byte. The disk uses 680 data blocks and leaves 2,480 free.
A rebuild from a separate source copy reproduced both hashes.

Run the [CPU and rendering suites](stage4a.md#reproduce) from the
current checkout with the Stage 4b checksum path. In build also run
`python3 ../tools/verify_progression.py`. It checks the pause, missing
LEVEL2, the actual warm load with two lives, four hearts and 4,150
points, independent input releases, a yarn pickup, a timeout and
retry, the final door and a fresh title. The loader suite rejected
145 simulated errors.

For [Windows Xemu](stage2a.md#windows-xemu) use the current build and
`--wait 20`. Keep the [selection tests](stage4a1.md#build-and-verification)
and the Stage 4a level, timer, basket and enemy checks. Run each mode
separately. All 23 Xemu runs passed on the release D81. The following
cases exercise the two doors.

| Option | Expected result |
|---|---|
| `--score-finish` | Pause at the first door with 700 points |
| `--advance` | Arrive at x = 0 with 700 points despite holding right |
| `--carry` | Lose a life in a puddle, retry, take a rat hit, arrive with 2 lives, 8 hearts and 300 points |
| `--campaign` | Reach home with 1,000 points after reading CORE, LEVEL1 and LEVEL2 once each |
| `--exit-win` | X during the first door message returns to BASIC before the next load |
| `--restart` | Start Level 2 directly, finish, return to its title and play again |
