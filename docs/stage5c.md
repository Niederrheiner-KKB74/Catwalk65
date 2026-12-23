# Stage 5c - Calls in the canopy

[PAL disk](../releases/stage5c/CW65-5C.D81) | [Stereo preview](audio/Catwalk65-5C.wav) | [Build](../releases/stage5c/README.md) | [Memory map](memory_map.md)

![Ami on the first forest branch, with a chestnut hanging overhead and another resting beside the spring](img/stage5c-chestnut.png)

## Forest

The chestnut above Ami shakes for 0.75 seconds. It falls at three
quarters of the previous animation speed. Move away, or jump and
swat it before it drops to earn 10 points. The chestnut on the branch
to her right stays there until she hits it. The ground beneath that
branch is safe.

The forest has seven new hanging chestnuts and six paw targets on
platforms. The two existing biscuit rewards still appear at the landing
sites after impact. Broken chestnuts stay broken on a life retry.
Paw strikes on platform objects keep their original timing. The
courtyard pots, street pots and garden apples play as in 5b.

## Listening guide

The nine-second [Xemu recording](audio/Catwalk65-5C.wav) opens with
Ami, then plays the five land animals in the same order as **T**.
At 6.32 seconds the forest music and gameplay effects come in.
The excerpts share the same gain and were downsampled to 11,025 Hz.

Press **S** at the armchair to pause the music. Tap **A** or **F** for
Ami, **T** to advance through the land animals, **V** for birds or
**G** for bridge and platform noises. Press **S** again to resume.

| Animal | Trigger | DMA level |
|---|---|---:|
| Ami, meow | Wake-up or basket | 156, previously 173 |
| Ami, hiss | Successful paw strike | 96, previously 107 |
| Dog | First step of a charge in the courtyards or street | 92 |
| Fox | First step of a charge in the forest | 99 |
| Marten | First step of a charge in the gardens | 105 |
| Rat | First close approach on the same level | 39 |
| Hedgehog | First close approach on the same level | 31 |

The five new calls were generated for Catwalk65 with OpenAI Sound,
trimmed, filtered and converted to signed 8-bit mono with short fades.
Ami's two original clips are unchanged. The playback levels are
rounded to the nearest integer after a further ten percent reduction.
The five SID scores, birds and scenery sounds are unchanged.

Each rat or hedgehog can squeak once per life. It can be heard when
Ami comes within 72 pixels horizontally and 24 vertically in the
same section. A rat inside a mouse hole stays quiet. Sneaking past
a sleeping hunter avoids its call. A turn, recovery from a swat or
return to the sleeping spot does not replay the call.

## Verification

- A fresh build from the staged sources matched the PRG and both
  D81 images byte for byte. All 42 compressed members were read back
  from the disk and compared with the build. The loader rejected
  truncation, checksum damage and invalid WZ headers for TREE, WOOD,
  DENS, AUDIO and MUSIC12.
- The player test compared all 5,400 SID rows, all 16 clips and
  four simultaneous DMA channels. The encounter checks covered
  13 hunters, 26 small animals, 21 attacking birds, ten pigeon
  launches, eight bridges and eight rides.
- The forest tests checked all seven warnings, dodges to both sides,
  jump strikes, the six stationary objects, debris, rewards and retries.
  Six warnings were visible for at least 0.6 seconds on the through
  route. The remaining one is on the optional first spring route.
- Against Stage 4f, 196,328 map cells matched exactly. The 280 cells
  around the seven new crowns were checked separately. Terrain,
  11,952 PAL frames of campaign replay and 7,554 wall-jump frames
  matched. The replay ended with 10,760 points and nine hearts.
- Seventeen Xemu runs covered all three sound previews, the intro,
  three chestnut situations, the lily, courtyard rail, street cradle,
  forest web, garden swing, both approaches to the street dog,
  homecoming, BASIC exit and a fresh RUN. The checked audio windows
  had no clipped samples. The dog barked during the running approach
  and stayed silent during the sneak.

Run these from build/ after assembly. REF denotes a separate build
directory from stage4f-stable.

```sh
python ../tools/verify_audio.py
python ../tools/verify_sound_events.py
python ../tools/verify_hunters.py
python ../tools/verify_mousehole.py
python ../tools/verify_fruit.py
python ../tools/verify_trails.py
python ../tools/verify_exit.py
python ../tools/verify_memory.py
python ../tools/verify_storage.py
python ../tools/verify_4f.py REF
python ../tools/verify_wall_timing.py REF
```

## PAL hardware checklist

1. Confirm disk ID **5C** and the loader banner. Compare **A** and **F**
   with **T** at the title, first with music and then without it.
2. Start the forest with **1**. Test both chestnuts by the first
   spring. Dodge the overhead fall, try a jump strike and walk
   underneath the stationary chestnut.
3. Try sneaking and running near a hunter. Listen for a single call
   on the first running step. Check that the quieter squeaks remain
   audible over the music without repeating while Ami waits.
4. Use **M** to revisit the title. Try **X**, type `PRINT 12345` at
   the BASIC prompt and start another `RUN` with the same disk.

Confirmed on a physical MEGA65 at [47977ac](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/47977ac7213d7098d430c5ea81171f82e0d33339).
