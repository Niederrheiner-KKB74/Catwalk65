# Stage 7 · Catwalk65 1.0 RC1

[Player ZIP](../releases/stage7/CATWALK65-1.0-RC1.ZIP) · [PAL disk](../releases/stage7/CW65-7.D81) · [Build](../releases/stage7/) · [Memory map](memory_map.md)

**Physical MEGA65 check pending.** The most recent approved build is
[Stage 6h](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage6h-stable).
RC1 keeps the approved levels, timing, chapter controls and soundtrack.
The disk label is `CATWALK65 1.0RC1`, ID `R1`. The loader displays
`CATWALK65 1.0 RC1 - ATTIC OK`.

## Check on a PAL MEGA65

1. **Cold start.** Mount **CW65-7.D81** in drive 8. Connect the joystick
   to port 2, release both buttons and enter `LOAD "CATWALK",8` followed
   by `RUN`. Check the version and the title with both cats.
2. **Controls.** Press **H**, flip between the two help pages, close with
   fire 1 and start **Geschichte**. Check jumping with fire 2 and up,
   climbing, paw strikes and dropping through a platform with down + fire 1.
3. **Music.** In the courtyards or street, **B** should leave the song
   alone. **S** should pause the music while effects continue. Press **S**
   to resume. At the title, A, F, V, G and T should produce no test sounds.
4. **Campaign.** Play through all four chapters, watching the three
   transitions. Try the basket and one retry. Check the garden swing
   and the apple warning at the greenhouse, then reach the armchair.
   Press fire 1 to return to the title.
5. **Restart.** Start a chapter with **1–4** and return with **M**.
   Press **X**, check the BASIC screen and sound, then enter `RUN` again.

If an issue occurs, note the chapter, nearby landmark and last input.
Hardware approval of Stage 7 and publication of version 1.0 remain separate
decisions. No Stage 7 stable tag or final version tag is created by this build.

## Verification record

| Check | Result |
|---|---|
| Clean build | Two independent assemblies produced identical PRG, symbol file and PAL disk |
| Approved data | CORE and LEVEL1 match 6h byte for byte |
| CPU and graphics | 46 checks passed, including input, collision, rendering, sound, title, chapter cards, retries and exit |
| Loader | 42 members and 2,398,380 expanded bytes on cold boot. 342 simulated faults rejected, including 144 malformed headers before the first level stream |
| Sound | All five songs matched the reference registers for two loops each. The development build retained working audition keys |
| Distribution | All disk copies match. Both sets of SHA-256 checksums pass. The package check rejects the audio test build |

### Xemu PAL · ROM 920395

- Loaded through BASIC and played the complete story using fire 1 from
  the default title choice. All four chapters reached home with 10,760
  points, nine hearts and three lives. The 515 sampled frames from this
  replay matched the equivalent 6h run byte for byte.
- Two retries, game over and the return to a fresh title matched 6h in
  244 sampled frames. In a separate street run, the clock expired while
  Ami slept outside the ice cream shop. She resumed at the basket with
  two lives, nine hearts, 1,050 points and 6:30 remaining.
- Checked all four number keys, both help pages, the cellar and its
  three gold fish, M, X and a BASIC restart. The five audition keys
  left the PCM buffers unchanged. B kept the new street score playing.
  S held the music cursor during an 80-tick pause.

The comparator uses the same input sequence on both disks. The timing
and sound on the physical machine still need the owner's check.

## Internal sound tests

The default build omits the keyboard handlers for the old music
comparisons and sample auditions. To reproduce them in a separate
working copy, run `python3 tools/build.py --define AUDIO_TEST_KEYS`.
The internal disk is labelled `CW65 AUDIO TEST`, ID `AT`. The
`verify_audio.py` test covers both profiles. The old comparison and
sample routes in `xemu_smoke.py` require this build. Always restore the
default build before checking a release.
