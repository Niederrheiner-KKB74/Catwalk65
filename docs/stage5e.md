# Stage 5e – Grüne Welle

[PAL disk](../releases/stage5e/CW65-5E.D81) | [Stereo WAV](audio/Catwalk65-5E.wav) | [MP3](audio/Catwalk65-5E.mp3) | [Source sketch](audio/entwuerfe/03-Gruene-Welle.wav) | [Memory map](memory_map.md)

Press **3** at the armchair. Stay at the entrance for 35 seconds to
hear the first repeat. The short high runs around 6.7 and 13.8 seconds
answer the opening melody. The beat thins out at 14.2 seconds. Listen
for the dip in pitch around 18.4 seconds, then the return of the full
rhythm at 21.3 seconds. A final rising figure overlaps the melody
before the bass returns to the first beat.

The stereo preview is one pass recorded from the running game in
Xemu. A brief rat squeak near the beginning is part of the street.
The SDL disk recording took 29.24 seconds per loop. The preview
corrects this to 32 seconds without changing pitch, with short fades
at the cut. In the game the PAL timer sets the duration.

## SID arrangement

The approved 32-second OpenAI Sound sketch supplied the melody,
bass, tempo and drum accents. The [measurements](../assets/audio/gruene_welle.csv)
use absolute PAL frames, with bends sampled at 20 ms intervals. The
opening rhythm follows a 135 BPM grid. Simultaneous pitches, note
lengths and the separation of bass from kick are estimates from the
stereo mix. The SID version uses 52 lead attacks, 83 bass attacks,
42 chord and run entries, 40 kicks and 32 snare hits per loop.

| SID pair | Voice | Street role |
|---|---:|---|
| $D420 and $D460 | 1 | Pulse melody with different widths on the two sides |
| $D420 and $D460 | 2 | Triangle bass outside the low-pass filter |
| $D420 and $D460 | 3 | Sawtooth chords and high runs, with a brief hard-sync accent on re-entry |
| $D400 and $D440 | 1 | Gameplay effects, including jumps and paw strikes |
| $D400 and $D440 | 2 | Snare with a noise attack, two pitched pulse steps and a noise tail |
| $D400 and $D440 | 3 | Separate triangle kick with a rapid pitch drop |

The [packer](../tools/pack_audio.py) cycles chord tones once per PAL
frame and gives the high runs more time per step. The low-pass filter
opens for the high figures and closes quickly on the short chords.
The [player](../src/audio.asm) writes 20 bytes per frame, using the
17 courtyard registers and three more for the kick. All 1,600 rows
fit before the garden. The four DMA channels remain available for
calls and environmental sounds. No disk access is needed during a loop.

## Checks

- A clean build reproduced the PRG, both disk images and all three audio
  banks. Comparing 42 decompressed disk members against Stage 5d found
  changes only in the first half of MUSIC34.
- Two full passes through each 50 Hz track checked the register writes,
  the loop boundary, a pause and a jump while muted. The replay matched
  11,952 PAL frames across all four worlds and 7,554 wall-jump frames.
- Xemu reached frame 404 of the second loop after 40 seconds on the
  street. Both audio channels remained active with no clipped samples.
  The normal courtyard exit reached the street with 3,060 points and
  all nine hearts.
- The crow test now drops through both platforms to reach the pavement.
  At the end of the dive the crow was back on the bicycle rack and
  Ami still had nine hearts. The call was audible over the new music.
  The quiet and running approaches to the dog, title previews, chestnut
  tests, BASIC exit and a fresh RUN passed too.

Run the checks in [Stage 5c](stage5c.md) and the Xemu routes in
[Stage 5d](stage5d.md), plus `--audio --duck-crow`. For the new recording run the Windows Xemu
test with `--audio --street-music` in isolation. It pauses the title,
selects **3** and resumes at the first street frame. The test compares
the position in the music bank with the level timer after the wrap.

## PAL hardware checklist

1. Check disk ID **5E** and the **CATWALK65 5E** loader banner. Press **3**.
2. Listen through the first wrap. Check the balance between the bass,
   snare and high runs. Compare the long bend with the sketch.
3. Jump, duck under a crow and cross the first moving platform. Check
   that warning calls and the clacking remain distinct over the music.
4. Toggle **S** during a held tone. Use **M** to return to the armchair,
   then **2** and **4** to compare the courtyard and garden on separate
   visits. Check that the street percussion stops. Exit with **X**.

Confirmed on a physical MEGA65 at [f0ced96](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/f0ced96a42a1a5c59d395ab5fd285b18439c50cc).
