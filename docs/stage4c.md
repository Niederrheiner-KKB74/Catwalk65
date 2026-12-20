# Stage 4c - Shared graphics and enemy profiles

[CATWALK65.D81](../releases/stage4c/CATWALK65.D81) | [Checksums](../releases/stage4c/SHA256SUMS) | [Memory map](memory_map.md)

**Stable.** The owner confirmed [6266963](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/62669636a18533ab5d0c0b7a5d706bed90127629) on a physical MEGA65 on 2026-12-20.

Use the complete Stage 4c disk. The executable, CORE and both
CWLV v2 files form one set. The file names have stayed the same.

## What changes during play

Both streets should look and play as before. After the first heart door
the game reads just LEVEL2. The loading screen may pass more quickly.
The title selection, automatic transition, score, hearts, lives, clock
and basket follow the [4b rules](stage4b.md). The route redesign belongs
to [Stage 4d](roadmap.md#level-design-pass).

![Xemu after the automatic change to BLUMEN with two lives, eight hearts and 300 points](img/stage4c-carry.png)

The screenshot was taken after waiting at the entrance. Level 2 begins
at 5:00. Holding right through loading still requires a release.

## Disk and transfer sizes

| Item | Stage 4b1 | Stage 4c |
|---|---:|---:|
| CATWALK in bytes | 11,416 | 11,376 |
| CORE in bytes | 23,105 | 63,234 |
| LEVEL1 in bytes | 69,029 | 29,815 |
| LEVEL2 in bytes | 69,299 | 30,162 |
| CORE plus LEVEL1 on initial RUN | 92,134 | 93,049 |
| Data blocks used | 681 | 531 |
| Data blocks free | 2,479 | 2,629 |

The first RUN reads 915 extra data bytes after loading the program.
A subsequent switch to Level 2 reads 39,137 fewer bytes (56.5%).
These are byte counts. Physical load times depend on the drive and
the verification steps. The D81 image itself remains 819,200 bytes.

## Library layout

CORE holds nine WZ streams. The five existing streams for actors,
Ami and enemies match 4b1 byte for byte. They are followed by three
banks of common graphics and a single backdrop. The first 64 FCM cells
hold the guarded HUD font. The build shares all 2,647 street patterns
used in both levels. The remaining 254 and 270 patterns use the same
fourth bank in turn. Only the current level needs to fit there.

| Logical words | Data | Cells |
|---|---|---:|
| $1000-$1387 | Shared bank 0, including HUD | 904 |
| $1400-$1787 | Shared bank 1 | 904 |
| $1800-$1B86 | Shared bank 2 | 903 |
| $1C00-$1CFD or $1C00-$1D0D | Local bank 3 | 254 or 270 |

These logical words select Attic data for the tile cache. The existing
cache still supplies the VIC with chip addresses. The first 64 cells
remain at their original offsets. Each bank fits at most 1,023 cells
because the WZ length field holds 16 bits.

Eight profiles in the PRG describe all 32 enemy placements across the
two levels. Each of the 16 slots per level selects a profile by ID.
Its slot supplies the high X byte. The profile supplies the half of
the section, start X, left and right limits, foot Y and kind. The CPU
rebuilds the original 160 bytes of patrol data once at load time. The
height and return target occupy separate arrays. The enemy graphics
and AI remain shared.

## CWLV v2

The loader accepts format 2 and CORE ABI 2. Numbers with more than
one byte use little-endian order.

| Byte offsets | Meaning |
|---|---|
| 0-15 | CWLV, format, level ID, five entries, CORE ABI, dimensions and counts |
| 16-50 | Five entries of seven bytes each, with slot, raw size, byte sum and WZ length |
| 51-54 | Library ID, bytes D7 95 AE 49 in this build |
| 55-102 | Eight climbing lanes |
| 103-133 | Pickup chains |
| 134-225 | Pickup coordinates |
| 226-241 | One enemy profile ID per 256-pixel page |
| 242-243 | Sum of the preceding header bytes modulo 65,536 |
| 244 onward | Local graphics, upper map, lower map, collision, masked pickups and HUD icons |

The builder calculates the library ID using CRC32 over the ordered
profiles followed by the length-prefixed raw shared tile banks, backdrop,
actors and enemy frames. The loader compares it with the ID in the PRG
before expanding a level. It also checks each profile ID and page parity.
The build validates each tile reference and the absolute patrol positions.
All DMA destinations remain fixed in the executable.

## Hardware checklist

Mount the full D81 in drive 8 of a PAL MEGA65 with Attic RAM. Enter
`LOAD "CATWALK",8` and `RUN`. Use joystick port 2.

- [ ] Check for `CATWALK65 4C - ATTIC OK`, CORE, LEVEL1 and BACKSTUBE.
- [ ] Choose 2, 1, then 2. Repeat with the stick. Watch the loading
      screen and check for stale shop signs, awnings or background tiles.
- [ ] Walk and climb in both levels. Check the scrolling skyline,
      first rat, dog charge, crow dive, swat, stun and return.
- [ ] Take damage and collect points. Reach the first door. Check that
      Level 2 starts with the same lives, energy and points, a fresh
      five minutes and an unused basket.
- [ ] Use M, change levels again and try both a retry and game over.
      At the final door check the total. Press X and try RUN again.

## Verification

Follow the [rebuild instructions](../releases/stage4c/README.md).
The storage test decodes both approved 4b1 maps independently and
compares all 49,152 cells per level, the guarded font, backdrop, pickups,
collision data and original records. It also checks the exact intersection
of the street graphics and the two disjoint local banks. The loader test
compares the CPU's expanded patrol tables with the original generator
output. It rejected 182 simulated errors, including 97 header cases.

Run the [CPU and pixel tests](stage4a.md#reproduce) from the current
checkout using the 4c checksum path. Include verify_progression.py.
For [Windows Xemu](stage2a.md#windows-xemu), use `--wait 20`, the
[4b1 runs](stage4b1.md#reproduce), `--start`, `--level2`, `--collect2`,
`--timeout`, `--nap-collect`, `--stun-dog`, `--return-dog`,
`--stun-crow` and `--return-crow`. Mid-load tests capture earlier in
4c because the smaller files finish sooner.

All 25 Xemu cases passed on the release D81, including both manual
loading screenshots after adjusting the capture window. The two-level
run finished at 1,000 points. The separate damage run carried two lives,
eight hearts and 300 points to BLUMEN. The five-minute timeout also
passed. Rebuilding the Git archive reproduced both release hashes.

The following Xemu modes each modify only the temporary disk copy.
All five returned to the original BASIC display and READY prompt.

| Mode | Expected diagnostic |
|---|---|
| `--bad-library`, `--bad-patrol`, `--old-level` | `INVALID LEVEL: LEVEL2` |
| `--short-level` | `WRONG SIZE: LEVEL2` |
| `--missing-level` | `DISK ERROR: LEVEL2` |
