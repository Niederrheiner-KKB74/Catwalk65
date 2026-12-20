# Stage 4a — Two levels, one shared CORE

[Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage4a/releases/stage4a/CATWALK65.D81) · [Checksums](../releases/stage4a/SHA256SUMS) · [Memory map](memory_map.md) · [Roadmap](roadmap.md)

**Test build.** Physical MEGA65 confirmation is pending. [Stage 3j](stage3j.md)
remains the hardware-confirmed baseline.

## Try the switch

Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`. Wait for the title. Use the number
row to select **2**, then **1** to return. Fire 1 on joystick port 2
starts the displayed level. Leave fire 2 released until play begins.

| Level 1 after switching back | Level 2 after pressing 2 |
|---|---|
| ![BACKSTUBE with red awnings and Lvl.1](img/stage4a-level-back.png) | ![KUCHEN with turquoise awnings and Lvl.2](img/stage4a-title2.png) |

Level 2 is a test variant of the same 4,096 × 768 route. Look for
different signs, masonry and awnings, changed pickup positions and
different rat and dog encounters. Matching platform geometry makes
it possible to compare the same jumps in both versions. The first
three jumps to the right can give **400** points in Level 1 and
**300** in Level 2. In the second layout Ami finds one fish and a
ball of yarn on that path.

![Ami on the third ledge in Level 2 with 00300 points and all nine hearts](img/stage4a-collect2.png)

Level selection also works after reaching home or losing all lives.
Selecting the current level leaves the disk idle. During play and at
a retry prompt both number keys are ignored. The [3j rules](stage3j.md)
apply independently in each level. Stage 4b will handle automatic
transitions and carrying progress forward. The route redesign and
flowerpot trial are scheduled for Stage 4d.

## Hardware checklist

- [ ] Cold start shows `CATWALK65 4A - ATTIC OK`, reads CORE and LEVEL1,
      then shows `DMA AND CHECKSUMS OK`. The bakery appears with Lvl.1.
- [ ] On the title press **2**, wait for KUCHEN and press **1**. Only
      LEVEL2 and then LEVEL1 should load. No second CORE read, stale
      lettering, leftover items or blank tiles should appear.
- [ ] Select **2** again. Start with fire 1. Check Lvl.2, three lives,
      nine hearts, 00000 points and a clock counting down from 5:00.
      Collect the fish on the first awning. Press **1** during play
      and confirm that the game continues.
- [ ] Check jumping, climbing, parallax, contact damage, swats and the
      single basket at EIS. The selected number should survive a retry.
- [ ] On an ending screen, choose the other level. Fire 1 should start
      a fresh game with no old score, missing pickups or active save.
- [ ] After a switch, press **X**, try `PRINT 12345` at BASIC and enter
      `RUN`. CORE and LEVEL1 should load again.

## What the drive reads

| File | Bytes | D81 blocks | When read |
|---|---:|---:|---|
| CATWALK | 10,873 | 43 | BASIC LOAD |
| CORE | 23,103 | 91 | Once per RUN |
| LEVEL1 | 69,035 | 272 | At startup or when switching back |
| LEVEL2 | 69,885 | 276 | On selecting 2 |

The four files use **682 blocks** and leave **2,478 free**. With the
same PRG and shared CORE a capacity test fits eleven copies of the
Level 1 payload or ten of Level 2. Actual capacity depends on the
graphics and packing of later worlds. This build selects IDs 1 and 2.

CORE and the eight compressed Level 1 streams match Stage 3j byte for
byte. LEVEL1 now starts with 405 additional bytes. Keep the matching
disk set together, since the 3j loader expects a WZ stream at byte zero.

## CWLV v1

The [packer](../tools/level_format.py) and [loader](../src/level.asm)
read unsigned little-endian fields. The prefix fixes the meaning of
every array. All file offsets are decimal.

| Offset | Bytes | Contents |
|---:|---:|---|
| 0 | 4 | ASCII CWLV |
| 4 | 4 | Format 1, requested ID, eight members, CORE interface 1 |
| 8 | 4 | Width 4096 and height 768 as two words |
| 12 | 4 | Counts for eight climbing lanes, 16 enemies, 23 pickups and one midpoint basket |
| 16 | 56 | Eight entries, each a one-byte slot ID followed by words for raw length, byte sum and packed length |
| 72 | 48 | Trellis X, top and bottom positions |
| 120 | 31 | Eight first-item indices and 23 next-item indices, $FF ends a chain |
| 151 | 92 | X and Y coordinates for ten fish, five biscuits and eight balls of yarn |
| 243 | 160 | Enemy start X, patrol limits, feet Y, home Y low bytes and kinds |
| 403 | 2 | Sum of bytes 0 through 402 modulo 65,536 |
| 405 | variable | Eight consecutive WZ members in slot order |

Coordinates use low-byte arrays followed by high-byte arrays. Enemy
kinds 0, 1 and 2 select rat, dog and crow. Spatial sections only index
nearby records. The midpoint remains fixed at X = 2048.

The eight slots hold three FCM banks, two map halves, collision data,
the parallax backdrop and the masked pickups with HUD icons. Each
member has its own input and output limits, so both files can exceed
64 KiB. Only the final member may end with EOI. The program fixes all
DMA destinations. Checks cover slot order, bank sizes, map lengths,
HUD clearance, climbing bounds, complete ascending item chains, the
two-pixel rat patrol step, dog and crow origins and collision pages.
The packer additionally checks supporting surfaces and tile references.

A switch restores BASIC I/O, replaces the selected level in the same
Attic slots and restores the chip copies overwritten by WZ history.
CORE stays in Attic. All thirteen members pass DMA read-back before
the active level changes. The display, tile cache and gameplay state
are then initialised again. On a failed read the loader names the file
and returns to BASIC. Correct the disk and use `RUN` to start again.

## Verification

- A separate build from a Git archive reproduced the PRG and D81
  byte for byte. The CPU loader read 92,138 bytes on startup, 69,885
  on the switch to Level 2 and 69,035 on the return to Level 1.
- The loader suite rejected 145 simulated faults, including 64
  malformed headers. Cases include a wrong file ID, a cyclic pickup
  chain, invalid patrols, truncated streams and a collision page outside
  the resident map. The tests recompute checksums to exercise the
  individual record checks.
- CPU replays finished both levels with all 23 items, nine hearts and
  4,200 points including two stuns. Each direct route took 2,024 ticks.
  Collecting everything took 3,445 ticks in Level 1 and 3,429 in Level 2
  at 40 simulation ticks per second. These timings exclude disk I/O.
- Pixel tests reconstructed both 49,152-cell maps and checked all 23
  pickup masks per level, including the revised shop window. The
  renderer suite also covered 176 Ami poses, 47 enemy poses, eight
  vertical offsets, HUD seams, cache reuse and a warm level switch.
  The wall-jump replay matched the 3a reference for 18,000 PAL frames.
- Xemu recorded `CORE LEVEL1 LEVEL2 LEVEL1` for the round trip. The six
  Level 2 checks ran on the final D81. Fifteen Level 1 runs, including
  the five-minute timeout, checkpoint, stuns and returns, used identical
  CATWALK, CORE and LEVEL1 files before the Level 2 display case was
  recoloured. After X, BASIC answered `PRINT 12345` and accepted `RUN`.
- Three disposable Xemu disks substituted LEVEL1 for LEVEL2, omitted
  LEVEL2 or cut its header short. The loader reported `INVALID LEVEL`,
  `DISK ERROR` and `WRONG SIZE` respectively, each followed by READY.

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
sha256sum -c ../releases/stage4a/SHA256SUMS
```

Use the [isolated SD procedure](stage2a.md#windows-xemu) for Windows
Xemu. Run each selection check separately with `--wait 20` per load.
The six options are `--title2`, `--level2`, `--collect2`, `--level-back`,
`--exit-level2` and `--rerun-level2`. Preserve the Level 1 checks for
`--start`, `--timeout`, `--nap-collect`, `--stun-dog`, `--return-dog`,
`--stun-crow` and `--return-crow`. The timeout run takes five minutes.
