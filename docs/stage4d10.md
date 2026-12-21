# Stage 4d10 - Space for new game logic

Confirmed on a physical MEGA65 on 2026-12-21 at `7e0dfa13c80309b2b06b04e1bc356ea9f857ef97`.

[Stable disk](../releases/stage4d10/CATWALK65.D81) | [Build and controls](../releases/stage4d10/README.md) | [Memory map](memory_map.md)

The street, artwork, controls and rules are unchanged from [4d9](stage4d9.md).
Use the complete 4d10 disk. The program and LEVEL1 use CWLV v4.
The CORE file remains byte-identical to 4d9.

| Measure | 4d9 | 4d10 |
|---|---:|---:|
| Contiguous program space | 33 B | 3,668 B |
| PRG including load word | 14,816 B | 14,509 B |
| Resident collision data | 5,424 B | 1,728 B |
| Loader descriptors | 255 B | 204 B |
| Free Attic RAM | 7,620,112 B | 7,623,808 B |
| Disk data blocks used | 646 | 645 |

## How the space was recovered

The first occupied address after the PRG moved from $5A00 to $6700.
That adds 3,328 bytes. The PRG shrank by 307 bytes for a total gain
of 3,635 bytes. The table now has room for four more descriptors
within the 8-bit index limit. File names are selected per bundle.

Each collision strip represents 512 by 16 pixels. Only 42 distinct
strips are needed for 384 positions. A probe reads one relative ID
and then the metatile, without expanding a row or fetching Attic data.
This costs extra shifts on the CPU. The two eastern barriers and
dynamic fire escapes still use the 4d9 overlays. The loader checks
every ID before play, including the final 128 entries.

The screen now follows the actor data. The 320 bytes between the
screen and the pots hold patrol data. The loader checks profile IDs
when reading the header and expands the profiles after the WZ ring
is retired. No additional disk reads occur during play.

## Verification

Two builds produced identical PRG and D81 files. The archive comparison
matched CORE, the other seven LEVEL1 streams, gameplay records and
expanded terrain. CPU probes matched both corners of all 98,304 squares.
The route took 4,360 ticks with nine hearts. A replay with identical
inputs on both builds matched 219 values per PAL frame across 5,449
frames, including movement, camera, enemies, pickups, score and timer.
The collection run finished with 46 pickups and 8,850 points. Rendering
checks covered the HUD, birds, pot animation and ledges. The parallax
test swept all 7,873 horizontal and 569 vertical camera positions.

The loader rejected 250 simulated faults, including 153 invalid headers.
Overlapping matches and the full 16 KiB decompression window passed.

All eight PAL Xemu runs passed. They covered the title, a second RUN,
pigeons, the roof, the district boundary, the basket, the exit to BASIC
and the door at X=8144 with nine hearts.

## Physical MEGA65 checklist

1. Mount the matching D81 in drive 8. Enter `LOAD "CATWALK",8` and
   `RUN`. Check the 4D10 banner and the successful CORE and LEVEL1 load.
2. Watch for screen corruption or a change in response while climbing
   the alley, dropping from the roof and swatting a shaking pot.
3. Cross the florist in both directions. Save at the basket, lose a
   life and check the checkpoint, active enemies and broken pots.
4. Check the eastern barriers and finish at the door. Return to the
   title with M. Exit with X and RUN again without reloading the PRG.
