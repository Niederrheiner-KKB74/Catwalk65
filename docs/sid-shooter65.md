# What makes ShooterMega65's SID player useful for Catwalk65?

This is a source review for Stage 6b1. The D81 retains Catwalk65's five
scores and all samples. The extracted AUDIO, MUSIC12 and MUSIC34 data
are byte-identical to the hardware-approved Stage 6b disk.

## How ShooterMega65 works

The [Stage 5 notes](https://github.com/Niederrheiner-KKB74/ShooterMega65/blob/1ab58d6267040702a0a74e460c0701f77f7402c1/docs/stage5.md#L6-L22)
credit Claude with the first four pieces. The
[build tool](https://github.com/Niederrheiner-KKB74/ShooterMega65/blob/1ab58d6267040702a0a74e460c0701f77f7402c1/tools/build_music.py#L1-L18)
packs pattern data, a playback order for each voice and instrument
definitions. Each instrument has 16 bytes that specify the envelope,
waveform, pulse movement, vibrato, filter routing and pointers to
arpeggio and waveform tables.

The [SID player](https://github.com/Niederrheiner-KKB74/ShooterMega65/blob/1ab58d6267040702a0a74e460c0701f77f7402c1/src/sound.asm#L1-L18)
mirrors three music voices across SIDs 1 and 3. SIDs 2 and 4 carry
effects. Two PAL frames before the next row, the player
[checks which voices need a fresh attack](https://github.com/Niederrheiner-KKB74/ShooterMega65/blob/1ab58d6267040702a0a74e460c0701f77f7402c1/src/sound.asm#L276-L297).
For those voices it clears the gate and envelope settings. A connected
note keeps its envelope. That distinction lets the same instrument
play a crisp repeated note and a smooth connected phrase.

[Per-frame processing](https://github.com/Niederrheiner-KKB74/ShooterMega65/blob/1ab58d6267040702a0a74e460c0701f77f7402c1/src/sound.asm#L519-L707)
can shape a drum hit with a short series of waveform changes,
introduce vibrato after the attack or gradually change pulse width.
The arrangement also matters. The first level's documented 84.5-second
piece has an introduction, variations and a quieter break. Playback
resumes at bar five when the piece ends.

## Where the difference could matter

[Catwalk65's player](https://github.com/Niederrheiner-KKB74/Catwalk65/blob/50d5492fbf633117db43ee7fbd06c10328a6faa5/src/audio.asm#L273-L440)
loads a profile per scene. During a level it streams selected SID register
values from Attic RAM at 50 Hz. This already supports moving filters,
stereo differences and changes in pulse width or envelope, depending
on the scene. The player returns to the first frame of the track.

| Scene | Bytes per frame | Frames | Time to repeat |
|---|---:|---:|---:|
| Forest | 16 | 1,800 | 36 s |
| Courtyards | 17 | 1,400 | 28 s |
| Street | 20 | 1,600 | 32 s |
| Gardens | 17 | 1,800 | 36 s |

The different lengths alone cannot explain a preference for one
sound. A useful first comparison would use the same passage from
**Auf Samtpfoten** at matched volume on the same MEGA65. Keep the
phrasing, tempo, stereo layout and effect channels fixed. Compare
fresh attacks on detached notes with uninterrupted envelopes on
connected notes. Then test delayed vibrato and slow pulse movement
separately. Check that the quiet forest pad stays continuous.

Try producing these changes at build time where the existing register
maps allow it. Some maps omit attack and decay writes. Measure the cost
of additional writes or a small event stream before changing the player.
The current game has 1,205 bytes of resident space left. Longer forms
and a separate loop entry can be assessed independently once the
instrument comparison has been heard.
