# Stage 2b · Ami's eight streets

**Stable** · On 2026-12-17 the owner confirmed [build 94db287](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/94db2877fab035a3501b6e7e5df77cc118bfac41)
in Xemu and on a physical MEGA65. The D81, loader and CPU tests also passed.
The release directory preserves the original test package and its notes.
Both game files match the [SHA-256 manifest](../releases/stage2b/SHA256SUMS).

[Disk](../releases/stage2b/CATWALK65.D81) · [Layout](memory_map.md) · [Renderer](design.md)

![Eight views reconstructed from the running game code by the CPU test](img/stage2b.png)

## Start and hardware checks

1. Mount the entire Stage 2b D81 as drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. The standalone PRG requires the four
   matching SEQ files. The larger artwork takes longer to load than Stage 2a.
2. Check for the 2B Attic message, L1GFX, L1MAP, ACTORS and AMIAIR. The title
   should show a sunset, a tree on the left and a bookshop on the right.
3. Start with fire 1 on joystick port 2. Check three hearts, zero fish and
   1/8. Walk with left/right, swat with fire 1 and jump with up or fire 2.
   Release before pressing again. Check diagonal jumps, turns and landings.
4. Jump from the highest striped awning in section 2 or 7. The ears can
   leave the playfield but the status line must remain intact. Watch for
   missing pixels behind Ami and the rats, especially where they overlap.
5. Collect a fish. Check that its backdrop reappears. Walk through a
   puddle to test damage and blinking. Check that losing the last heart
   allows a restart with fresh fish and three hearts.
6. Cross all seven boundaries to the right. The map changes one screen at
   a time without disk access. Check that 4/8 continues, 8/8 has a heart
   door and walking to it at pavement height wins. Fish are optional.
   Fire 1 restarts after winning. Reset exits.

## Reproduce

From the repository root, use Java, Python 3, Pillow, py65 and
KickAssembler 65CE02 5.25. Set KICKASS_JAR or put the pinned jar in
tools/bin. The build checks its SHA-256. This release used Pillow 13.0.0
and py65 1.2.0. Leave Python assertions enabled.

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify.py
sha256sum -c ../releases/stage2b/SHA256SUMS
```

- The build stages the immutable palette, icons, actors and glyphs from
  src/street, then runs the street and pose generators. It checks tile
  bounds, the wide map size and all five files read back from the D81.
- The loader test executes the assembled program with KERNAL and DMA
  models. It checks Attic and chip bytes, devices 8 and 9, fallback,
  absent Attic RAM, channel errors, truncation, excess data and a
  corrupt high byte at the end of L1MAP.
- The gameplay test executes the assembled renderer and input logic. It
  checks all eight page copies, every fish and puddle, a full-health
  eight-fish win, loss, restart, attack and animation transitions.
  Pixel comparisons cover the screen edges, all four horizontal shifts,
  overlapping actors and jumps above the top edge of the playfield.
  The preview comes from that CPU test. It does not measure PAL timing,
  VIC-IV output, sound or a real joystick.

## Xemu on Windows

Use the [isolated Windows procedure](stage2a.md#windows-xemu) with this
stage's build directory. The updated helper checks both high banks,
the first 40-column view, character ranges and input. Boot wait defaults
to 25 seconds. Increase `--wait` if needed. Run both without and with
`--play`. Keep the ROM, SD image and dumps local.
