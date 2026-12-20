# Stage 4b1 - Loading a level in game mode

[CATWALK65.D81](../releases/stage4b1/CATWALK65.D81) | [Checksums](../releases/stage4b1/SHA256SUMS) | [Memory map](memory_map.md)

**Stable.** The owner confirmed [22e58c7](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/22e58c74ee5cbb16d10c6c81d6d3d34090aac003) on a physical MEGA65 on 2026-12-20.

The level data and game rules are unchanged from [Stage 4b](stage4b.md).

The first heart door still shows the score for 2.5 seconds. While the
disk is active Ami's title, the destination level and `EINEN MOMENT ...`
appear in the game font. Manual switches on the title use the same
display. Selecting the resident level does not reload it.

| Returning to BACKSTUBE | Heading to BLUMEN |
|---|---|
| ![Loading Level 1](img/stage4b1-loading1.png) | ![Loading Level 2](img/stage4b1-loading2.png) |

At initial startup BASIC shows the Attic check and the names of CORE
and LEVEL1. During a warm load BASIC appears only if an error requires
a diagnostic. X still exits to BASIC from the game.

## Hardware checklist

Mount the full disk in drive 8 on a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`. Use joystick port 2.

- [ ] Check for `CATWALK65 4B1 - ATTIC OK` and the bakery title.
- [ ] Press 2, then 1 after the title returns. Repeat with the stick.
      Watch for an unintended BASIC flash, a cursor or a damaged text
      row during each load. Check that the destination matches the star.
- [ ] Start Level 1 and reach the first door. Watch the score message,
      the loading page and the start at BLUMEN. No extra fire press
      should be needed. Release any controls held across the switch.
- [ ] Check lives, energy, points, the new clock and basket. Return
      with M and start again. Check jumping and swatting.
- [ ] After several changes press X, try `PRINT 12345` and enter `RUN`
      again. Check the original BASIC colours and a fresh title at 1.

## Reproduce

Follow the [rebuild instructions](../releases/stage4b1/README.md).
The PRG measures 11,416 bytes. The disk uses 681 data blocks and leaves
2,479 free. CORE, LEVEL1 and LEVEL2 are identical to the hardware-tested
Stage 4b files.

Run the loader, exit and progression tests in the rebuild instructions.
The loader model checks SETNAM and every CHRIN, verifies that successful
warm loads emit no CHROUT and requires a display restore before errors.
The exit suite exercises the original SYS frame and VIC snapshot.

Use the [Windows Xemu procedure](stage2a.md#windows-xemu) with
`--wait 20`. Run each option separately on the release disk.

| Option | Check |
|---|---|
| `--loading2`, `--loading1` | Stop during each manual switch and compare all 2,000 screen bytes |
| `--auto-loading` | Stop during the automatic switch after the first door and check the same page |
| `--advance`, `--carry`, `--campaign` | Preserve points, damage and lives, then finish the two-level run |
| `--title2`, `--level-back`, `--stick-back`, `--reselect` | Change levels from the title and check the final viewport |
| `--restart`, `--menu2`, `--loss-title` | Restart or return to selection |
| `--exit-win`, `--exit-level2`, `--rerun-level2` | Exit at the first door or after switching, test BASIC and restart |

The three mid-load tests use wall-clock timing. A slow host can miss
the capture window. Inspect the screenshot and check which frame was
captured before interpreting a failed assertion.

All 16 Xemu cases passed on the same release disk. The two paths to
Level 2 produced identical loading screenshots. The campaign reached
home with 1,000 points. The damage test entered Level 2 with two lives,
eight hearts and 300 points. A separate build from a Git archive
reproduced the PRG and D81 byte for byte.

## Error paths

Three additional Xemu checks used disposable copies. Each left the
original BASIC prompt ready for commands after the diagnostic.

| Change to the test disk | BASIC diagnostic |
|---|---|
| LEVEL2 omitted | `DISK ERROR: LEVEL2` |
| LEVEL1 data supplied as LEVEL2 | `INVALID LEVEL: LEVEL2` |
| LEVEL2 truncated to 400 bytes | `WRONG SIZE: LEVEL2` |
