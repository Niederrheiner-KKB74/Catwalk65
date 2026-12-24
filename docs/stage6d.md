# Stage 6d - Grüne Welle

[PAL disk](../releases/stage6d/CW65-6D.D81) | [Checksums](../releases/stage6d/SHA256SUMS) | [Memory map](memory_map.md) | [Hardware baseline](stage6c.md)

## Listen in the street

[New 6d mix](audio/Catwalk65-6D-Gruene-Welle.mp3) | [Original 6c mix](audio/Catwalk65-6C-Gruene-Welle.mp3)

Press **3** at the armchair. Stay at the entrance. The new mix plays
first. **B** switches to the 6c sound and back without restarting the
track. **S** pauses both the music and the pulse sweep. You can still
change the mix while paused. Entering another scene resets the choice.

- Listen for the quick high replies at about 6.7 and 13.8 seconds.
  They share a filter with the melody. Its highest setting now reaches
  87 instead of 128, leaving more room for the melody between replies.
- At about 18.4 seconds the melody bends down. Its pulse width moves
  in smaller steps, even when two phrases are just one frame apart.
- The full beat returns around 21.3 seconds. Listen for the sync accent
  at 22 seconds and for the bass re-entry at the 32-second loop.

The two MP3s come from the assembled player on this disk. A CPU test
recorded the four SIDs' register writes at 50 Hz in each mode. The
[Xemu SID core](https://github.com/lgblgblgb/xemu/blob/e2a668f809b6e7ab12d689a82d773ff35a0ea002/xemu/sid.c)
rendered the writes at 44.1 kHz with the MEGA65 emulator's default
stereo balance. Both captures had zero clipped samples. The files
contain one loop without game effects. They have an 80 ms end fade
and measure −20.0 LUFS each after encoding. These adjustments apply
only to the previews.

## What changes in the player

The [performance](../assets/audio/gruene_welle.csv), pitches, timing,
bends, snare and kick are unchanged. The two mixes use the same 1,600
rows in MUSIC34. The player applies a separate envelope to each pitched
voice and clears it only when two gate-off frames precede the attack.
This extends the [courtyard technique](stage6c.md) to the street.

| Voice | Attacks per loop | Two-frame resets | Attack/decay, 6c → 6d |
|---|---:|---:|---|
| Pulse melody | 52 | 12 | $15 → $25 |
| Sawtooth chords and runs | 42 | 42 | $08 → $15 |
| Triangle bass | 83 | 58 | $17 → $15 |

The pulse sweep spans $400 to $700 on the left. The right side
keeps its $200 offset. The bass bypasses the filter. Separate
voices still carry all 40 kicks and 32 snare hits. The other four
themes and the 16 PCM clips keep their existing data and playback.

## Verification

- Repeated builds reproduced the PRG, D81 and symbol file byte for
  byte. Of 42 disk members, only MUSIC34 differs from 6c. Masking
  the flags in 164 street rows restores the complete 6c bank.
- From build/, run `python ../tools/verify_audio.py` for three passes
  each through street and courtyard. It checks both original row
  digests, uppercase and lowercase B, a switch during hard sync, pause,
  jump effects, all four DMA channels and the change to the gardens.
- The storage, memory, sound event, exit, chapter, retry, fruit,
  street and title checks passed. The 4f comparison matched the
  expected gameplay over 11,952 PAL frames and the separate wall
  jump test matched another 7,554 frames.
- The cold loader expanded 2,398,380 bytes from the disk and passed
  all 342 simulated error cases in `verify_loader.py`.
- Full Xemu and physical MEGA65 checks remain open. The Xemu routes
  are `--street-music`, `--street-original`, `--yard-music` and
  `--yard-original`. Run each capture separately.

## PAL hardware check

1. Check **CATWALK65 6D**, disk ID **6D** and the startup message
   **CATWALK65 6D - ATTIC OK**.
2. Select **3**, try **B** and listen past 32 seconds. Compare the
   high runs and listen for a clean return to the opening beat.
3. Press **S**, jump, try **B**, then resume with **S**. Check
   animal sounds and the moving platform with the music playing.
4. Use **M** and **3** to hear 6d again. Select **2** to check
   the courtyard comparison. Exit with **X** and try another `RUN`.
