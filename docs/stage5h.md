# Stage 5h - Space for the next stage

[PAL hardware disk](../releases/stage5h/CW65-5H.D81) | [Checksums](../releases/stage5h/SHA256SUMS) | [Memory map](memory_map.md) | [Stage 5g](stage5g.md)

The resident game can grow by **2,221 bytes**. The disk still contains
CATWALK, CORE and LEVEL1. Both data files match the hardware-approved
5g disk byte for byte, including the graphics, scores, samples and maps.
Only the PRG and disk identification changed.

| Resource | 5g | 5h |
|---|---:|---:|
| Space before the collision table | 13 B | 2,221 B |
| Space after the PRG up to its first protected address | 4 B | 2,468 B |
| Usable growth of the resident program | 4 B | **2,221 B** |
| Loader size | 2,313 B | 2,313 B |
| PRG including the load word | 21,245 B | 21,341 B |
| Free Attic RAM | 6,010,123 B | 6,004,875 B |
| Free disk blocks | 1,032 | 1,031 |

## Startup and a second RUN

The PRG contains the resident game followed by the loader. On 5g the
loader had to fit below its own destination at $7300. A longer game
would overwrite the source during relocation.

On 5h the installer saves the 2,313 bytes at $3000 in the future tile
cache, then copies the loader into that part of the game. Movement
and rendering start only after the load returns. The installer restores
the exact bytes it found, preserving the carry flag and any instructions
modified during earlier play. This also happens after a failed Attic
probe or a disk error. The WZ history stays at $8000-$BFFF.

The loader backs up its original PRG image in Attic RAM before reading
the first stream. Terrain may overwrite the end of that image. Pressing
**X** or encountering a disk error restores it so BASIC can run the
program again. The two copies have different lifetimes. Once the loader
returns, the tile cache can overwrite the temporary copy at $40000.

## Drawing

Each of the 32 cached rows uses two identical sequences of 41 screen
words. A single DMA can read across the wrap. Moving these 5,248 bytes
to Attic RAM frees the former table space in bank 5 for four enemy
composites and Ami's streamed poses. The number of row reads stays
the same. There are no extra disk reads.

The CPU now paints Toffi and the enemies one at a time at $B700.
Toffi uses up to 20 glyphs. Each visible enemy adds one 768-byte DMA
to its own 12-glyph slot before the next actor starts. The next actor
reads the finished background, including any previous actor. That
costs up to 3,072 additional bytes of chip-to-chip transfers when four
enemies are visible. Ami's streamed pose and guard remain separate.

Terrain moves from $6A00 to $7300. Toffi's raw pose reuses 116 bytes
of map scratch after the last row lookup. The next map fetch replaces
those bytes before use. The VIC only sees finished glyphs.

## Verification

- A clean build reproduced the archived PRG and both D81 files, including
  the stage banner, directory title, disk ID and embedded PRG.
- The assembled loader read 518,914 bytes through CHRIN and verified
  2,354,860 bytes in 42 members. A second fixture filled the new code
  space up to $7300. It checked the restore with modified program bytes,
  an overwritten cache and a late LEVEL1 checksum error. The loader
  rejected 342 simulated errors, including 144 malformed headers.
- The CPU replay matched Stage 4f on 11,952 PAL frames, all collision
  squares and the four transitions. Both alley tests matched on another
  7,554 frames. The renderer tests check the source, destination and
  contents of each projected row and the painted pixels of the actors.
- A direct replay of 5g and 5h used the same controls for 1,270 PAL
  frames on the street. All 216 sampled frames, including every frame
  from 721 through 817 around the alley, matched on pixel indices,
  position, points and health.
- Audio tests followed two complete loops of each world theme, the
  home theme, muting, resuming and all 16 samples.
- The Xemu wall routes now cross the trolley before taking the first
  alley. The slide reached X=736 and the terrace landing reached Y=472.
  Toffi's waiting pose was checked pixel by pixel above the opening.
  The exit test compared the restored loader with the PRG, executed
  PRINT in BASIC and checked READY. A second RUN loaded both files again.
- All 33 Xemu routes passed with the archived disk. The first parallel
  run missed a sound effect and included silence in the garden capture.
  Separate runs detected all nine effects and both stereo channels past
  the garden loop. The forest replay needed two retries. The successful
  run reached the courtyard with nine hearts and 2,620 points. A shorter
  scripted wait also missed the transition, so the test retains its
  original timing. The deterministic CPU replay reached the courtyard
  with the same score and health.

## PAL hardware check

1. Mount **CW65-5H.D81** on drive 8. Check **CATWALK65 5H** and disk
   ID **5H**, enter `LOAD "CATWALK",8` and then `RUN`. Look for
   **CATWALK65 5H - ATTIC OK**.
2. Select **3**. Watch Toffi and the enemies while crossing the trolley
   and climbing the first alley. Hold toward the left wall long enough
   to slide. Check the edges of Ami's pose and the scrolling background.
3. Switch worlds with **M** and **1**, **2** or **4**. Check rides,
   enemy movement, the garden bonus room and the music during scrolling.
4. Use **X** during play. Enter `RUN` at the BASIC prompt and start
   another world without reloading the PRG.

Stage 5g remains the hardware baseline until 5h is confirmed.
