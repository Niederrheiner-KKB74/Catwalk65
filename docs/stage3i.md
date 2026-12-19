# Stage 3i — Four sleeping spots

[Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage3i/releases/stage3i/CATWALK65.D81) · [Checksums](../releases/stage3i/SHA256SUMS) · [Memory map](memory_map.md)

**Stable.** On 2026-12-19 the owner confirmed [build a9c1232](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/a9c12329e889967ddd42daf5f01c8a21e6a09474)
on a physical MEGA65.

This first balance trial builds directly on [Stage 3h1](stage3h1.md).
The first basket stays near the bakery so the player can discover
sleep early. After that, each pair of streets has one basket.
The point values stay at 50 for a biscuit, 100 for a fish and 200 for
yarn. Keeping the same rewards lets us compare the two checkpoint
layouts on the same route. The separate 3h1 disk remains unconfirmed.

## Where a retry takes Ami

| Streets | Hold straight down at the midpoint | After a lost life |
|---|---|---|
| 1, 3, 5, 7 | Sleep in the basket after 0.8 seconds | The saved basket, or this street's entrance if unused |
| 2, 4, 6, 8 | Crouch on the pavement | This street's entrance |

The HUD crescent only appears in a street where Ami has saved. Walking
away and returning preserves that save. Every retry keeps the collected
items and points. A new game clears both the collection and the saves.

![Ami crouches on bare pavement by BLUMEN in street 2 with 0350 points](img/stage3i-empty-spot.png)

Hold down opposite the flower shop in street 2. Ami should stay
crouched. The pavement has no chime, sleep animation or HUD crescent.

| Street 2 after retry | Street 3 after retry |
|---|---|
| ![Ami at the bookshop by the street entrance with no moon](img/stage3i-nap-collect.png) | ![Ami back on the basket with the HUD moon](img/stage3i-nap-third.png) |

These Xemu runs collected all three items in street 1. Both retries
show eight lives, three hearts and 0350 points. Only the right-hand
screen has the crescent next to the street number.

## Route measurements

`verify_pickups.py` drives the assembled game with enemies active.
It counts simulation ticks at the [40 Hz game rate](stage2f2.md).
Both routes finish with nine lives and three hearts, without naps.
The times describe the scripted inputs and exclude loading and menus.

| Route | Ticks | Game time | Points |
|---|---:|---:|---:|
| Stay on the pavement and jump hazards | 2,024 | 50.6 s | 0000 |
| Collect all 24 items | 3,425 | 85.6 s | 2800 |

Reaching the yarn takes three upward jumps in street 1 and ten in
street 8 on this route. Collecting all three items in street 1 takes
the same 256 ticks as the direct route. In street 8 the collection
takes 573 ticks against 232, an extra 8.5 seconds for the same 350
points. Streets 7 and 8 together account for 645 of the 1,401 extra
ticks. These are the best places to judge whether 200 points for
yarn still feels worthwhile.

The remaining baskets are 1,024 pixels apart. At 80 pixels per second,
an uninterrupted run between them takes 12.8 seconds. Restarting at
the street entrance adds 256 pixels, or 3.2 seconds of straight running,
compared with a saved midpoint. Previously collected items stay collected.

## Hardware checklist

1. Mount the complete D81 on drive 8 of a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Look for
   `CATWALK65 3I - ATTIC OK` and `DMA AND CHECKSUMS OK`. Use port 2,
   leave fire 2 released and start with fire 1.
2. Collect the biscuit, fish and yarn in street 1. Check 0050, 0150,
   then 0350. Drop to the basket. Hold straight down for 0.8 seconds.
   Check the sleep animation and the crescent. Cross into street 2.
3. Hold down by BLUMEN for a full second. Lose a life in the puddle and
   press fire 1. Check the return to the bookshop and the retained score.
   In street 3, save before trying the same puddle test. Check that the
   basket and moon return. Further saves are available in 5 and 7.
4. Try collecting the high yarn in streets 7 and 8. Is the reward worth
   the climb? Does the run from the entrance of street 8 feel fair?
   Compare with [the eight-basket disk](../releases/stage3h1) if useful.
5. Check the final score at the door, then start a new game with fire 1.
   Check 0000 and no moon. Press X to return to BASIC and try `RUN`.

## Verification

- Three builds produced identical files. The 9,220-byte PRG leaves
  5,629 bytes for growth. The thirteen packed streams occupy 91,357
  bytes. The disk uses 403 blocks and leaves 2,757 free.
- The decoded street differs from 3h in exactly 1,899 pixels, all
  inside the four removed baskets. The exposed pavement matches 3f.
  The collision map is identical to 3h after expansion.
- CPU tests checked every street, 32-tick activation, interrupted
  holds, all eight sleep poses, all four absent spots and both resets.
  A single joystick replay collected a biscuit and lost one life in each
  street. Ami reached home on her ninth life with all eight biscuits,
  after four basket retries and four entrance retries. All 729 score
  combinations passed for play, retry and both endings.
  The loader rejected 60 simulated failures.
- All 45 Windows Xemu runs passed. These included the three routes
  above, the heart door with 0350 points, game over with 0050 and a
  restart at 0000. All six exits with X accepted a BASIC PRINT command.
  The highest observed raster span was 31 PAL lines modulo one frame.
- The hardware confirmation applies to the Stage 3i disk. Its release
  directory retains the original test notes.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` to its absolute
path for both builds. Use a fresh checkout with the Stage 3a tag.

```sh
python3 tools/build.py
git archive --format=zip -o build/ref3a.zip stage3a-stable
python3 -m zipfile -e build/ref3a.zip build/ref3a
(cd build/ref3a && python3 tools/build.py)
cd build
python3 ../tools/verify_naps.py
python3 ../tools/verify_lives.py
python3 ../tools/verify_pickups.py
python3 ../tools/verify_enemies.py
python3 ../tools/verify_sneak.py
python3 ../tools/verify_climb.py
python3 ../tools/verify_wall_timing.py ref3a/build
python3 ../tools/verify_wall.py
python3 ../tools/verify_collision.py
python3 ../tools/verify_camera.py
python3 ../tools/verify_parallax.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify.py --perf
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage3i/SHA256SUMS
```

Follow the [isolated SD procedure](stage2a.md#windows-xemu) for Xemu.
Run `--empty-spot`, `--nap-collect` and `--nap-third` separately with
`--wait 20` to reproduce the three screenshots. The last two routes
expect world X = 512 and X = 1280 respectively.
