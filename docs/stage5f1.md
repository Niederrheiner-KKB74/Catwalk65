# Stage 5f1 – Blattlicht in the forest

[PAL disk](../releases/stage5f1/CW65-5F1.D81) | [Stereo WAV](audio/Catwalk65-5F1.wav) | [MP3](audio/Catwalk65-5F1.mp3) | [Original sketch](audio/entwuerfe/01-Blattlicht.wav) | [Earlier 5f recording](audio/Catwalk65-5F.wav) | [Memory map](memory_map.md)

At the armchair, press **1**. The first notes now settle into two
sustained parts that continue through the spaces between phrases.
Listen for the high point around **8.4 seconds**, the descending
echo at **18 seconds** and the return to the opening at **36 seconds**.
The pads continue through that return without a second attack.

## Arrangement

The [melody measurements](../assets/audio/blattlicht.csv) retain the
timing and small changes in pitch from the sketch. The lead and its
51 echoes move down one octave. The bass and the 39 lower answers
keep their register. A triangle with a slower attack replaces the
pulse lead. A low-pass filter follows the strength of the phrase.

The [pad measurements](../assets/audio/blattlicht_pad.csv) trace
longer midrange tones in the stereo sketch. Each row gives the start
frame and the estimated frequencies. A blank cell holds the previous
value. Some peaks may be overtones of the bass. The packer groups
close peaks into a single pitch, tunes them to the same scale as
the bass and sustains each part until its next change.

| SID pair | Voice | Forest role |
|---|---:|---|
| $D420 and $D460 | 1 | Filtered triangle melody, about 165–415 Hz |
| $D420 and $D460 | 2 | Triangle bass |
| $D420 and $D460 | 3 | Sustained filtered harmony, slightly detuned between the two sides |
| $D400 and $D440 | 1 | Gameplay effects |
| $D400 and $D440 | 2 | Second sustained harmony |
| $D400 and $D440 | 3 | Quiet echoes and broken chords |

The [player](../src/audio.asm) loads an instrument profile on each
song change, including changes while muted. The forest uses both
percussion slots for pitched voices. Its [16-byte rows](../tools/pack_audio.py)
store five frequency and gate triples plus the cutoff. The upper
pad frequency starts at byte index 2, where the courtyard and street
store pulse width. The right SID adds two to this byte, a difference
of about 0.12 Hz in the forest. The packer checks that it cannot carry.

## Verification

- The build and the audio and storage tests passed. Two complete
  passes through each 50 Hz song checked the SID writes, mute and
  resume, jump effects, the loop point and instrument changes.
- In Xemu, after 44 seconds at the entrance, the music cursor was
  405 frames into the second pass. Both channels were active with
  zero clipped samples. The disk recording clock captured a loop in
  33.08 seconds. The stereo preview restores the 36-second PAL timing
  without changing the pitch. The cut has short fades.
- The PRG and disk were recovered after the test PC disconnected.
  The SHA-256 prefixes recorded during the build and Xemu run match
  the [release files](../releases/stage5f1/SHA256SUMS). All 37 CORE
  descriptors match. Only the forest area of MUSIC12 changed among
  the 42 data members, including the five in LEVEL1.

## PAL hardware check

1. Check **CATWALK65 5F1**, disk ID **F1**, and select **1**.
2. Listen past the first loop. Check the balance of the melody and
   the two sustained voices, especially on the climb to the high note.
3. Listen for the owl and the lily. Pause with **S**, jump, then
   resume with **S**. Check that the harmony returns.
4. Use **M**, then **2** or **3**. Check that the percussion returns.
   Use **X** to exit to BASIC.

Stage 5f1 was confirmed on a physical MEGA65. The subsequent local
rebuild reproduced the published PRG and D81 byte for byte.
