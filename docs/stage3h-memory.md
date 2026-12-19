# Stage 3h memory and disk study

[Stage 3h](stage3h.md) at [ba62436](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/ba6243693577ef5acafe811e5af2a12a4b6b4320)
is the hardware-confirmed baseline. Both experiments ran in isolated
builds. The [release](../releases/stage3h) and [active memory map](memory_map.md)
are unchanged.

**Recommendation.** Before changing the balance, test the RAM layout
alone on a physical MEGA65 with the existing thirteen SEQs. That gives
5,642 bytes for code growth. Introduce the two-file data layout with the
level loader in Stage 4a. It saves six disk blocks today and makes it
possible to store common art once for future levels.

## Results

| Build | PRG bytes | Space for code | Files with PRG | D81 used | D81 free |
|---|---:|---:|---:|---:|---:|
| Approved 3h | 9,208 | 2 before fixed loader | 14 | 405 | 2,755 |
| A · Compact collision rows and move display buffers | 9,207 | 5,642 | 14 | 405 | 2,755 |
| B · A plus two SEQ files | 9,256 | 5,593 | 3 | 399 | 2,761 |

All three PRGs use 37 blocks. Each D81 image is 819,200 bytes. Of the
3,160 available data blocks, each carries up to 254 bytes of file data.
Six recovered blocks provide 1,524 bytes of additional payload capacity.
No loading time improvement was measured.

## A · Where the memory comes from

The release leaves two bytes at $3E8E–$3E8F before the fixed loader
and another nine at $43F7–$43FF after it. The limit concerns contiguous
code in CPU bank zero. The game already keeps most graphics in Attic RAM.

The 12,288-byte collision map has 48 rows of 256 bytes. Twenty-eight are
blank and there are only 16 distinct rows in total. Storing each distinct
row once needs 4,096 bytes. An index of 48 page numbers brings this to
4,144 bytes, saving **8,144 bytes of RAM**. The disk version already
compresses repeated rows well. Its WZ stream shrinks from 396 to 371 bytes
and still needs two blocks.

| Bank-zero use | Approved 3h | Experiment A |
|---|---|---|
| Engine and loader | $2100–$3E8D and $3E90–$43F6 | $2100–$43F5, loader follows engine at $3E8F |
| Visible screen | $4400–$59BF | $5A00–$6FBF |
| Clean page | $5A00–$6FBF | $9F00–$B4BF |
| Enemy buffers, scratch and ACTORS | $7000–$847F | Unchanged |
| Collision data | $8500–$B4FF | $8500–$94FF plus $9500–$952F index |
| Spare space after collision data | None | $9530–$9EFF, 2,512 bytes |
| BASIC snapshot and timing counter | $B500 and $B600 | Unchanged |
| WZ history during loading only | $4400–$83FF | $5A00–$99FF |

The material lookup keeps X and the quadrant carry. A table load indexed
by Y replaces the page addition. The loader follows the assembled engine
so an unused gap never becomes part of the PRG. The combined variant B
ends at $4426, leaving $4427–$59FF for growth. The RAM saved by row
sharing **includes** the space used to relocate the clean page.

Two constraints matter for future levels.

- The WZ ring overlaps ACTORS and the compact collision table. Decode
  every stream into Attic RAM before installing the resident copies.
  When changing levels, blank the display and restore all overwritten
  buffers, even if common assets were already loaded.
- At most 25 distinct rows plus the index fit below $9F00. The build
  must check this for each new level. A denser level may need a different
  layout. Keep the 192-byte pitch, FCM guards and DMA destination checks.

## B · Which files can share a container

| Directory entry | Contents in order | Bytes | Blocks |
|---|---|---:|---:|
| CATWALK | BASIC entry, engine and experimental loader | 9,256 | 37 |
| CORE | ACTORS, AMIRRB, AMIWALL, AMISNEAK, FOES | 22,428 | 89 |
| LEVEL01 | L1GFX, L1GFX2, L1GFX3, L1MAP, L1LOW, L1COL, L1BACK, LOOT | 69,275 | 273 |

The new loader opens two data files and decodes thirteen independent WZ
streams. The level file can exceed 65,535 bytes because each member keeps
its own 16-bit lengths and destination. Reset the history and flush the
last partial page at each member boundary. Require KERNAL end-of-input
only on the last byte of the last member in each file. An error must close
the channel. Each unpacked member retains its checksum and DMA read-back.

The experiment stores all thirteen descriptors in the PRG. The original
3h loader expects separate files. Simply joining SEQs on an existing
disk will fail. A general loader needs a versioned directory with bounded
sizes, checksums and a validated slot order. Keep destinations under the
loader's control. Move the current level-specific coordinates and enemy
types out of the PRG as well. A level must keep its own LOOT because the
masked pickup tiles contain pixels from the surrounding street. Sharing
ACTORS assumes compatible HUD art and palette.

### Capacity with repeated level-one data

The following figures use actual sector allocation and duplicate the
same level for sizing. They exclude future music, titles, additional
metadata, code growth and changes in art complexity.

| Layout | One-time blocks incl. PRG | Per level | Complete sets | Blocks left |
|---|---:|---:|---:|---:|
| Separate SEQs, repeat all data | 37 | 368 | 8 | 179 |
| Separate SEQs, share five | 128 | 277 | 10 | 262 |
| One combined SEQ per level, repeat all data | 37 | 362 | 8 | 227 |
| CORE plus one SEQ per level | 126 | 273 | 11 | 31 |
| CORE plus two SEQs per level | 126 | 273 | 11 | 31 |

Ten sets with CORE and one SEQ per level leave **304 blocks** for other
content. Eleven is a tight upper bound at these sizes. The prototype
boots one level only. If a future tool requires files below 64 KiB, the
three graphics streams can form an independent ART file with no extra
blocks at today's sizes, before adding headers.

## Checks and reproducibility

- The assembled material lookup matched both tested corners of all
  49,152 collision squares against the released map. The original
  collision routes, the 689-frame checkpoint replay and the loader's
  60 error fixtures passed with layout A.
- In B the CPU model decoded all thirteen members via two opens, verified
  resident and Attic copies and closed the channel in 60 malformed or
  missing-file cases. Twelve streams match the original packed bytes.
  Expanding the row index restores the thirteenth member byte for byte.
- Both experimental builds passed the same 12 Windows Xemu cases using
  disposable SD images. The cases were title, collect, nap-collect,
  awning, exit-play, rerun, fall, score-finish, restart, wall, bin-jump
  and vertical. Neither experiment has been confirmed on hardware.
- Before adopting A, test cold start, X to BASIC, a warm RUN, long falls,
  the first HUD raster, four simultaneous enemies, basket respawns and
  an entire route on hardware. Before adopting B, also test real drive
  reads across the 64 KiB boundary, truncated files and disk errors.

Run `python3 tools/measure_stage3h.py` from the repository root with
Python 3.10 or later. It checks the approved hashes, reconstructs the
collision map and writes and reads trial D81 layouts in memory only.
The optional positional arguments accept local experimental D81 paths
for checking payloads and measuring PRG boundaries. The script reproduces
the storage calculations. The two experimental builds are local test
copies and are excluded from the releases.
