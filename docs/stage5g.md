# Stage 5g - Forest canopy and Noch ein Zaun

[PAL disk](../releases/stage5g/CW65-5G.D81) | [Stereo WAV](audio/Catwalk65-5G.wav) | [MP3](audio/Catwalk65-5G.mp3) | [Original sketch](audio/entwuerfe/04-Noch-ein-Zaun.wav) | [Memory map](memory_map.md)

## Forest

Press **1** at the armchair. Look just above the first chestnut.
The stem meets a cluster of leaves, with the original trunk visible
through the gaps. Jump onto the branch and watch the chestnut fall.
The same foliage stays in place after the impact.

[Forest entrance in Xemu](img/stage5g-forest.png)

| First chestnut in Stage 5c | Same jump in Stage 5g |
|---|---|
| ![Earlier crown with rectangular edges](img/stage5c-chestnut.png) | ![Leaves against the local bark and sky](img/stage5g-chestnut.png) |

The seven hanging chestnuts previously used rectangular pieces copied
from other trees. That also copied the sky and bark behind the leaves.
The [forest generator](../assets/source/forest.py) now draws each
cluster directly onto the local background. Groups of three pointed
leaves follow the branch, with a bright edge above and a shadow below.
The 25 larger crowns use the same shapes. The canopy covers the upper
ends of the trunks, and the distant trees continue across the seams
of the repeating background.

![Forest branch after the chestnut has fallen, near the first web](img/stage5g-forest-web.png)

The forest now needs 2,457 distinct tiles. Its last 411 tiles occupy
the beginning of YARDA. The courtyard begins at tile 411 of that bank.
Both worlds stay in Attic RAM. No extra disk read is required.
The route, collision map, chestnut timing and *Blattlicht* are unchanged.

## Gardens

Press **M**, then **4**. At the entrance, listen through the first
repeat. On the way to the pond, listen for the jay and for the wind
when Ami rides the swing.

![Ami riding the garden swing](img/stage5g-garden-swing.png)

| Time | What to listen for |
|---|---|
| 0 s | A rising phrase over short bass notes. The pulse width changes slowly on held notes |
| 9 s | A softer triangle voice answers the lead |
| 18 s | The melody leaves more room for the bass and offbeats |
| 22.5 s | The exposed lead changes to a triangle |
| 27 s | The opening phrase returns |
| 36 s | After the last bass note dies away the cycle begins again |

The [measurements](../assets/audio/noch_ein_zaun.csv) come from the
36-second garden sketch. They capture pitch, duration, level, small
pitch changes on sustained notes and the strength of the percussion.
The [packer](../tools/pack_audio.py) keeps the stronger ticks and
adds the low accents to the bass envelope. The lead opens the
low-pass filter on attack and softens over the course of the note.

| SID pair | Voice | Garden role |
|---|---:|---|
| $D420 and $D460 | 1 | Filtered pulse or triangle melody |
| $D420 and $D460 | 2 | Triangle bass |
| $D420 and $D460 | 3 | Filtered triangle answer |
| $D400 and $D440 | 1 | Gameplay effects |
| $D400 and $D440 | 2 | Short noise accents |
| $D400 and $D440 | 3 | Gate closed in the gardens |

The player streams 1,800 rows of 17 bytes at 50 Hz from MUSIC34.
Each level now uses a full-rate SID track. The armchair and homecoming
retain the 25 Hz theme. The preview is a stereo recording of the
released disk in Xemu. The SDL disk writer captured a cycle in
32.84 seconds. The preview restores the PAL duration of 36 seconds
without changing pitch and has short fades at the cut. The game
plays directly on the SIDs.

## Verification

- A clean build reproduced the [PRG and both D81s](../releases/stage5g/SHA256SUMS)
  byte for byte. The disk title, ID, loader banner and embedded PRG
  match Stage 5g.
- The storage test reconstructs all 196,608 map cells from the disk.
  The three other maps match 5f1 pixel for pixel. The test checks
  that each physical trail tile belongs to exactly one world.
  The fruit test draws each small crown on both bark and sky and
  checks the corners, stem and cleared background.
- A replay against Stage 4f matched all collision squares and
  11,952 PAL frames, including homecoming and the next title.
  The wall-jump test matched 7,554 PAL frames. Targeted loader
  tests rejected incorrect lengths, truncation and checksum errors
  in FORESTB, YARDA and MUSIC34.
- Two full passes through each level track verified SID writes,
  pause, resume, jumps and wraparound. The garden check counts 26
  melody attacks, 90 bass steps, 40 answers and 60 ticks per pass.
  It also checks the switch to the home theme during a tick and
  while muted. The other four scores and all 16 samples match 5f1.
- The garden capture reached frame 404 of the second pass after
  44 seconds. Both stereo channels were active with zero clipped
  samples. Two wind cues were detected in the separate swing recording.
- All 26 Xemu routes passed, including the four music loops, the
  garden bonus room, the swing, homecoming and the exit to BASIC.
  Two runs needed a separate retry. During parallel testing one run
  was still loading CORE at the chestnut input, and the forest run
  missed the second pond crossing. The same disk and input scripts
  passed in isolation. Ami entered the courtyard with nine hearts
  and 2,620 points.

## PAL hardware check

1. Check **CATWALK65 5G** and disk ID **5G**. Start the forest with
   **1** and check the outline of the first chestnut branch against
   both the trunk and the sky. Climb and watch the upper canopy scroll.
2. Use **M**, then **4**. Listen through the first repeat, ride the
   swing and compare the wind and bird calls with the theme.
3. Press **S** on a long note, jump, then resume with **S**. Check
   the switch to the armchair music and use **X** to return to BASIC.

Stage 5g was confirmed on a physical MEGA65.
