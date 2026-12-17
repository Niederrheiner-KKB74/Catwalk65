# Stage 2e — streaming street tiles from Attic RAM

**Stable.** On 2026-12-17 the owner confirmed [build e4851a8](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/e4851a812d0b5eadda865ed922a744b950037ccd)
in Xemu and on a physical MEGA65. Two builds produced identical binaries.
Disk read-back, loader tests, CPU checks and eleven automated Xemu runs
passed. Both binaries match the SHA-256 manifest. The release directory
preserves the original test package and its notes.

[Disk](../releases/stage2e/CATWALK65.D81) | [Checksums](../releases/stage2e/SHA256SUMS) | [Cache design](design.md) | [Memory](memory_map.md)

The street, poses and controls are unchanged. Stage 2e keeps the map and
atlas in Attic RAM. During play DMAgic brings tiles into a 96 KiB ring
in chip RAM. The original four SEQ files match Stage 2d byte for byte.
The CPU test also reproduced this 190-frame preview exactly.

![Ami climbing, crossing a section boundary and returning](img/stage2d.gif)

## Hardware checklist

1. Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for the 2E Attic message,
   four successful loads and the normal street title. Leave the image
   mounted. During play there should be no further disk loads.
2. Use joystick port 2. Fire 1 starts or swats, up or fire 2 jumps.
   Walk from 1/8 to 2/8, then return to 1/8. Cross the boundary several
   times and reverse direction quickly. Watch window frames, lampposts,
   the kerb and both screen edges for old tiles, gaps or pauses.
3. Collect the first fish and jump from the middle awning to the roof.
   Jump straight up, then diagonally off the roof. Check for a steady
   status line, complete scenery during descent and correctly drawn
   rats. Return to the fish. Its original backdrop should remain visible.
4. Travel through all eight sections. Check for regular stutters as
   new tiles appear. Pay particular attention to the last two streets,
   which use map columns above 255. Reach the heart door at street
   level in 8/8. The fish are optional.
5. Press fire 1 after winning and again after a later loss. A restart can
   briefly blank the screen while the opening view is rebuilt. Check
   for the original street, three hearts, no collected fish and no
   leftover pieces of the final street. Reset exits.

## Reproduce

Use Java, Python 3.10 or later, Pillow, py65 and KickAssembler 65CE02
5.25. Set `KICKASS_JAR` or put the pinned jar in `tools/bin`. The build
checks its SHA-256. These runs used Pillow 13.0.0 and py65 1.2.0 with
assertions enabled. From the repository root run

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2e/SHA256SUMS
cmp stage2e.gif ../docs/img/stage2d.gif
```

The loader tests cover device selection, missing Attic RAM, I/O errors,
incorrect lengths and corruption in the final partial pages of L1GFX and
L1MAP. Before the game's cache starts, the loader must leave both cache
banks untouched. The test verifies every checksum read address and length.

The CPU model seeds the cache with stale data. It checks DMA sources,
destinations, transfer counts and resulting slots against the Stage 2d assets. The
pixel tests cover all 64 fine offsets, camera limits, overlapping actors,
the fixed HUD and all eight roof ledges. One route wins with every fish
and all three hearts. Both victory and loss exercise the restart code.

### Measured cache activity

After the initial fill, the CPU test crossed all 320 map columns and
returned, adding reversals at wrap points and changing both axes.
It checked that each normal step replaced at most one offscreen column.

| Measurement | Result |
|---|---:|
| Initial ring fill | 1,536 tiles |
| Column replacements during the sweep | 600 |
| Slot comparisons | 19,200 |
| Matching tiles reused | 7,072 |
| 64-byte glyph transfers | 12,128 |
| Peak glyph transfers in one step | 26 |
| Peak glyph and index payload in one step | 1,728 bytes |

The peak includes 26 glyphs and 32 two-byte map words. It excludes the
one-time fill, restart, screen copies, sprite composition and descriptor
overhead. Counts measure data movement. They do not measure frame timing.

## Windows Xemu

Use the [isolated Windows procedure](stage2a.md#windows-xemu) in this
stage's build directory. Each pass uses a disposable SD copy, the
unmodified disk and a private emulator instance. The recorded tests
used Xemu win64 20260129235930 in PAL mode with a local 128 KiB ROM,
keypad input, sound disabled and a 19–20 second boot wait. Timed input
can vary slightly on busy hosts.

Each run checks the final 48 column tags, all 1,536 logical IDs and
tile contents, pinned glyphs, actor poses, page words and game state.
The screenshot check compares the HUD, skyline and visible static tiles
with the map and chip data. Counts below include the cold start.

| Mode | Check | Column fills | Glyph transfers |
|---|---|---:|---:|
| Default | Title | 48 | 1,536 |
| `--play` | First jump | 48 | 1,536 |
| `--climb` | Roof awning | 55 | 1,688 |
| `--vertical` | Vertical jump to upper stop | 55 | 1,688 |
| `--summit` | Diagonal jump | 59 | 1,777 |
| `--fall` | Descent | 64 | 1,875 |
| `--scroll` | Entered 2/8 | 76 | 2,108 |
| `--reverse` | Returned to 1/8 | 97 | 2,528 |
| `--turn` | Four quick round trips | 124 | 3,036 |
| `--finish` | Reached the heart door with three hearts | 320 | 7,024 |
| `--restart` | Restarted at the first street after victory | 368 | 7,924 |

The owner confirmed the physical MEGA65 run separately. No frame-rate
measurement was reported for the 50 Hz target.
