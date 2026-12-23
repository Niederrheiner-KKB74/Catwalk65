# Stage 5a - Homeward

Confirmed on a physical MEGA65 at [fa60272](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/fa60272061dbe8d435e1903a8b378aaf22574492).

[PAL disk](../releases/stage5a/CW65-5A.D81) | [Stereo preview](audio/Catwalk65-5A.wav) | [Build](../releases/stage5a/README.md) | [Memory map](memory_map.md)

The preview joins two excerpts captured directly from Xemu. Listen
for Ami waking up in the armchair, then jumping and confronting an
enemy in the garden. The capture uses stereo output at a reduced
sample rate. The game plays the score on the SIDs in real time.

## Controls and cues

| Action | Sound |
|---|---|
| Press S anywhere | Pause or resume the music while effects and samples continue |
| Press A or F on the title screen | Audition the meow or hiss |
| Start the story with fire 1 | Ami meows when she sits up |
| Set a basket checkpoint | A short chime and one meow |
| Jump, swat or collect an item | Pitch slide, brief noise or two-part chime |
| Strike a bird or a larger opponent | Hiss, with a two-second gap between calls |
| Swat a rat or empty air | SID effect only |
| Press X | Silence the game and restore BASIC |

One 48-second piece runs continuously through the title and all four
worlds. The melody returns after a contrasting middle section. Music
continues across rooms and retries. The soundtrack for this stage is
shared across all four levels.

## Sound sources and playback

*Homeward* is an original instrumental generated for Catwalk65 using
OpenAI Sound. Its measured pitch and percussion tracks are stored in
[homeward.csv](../assets/audio/homeward.csv). The transcription uses
quarter-second windows to follow the principal tones and percussion.
The build quantizes the measured pitches and produces SID register
updates with stereo pulse widths, a centred triangle bass and separate
harmony parts. Only the two cat calls use sample playback.

| Hardware | Voice 1 | Voice 2 | Voice 3 |
|---|---|---|---|
| SID 1 at $D400 | Main gameplay cue | Noise percussion | Low drum |
| SID 2 at $D420 | Pulse lead | Bass | Upper harmony |
| SID 3 at $D440 | Noise or pitched response | Noise percussion | Low drum |
| SID 4 at $D460 | Second pulse lead | Bass | Lower harmony |

The PAL loop updates music at 25 Hz and effects at 50 Hz. The player
uses 1,200 rows and returns to the first row after 2,400 PAL frames.
Ten voices carry eight musical parts, including the mirrored percussion.
The two effect voices never take a note away from the lead.

The meow and hiss are generated cat sounds from OpenAI Sound. They
are stand-ins for recordings of Ami. Both clips were trimmed, filtered,
resampled, levelled and faded to signed silence. Replacement files
need signed 8-bit mono with zero endpoints. The meow uses 9,000 Hz
and the hiss 8,300 Hz. Together with two four-byte silent tails they
must occupy less than 16,384 bytes. Change the rates in
[pack_audio.py](../tools/pack_audio.py) if needed. The build derives
addresses and frequency steps automatically.

The loader verifies all 40 members before the player starts. The DMA
channel reads the two calls from physical RAM. It writes the bank
byte of the current pointer last and starts only after setting the
exclusive end address, frequency and both levels. Audio playback
never delays a movement tick. The driver keeps the existing mixer
routing. Xemu and hardware can differ in stereo balance and pitch.

## Verification

- A clean second build reproduced the PRG and D81 byte for byte.
- The player test checked all 1,200 rows, the repeat point, all ten
  music voices, both effect voices, POT X, the two calls, their
  triggers, music pause and resume, and channel shutdown.
- The simulated loader rejected 144 invalid level headers and 13
  malformed WZ streams. Additional checks included a corrupted,
  truncated or invalid AUDIO member and a missing CORE.
- The 4f comparison matched the decoded maps and collision data,
  11,952 frames of joystick replay, all transitions and the ending.
  Both alleys also matched over 7,554 frames of wall-jump tests.
- Xemu with stereo capture tested the calls, intro, forest chestnut,
  lily pad, courtyard rail, street cradle, garden ending, X to BASIC
  and a fresh RUN. The nine recordings had signal on both sides and
  no samples at digital full scale. These checks use Xemu's audio
  output. The owner subsequently confirmed the build on a physical MEGA65.

Run the following checks from build/ after assembly. Replace REF with
the absolute path to the build directory of a separate checkout built
from stage4f-stable.

```sh
python3 ../tools/verify_audio.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_storage.py
python3 ../tools/verify_4f.py REF
python3 ../tools/verify_wall_timing.py REF
```

On Windows use tools/xemu_smoke.py with the project's usual local
Xemu, ROM and SD paths. Add `--calls` for the title audition or
`--audio` to an existing route. Capture uses an isolated SDL file
output without changing the host's volume or mixer settings.

## PAL MEGA65 checklist

1. Check disk ID 5A and the loader banner. Let the title play for a
   full minute. Check the return of the opening phrase around 48 seconds.
2. Press S, then A and F with a brief pause between them. Check for
   clear calls, silence between calls and no cut-off. Press S to resume.
3. Start with joystick fire 1. Check that the wake-up meow lines up
   with Ami sitting up. Check that Toffi still wakes up at the flap.
4. Jump with fire 2 and swat with fire 1. Check pickup sounds, a falling
   object, a basket, an enemy and a moving platform. Listen for changes
   in volume, dropouts, recurring clicks or interference with the music.
5. Press M and select another world. Check the music with different
   scenery, several enemies and a hidden room.
6. Press X during a call. Confirm that BASIC responds and stays quiet.
   Type RUN again and listen for a clean start.
