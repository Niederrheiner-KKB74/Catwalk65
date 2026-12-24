# Stage 6b1 - Courtyard pots and homecoming portraits

[PAL disk](../releases/stage6b1/CW65-6B1.D81) | [Checksums](../releases/stage6b1/SHA256SUMS) | [Memory map](memory_map.md) | [Hardware baseline](stage6b.md)

## Watch the balcony

In the courtyards the warning alternated between a standing pot and
a tilted falling pose with yellow marks. The base stayed in one place.
All three automatic pots now follow the street's 12-step rocking motion.
The pot shifts up to three pixels in either direction and leans slightly.
It retains the original 30 simulation ticks of warning. Swatting, falling,
impact and the remaining fragments follow the existing rules.

![First pot on the balcony as Ami leaves the moving platform](img/stage6b1-yard-pot.png)

## Read the signs

The large letters have twelve individually drawn rows, separate umlaut
dots, fine diagonals and a one-pixel shade. All nine signs use the new
lettering. The smaller captions, two-second pauses, paw animation and
fire controls keep their Stage 6b behaviour.

![Hinterhöfe at the end of the forest](img/stage6b1-forest-end.png)
![Straße at the end of the courtyards](img/stage6b1-yard-end.png)
![Gärten at the end of the street](img/stage6b1-finish.png)

## Back at the armchair

Ami's pale fur and blue eyes and Toffi's broader mask and green eyes
come from two dedicated portraits drawn at the game's native resolution.
The final room has a stitched cushion, a flowering plant and small glints
around the cat flap. The sleeping cats still breathe together below the sign.

![Both portraits and the sleeping cats on the cushion](img/stage6b1-home.png)

## Checks

A fresh build from the staged sources reproduced CATWALK.PRG, the D81
and the symbol file byte for byte. The disk still contains CATWALK, CORE
and LEVEL1. The [ShooterMega65 sound review](sid-shooter65.md) is
separate from the game changes. The extracted audio and music data match 6b.

From build/, run the following with the matching assembler output.

- `python ../tools/verify_fruit.py` checks all 30 warning steps at all
  three sites, edge clipping, HUD protection, swats, hits and resets.
- `python ../tools/verify_storage.py` reconstructs the nine cards at
  all five animation steps from the disk.
- `python ../tools/verify.py --quick --cards` checks both sign positions,
  eight scroll offsets and the restored actor graphics.
- `python ../tools/verify.py --quick --home` checks the room animation.
  `python ../tools/verify_chapters.py` checks the pauses and input.
- `python ../tools/verify_loader.py` exercises cold loading and error recovery.

Xemu checked the two courtyard strips, their vertical guards and the
three visible RRB rows at the rightmost point of the motion. The chapter
and ending captures matched all 320 cells and 20,480 pixels per card.
The screenshots above are from the disk identified in the checksums.

## PAL hardware check

1. Mount **CW65-6B1.D81** in drive 8. Check disk ID **B1** and
   **CATWALK65 6B1 - ATTIC OK** on startup.
2. Select **2** at the title. Ride the first moving platform across
   the water. As Ami steps onto the crates, watch the pot on the
   balcony overhead. Look for smooth sideways rocking, a clean
   background and a single fall. Compare the warning with **3**.
3. Finish the forest or street to check the umlauts in **HINTERHÖFE**
   or **GÄRTEN**. Skip with a fresh press of fire 1. Check Ami and
   the HUD immediately afterwards. Repeat after losing a life.
4. Finish the gardens. Check both pairs of eyes and the whiskers in
   **WIEDER ZU HAUSE**. Fire 1 should return to the title. Try **X**
   and then `RUN` to check a second launch.

Stage 6b1 was confirmed on a physical MEGA65.
