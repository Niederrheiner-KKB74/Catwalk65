# Stage 2f2 - A calmer pace for Ami

**Stable.** On 2026-12-17 the owner confirmed [build f5a3726](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/f5a372620807e8e57988056f42098f703a2fb68b)
on a physical MEGA65 and selected it as the new development baseline.
Build, disk read-back, CPU and all 16 Xemu checks passed. The PRG and
D81 match the SHA-256 manifest. The release directory retains its
original test notes.

[Disk](../releases/stage2f2/CATWALK65.D81) | [Checksums](../releases/stage2f2/SHA256SUMS) | [Design](design.md) | [Memory](memory_map.md)

## Compare the pace

The two runs follow the same route. On the left Ami moves at the
Stage 2f1 pace. On the right she moves at 80% of that speed. This
four-second CPU replay samples every second PAL frame on both sides.
The left side matches the [Stage 2f1 recording](img/stage2f1.gif)
pixel for pixel. Actual game output remains at the PAL display rate.

![Stage 2f1 at 100% and Stage 2f2 at 80%](img/stage2f2.gif)

| Measurement | Stage 2f1 | Stage 2f2 |
|---|---:|---:|
| Game ticks per second | 50 | 40 |
| Horizontal speed | 100 px/s | 80 px/s |
| Full eight-pose stride | 320 ms | 400 ms |
| Airborne time for a level jump, nominal | 440 ms | 550 ms |
| Landing recovery, nominal | 80 ms | 100 ms |
| Maximum jump height | 66 px | 66 px |
| Joystick polls per second | 50 | 50 |

The owner reported a clear improvement in game feel at 80% speed.
Each action takes 25% longer on average. Individual display times
are rounded to whole PAL frames. The camera and Ami's position are
interpolated every frame. Rats and gameplay timers slow down with Ami. Sound effects
keep the six-frame SID gate. The RRB artwork, palette and level data
are unchanged.

## Physical MEGA65 checklist

1. Mount the matching disk in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Start with fire 1 on port 2.
2. Run right, turn, stop and cross into the second street and back.
   Check the stride and smoothness of the scrolling. Watch the HUD
   and the right edge as the camera starts and stops.
3. Try a short tap of up, then fire 2. Compare a standing jump and
   a running jump. Climb the three awnings in the first street and
   jump from the roof. Check takeoff, the highest point and the landing.
4. Try a short swat near a rat. Check the time available to react
   and whether the feet or camera appear to hesitate.
5. Press **X** during play. Check that BASIC accepts `PRINT 12345`
   and that `RUN` returns to the title. Check a restart after a win or loss.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. From the repository root run

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify_exit.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2f2/SHA256SUMS
```

The preview option writes `stage2f2.gif` into the build directory.
For Windows Xemu use the [isolated SD procedure](stage2a.md#windows-xemu)
and the current `tools/xemu_smoke.py`. Run each mode separately. The
recorded runs used Xemu win64 20260129235930, PAL, a local 128 KiB ROM,
keypad input, sound disabled and `--wait 26`.

## Recorded checks

- Repeated builds produced identical files. All four SEQ files match
  Stage 2f1 byte for byte. The loader caught ten injected faults.
- The CPU replay matched 380 simulation ticks over 475 PAL frames
  across two streets. It checked the displayed coordinates, RRB pose,
  fine scroll, camera, cache and gameplay state through the reversal.
- One-frame direction, jump, POTX and swat taps worked at each of
  the five phases. Held fire and the six-frame SID gate were checked.
- The CPU checks also covered all 84 poses at eight offsets, all
  rooftops, a win with eight fish and three hearts, return to BASIC
  with X or x in every state and a second run with reused memory.

| Xemu modes | Observed result |
|---|---|
| Default, `--play` | Complete idle and jumping poses |
| `--climb`, `--vertical`, `--summit`, `--fall` | Roof reached, upright and stretched apexes, long fall |
| `--scroll`, `--reverse`, `--turn` | Street crossing, return and repeated turns |
| `--finish`, `--restart` | Heart door with three hearts, then a fresh first street |
| `--exit-title`, `--exit-play`, `--exit-win`, `--exit-loss` | BASIC printed 12345 and returned to READY |
| `--rerun` | X from play followed by RUN returned to the title with a cold cache |
