# Stage 6c - Two familiar faces and Auf Samtpfoten

[PAL disk](../releases/stage6c/CW65-6C.D81) | [Checksums](../releases/stage6c/SHA256SUMS) | [Memory map](memory_map.md) | [Hardware baseline](stage6b1.md)

## The homecoming

Ami and Toffi have more space without the circular frames. Ami uses a
51 × 51 grid and Toffi a 55 × 53 grid. The rounder eyes have inward
catchlights. Each smile curves up again at the outside corners.
The lighter muzzle keeps Toffi's mouth visible against his seal mask.
Ami's revised portrait also appears on the retry and game-over signs.

![Ami and Toffi above the two sleeping cats](img/stage6c-home.png)
![Ami on the retry sign](img/stage6c-retry.png)

## Listen in the courtyards

[New 6c mix](audio/Catwalk65-6C-Samtpfoten.mp3) | [Original 6b1 mix](audio/Catwalk65-6B1-Samtpfoten.mp3) | [ShooterMega65 player comparison](sid-shooter65.md)

Press **2** at the title. **6c plays first.** Tap **B** for the original
mix and tap it again to return. The player keeps its position. Listen
to the bass attacks at the entrance and to the longer melody bends
from about seven seconds. **S** pauses both versions and leaves game
sounds available. Changing to another scene resets the choice to 6c.

The 28-second performance and the stereo routing remain the same.
The new player borrows the idea of a two-frame hard restart from
[ShooterMega65](https://github.com/Niederrheiner-KKB74/ShooterMega65/blob/1ab58d6267040702a0a74e460c0701f77f7402c1/src/sound.asm#L276-L297).
It clears each voice's envelope only if that voice is already silent
for both frames. This affects 25 melody attacks, 90 saw transients
and 44 bass attacks per loop. Shorter gaps and the existing pitch
bends keep their original timing.

A gentler melody attack, a shorter saw transient, a different bass
envelope and a slightly lower filter cutoff shape the comparison.
The player uses both pulse-width bytes to smooth the movement of
held tones. The original melody, bass, bends and percussion are
unchanged. No additional notes or vibrato were added.

The MP3s are stereo captures from the two modes of this disk.
The SDL recording clock compressed the 28-second loop to about 25.53
and 25.52 seconds respectively. The previews were tempo-corrected
without a pitch shift and given a short end fade. Both measure
−20.0 LUFS integrated after encoding. The game has no fade or
loudness normalisation.

## Verification

A separate build from the staged sources reproduced the PRG, disk
and symbol file byte for byte. Of 42 disk members only the three card
banks and MUSIC12 differ from 6b1. Removing the envelope flags restores
the exact 6b1 MUSIC12 contents, including the forest and animal calls.

- From build/, run `python ../tools/verify_audio.py`. Three courtyard
  passes check both mixes, the full original row digest, gate order,
  independent resets, stereo widths, mute, effects and a scene change.
- Run `verify_storage.py`, `verify_chapters.py`, `verify.py --quick --cards`
  and `verify.py --quick --home` from the same directory using the
  scripts in ../tools. The disk reconstructs all 45 sign frames.
- Xemu passed 16 runs including both listening modes, a repeat of
  the new mix, the moving platform and pot, all chapter transitions,
  retry, last life, homecoming, restart, BASIC exits and another RUN.
  Both mixes reached the second loop with stereo sound and no clipped
  samples. The end sign matched all 20,480 reference pixels.

## PAL hardware check

1. Check the directory for **CATWALK65 6C**, ID **6C**. Look for
   **CATWALK65 6C - ATTIC OK** at launch.
2. Enter **2**, compare the two sounds using **B** and listen through
   the wrap. Pause with **S**, jump, then resume. Check animal calls and
   the moving platform. Use **M** and **2** to start with 6c again.
3. Check Ami on a retry. Finish **4** to see both cats. Check their
   eyes and the corners of their mouths at normal viewing distance.
4. Return to the armchair with fire 1. Try **X** and another `RUN`.

Stage 6c was confirmed on a physical MEGA65.
