# Stage 5b - Music on the way home

[PAL disk](../releases/stage5b/CW65-5B.D81) | [Stereo preview](audio/Catwalk65-5B.wav) | [Build](../releases/stage5b/README.md) | [Memory map](memory_map.md)

The 32-second preview joins stereo excerpts recorded from Xemu. It
opens with Ami's wake-up, then visits the four worlds in story order.
At 25.7 seconds the music drops out for all five birds and the four
scenery sounds. The recording is downsampled to 11,025 Hz.

## Listening guide

| Scene | SID theme | Length | Bird at takeoff | Bridge | Moving platform |
|---|---|---:|---|---|---|
| Armchair, intro and homecoming | By the Fire | 40 s | | | |
| Forest | Homeward | 48 s | Owl | Wooden thud | Breeze over both lilies |
| Courtyards | Tiptoe | 40 s | Magpie | Metal clang | Quiet clack |
| Street | Rush Hour | 40 s | Crow and pigeons | Metal clang | Quiet clack |
| Gardens | In Bloom | 48 s | Jay | Wooden thud | Breeze on the swing, clack on the rail |

**S** pauses and resumes the music throughout the game. With the
music paused, the following title controls let you compare the cues.

| Key | Cue |
|---|---|
| A | Meow |
| F | Hiss |
| V | Advance through owl, magpie, crow, jay and pigeon |
| G | Advance through wood, metal, wind and clack |

The title and intro share the same playback position. Returning
from the gardens starts the armchair melody again. A direct start
with keys **1-4** picks that world's theme. Bonus rooms and retries
keep the current piece going.

Ami now hisses when her paw connects with a rat or hedgehog as well
as larger enemies and birds. The 40-frame gap lets one hiss finish
when a single swat lands on several targets. The meow level falls
from 192 to 173 and the hiss from 119 to 107. Both changes are about
10 percent. The two 5a sample files are unchanged.

Each attacking bird calls on the first flight pose. Paired pigeons
call twelve simulation ticks apart. A bridge strikes its support
once on the transition to step ten, when it becomes walkable.
The moving platform's centre must be on screen below the HUD. A
rail clacks every 16 simulation ticks. The swing and lilies make
a short airy sound at the two fastest points of each cycle.

## Sound sources

The four new instrumental sources and the bird and scenery effects
were generated for Catwalk65 with OpenAI Sound. *Homeward* from
Stage 5a now belongs to the forest. The build uses measurements of
the recordings in [assets/audio](../assets/audio). Each CSV contains
the lead, bass, two harmony frequencies and two transient strengths.
The forest uses the existing 192 measurement windows. The new
40-second tracks use 256 or 384 windows and the gardens use 384.
[pack_audio.py](../tools/pack_audio.py) quantizes the measured
frequencies and builds the register streams. All music plays on
the four SIDs. Home and gardens have no drums.

The one-shot effects are filtered, trimmed signed 8-bit mono with
short fades and silent tails. The pigeon is a shorter, lower
playback of part of the owl recording. These sounds are stylized
game cues. Ami's calls are still the generated stand-ins from 5a.
The game uses three audio DMA channels so bird and scenery sounds
can play alongside Ami's voice. No sound needs a disk read during play.

## Checks

- A clean second build matched both the PRG and D81 byte for byte.
  The PRG and all three audio members read back from the D81 match
  the corresponding build outputs.
- The loader rejected a short stream, damaged checksum and bad WZ
  header independently for AUDIO, MUSIC12 and MUSIC34.
- The player test compared all 5,400 SID rows over 10,800 PAL frames,
  including all five wraps, mute and resume, a muted level change,
  three simultaneous samples, both effect voices and POT X.
- The gameplay test covered 21 attacking birds, ten pigeon launches,
  26 small enemies, eight bridges and eight rides, including silence
  off screen and in the street bonus room.
- The 4f comparison matched 196,608 map cells, 11,952 PAL frames of
  campaign replay and another 7,554 frames in both wall-jump alleys.
- Twelve Xemu runs covered calls, effects, intro, chestnut, lily,
  forest web, courtyard rail, street cradle, garden swing, homecoming,
  X to BASIC and a second RUN. Neither stereo channel clipped in any
  capture. The measured music pause was silent.

Run these from build/ after assembly. REF denotes a separate build
directory from stage4f-stable.

```sh
python ../tools/verify_audio.py
python ../tools/verify_sound_events.py
python ../tools/verify_exit.py
python ../tools/verify_storage.py
python ../tools/verify_loader.py
python ../tools/verify_4f.py REF
python ../tools/verify_wall_timing.py REF
```

## PAL hardware checklist

1. Confirm disk ID 5B and the loader banner. Let the soft armchair
   melody play. Try A and F, then S, V five times and G four times.
2. Resume with S. Check the mix with gameplay effects on a jump,
   a successful swat and a bird attack. Listen for both stereo sides.
3. Switch between levels with M and 1-4. Listen for the correct
   piece, a single bridge impact, quiet passing platforms and clean
   returns to the first bar.
4. Finish the garden. The armchair melody should return. Exit with X
   and check that BASIC accepts input and a fresh RUN works.

Confirmed on a physical MEGA65 at [417e449](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/417e4494d280fa86e9adcc10a09612c12fd0643c).
