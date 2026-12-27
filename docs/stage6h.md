# Stage 6h – Four-level quality pass

[PAL test disk](../releases/stage6h/CW65-6H.D81) · [Build and checksums](../releases/stage6h/) · [Memory map](memory_map.md)

**Physical MEGA65 test pending.** [Stage 6g](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage6g-stable) remains the confirmed version.
The level layouts, pickups, music and 6:30 clock are unchanged.

## Check on a PAL MEGA65

Mount **CW65-6H.D81** in drive 8. The disk name is **CATWALK65 6H** and
the ID is **6H**. Enter `LOAD "CATWALK",8` and then `RUN`. Use a joystick
in port 2. At the armchair, press **1–4** to start a chapter. **M** returns
to the title.

1. **Gardens (4).** Ride the swing across the pond. On a second pass,
   press **down + fire 1** while the seat descends over open water. Ami
   should fall clear, lose one heart and return to the bank. At the
   greenhouse, approach the middle apple from below and then try dropping
   from the upper ledge on a fresh run. The whole shaking apple should
   stay visible below the hearts until it falls.
2. **Courtyards (2).** Walk through the fish on the raised platform at
   the first quarter of the level, approaching from the left. It should
   disappear on contact and score once. Miss a crossing near the far
   bank and check that Ami can move immediately after recovery.
3. **Street (3).** Wall-jump by the café and watch the crow near the
   top of the view. Its visible part should stay on screen as it passes
   under the HUD. Check that the hearts and timer remain intact. Try
   both moving platforms and the route back from the cellar.
4. **Forest (1).** Approach the ground hedgehog near the final eighth
   from both sides. Check its warning and try a paw strike. Sleep in
   the basket, retry and continue to the next chapter.
5. Play through to the armchair. Listen for uninterrupted music and
   effects, press **X** to return to BASIC and use `RUN` to restart.

## What changed

| Case | Stage 6g observation | Stage 6h result |
|---|---|---|
| Collecting fish | Five fish missed part of their pickup range at 512-pixel boundaries | All 98 regular pickups respond across their 30 valid horizontal positions and score only once |
| Hedgehogs | Two patrols could overlap Ami across a boundary without a warning, hit or swat | Checks include the neighbouring section within cue range, with one patrol step per tick |
| Return from water | A landing on the far bank could leave the old section active for the rest of the tick | Enemy checks use the landing section immediately |
| Upper screen edge | The renderer removed an entire enemy when its origin left the view | Visible rows remain below the HUD until the last row leaves the playfield |
| Dropping from the swing | The descending seat caught Ami again in 8 of 128 phases | Ami clears the seat in all 128 phases |
| Garden apple | Only 18 of 37 warning frames showed the entire fruit on the drop route | All 37 frames show the warning on both approaches |

### Garden warning

Stage 6g on the left and 6h on the right, captured in Xemu on the same
PAL frame. Look just below the hearts. The camera now keeps an extra
eight pixels in view while the apple starts to fall.

![The red apple is partly covered by the HUD on the left and fully visible on the right](img/stage6h-apple.png)

### Crow at the café

The assembled game rendered at the same camera position with the CPU
test harness. In 6h on the right, the underside of the crow remains
visible above the upper café window.

![The crow disappears early in 6g on the left and clips at the top edge in 6h on the right](img/stage6h-crow.png)

## Balance on a repeatable route

The same joystick sequence traversed all four 4,096-pixel levels.
Times include waiting for platforms at 40 game ticks per second. They
exclude chapter cards and separate visits to the four hidden rooms.

| Chapter | Time | Pickups | Points earned | Wall jumps |
|---|---:|---:|---:|---:|
| Forest | 53.93 s | 18 / 25 | 2,620 | 2 |
| Courtyards | 60.45 s | 21 / 25 | 3,060 | 4 |
| Street | 64.25 s | 13 / 23 | 1,790 | 6 |
| Gardens | 60.45 s | 23 / 25 | 3,290 | 0 |
| **Total** | **239.08 s** | **75 / 98** | **10,760** | **12** |

The street asks for the most precise timing. Each moving platform
offers a 0.70-second boarding window from the tested left takeoff point.
The route also leaves ten optional items there. These times describe
a rehearsed run. A first playthrough with exploration and retries can
take much longer, so the test gives no reason to shorten the timer.

## Verification

- **Build.** Two independent builds produced identical PRG and D81 files.
  CORE and LEVEL1 match 6g byte for byte. The cold loader expanded 42
  members and rejected 144 malformed headers in the separate CPU checks.
- **Automated checks.** All 46 test runs passed. They cover gameplay,
  graphics, storage, sound, transitions and return to BASIC. The five
  songs matched their reference streams at all 50 registers for two loops
  each. Additional joystick routes collected the three gold fish in each
  hidden room and returned Ami to the entrance with 750 extra points.
- **Xemu PAL, ROM 920395.** Both disks reached home with 10,760 points,
  nine hearts and three lives in an uninterrupted run. Separate chapter
  runs yielded 301 matched frame pairs. The four differences were all
  confined to enemy pixels immediately under the HUD. Separate runs
  checked the swing drop, apple warning, street cellar and BASIC restart.
- **Physical hardware.** Awaiting the owner's report on graphics, input,
  sound and timing.

After building, run these focused checks from `build/`.

```sh
for check in pickups enemies floats swing fruit trails storage audio exit
do
    python3 "../tools/verify_${check}.py" || exit 1
done
python3 ../tools/verify.py --quick --foe-clip
```
