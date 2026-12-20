# Stage 4a1 – Level selection and energy display

[CATWALK65.D81](../releases/stage4a1/CATWALK65.D81) · [Checksums](../releases/stage4a1/SHA256SUMS) · [Memory map](memory_map.md)

**Stable.** The owner confirmed [68b9a18](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/68b9a18201ff5787b50f7f256b9118905cb0385e) on a physical MEGA65 on 2026-12-20.

This revision keeps the two [Stage 4a](stage4a.md) test layouts and
their shared platform geometry. It changes the opening storefront of
Level 2 and the way players return to the title.

| Level 1, bakery | Level 2, florist |
|---|---|
| ![Gold star at 1 over BACKSTUBE](img/stage4a1-level-back.png) | ![Gold star at 2 over BLUMEN](img/stage4a1-title2.png) |

## Controls

| Screen | Action | Result |
|---|---|---|
| Title | 1 or joystick left | Select the bakery |
| Title | 2 or joystick right | Select the florist |
| Title | Fire 1 | Start the marked level |
| Playing or retry | M | Abandon this run and return to the title |
| Retry with lives left | Fire 1 | Continue at the entrance or saved basket |
| Game over or home | Fire 1 | Return to the title with the same level selected |
| Game over or home | 1 or 2 for the other level | Load it and show its title |
| Any game screen | X | Return to BASIC |

On the title, use the number row or move the stick horizontally.
Wait for the gold star to move. Fire held during loading or on returning
to the title must be released before starting. Release fire 2 as well
so the title can sample its idle polarity. The number keys remain
inactive during play and retry. M resets points, pickups, time and the
checkpoint. Returning to the title keeps the resident level in memory.
Only a change of level reads another file.

![Three lives and nine separated hearts](img/stage4a1-start.png)

The old eight-pixel heart touched both neighbours and had an off-centre
tip. The new six-pixel heart has matching left and right halves in every
row. The unused edge columns leave two sky pixels between hearts.
The adjacent sky glyphs still guard vertical scrolling.

## Hardware checklist

Mount the complete disk in drive 8 on a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and `RUN`.

- [ ] Check for `CATWALK65 4A1 - ATTIC OK`, CORE, LEVEL1 and the star at 1.
- [ ] Select 2, 1, then 2. Compare the shop names and displays above.
      Repeat with the stick. The selected level should stay on its title.
- [ ] Start Level 2. Confirm Lvl.2, three lives, nine separate hearts,
      zero points and 5:00. Check the gaps while climbing and after a hit.
- [ ] Press M in play. Check that the star stays at 2 without a disk read.
      Select Level 1 and start it. Try M again at a retry prompt.
- [ ] Lose two lives and use fire to continue each time. After the third
      loss, hold fire, release it, then press once. The title must stay
      visible until the next press. Select the other level.
- [ ] Reach home. Return with fire and check that a new game starts
      without an old checkpoint or score. Use X and try RUN again.

## Build and verification

Follow the [rebuild instructions](../releases/stage4a1/README.md).
The disk uses 680 data blocks and leaves 2,480 free. The PRG measures
10,942 bytes. CORE, LEVEL1 and LEVEL2 measure 23,105, 69,029 and
69,299 bytes respectively. Keep the four files together.

Run the [Stage 4a CPU suites](stage4a.md#reproduce) from the current
checkout, substituting stage4a1 for the checksum path. The storage
test checks both heart bitmaps and compares Level 1 to 3j outside
the updated HUD. The lives and rendering tests check that holding
fire cannot pass through the title into a new game.

Use [isolated Xemu](stage2a.md#windows-xemu) with `--wait 20`.
In addition to the Stage 4a checks, run each of these separately.

| Option | Expected result |
|---|---|
| `--stick-back` | Select 2 then 1 by joystick, reading CORE just once |
| `--menu2` | Walk in Level 2, press M and return to the florist title |
| `--loss-title` | Exhaust three lives, press fire and remain at the bakery title |
| `--reselect` | Select 2, play, use M, select 1, lose three lives, return with fire, select 2 |
| `--restart` | Reach home, return to title, then start with a second press |

## Test results

A second build from a clean source copy reproduced the PRG and D81
byte for byte. All 19 Xemu runs used that D81. The combined run read
CORE, LEVEL1, LEVEL2, LEVEL1 and LEVEL2 in order. With the florist title
back on screen it showed three lives, nine hearts, zero points and 5:00
in RAM. The keyboard and joystick round trips also passed independently.

The other runs covered the title, starts in both levels, three jumps in
Level 2, the M shortcut, game over and return, finishing and restarting,
timeout, the midpoint save, dog and crow stuns and recovery, BASIC exit
and a fresh RUN.
