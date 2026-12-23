# Stage 5f – Blattlicht

[PAL disk](../releases/stage5f/CW65-5F.D81) | [Stereo WAV](audio/Catwalk65-5F.wav) | [MP3](audio/Catwalk65-5F.mp3) | [Source sketch](audio/entwuerfe/01-Blattlicht.wav) | [Memory map](memory_map.md)

Press **1** at the armchair or follow Ami through the cat flap. Wait
at the forest entrance for 40 seconds to hear the theme return. The
melody reaches its highest point around 8.4 seconds. The sound softens
on the descent as the filter closes. At 18 seconds a quieter voice
holds the previous pitch under each step down. The last pickup has
no answer, leaving room for the first note of the next pass.

The stereo preview comes from Xemu with Ami standing still. The SDL
disk recording clock captured a loop in 33.28 seconds. The preview
restores the 36-second PAL timing without transposing the audio, with
short fades at the cut. In the game the loop is exactly 1,800 PAL frames.

## From the sketch to the game

The [measurements](../assets/audio/blattlicht.csv) come from the approved
36-second OpenAI Sound sketch. They capture 60 melody entries, 40 bass
entries and 90 entries on the answering voice. Of those 90, 51 follow
the upper melody and 39 pick out the lower broken chords. The echo
typically lasts about 14 frames. Short overlapping notes and their
levels are estimates from the stereo mix. The measurements preserve
the small pitch changes in longer notes.

| SID pair | Voice | Forest role |
|---|---:|---|
| $D420 and $D460 | 1 | Pulse melody with slowly changing widths, offset between left and right |
| $D420 and $D460 | 2 | Triangle bass outside the low-pass filter |
| $D420 and $D460 | 3 | Quiet triangle answers and broken chords with a slow attack |
| $D400 and $D440 | 1 | Jump, paw and other gameplay effects |
| $D400 and $D440 | 2 and 3 | Percussion gates stay closed in the forest |

The [packer](../tools/pack_audio.py) writes 14 bytes per frame. The first
13 describe the same pitched voices as the courtyard and street. Byte
14 carries the low-pass cutoff in the forest. The [player](../src/audio.asm)
selects that register once on entry, then restores the percussion
register and regular envelopes when changing songs. Switching worlds
also works while muted. The music uses 25,200 bytes of MUSIC12, leaving
3,728 bytes before the courtyard. All four PCM channels remain available
for game events. No music loads are needed during play.

## Checks

- A clean build reproduced the PRG, both disk images and all three audio
  banks. Of the 42 decompressed disk members, only the forest region of
  MUSIC12 changed compared with Stage 5e. The 16 sampled cues are identical.
- Two full passes through each 50 Hz track checked the SID writes, filter
  routing, loop boundaries and a jump while muted. The replay matched
  11,952 PAL frames across four worlds and 7,554 wall-jump frames.
- Xemu reached frame 404 of the second loop after 44 seconds at the
  entrance. Both channels remained active with no clipped samples.
  The forest exit reached the courtyard with 2,620 points and nine hearts.
- All 21 Xemu routes passed. The two sound preview sequences needed
  separate recordings to distinguish all the calls. The web approach
  reached the knot on the third run after two missed wall jumps. The
  full forest crossing passed on the first run.
- The loader rejected a malformed header, a truncated stream, an early
  file end and a checksum mismatch in MUSIC12.

Use the regression checks in [Stage 5c](stage5c.md) and the Xemu routes
from [Stage 5e](stage5e.md). Include `--forest`, `--forest-end`, `--lily`
and `--forest-web`. Run `--audio --forest-music` alone for the recording.
This mode pauses the title, starts the forest, resumes at the first
frame and compares the music cursor with the level timer after the wrap.

## PAL hardware checklist

1. Confirm disk ID **5F** and the **CATWALK65 5F** loader banner.
2. Select **1**. Listen through the first wrap, including the quieter
   answer to the descending melody halfway through.
3. Check the owl call, paw strike and rustling lily against the music.
   Use **S** during a long note and jump while muted. Resume with **S**.
4. Compare the transition into the courtyard with a direct start via
   **M** and **2**. Check the drums in **3** and return to BASIC with **X**.

Stage 5e remains the hardware baseline pending confirmation of 5f.
