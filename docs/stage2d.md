# Stage 2d — above the awnings

**Stable.** On 2026-12-17 the owner confirmed [build 55f1d7a](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/55f1d7a2a0b043d43119b18fec60067b4ae955da)
in Xemu and on a physical MEGA65. Two builds produced identical files.
Disk read-back, loader tests, gameplay checks and nine automated Xemu
runs passed. Both binaries match the SHA-256 manifest. The release
directory preserves the original test package and its notes.

[Disk](../releases/stage2d/CATWALK65.D81) | [Checksums](../releases/stage2d/SHA256SUMS) | [Camera and display](design.md) | [Memory](memory_map.md)

![Ami climbs to a roof awning, jumps down and returns to the first street](img/stage2d.gif)

This 7.6-second preview comes from the CPU test. It renders every other
game tick at 25 frames per second. The return trip shows all eight camera
directions. The level is 2,560 × 264 pixels. Each street has a fourth,
higher awning. The original ground route and all eight fish remain.

## Hardware checklist

1. Mount the complete Stage 2d D81 in drive 8 on a PAL MEGA65 with Attic
   RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check for the 2D Attic message
   followed by L1GFX, L1MAP, ACTORS and AMIAIR. Use joystick port 2.
2. Start with fire 1. Move with left or right, swat with fire 1 and jump
   with up or fire 2. Release before pressing again. An ordinary jump from
   the pavement should keep the vertical view still.
3. In street 1, run right and jump by the potted tree onto the low striped
   awning. Jump again near its right end to reach the fish. From the right
   side of this middle awning jump right onto the small roof awning above
   the bookshop. Pause there. The street should settle with the hearts,
   fish count and street number still in their original positions.
4. Jump straight up from the roof. Check for stars, the complete pose at
   the top and a steady HUD. Jump diagonally off the roof to the right,
   then turn back and repeat to the left. Check for broken text, repeated
   sky lines, flicker or stray tiles along all four edges. The camera
   should follow the fall back to street level. A fall itself costs no
   hearts. Puddles and rats can still hurt Ami.
5. Cross 1/8 into 2/8 and turn back. Collected fish and defeated rats
   should stay gone. Check a high jump in section 2 or 7 and watch rats
   enter the bottom of the view as Ami descends. After losing all hearts,
   restart with fire 1. Check three hearts, zero fish and the initial view.
6. Continue to 8/8. Walk to the heart door at pavement height to win.
   Fish and roof visits are optional. Fire 1 restarts. Reset exits.

## Reproduce

Use Java, Python 3.10 or later with Pillow and py65, and KickAssembler
65CE02 5.25. Set `KICKASS_JAR` or put the pinned jar in `tools/bin`.
The build checks its SHA-256. These runs used Pillow 13.0.0 and py65
1.2.0 with assertions enabled. From the repository root run

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2d/SHA256SUMS
```

- The build checks the 723-glyph atlas, 33 map rows and all five files
  read back from disk. The loader test covers both memory transfers,
  devices 8 and 9, fallback, missing Attic RAM, channel errors, wrong
  lengths and checksum failure.
- The CPU test runs the assembled game. It compares a separate crop of
  the full map with original icons and poses against the displayed tiles.
  Checks cover all 64 combinations of fine offsets, camera limits, cache
  updates, the two HUD spans, overlapping actors and clipped rats.
- A route through all eight sections collects all eight fish and wins with
  three hearts. Other checks cover all eight roof ledges, jumps and turns,
  a fall that crosses the 8-bit limit, damage, loss and restart. Omit
  `--preview` to skip GIF creation.

## Windows Xemu

Use the [isolated Windows procedure](stage2a.md#windows-xemu) in this
stage's build directory. Each mode starts a separate instance with a
disposable SD copy and the unmodified D81. The boot wait defaults to
25 seconds. The recorded runs used Xemu win64 20260129235930, PAL, a
local 128 KiB ROM and 18–19 seconds of boot time. Timed keypad input can
vary by a frame on a busy host.

| Mode | Observed result | Camera (x, y) |
|---|---|---|
| Default | Title | (0, 64) |
| `--play` | Started, moved and jumped | (0, 64) |
| `--climb` | Landed on the first roof awning with a fish | (85, 22) |
| `--vertical` | Jumped straight up from the roof | (84, 0) |
| `--summit` | Reached the upper stop while moving right | (119, 0) |
| `--fall` | Followed a diagonal descent | (153, 26) |
| `--scroll` | Entered 2/8 | (251, 64) |
| `--reverse` | Returned to 1/8 | (87, 64) |
| `--finish` | Won at the heart door with three hearts | (2240, 64) |

All nine runs checked the four chip ranges, cached map rows, HUD tokens,
screen words and game state. The screenshot check compared the HUD and
skyline with the font and map data. It allows a one-tick offset between
the screenshot and the exit dump. All nine captures matched their exact
camera positions, so the helper also checked every visible static tile
against chip RAM at 320 × 200 resolution. The automated runs used keypad
input with sound disabled. The owner confirmed the physical MEGA65 run
separately on 2026-12-17.
