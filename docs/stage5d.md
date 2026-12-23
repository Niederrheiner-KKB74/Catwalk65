# Stage 5d · Auf Samtpfoten

[PAL disk](../releases/stage5d/CW65-5D.D81) | [Stereo WAV](audio/Catwalk65-5D.wav) | [MP3](audio/Catwalk65-5D.mp3) | [Source sketch](audio/entwuerfe/02-Auf-Samtpfoten.wav) | [Memory map](memory_map.md)

Press **2** at the armchair and leave Ami at the entrance. The courtyard
is safe here. The opening bass and soft ticks make room for the first
melody after four seconds. Listen to the pitch bend near seven seconds,
the pause around eleven and the higher response in the middle. At 28
seconds the last short pickup leads back into the opening bass.

The stereo preview comes from the game running in Xemu, with Ami
standing still. SDL's disk capture recorded 25.79 seconds per loop.
The preview was tempo-corrected to 28 seconds without transposing the
audio, downsampled to 22,050 Hz and faded briefly at the cut. In the
game, the 1,400 PAL frames set the duration independently of the capture.

## From the sketch to the game

The source is the approved 28-second OpenAI Sound listening sketch.
The [measurements](../assets/audio/samtpfoten.csv) describe 90 bass
attacks, 53 lead attacks and 58 ticks. Each timestamp is an absolute
PAL frame. The first offbeat lands 16 frames into a 25-frame beat.
The pitch bands were separated from the stereo mix and checked against
their harmonic peaks. Three longer bends retain their measured frequency
contours. The quieter overlapping notes and their durations are estimates.

The [packer](../tools/pack_audio.py) turns these measurements into
1,400 complete register updates. The [game](../src/audio.asm) reads one
17-byte row per PAL frame. The 23,800 bytes fit in the old Tiptoe slot,
with 264 bytes left before the animal samples. No sound file needs to be
loaded while playing.

| SID pair | Voice | Courtyard role |
|---|---:|---|
| $D420 and $D460 | 1 | Pulse melody with different widths on the two sides |
| $D420 and $D460 | 2 | Dry triangle bass with accents following the measured levels |
| $D420 and $D460 | 3 | Short sawtooth attack underneath the bass |
| $D400 and $D440 | 1 | Gameplay effects, including the jump and paw strike |
| $D400 and $D440 | 2 | Short, soft noise ticks |
| $D400 and $D440 | 3 | Silent during this piece |

A shared low-pass filter on each melodic SID follows the pulse and
sawtooth attacks. The dry triangle preserves the fundamental while the
filter closes. The four DMA channels remain available for the 16 game
cues. Intro, homecoming and the three other worlds keep their 25 Hz
music data and original envelopes. Muting freezes the position.
Switching worlds resets the filter routing even when muted.

## Checks

- A second build in a fresh directory produced identical PRG and D81
  files. Reading the 42 decompressed members back from the disk showed
  that only the courtyard region of MUSIC12 changed compared with 5c.
- The player test checked every SID update across two loops, a pause
  inside a bend, simultaneous effects and restoration of the other
  instruments. Sample playback and BASIC return passed.
- The four-world replay matched the movement checks over 11,952 PAL
  frames, including level transitions. All 7,554 wall-jump frames matched.
- Xemu covered the courtyard at rest, its moving platform and the exit to
  the street, all three sound previews, quiet and running approaches to
  the dog, three chestnut situations, BASIC exit and a fresh RUN.
  The isolated cat-call test passed on a solo rerun after the parallel
  recording drifted outside its time window.

From `build/`, run the Stage 5c checks in [the previous guide](stage5c.md).
For the solo recording, add `--yard-music` to the usual Windows Xemu
smoke test. The mode silences the title before entering the courtyard,
resumes at the first row and checks the position after the wrap.

## PAL hardware checklist

1. Confirm disk ID **5D** and the **CATWALK65 5D** banner. Select **2**.
2. Listen through the first wrap. Check the balance between the bass,
   melody and ticking. Compare the long bend with the sketch.
3. Try **S** mid-phrase. Jump while muted and resume. Check animal
   calls, the bridge and platform noises with the music playing.
4. Return to the armchair with **M** and try the other worlds. Check
   that the courtyard filter has cleared. Exit with **X**.

Confirmed on a physical MEGA65 at [48ec9f9](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/48ec9f923c5bac07f29d52b2ef9adf774ee686d2).
The owner approved the sound of *Auf Samtpfoten* and its fit for the courtyards.
