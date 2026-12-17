# Stage 2f — Ami in the raster rewrite buffer and X to BASIC

**Stable.** On 2026-12-17 the owner confirmed [build 97b9f82](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/97b9f8245e82a817ad2a7017fca4005fd2e99c33)
in Xemu and on a physical MEGA65. Both builds produced identical files.
Disk read-back, loader, CPU and Xemu checks passed. The two binaries
match the SHA-256 manifest. The release directory retains its original notes.

The owner also requested brighter, more alert eyes and more complete
walking, jumping and falling animations for the next build.

[Disk](../releases/stage2f/CATWALK65.D81) | [Checksums](../releases/stage2f/SHA256SUMS) | [Design](design.md) | [Memory](memory_map.md)

## Ami at game resolution

The left pose is from the Stage 2e disk and the right pose is from Stage
2f. Both are enlarged ten times with no smoothing.

![Stage 2e and Stage 2f title poses](img/ami-2f.png)

Ami now has a 32 × 24 pixel cell. The seal mask reaches her nose,
with blue eyes, separate whisker marks and a tan chin above the white
chest. All 34 poses share this face. The wider picture keeps the
original collision rules. Rats, fish, street art and jump timing are
unchanged.

![Ami climbs, jumps, crosses the street boundary and returns in the CPU test](img/stage2f.gif)

## Physical MEGA65 checklist

1. Mount the complete Stage 2f disk as drive 8 on a PAL MEGA65 with
   Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. The loader should list
   L1GFX, L1MAP, ACTORS and AMIRRB and report successful checksums.
2. On the title, inspect the eyes, chin, ears and tail. Press and hold
   **X** briefly, then release. Check for normal BASIC colours, a
   blinking cursor, no stray X and no sustained SID tone. Enter
   `PRINT 12345`. Expect 12345 and a new READY prompt.
3. Enter `RUN` again. Use joystick port 2 and fire 1 to start. Turn
   both ways. Jump using up or fire 2. Try a swat on the ground and
   another in mid-air. Look for holes, duplicate outlines or remnants
   around the paws when Ami overlaps a rat or blinks after a hit.
4. Climb the first three awnings, jump straight up from the roof and
   then leap right. Check the ears against the fixed HUD, the landing
   and the street to Ami's right. Cross into 2/8 and turn back several
   times. Check the right border and the scenery during fast turns.
5. Press X during a jump. Verify that BASIC accepts input and that
   `RUN` starts with a fresh title. X also works on the victory and
   game-over screens. Fire 1 there still starts a new round.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or place the jar in
`tools/bin`. From the repository root run

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify_exit.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2f/SHA256SUMS
```

The preview option writes the disk comparison and a 190-frame CPU
simulation in the build directory. For Windows Xemu use the
[isolated SD procedure](stage2a.md#windows-xemu) with the current
`tools/xemu_smoke.py`. Use a separate launch per mode. The test runs
used Xemu win64 20260129235930, PAL, a local 128 KiB ROM, keypad input,
sound disabled and `--wait 22`. Allow more boot time on a slower host.

## Recorded checks

- The PRG and all four SEQ files matched disk read-back. The loader
  test exercised ten fault cases, including corruption in AMIRRB's last
  partial page. Chip copies were checked in banks 0 and 1.
- The CPU tests covered 34 poses at all eight vertical offsets, both
  directions, the high X bit, 64 fine-scroll combinations, damage
  blinks, overlapping actors, the eight rooftop jumps and a win with
  all fish and hearts. A second entry reused the loaded program.
- The exit test covered X and x in all four game states, including
  held keys, stack balance, palette, display and keyboard restoration.

| Xemu modes | Observed result |
|---|---|
| Default, `--play` | Complete idle and jumping poses |
| `--climb`, `--vertical`, `--summit`, `--fall` | Roof reached, vertical and diagonal jumps, descent |
| `--scroll`, `--reverse`, `--turn` | Street crossing, return and repeated turns |
| `--finish`, `--restart` | Heart door with three hearts, then a fresh first street |
| `--exit-title`, `--exit-play`, `--exit-win`, `--exit-loss` | X returned to BASIC. Each PRINT command produced 12345 and READY |
| `--rerun` | X from play followed by RUN returned to the title with a cold cache |

All twelve in-game captures contained one complete Ami pose matching
the indexed pixels. Separate checks compared the street, HUD, right
border and chip data. The four BASIC captures were checked in screen
RAM. The owner confirmed the physical MEGA65 run separately.
