# Stage 6d1 - A quieter ending for Grüne Welle

[PAL disk](../releases/stage6d1/CW65-6D1.D81) | [Xemu recording](audio/Catwalk65-6D1-Gruene-Welle.mp3) | [Checksums](../releases/stage6d1/SHA256SUMS)

## Listening test

Press **3** at the armchair and stay at the entrance. The high
sawtooth run that overlapped the last melody from 30.24 to 31.50
seconds is gone. The filter follows the melody there. The shorter
reply at 28 seconds remains, as do the final bend, bass, kick and
snare. The loop is still 32 seconds long.

**B** switches to the [6c mix](audio/Catwalk65-6C-Gruene-Welle.mp3)
at the current position. It includes the old run. Use the
[6d recording](audio/Catwalk65-6D-Gruene-Welle.mp3) to compare the
previous default ending.

The 36-second stereo recording includes the first four seconds of
the next loop. Xemu's SDL disk recording clock compressed the loop
to about 29.23 seconds. The preview restores the PAL tempo without
changing pitch, fades out over the final 300 ms and measures −20 LUFS.
The game loops continuously without this fade.

## Checks

- Two builds matched byte for byte for the PRG, disk and symbols.
  Comparing all 42 expanded members with 6d found differences only
  in 65 bytes of MUSIC34, confined to 63 saw controls and two restart
  flags. See the [decoder](design.md) and [memory map](memory_map.md).
- Run `python ../tools/verify_audio.py` from build/. Three passes
  cover the revised ending, B during the run, the full 6c register
  reference, stereo filter settings, pause and the wrap.
- Xemu passed `--street-music`, `--street-original`, `--yard-music`,
  `--yard-original`, `--exit-play` and `--rerun`. Both street captures
  reached the second loop with stereo sound and no clipped samples.

## PAL hardware check

1. Mount **CW65-6D1.D81** and check for **CATWALK65 6D1**, ID **D1**.
   The loader should show **CATWALK65 6D1 - ATTIC OK**.
2. Select **3** and listen through 32 seconds. The last melody should
   be clear and the bass should return on the next beat.
3. Use **B** to hear the older ending, then **B** to return. Check
   **S** for pause, **M** for the menu and **X** for BASIC.

Stage 6c remains the hardware-confirmed baseline.
