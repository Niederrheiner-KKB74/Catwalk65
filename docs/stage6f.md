# Stage 6f – Music for the armchair, courtyards and street

[PAL disk](../releases/stage6f/CW65-6F.D81) | [Build](../releases/stage6f/) | [Checksums](../releases/stage6f/SHA256SUMS)

Four six-voice scores now play from the approved demo streams. The
garden keeps its previous score pending a separate listening test.

| Scene | Default score | Loop |
|---|---|---|
| Armchair, departure and homecoming | Fensterlicht | 77.76 s |
| 1 · Forest | Pfoten im Moos | 96 s |
| 2 · Courtyards | Dachgeflüster | 96 s |
| 3 · Street | Ampelsprung | 76.8 s |
| 4 · Gardens | Noch ein Zaun | 36 s |

## Test on a PAL MEGA65

1. Mount **CW65-6F.D81** in drive 8. Check for **CATWALK65 6F**, ID **6F**.
   Enter `LOAD "CATWALK",8` and then `RUN`. Use joystick port 2.
2. Listen at the armchair. Start the story with fire 1. The melody should
   continue as Ami wakes up, then change when she enters the forest.
3. Use **M** to return to the title. Press **2** and **3** on separate visits.
   Stay near each entrance through the first wrap. Check the percussion
   against the demo and jump or swat while the music plays.
4. Tap **S** twice with a pause in between. Effects should keep playing
   while the music is off. Try the three **B** steps below.
5. Press **4** from the title to check the familiar garden tune. On
   reaching home, listen for the arrival chime over *Fensterlicht*.
   Use **X** to return to BASIC and `RUN` to check a warm restart.

## Comparing the earlier music

In the courtyards and street, press **B** once to start the previous
score from 6e. A second press switches to its older mix at the same
position. A third press restarts the new score. Changing scenes restores
the default. In other scenes **B** has no effect.

| Presses | Courtyards | Street |
|---|---|---|
| 0 or 3 | Dachgeflüster | Ampelsprung |
| 1 | Auf Samtpfoten, 6c mix | Grüne Welle, 6d1 ending |
| 2 | Auf Samtpfoten, 6b1 mix | Grüne Welle, 6c ending |

## Checks

From `build/`, run `python3 ../tools/verify_audio.py` and
`python3 ../tools/verify_storage.py`. The first test executes the
assembled player for two loops of every CW6 score and compares the
register images with the demo digests. It also covers the garden,
both comparison tracks, all 16 PCM clips, the four simultaneous DMA
channels, pause and return home. The second test reads the disk and
checks the four streams, their padding and adjacent sample data.

Across 42 expanded disk members, the only changes from 6e occur in
the former title slot in AUDIO. The complete LEVEL1 file is identical.
MUSIC12 and MUSIC34 still contain the forest, both comparison tracks,
animal calls and the garden performance.

Two builds matched byte for byte for the PRG, D81 and symbol file.
The register test covered 1,732,800 values across the four CW6 scores.
In PAL Xemu with ROM 920395, the title, courtyard and street register
images matched the approved demo in the second loop. The forest,
garden, B comparison in the courtyard, S, M and X also passed.

The owner confirmed [build a81a2f1](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/a81a2f134e247b633422dae709fbf5dc157a5611)
on a physical MEGA65. The stable tag points to that tested build.
