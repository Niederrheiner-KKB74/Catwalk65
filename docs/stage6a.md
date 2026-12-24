# Stage 6a – At the armchair

[PAL disk](../releases/stage6a/CW65-6A.D81) | [Checksums](../releases/stage6a/SHA256SUMS) | [Memory map](memory_map.md) | [Hardware baseline](stage5h.md)

The first step in Stage 6 puts the title, chapter selector and help
in the room where the story begins. Ami breathes in her sleep while
Toffi rests on the back of the chair. Both cats stay in view when
the guide is open. The clock stays at 6:30.

![Title with Geschichte selected](img/stage6a-title.png)

## Starting a game

| Input at the title | Result |
|---|---|
| Fire 1 on **Geschichte** | Watch the departure and start in the forest. A second press skips the intro |
| Left or right | Step through the story, forest, courtyards, street and gardens in either direction |
| Fire 1 on a chapter | Start a new run at that chapter with 3 lives, 9 hearts and no points |
| Up, down or **H** | Open the controls |
| Left or right in help | Switch between the controls and tips |
| Fire 1, up or down in help | Return to the same selection |
| **1** to **4** | Start the corresponding chapter immediately, including from help |
| **M** | Return to the default story selection. During play this ends the run |
| **S** or **X** | Toggle music or exit to BASIC |

![The courtyards selected with two right presses](img/stage6a-chapters.png)

The guide uses F1 and F2 for the two joystick buttons. The second page
covers wall jumps, the knot, the basket and the common pickups. Golden
fish in hidden rooms are worth 250 points each.

![Joystick controls and both fire buttons](img/stage6a-help-page.png)
![Wall jumps, knots, rest, pickups and shortcuts](img/stage6a-tips.png)

## Storage and drawing

The eight original room maps and all 767 of their tiles retain their
indices. The sign and text add 384 distinct 8 by 8 tiles. The first
128 occupy the end of HOME. RAIL holds the next 129 and FERRY the
last 127. The seven screen maps occupy 13,440 bytes in CRADLE. All
three ride banks keep the poses below $C000 and the path at $FC00.

Two extra DMA jobs run on entering the title. Turning a page copies
only 24 rows of 80 bytes. Holding a direction or watching the cats
requires no new page transfer. Starting the intro forces a redraw of
the original room on its first frame. The ending uses its own room
map from the start. The level cache takes over the same memory during
play. No extra disk access is needed to choose a chapter.

| Resource | 5h | 6a |
|---|---:|---:|
| Resident program space available | 2,221 B | 1,956 B |
| Free Attic RAM | 6,004,875 B | 6,004,875 B |
| CATWALK including load address | 21,341 B | 21,606 B |
| LEVEL1 | 54,815 B | 54,815 B |
| Free disk blocks | 1,031 | 1,002 |

## After the last life

The old idle branch could reach the checkpoint restore while waiting
for fire on the game-over screen. In the street test Ami jumped from
X=320 to 16,392 and the camera from X=188 to 16,264. The branch now
goes straight to the return instruction. The regression test follows
three losses from the joystick, checks both coordinates of Ami and
the camera during each prompt, and holds fire through the restart.

![Ami stays at the puddle after losing the final heart](img/stage6a-loss.png)

## Verification

- A clean build from the staged sources reproduced both release files
  byte for byte. The directory, disk ID, startup banner and embedded
  PRG identify the same build.
- LEVEL1 matches the 5h disk byte for byte. Of the 42 compressed
  members, 38 match exactly. The four others differ after unpacking
  only in previously empty space in HOME, RAIL, CRADLE and FERRY.
- The loader expanded 2,354,860 bytes from 526,171 CHRIN reads.
  The final run split the 342 fault cases across processes. These
  included 144 invalid headers, 183 disk and stream failures, 13
  malformed WZ streams, a bad collision strip and a late checksum
  failure with the loader image at the resident limit.
- The CPU test in `verify.py --quick --home` compared every pixel
  of all seven title pages, the 249 departure frames and the return
  home against the source. It exercised both directions of wraparound,
  held controls, repeated H, the four direct starts, numeric overrides
  and returning with M.
- A replay against 4f matched all collision squares and 11,952 PAL
  frames including the four transitions. Both alley tests matched
  on another 7,554 frames. The movement, timer, pickups, rides,
  animal cues, audio, exit and storage tests passed.
- The initial 39 Xemu routes passed, including the keyboard and
  joystick guide, direct chapter selection, the normal and skipped
  intro, homecoming, return to BASIC and a second RUN.
  The new checks compare all 960 screen words with the selected map.
  Three audio checks needed individual runs. The first captures missed
  a cat call and one effect and included silence at the start of the
  garden window. Separate captures found both calls, all nine effects
  and uninterrupted stereo through the garden loop.
- The short forest replay twice missed the first shaft, then reached
  the web at X=1202 with nine hearts. The CPU replay found that a
  takeoff on ticks 367 through 371 works for this approach. The Xemu
  input script now jumps on tick 369 to allow two ticks of timing
  variation either way. The game keeps the original jump rules.
- The final disk differs from the first test image by one byte, the
  displacement of the idle branch. Xemu checked the last life twice,
  once at **OH NEIN!** and once after pressing fire. On the first run
  Ami stayed at X=324 and the camera at X=192. The second returned to
  **Geschichte** with 3 lives, 9 hearts, zero points and 6:30 remaining.
  The loss script now targets the middle of the puddle and releases
  the last swat before sending down and fire. The first scripted
  attempt missed the puddle and left all three lives intact.

## PAL hardware check

1. Mount **CW65-6A.D81** on drive 8. Check disk ID **6A** and run
   `LOAD "CATWALK",8` followed by `RUN`. Check the **CATWALK65 6A**
   banner. Release fire 2 before starting or skipping the intro.
2. Hold left from **Geschichte**. It should stop at **4 Gärten**.
   Release the stick. Tap right three times to select **2 Hinterhöfe**.
   Check the arrows, umlauts and bottom line on your display.
3. Press down, then right for the second page. Hold fire 1 to return.
   The courtyards should still be selected. Release and press again
   to start. Check the HUD and ride the first platform.
4. Return with **M** while holding a direction. The choice should stay
   on **Geschichte**. Hold fire 1 through the start of the intro,
   then release and press it again to skip. Check the forest.
5. Press **M**, **H**, then **3**. Check the street. Try **M** and
   **4** for the gardens. Use **X** and enter `RUN` again in BASIC.
   Check that the title and both pages are still readable.
6. After the last life, wait at **OH NEIN!** before pressing fire.
   The street and Ami should stay in place. Press fire 1 once to
   return to **Geschichte**. Holding it should leave the title visible.

Stage 6a was confirmed on a physical MEGA65.
