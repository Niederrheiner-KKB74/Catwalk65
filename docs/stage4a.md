# Stage 4a - Choose a level at the title

[Disk and program](../releases/stage4a) Â· [Memory map](memory_map.md) Â· [Game rules](stage3j.md)

This build is ready for hardware testing. Stage 3j remains the approved
baseline. Level 2 is a variation of the same town. It changes the brick
colours, all 23 pickup positions and the starting positions of ground
rats and dogs. The perches, trellises, basket and jump routes stay in
place. The automatic transition and carried progress belong to Stage 4b.

## Hardware checklist

1. Mount the D81 on drive 8 of a PAL MEGA65 with Attic RAM. Enter
   `LOAD "CATWALK",8` and `RUN`. Expect CORE then LEVEL1. Check for a
   star beside 1, a warm brick bakery and the usual opening view.
2. With fire released, press 2. The BASIC screen returns during loading.
   Only LEVEL2 should load. Check the star beside 2, blue-green brick,
   a gold fish in front of the dark centre shelf and the rat closer to Ami.
3. Press 2 again. The same choice should cause no disk access. Press 1
   to restore the original bakery and positions. Switch back to 2.
4. Start with fire 1 on joystick port 2. Check Lvl.2, three lives, nine
   hearts, 00000 and 5:00. Press 1 during play. The game must continue.
   Collect both fish at the bakery and check that no graphic remains.
5. Check the dog and crow stuns, midpoint basket, retry and heart door.
   A restart should still show Lvl.2. X returns to BASIC. RUN should
   load CORE and LEVEL1 again. Check the original route with Lvl.1.

## Disk and record format

| File | Bytes | 254-byte blocks |
|---|---:|---:|
| CATWALK | 10,022 | 40 |
| CORE | 23,103 | 91 |
| LEVEL1 | 68,872 | 272 |
| LEVEL2 | 68,943 | 272 |

The disk has 2,485 free data blocks. CORE holds five bounded WZ streams.
Each level contains three tile banks, the upper and lower maps, compact
collision data, backdrop, metadata and masked pickup art with HUD icons.
The active table and alternate table exchange places on selection. All
DMA addresses and byte limits come from the assembled program. After a
disk error the program returns to BASIC. A fresh RUN resets the choice.

The 16-byte CWLV header contains four ASCII bytes, version 1, level ID,
section count, enemy count, pickup count, trellis count, then little-endian
words for width, height and checkpoint X. The remaining 315 bytes are
[fixed arrays](memory_map.md#stage-4a-memory-map). Positions use separate
low and high bytes. The build checks support surfaces and patrol bounds.
The loader checks the header and CRC-16/CCITT-FALSE of the entire record
against the selected build in addition to the stream checksums. Rebuild
the PRG together with any changed level file.

## Verification

A clean rebuild reproduced both release files byte for byte. The CPU
loader read 91,975 bytes on startup, 68,943 on selecting 2 and 68,872
on returning to 1. It checked the resident copies after overwriting the
decode ring and rejected 86 simulated faults, including a permutation
of two pickup indices that leaves the ordinary checksum unchanged.

Two joystick replays in each level reached home with enemies active.
The direct route took 2,024 ticks each. The collection routes took
3,473 and 3,441 ticks at 40 Hz, both ending with 23 pickups, nine hearts
and 4,200 points. The wall replay matched 18,000 PAL frames of Stage 3a.

Windows Xemu verified the level selection, round trip, Level 2 HUD,
X to BASIC and warm RUN. Missing LEVEL2 and a damaged WZ signature on
private disk copies produced the expected errors. BASIC answered PRINT
after both. The Level 1 checks covered the two stuns and returns and
a midpoint retry with two fish, one ball of yarn and 550 points.
The real-time timeout stopped at 0:00 with two lives left. These Level 1
regressions ran before the final Level 2 bakery contrast adjustment.
The selection, BASIC and error cases passed on the final disk.

## Reproduce

Follow the [Stage 3j build and CPU test sequence](stage3j.md#reproduce),
using `../releases/stage4a/SHA256SUMS` for the final comparison.
The loader and pickup tests now cover both levels. Run the
[isolated Windows Xemu procedure](stage2a.md#windows-xemu) from build/
with `--wait 20`, increasing the delay on slower hosts. Run each option
set separately.

- `--select 2`, `--select 2 --start`, `--select 21`
- `--select 2 --exit-title`, `--select 2 --rerun`
- `--fault missing`, `--fault damaged`
- `--start`, `--stun-dog`, `--return-dog`, `--stun-crow`, `--return-crow`
- `--nap-collect`, `--timeout`
