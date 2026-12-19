# Stage 2j - Disk packing and PAL performance

**Stable.** On 2026-12-19 the owner confirmed
[build 4ed18f0](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/4ed18f028f015cff624330e002d8b50bfd2b7be9)
on a physical MEGA65. Play was unchanged and the BASIC check after
one game returned **92 logical PAL lines**. Both binaries match the
SHA-256 manifest. The release directory retains its original test notes.

Stage 2j ships **one playable level**. The street, its twelve houses,
the 84 Ami poses and the controls are unchanged from [Stage 2i3](stage2i3.md).

[Disk](../releases/stage2j/CATWALK65.D81) | [Checksums](../releases/stage2j/SHA256SUMS) | [Design](design.md) | [Memory map](memory_map.md)

## Physical MEGA65 checklist

1. Mount the complete Stage 2j D81 as drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Check for
   `CATWALK65 2J - ATTIC OK`, nine file names and `DMA AND CHECKSUMS OK`.
   Use the new PRG and its matching packed files together.
2. On joystick port 2, leave fire 2 released and start with fire 1.
   Check the transition from the title, jump with fire 2 and swat a
   rat. Check both directions of movement for missing pixels or trails.
3. Pick up a fish, cross into another street and lose a heart. Each
   change should appear in the HUD immediately. Climb the awnings
   in [street 3](stage2i3.md#physical-mega65-checklist) and check
   the top line, fixed sky and half-speed skyline.
4. From the last awning in street 2, jump towards street 3, then let
   go of right on the way down. Check for pauses or torn rows during
   the long fall. Check the goal in street 8 and restart with fire 1.
5. Press X, release it and read the peak raster span in BASIC before
   the next `RUN`. A new `RUN` clears the peak and reloads the files.

Enter these two commands at the BASIC prompt. The result is a count
of logical PAL lines. After a short run and jump in Xemu, BASIC showed
12, matching the saved value in memory.

```basic
BANK 0
PRINT PEEK(46592)+256*PEEK(46593)
```

Record the number along with the route you played. Try `RUN` again
to check that the title, HUD and controller still work.

## Disk space

Each SEQ uses its own WZ stream. The loader expands it into its
original slot and verifies the result before starting the game.
The D81 image is always 819,200 bytes. What matters for additional
levels is the number of free data blocks, each holding 254 bytes.

| File | 2i3 bytes | 2j bytes | 2i3 blocks | 2j blocks |
|---|---:|---:|---:|---:|
| CATWALK (PRG) | 8,055 | 8,083 | 32 | 32 |
| L1GFX | 62,400 | 13,750 | 246 | 55 |
| L1GFX2 | 62,400 | 13,873 | 246 | 55 |
| L1GFX3 | 62,336 | 12,912 | 246 | 51 |
| L1MAP | 49,152 | 8,158 | 194 | 33 |
| L1LOW | 49,152 | 13,256 | 194 | 53 |
| L1COL | 12,288 | 324 | 49 | 2 |
| L1BACK | 21,760 | 2,234 | 86 | 9 |
| ACTORS | 1,152 | 236 | 5 | 1 |
| AMIRRB | 54,848 | 8,341 | 216 | 33 |
| **All nine SEQs** | **375,488** | **73,084** | **1,482** | **292** |
| **Used including PRG** | **383,543** | **81,167** | **1,514** | **324** |
| **Free blocks** | | | **1,646** | **2,836** |

The nine files require 80.5% fewer bytes. Their uncompressed contents
match the Stage 2i3 disk byte for byte. The PRG still fits 32 blocks.
[verify_storage.py](../tools/verify_storage.py) builds trial images in
memory, checks the allocation bitmap and reads back every file with
copies of the current data under different names.

| Files shared between levels | 2i3 sets | 2j sets | 2j free blocks after trial |
|---|---:|---:|---:|
| PRG only | 2 | 10 | 208 |
| PRG, ACTORS and AMIRRB | 2 | 11 | 256 |

With both actor files shared, the fixed part occupies 66 blocks.
Each further copy of the seven level files needs 258 blocks. Eleven
such levels would leave 65,024 payload bytes. Budget separately for
music, menus, level selection and differences in art compressibility.

## Startup and frame time

The Xemu launch-to-title estimate fell from **10.0 s to 5.2 s**.
These are medians of five warm launches per build on the same host.
The estimate includes process startup, PAL boot, autoload, unpacking
and initial drawing. A private timing run stopped about three seconds
after the last process read and subtracted elapsed title ticks at
50 Hz from the time since launch. SD image copying was excluded.
Physical disk and SD loading times will vary.

[verify_perf.py](../tools/verify_perf.py) replays the same inputs on
the Stage 2i3 and 2j engines. The table gives mean work per frame.
The py65 CPU model and DMA byte counts are separate measurements.
Neither accounts for bus contention on the physical machine.

| Route | Frames | 2i3 CPU cycles | 2j CPU cycles | Change | 2i3 DMA bytes | 2j DMA bytes |
|---|---:|---:|---:|---:|---:|---:|
| Idle | 50 | 24,463 | 15,577 | −36.3% | 7,170 | 6,336 |
| Run | 150 | 13,290 | 8,974 | −32.5% | 6,335 | 6,128 |
| Climb to street 3 | 1,127 | 20,141 | 14,659 | −27.2% | 7,638 | 7,155 |
| Roof to pavement | 85 | 25,169 | 19,245 | −23.5% | 10,241 | 9,751 |

The simulation still advances at 40 Hz with 50 Hz PAL presentation.
Starting from the title avoids a second load of 984 tiles. The long
fall still peaks at 164 tile fetches in one frame.

The new sampler reads the nine-bit logical raster after rendering.
It measures from line 249, excludes the cold draw and blanked restart,
and keeps the maximum elapsed line count modulo 312. It includes the
title, controls, simulation, rendering and DMA. The counter alone
cannot detect a workload that wraps an entire frame. Use the visual
checks above alongside the reading.

### Physical MEGA65 result

The reported peak of 92 corresponds to roughly 5.9 ms, or 29.5% of
a nominal 20 ms PAL frame. Counting from line 249 modulo 312 puts
the sample at logical line 29. With the standard PAL origin the
visible HUD begins around logical line 44 (physical raster 88).
The VIC-IV starts fetching earlier, so the gap of about 15 logical
lines to visibility is only a timing reference.

The counter does not record which scene produced the peak. The Xemu
maximum of 29 lines below came from a separate test route. These
values do not establish a hardware-to-emulator speed ratio.

## Verification

- A clean build reproduced the PRG and D81. The 850-frame first climb
  matched the Stage 2i GIF byte for byte. The full route, 84 poses,
  64 scroll combinations, camera, parallax, collision, second fire
  button, BASIC return and reused RAM checks passed.
- The assembled loader issued 73,084 CHRIN reads. Tests verified every
  output slot, page and partial page, including overlapping matches
  at distance 16,384. It rejected 35 simulated I/O, size or checksum
  faults and 13 malformed WZ streams. The raster check covered all
  312 PAL lines with seven previous peaks.
- All 20 Xemu modes passed on Win64 build 20260129235930, PAL,
  keypad input, sound disabled, `--wait 20`. The peak span was
  11 lines on the title, 25 on the awning route and 29 during the
  long fall, the highest value observed. The tested HUD images
  matched Stage 2i3 at the eight corresponding checkpoints.
- Six private disk copies tested KERNAL errors in Xemu. A missing
  L1MAP, bad signature, short and long inputs, impossible distance
  and a damaged literal all identified the file and returned to BASIC.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. The WZ encoder is part of the build.

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_camera.py
python3 ../tools/verify_collision.py
python3 ../tools/verify_parallax.py
python3 ../tools/verify.py --perf
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2j/SHA256SUMS
```

For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu).
Run each mode separately. The default tests the title. Other modes
cover play, scroll, reverse, turn, settle, climb, summit, vertical,
fall, awning, bin, bin-jump, finish, restart, exit-title, exit-play,
exit-win, exit-loss and rerun. Append
`--awning --wait 20` for the street 3 route or `--fall --wait 20`
for the descent. Increase the wait on slower hosts.
