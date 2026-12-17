# Stage 2c — Ami on a scrolling street

**Stable.** On 2026-12-17 the owner confirmed [build 67e3cdf](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/67e3cdf3d9132fb656f1c4a3a6c6f1208545ae1d)
in Xemu and on a physical MEGA65. Assembly, disk read-back, CPU and
loader checks and five automated Xemu runs also passed. Both binaries
match the SHA-256 manifest. The release directory preserves the original
test package and its notes.

[Disk](../releases/stage2c/CATWALK65.D81) | [Checksums](../releases/stage2c/SHA256SUMS) | [Camera and rendering](design.md) | [Memory](memory_map.md)

![Ami jumps, collects a fish, crosses a section boundary and returns](img/stage2c.gif)

The preview uses the assembled game and disk assets in the CPU test.
It shows every second game tick at 25 frames per second.

## Hardware checklist

1. Mount the whole Stage 2c D81 as drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check for the 2C Attic message,
   L1GFX, L1MAP, ACTORS and AMIAIR. The title should have a tree on the
   left and the bookshop on the right.
2. Use joystick port 2. Fire 1 starts or swats. Up or fire 2 jumps.
   Release before pressing again. Check three hearts, zero fish and 1/8.
3. Walk right past the middle of the screen. Stop briefly, then turn left
   and right several times. Watch the lampposts, window frames and kerb.
   The camera should settle smoothly. Check both edges for gaps, a stray
   column or fragments of rats. Hearts, fish count and street number
   should stay fixed even while the background moves by a single pixel.
4. Jump across the first boundary, then return to 1/8. Check for a
   continuous jump and a single counter change in each direction. Collect
   a fish, swat a rat and come back. Both should stay gone. Check that the
   remaining rats can enter and leave the picture cleanly.
5. Jump from a high awning in section 2 or 7. The ears can disappear
   above the playfield but the status line should remain intact. Step
   into a puddle and check damage and blinking. After losing all hearts,
   use fire 1 to restart with the camera at the left edge and fresh items.
6. Cross all seven boundaries without disk loads. The view should stop
   scrolling near the end. Walk to the heart door at street level in 8/8
   to win. Fish are optional. Fire 1 restarts after victory. Reset exits.

## Reproduce

Use Java, Python 3, Pillow, py65 and KickAssembler 65CE02 5.25. Set
`KICKASS_JAR` or put the pinned jar in `tools/bin`. The build verifies its
SHA-256. These checks used Pillow 13.0.0 and py65 1.2.0 with assertions
enabled. From the repository root run

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2c/SHA256SUMS
```

- Two builds produced identical binaries. All five disk files read back
  correctly. The four SEQ files match the Stage 2b disk byte for byte.
- The loader test runs the assembled loader against KERNAL and DMA models.
  It checks the transfers, device selection, missing Attic RAM, I/O errors,
  short and long reads and corrupted map data.
- The gameplay test checks forward and reverse travel, stopping, airborne
  transitions, persistence, damage, loss and restart. One route reaches
  the door with eight fish and all three hearts. Pixel comparisons use a
  separate crop of the full map with original icons and poses to check
  all eight fine offsets, overlapping actors, both edges and high jumps.
  Omit `--preview` to skip GIF creation.

## Windows Xemu

Use the [isolated Windows procedure](stage2a.md#windows-xemu) from this
stage's build directory. Run the helper once without a mode and then once
with each of the flags below. The default boot wait is 25 seconds. The
recorded runs used 17 seconds and Xemu win64 20260129235930 in PAL mode.
Keypad timing can vary on a busy host.

| Mode | Observed result |
|---|---|
| Default | Title at camera 0 |
| `--play` | Started, moved right and jumped |
| `--scroll` | Entered 2/8, camera at pixel 251 |
| `--reverse` | Returned from 2/8 to 1/8, camera at pixel 87 |
| `--finish` | Won at the heart door with three hearts, camera at pixel 2,240 |

Each pass checks the four loaded chip ranges, the cached map rows, screen
words and game state. The PAL screenshot check compares the HUD to the
unshifted font row and the next 56 scanlines to the disk map. It allows
one tick between the screenshot and the exit dump. All five screenshots
matched the recorded camera position. The emulator ran with sound off.
The automated runs used keypad input. The owner confirmed the physical
MEGA65 run separately on 2026-12-17.
