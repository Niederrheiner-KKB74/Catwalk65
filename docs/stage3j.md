# Stage 3j — Five minutes to get home

[Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3j/CATWALK65.D81) · [Checksums](../releases/stage3j/SHA256SUMS) · [Memory map](memory_map.md) · [Flowerpot study](stage3j-pots.md)

**Stable.** On 2026-12-20 the owner confirmed
[build 6f31862](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/6f31862ebc7be782dde53d467c4612fccbe41b5b)
on a physical MEGA65. Stage 3j is the new baseline.

This disk changes the rules for the entire 4,096-pixel journey. The
pavement, climbing routes and landing surfaces are the same as in 3i.
The [design pass](roadmap.md#level-design-pass) will revisit blind
drops and how balconies, awnings and walls attach to buildings.

![Ami at the bakery with three lives, nine hearts, Lvl.1, 00000 points and 5:00 remaining](img/stage3j-start.png)

## One level, one save

Ami starts with **three lives** including the current one. The hearts
measure health within a life. A damaging contact takes one of the nine
hearts. Brief protection prevents another immediate hit. A biscuit heals
one heart up to nine and awards its points even when Ami is healthy.

The basket is in front of **EIS** at the halfway point. Hold straight
down for 0.8 seconds to fall asleep. The crescent in the HUD confirms
the save. The clock keeps running while Ami sleeps. A later loss of
life returns her to that basket, even if she has walked back toward the
bakery. Without a save she returns to the start of the entire level.

![Ami asleep in the only basket with the checkpoint crescent lit](img/stage3j-nap.png)

| Before saving | After saving |
|---|---|
| ![A retry at the bakery with 00500 and two lives](img/stage3j-nap-third.png) | ![A retry beside EIS with 00550 and two lives](img/stage3j-nap-collect.png) |

These are separate Xemu runs. Both keep the collected items and points.
Fire 1 continues with nine hearts. The title, retry prompt and endings
pause the clock. A normal retry keeps the time remaining. Reaching
0:00 costs a single life and gives a fresh 5:00 on the next retry.
If the third life is gone, fire 1 starts a fresh game. X exits to BASIC.

![After the full five-minute countdown, two lives remain and the clock is paused at 0:00](img/stage3j-timeout.png)

## What to collect

| Item | Count | Points each | Where to look |
|---|---:|---:|---|
| Fish | 10 | 100 | Low awnings, with a second fish near the start of each half |
| Ball of yarn | 8 | 200 | Third or fourth ledge of a climb |
| Paw biscuit | 5 | 300 | Ledges 5, 5, 7, 9 and 10 in order along the route |

The items add up to **4,100 points**. Stuns score separately. All
items are optional. The first three jumps to the right above BACKSTUBE
give two fish and a ball of yarn for 00400. Jump left twice to climb
to the first biscuit. The total reaches 00700 before any stun bonus.

| One heart lost near the bakery | After the fifth ledge |
|---|---|
| ![Eight hearts after contact with the first rat](img/stage3j-injured.png) | ![Nine hearts after the first high biscuit and 00700 points](img/stage3j-heal.png) |

## Paw strikes

A rat disappears when hit. A hit on a dog or crow earns **50 points**
and starts three seconds of stun. Three stars circle above the animal.
It is harmless while stunned and on the way home. Repeated swats
during that period neither award points nor prolong it. A recovered
enemy can be stunned again.

| Stunned | Back home |
|---|---|
| ![The crow on the ground with three stars and 00050 points](img/stage3j-stun-crow.png) | ![The crow perched above the bookshop with 00050 points](img/stage3j-return-crow.png) |
| ![The dog under the stars with 00100 points after two stuns](img/stage3j-stun-dog.png) | ![The dog asleep at its starting point with 00100 points](img/stage3j-return-dog.png) |

## Three files on disk

| File | Type | Bytes | Blocks | Contents |
|---|---|---:|---:|---|
| CATWALK | PRG | 9,904 | 39 | Game, member descriptors and loader |
| CORE | SEQ | 23,103 | 91 | Shared actor data, HUD tables and poses |
| LEVEL1 | SEQ | 68,630 | 271 | Tiles, maps, collision, backdrop and masked collectibles |

There are two data opens instead of thirteen. The loader unpacks 13
separately bounded streams, verifies their destinations and closes
each file at its final stream. LEVEL1 crosses 64 KiB. Use the complete
disk with its matching PRG. Additional levels still require Stage 4a.

With the same 3j assets stored separately the disk would need 405 blocks.
Grouping them uses 401 blocks and leaves **2,759 free**. The earlier 3i
release used 403 blocks with its smaller program and fewer poses.
The main benefit is fewer load operations and shared data for later levels.
No physical loading time is claimed.

## Hardware checklist

1. Mount the D81 in drive 8 of a PAL MEGA65 with Attic RAM. Enter
   `LOAD "CATWALK",8` and `RUN`. Check for `CATWALK65 3J - ATTIC OK`,
   `LOADING CORE`, `LOADING LEVEL1` and `DMA AND CHECKSUMS OK`.
2. Leave fire 2 released and press fire 1 on joystick port 2. Check
   the lives, nine hearts, Lvl.1, 00000 and 5:00. Check that the clock
   counts down through 4:59 and the HUD stays steady on a long fall.
3. Touch a rat once, then climb above the bakery for the first biscuit.
   Check the scores, healing and nine-heart limit. Return to the same
   awning. The collected item should stay gone.
4. Swat a rat, a crow and a dog. Check the different outcomes, the stars,
   return paths and 50 points per new stun. Try sneaking past a sleeping
   dog and ducking under a crow.
5. Test a retry before saving. Save beside EIS, leave the area and lose
   a life. Check the midpoint return, remaining time and points.
6. In a separate run, wait at the safe start until the clock expires.
   Check that exactly one life is lost, then press fire 1 for 5:00.
   Try the heart door, the last life, X to BASIC and a fresh `RUN`.

## Verification

- A fresh Git archive built a byte-identical PRG and D81. The CPU
  loader read 91,733 bytes through two opens and expanded 495,024
  bytes. It rejected 79 simulated errors.
- The clock replay covered 15,000 PAL frames, menu pauses, sleep and
  coincident damage. A continuous joystick replay crossed the midpoint,
  retried at both locations and reached home on the last life.
- The direct route took 2,024 simulation ticks (50.6 s). A second route
  collected all 23 items and stunned two enemies in 3,445 ticks
  (86.1 s), finishing with 4,200 points, three lives and nine hearts.
  These are scripted routes with no loading or menu time.
- The movement and renderer checks include the original collision map,
  18,000 wall-jump frames, all 176 Ami poses, 47 enemy poses, the two
  guarded HUD spans, scoring, camera movement and parallax.
- All 52 Windows Xemu runs passed. The real-time five-minute idle run
  ended at 0:00 with two lives left. All six exits with X accepted a
  BASIC PRINT command. Warm RUN returned to the title. The highest
  observed raster span was 31 PAL lines modulo one frame.
- On a physical MEGA65 the owner verified that CORE and LEVEL1 load
  correctly and that the revised rules and stuns for both dogs and
  crows work as intended. The release directory retains its original
  test notes.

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
sha256sum -c ../releases/stage3j/SHA256SUMS
```

Use the [isolated SD procedure](stage2a.md#windows-xemu) for Xemu.
Run `--start`, `--injured`, `--heal`, `--stun-crow`, `--return-crow`,
`--stun-dog`, `--return-dog`, `--nap`, `--nap-third` and `--nap-collect`
separately with `--wait 20` to reproduce the screenshots. The separate
`--timeout` route waits five minutes at the safe start to capture the
retry screen.
