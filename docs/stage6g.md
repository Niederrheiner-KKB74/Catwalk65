# Stage 6g – Sommerwind in the gardens

[PAL disk](../releases/stage6g/CW65-6G.D81) | [Build](../releases/stage6g/) | [Checksums](../releases/stage6g/SHA256SUMS)

World 4 now plays *Sommerwind* from the second music demo in place
of *Noch ein Zaun*. The approved arrangement keeps each lead sound
for a whole section. Both percussion voices bypass the SID filters.

| Start at 50 Hz | Bars | Lead |
|---|---|---|
| 0.00 s | 1–16 | Sonne, pulse |
| 30.72 s | 17–32 | Duft, triangle |
| 61.44 s | 33–40 | Sonne, pulse |
| 76.80 s | Back to bar 1 | Sonne continues |

## Check on a PAL MEGA65

1. Mount **CW65-6G.D81** in drive 8. Check the disk name **CATWALK65 6G**
   and ID **6G**. Enter `LOAD "CATWALK",8` and then `RUN`.
2. Press **4** at the armchair. Stay near the garden entrance for
   80 seconds to hear both lead changes and the first repeat. Check
   that the percussion stays audible during the softer middle section.
3. Press **B** in the gardens. Music should continue without restarting.
   Press **S** to pause it. Jump or swat using a joystick in port 2.
   Listen for the effect, then press **S** to resume the same phrase.
4. Press **M** to return to *Fensterlicht*. Try **3**, then **B** for
   the previous street score. Return with **M** and press **4**.
   Listen for a clean opening of *Sommerwind*.
5. On completing the gardens, check the arrival chime over *Fensterlicht*.
   Use **X** to return to BASIC and `RUN` for a warm restart.

## Verification

Run `python3 ../tools/verify_audio.py` and `python3 ../tools/verify_storage.py`
from `build/`. The audio test compares two loops of every default score
with the demo register digests. For *Sommerwind* it also checks the lead
at each of the 3,840 frames, both filter cutoffs and the routing of both
percussion voices. The storage test checks the five streams on disk and
the boundaries of their slots.

Two builds produced byte-identical PRG, D81 and symbol files. Comparing
the 42 expanded disk members with Stage 6f found changes only in the
garden slot of MUSIC34. The street comparison data, all PCM samples
and the entire LEVEL1 file are unchanged.

The assembled player matched all 384,000 garden register values over
two loops. In PAL Xemu with ROM 920395 the 50-byte player image
matched the demo again at tick 2,790 of the second loop. Direct entry,
B, S, swatting with and without music, the return to the title,
BASIC exit and a warm restart passed.

The owner confirmed [build a0b46e7](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/a0b46e73edc7c5244fc2ce903e1164995071deae)
on a physical MEGA65 and found the revised soundtrack much more enjoyable.
