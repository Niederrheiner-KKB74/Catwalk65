# Stage 6e – Pfoten im Moos

[PAL disk](../releases/stage6e/CW65-6E.D81) | [Checksums](../releases/stage6e/SHA256SUMS) | [Player](../src/cw6.asm) | [Memory map](memory_map.md)

The forest now plays the 96-second version of *Pfoten im Moos* that
the owner auditioned on a physical MEGA65 with WALD65.D81. It replaces
*Blattlicht*. The full game still needs its own hardware check.

The six voices use two independent SID images. The melodic voices and
bass use the same low-pass settings as the audition disk. Percussion
bypasses the filter on both chips. The other two SIDs remain available
for effects. The four PCM channels still play calls and environmental
sounds. The music for the armchair, courtyards, street and gardens is
unchanged from 6d1.

## Test on a PAL MEGA65

1. Mount **CW65-6E.D81** in drive 8. Check for **CATWALK65 6E**, ID
   **6E**. Enter `LOAD "CATWALK",8` and then `RUN`. Use joystick port 2.
2. Press **1** at the armchair. Listen for the percussion under the
   melody and bass. Compare it with the six-voice setting of WALD65.
   Stay at the entrance for the return of the first phrase at 1:36.
3. Jump, swat and trigger an animal call. Check that the melody and
   percussion continue. Tap **S**, jump with the music muted, and tap
   **S** again. The music should continue where it paused.
4. Use **M** to return to the armchair. Select **2**, **3** and **4**
   on separate visits. Listen for any lingering forest notes. Check
   the **B** comparison in the courtyards and street. **X** should
   silence the game and return to BASIC.

## Verification

Two builds matched byte for byte for the PRG, D81 and symbol file.
The disk comparison expanded 42 members and matched every byte
outside the forest slot against 6d1. LEVEL1 is identical. CORE is
2,173 bytes smaller.

From `build/`, run `python3 ../tools/verify_audio.py`. The test executes
the assembled player and compares all 50 register values per frame
over two complete loops with the WALD65 reference digest. It also
checks write order, pause and resume, effects, and transitions to
the other scenes. The small CPU adapter checks instruction semantics.
It does not model SID sound or hardware timing.

The storage, memory, sound event, chapter, fruit and exit checks passed,
as did the quick renderer, home and card tests. In a separate PAL Xemu
run with ROM 920395, the forest played into the second loop. The
decoder's register image matched the reference after the wrap.
Music pause and resume, menu return, courtyard selection and exit
to BASIC also passed in Xemu.
