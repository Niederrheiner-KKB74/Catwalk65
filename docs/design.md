# Stage 8h · 1.1 RC1

[Player guide and PAL tests](stage8h.md) · [Build](../releases/stage8h/) · [Memory map](memory_map.md)

An 8×8 stamp and its copied background occupy separate buffers. In
`sceneCell`, X now counts down from 7 to 0. Each iteration handles all
eight rows at that X coordinate. Transparent bytes keep the background.
The slot check still rejects indices from 72 up and leaves carry clear
for the address calculation on success. Each composite saves 56 loop
iterations. DMA jobs, buffer layout and the order of stamps stay the same.

The version above the door is part of the shared title artwork. All
17 choices and guide views differ from 8g by the same 80 pixels. The
eight room scenes, chapter data and profile formats are unchanged.

The optional PROFIL.PY in the player ZIP combines transfer_profile.py
and d81.py. It checks the clean disk against the bundled manifest and
copies each valid CW65-A/B record without changing its generation or
format. The game selects the newest valid record on boot. The 8g
command still uses its own original disk as its template.

# Stage 8g · Game modes and profile version 2

[Controls and tests](stage8g.md) · [PAL disk](../releases/stage8g/) · [Memory map](memory_map.md)

The cold entry clears `gameMode`. At the armchair, a fresh Down edge
or the T key advances 0 → 1 → 2 → 0. Up and H open the guide. M starts
a new run in the selected mode. Changing modes never touches the disk.
The goal routes the result to one of three scoring rules.

| Mode | Chapter | Whole journey |
|---|---|---|
| 0 Klassik | Existing best PAL time, chapter score, paws, rooms, awards | Top five and campaign awards |
| 1 Entdeckungstour | Completion, paws, rooms and untimed awards | Campaign awards |
| 2 Zeitrennen | Dedicated best PAL time | Dedicated total time |

In the tour the game skips countdown updates. Keeping the clock nonzero
preserves the retry prompt. Damage, lives and baskets work as before.
The scenery clock can wrap without awarding a speed medal. A chapter
cleared only on tour can show its paws and room alongside missing
classic records. A zero best time means no classic result yet.

The time trial counts every active PAL frame, including interpolation
frames and earlier attempts. Title, departure, chapter cards, retries,
disk access and results consume no race time. The 40 Hz simulation
still controls the 6:30 chapter deadline. The live stopwatch counts
up across chapters at 50 Hz. The separate chapter counter resets on
entry to each world. A timeout restarts only the countdown.

The four 16-bit chapter records allow three attempts of 19,500 frames
each. The journey uses three independent bytes for minutes, seconds
and frames, compared in that order. This handles all six possible
attempts across four chapters. Display hundredths as twice the frame
remainder. Equal times keep the original record. Only finishing four
chapters in one run qualifies for a total. A sum of independent best
times would allow incompatible attempts.

## Profile migration

The game reads CW6 version 1 (64 bytes) and version 2 (72 bytes).
The layout of bytes 0–58 follows the Stage 8f table below. New saves
set byte 3 to 2. CRC-16/CCITT-FALSE covers bytes 0–5 and 8 through
the end of the exact-length record. Accept EOI only on the last byte
of that version. Generation comparison works across mixed versions.

| Offsets, decimal | Version 2 |
|---|---|
| 59–61 | Best full race, minutes, seconds and frame 0–49 |
| 62–63 | Reserved |
| 64–71 | Four little-endian PAL frame counts, in story order |

A v1 load clears 59–71 in RAM. The original eight header bytes remain
available for checking the disk before the first write. The next valid
save writes v2 to the other slot and verifies all 72 bytes on readback.
Loading alone never rewrites an old file. The optional local transfer
tool copies valid SEQ files verbatim onto a clean 8g disk. The game
retains responsibility for selecting the newest generation.

# Stage 8f · Persistent records

[Controls and tests](stage8f.md) · [Build](../releases/stage8f/) · [Memory map](memory_map.md)

One D81 holds one profile. Initials identify individual leaderboard
entries. The personal bests, rooms and medals belong to the whole
profile, even when the initials change. A new copy starts with AMI,
no completed chapters and no score files. M and game over reset only
the current run. X restores BASIC. No file write depends on exiting.

## Rules

Every time the goal opens the album, update the completed chapter.
Store the difference between the cumulative score and the previous
chapter's final score. Use `lifeClock` for elapsed PAL ticks, including
earlier attempts. Time, points and paw count have independent optima.
The title renders time in whole seconds and keeps all 50 ticks per
second for comparisons. Completion, rooms and medals use bitwise OR.
A room counts if its chapter was finished after the visit.

On the fourth consecutive completion, insert the run score into the
top five in descending order. An earlier entry wins a tie. A repeat
with the same initials and score does not take a second place. Empty
rows have a score of zero. Direct starts in chapters 2–4 cannot qualify.

The progress page awards one unit for each completed chapter, best
paw, room and medal. The displayed value is the integer part of
`100 × (chapters + sum of best paws + rooms + medals) / 34`.
The perfect-home medal still requires all 110 items in one run.

## Drive 8, SEQ format 1

Offsets are decimal. Multi-byte quantities are unsigned, little endian.

| Bytes | Contents |
|---|---|
| 0–3 | ASCII CW6 and version byte 1 |
| 4–5 | Generation, incremented modulo 65,536 |
| 6–7 | CRC-16/CCITT-FALSE of bytes 0–5 followed by 8–63 |
| 8–10 | Current initials, 0–9 digits, 10–35 uppercase letters, 36 space |
| 11–35 | Five rows of three initials and two score bytes |
| 36–43 | Best elapsed PAL ticks per chapter |
| 44–51 | Best points earned per chapter |
| 52–55 | Best paw count per chapter |
| 56 | Visited rooms in bits 0–3 in story order |
| 57 | Six medals in album order, least significant bit first |
| 58 | Completed chapters in bits 0–3 |
| 59–63 | Reserved, initially zero |

The title reads both reserved files, `CW65-A` and `CW65-B`, via KERNAL
logical file 2, device 8, secondary address 2. Accept only the expected
identifier, version, exact length with EOI at byte 64, and matching CRC.
The newer valid generation wins across wrap, with A first on a tie.
A save starts on a changed result, on another completion after failure
or when confirming the initials. It verifies the current disk header
and writes only the opposite slot. With no valid record, probe both
names again and create without replace. Files of unknown version are
left alone. A blank interrupted SEQ or an invalid format-1 copy can
be repaired while a verified generation remains available.

Only a complete byte-for-byte readback commits the new slot. If DOS
completed the write but readback failed, keep its exact image in RAM.
On retry, a matching slot supplies only the committed header, preserving
any newer unsaved chapter results. A different valid record blocks
replacement. An unreadable or protected disk leaves the profile in
RAM and shows NUR IM RAM. Two files protect the previous generation
against an interrupted record update. They cannot compensate for
directory, media or filesystem damage.

## Runtime

The loader still reads CATWALK, CORE and LEVEL1. The first records access
runs after the loaded street has been copied to Attic RAM. Outside gameplay
the collision strips hold the I/O overlay. The guide buffer holds the
chapter comparison, while the title and album alternate in the actor
workspace. `startWorld` restores the terrain before gameplay. No play
frame polls the disk. During KERNAL access, restore I/O and audio RAM,
then resume the saved CW6 state, song and mute selection. A manual save
uses the same raster-sample exclusion as a chapter change.

# Stage 8e · End-of-chapter results

[Controls, awards and captures](stage8e.md) · [Build](../releases/stage8e/) · [Memory map](memory_map.md)

## Data and eligibility

The exit at ground level calls `openAlbum` before `nextWorld`. The latter
still handles chapter changes and the ending. The award routine reads the
existing counters for normal fish, springs, biscuits and the three den
fish. A successful entry sets a separate den flag. An HP decrement adds
one injury. A timeout costs a life but adds no hit. A biscuit can heal
the player without removing an injury. Neither damage, sleep, nor a
retry clears the flags. Only `resetLevel` starts a new chapter tally.

The generator walks the eight reachable 512-pixel pickup lists of each
world. It rejects duplicate or out-of-range slots. The three trails have
25 ordinary objects each and the street has 23. The three goldfish per
world bring the sum to 110. A complete run visits each chapter exactly
once. The four-chapter gate excludes later direct starts from the three
journey medals, even with three lives remaining.

The rating gives one paw for finishing and one each for half the items,
all the items, visiting the den and avoiding injury. The two collection
thresholds include gold. Score, points for other actions and health are
independent of this rating. The clock for the speed medal is `lifeClock`
in active PAL frames. The inclusive cutoff is 4,500 frames. A retry
cannot zero this clock. Even three full attempts fit in 16 bits.

## Display and controls

The actor workspace is free between reaching a goal and loading the
next scene. A single DMA transfer installs the assembled result code and
its text in that space. The first presentation copies the FCM atlas and
the chapter's 24 map rows. It reuses the room renderer, holding back the
live actors and the camera. The regular HUD remains visible. Further
frames only reveal earned paw prints and handle input. The six labels
switch to hints without changing the map around them.

`chapterFrames` uses zero for play, 100 down to 1 for the existing
chapter cards and $FF for a result. The input latch still samples at
50 Hz. A held button cannot advance, and the fresh paw edge is consumed
before entering `nextWorld`. The fourth dismissal goes to the armchair.
Returning to the title starts a fresh run. The card does not time out.

## Build and regression tests

The first assembler pass resolves the overlay's resident references.
The build pads that segment to $700 bytes, installs it in ALBUM, repacks
only this member, and regenerates the directory. A second assembly must
produce exactly the same overlay. The folding ladder's two coordinate
tables now share one byte per cell, storing X and Y in separate nibbles.
The angles, collisions and artwork are unchanged.

`verify_results.py` drives the PAL loop and checks display words, input
edges, retries, direct starts and award cutoffs. `verify_perfect.py`
follows a continuous joystick route from the title through all four
secret rooms to the ending. `check_stage8e.py` compares the original
streams, the new overlay, map entries and text glyphs with the disk.

# Stage 8d · Moving details in all four chapters

[PAL test and captures](stage8d.md) · [Memory map](memory_map.md) · [Build](../releases/stage8d/)

The chapter banks hold 99 placements and 832 animation frames. The
18 motifs have 21 clips, including left and right sign lights, two
walkers and two types of washing. Each placement uses a world anchor,
a sequence of transparent 8 × 8 cells, a clock divisor and an initial
phase. The directory is copied once per chapter. The game fetches only
the lists and glyphs of nearby objects during play.

## Motion and timing

`lifeClock` starts at zero on chapter entry. It advances on PAL input
frames in active play, including the frame between simulation steps.
Shifting the 16-bit value before applying the phase allows clips to
continue smoothly across the low-byte wrap. Traffic lights and cars
use matching phases. A car passes behind the fence only on green.

The high bit of the phase enables intermittent activity. The entry
time and horizontal position select a pattern of rest intervals.
The renderer tests a group of 64 steps after adding the phase. The first
two groups always play. Each later rest holds the last frame for one
64-step group. Only 32- or 64-frame clips with a suitable resting pose
can use this option. It never interrupts a falling leaf or a walking
passer-by. No gameplay counter or enemy decision uses the result.

## Compositing and storage

The original 8,192-pixel street had 118 visible and reserved placements.
The current 4,096-pixel map uses 58. These still come from FOES.
The new directory reserves another 32 entries for every chapter. The
engine draws these first. Only the street runs the original second pass.
All new stamps are behind moving platforms, obstacles, items, enemies,
Toffi and Ami. The room, chapter cards, cellar and ending have no new
decorative pass. The renderer restores the page from its clean copy
each frame. It never writes these pixels into the scrolling cache.

The 24 pot landing distances have their own table so that the dormant
eastern gameplay slots retain their original values. The released
space also holds the projection row addresses, Toffi's source pointers
and both jump curves. The package check compares each of these tables
with the actual bytes of Stage 8c.

The build bounds simultaneous cell use for every camera tile, including
the partial columns. It allows unrelated animations to reach their
maxima independently. The garden reserves 61 cells for its swing. The
new test reconstructs every frame from the disk and calls the assembled
compositor on a patterned background, including edge clipping, held
frames and chapter changes. Guards check that reserved cells and the
source tiles remain untouched.

## Loader

The size table now spans 276 bytes. The byte index advances by the
three-byte destination stride. The loader selects CORE or LEVEL1,
doubles the index relative to that bundle, and copies a six-byte
descriptor for the existing decoder and checksum pass. Both subtables
fit independently. The header still supplies the last five records.
No new filenames, level format or reload during a chapter are needed.

# Stage 8c · Toffi meets Ami

[PAL test and captures](stage8c.md) · [Memory map](memory_map.md) · [Build](../releases/stage8c/)

The street uses the existing guide compositor. A single 34 × 26 image
occupies 20 background cells. Ami is drawn in front of it with the
original RRB slot and collision box. All other chapters, the title and
the ending retain their existing choreography. Toffi has no hit box.

At the street entrance `stepFriend` checks the first 20 simulation ticks.
Movement, a button or a spawn away from the origin skips the greeting.
Otherwise Toffi jumps down, lands with his left edge at X = 26, rubs his
cheek twice and jumps back. The sequence ends at tick 80. The shop
trigger can latch during the jump so that a player who runs ahead still
gets the demonstration after Toffi lands. When Ami is on the awning
approach and Toffi waits at tick 60, he looks back at her and towards
the next sill in turn.

The greeting never takes over input. Ami uses pose 188 only during ticks
39–51 when the greeting clock still matches her idle clock. The original
50 Hz input sampler clears the latter before either interpolation or
rendering. Toffi then uses pose 11 in place of either cheek pose, even
on a PAL frame with no simulation tick. No time is added to the four
seconds before grooming.

At each alley the transition from timer 0 to 1 requests the existing
meow sample once. A pending sample request keeps priority. The two
wall demonstrations still use their original movement records. After
the first one Toffi sniffs the grate at the café. From X = 1006 he
jumps clear of the entrance, lands at (1100, 696) and watches from the
table. The cellar suppresses the street layer and leaves his progress
intact for the return.

Each motion record contains a pose byte and two little-endian coordinates.
The additional clips reuse the alley DMA job, with a bias of 1024 in
the existing multiply-by-five calculation. Records 20–79 contain the
greeting, 80–95 the sniff loop and 96–127 the leap and landing.
The new artwork is in `assets/source/toffi_hello.py`. The timing and
arcs are generated in `assets/source/toffi.py`.

To make room, six awards now share a saturating 16-bit addition. The
300-point biscuit adds its high byte first and handles overflow on
either byte. The CW6 decoder now keeps its mutable state in the last
page of the retired decompressor history. The music streams, instrument
settings and samples are unchanged.

# Stage 8b · Ami washes her face

[PAL test](stage8b.md) · [Memory map](memory_map.md) · [Build](../releases/stage8b/)

The 40 Hz simulation owns one byte, `washTicks`. Spawn clears it after
the loader has released the WZ history. `stepWash` runs after movement
and damage, before the input edges are cleared. It counts only active
play on stationary ground. The platform check uses the current seat
coordinates and `overSeat`, since transport occurs before the stride
tracker sees Ami. Climbing, crouching, naps, attacks, hits, landings,
bonus rooms and chapter changes take precedence. Grooming never changes
position, collision bounds, energy or the game clock.

The first 160 ticks show the usual standing pose. The next 96 select
12 steps of eight ticks each. One byte wrap returns Ami to standing.
`choosePose` can read that byte repeatedly without advancing time. The
first six new IDs are the right-facing sit, lift, lick, muzzle, cheek
and ear poses. IDs 182–187 are exact mirrors. The corresponding 32 × 24
pixel art is generated by `assets/source/ami_wash.py` from Ami's existing
palette, mask and tail, with a folded hind leg and a fixed supporting paw.

At 50 Hz `sampleInput` cancels grooming before saving the previous pose,
including the display-only fifth frame. The normal edge buffer delivers
a short press to the next tick. A hit or timeout after input can also
invalidate the saved pose. In that case `stepWash` replaces it so that
the renderer cannot bring back a paw during interpolation.

`tools/verify_wash.py` checks the visible RRB words, the full 1,088-byte
slot, both orientations, all five PAL phases and action priority.
`tools/probe_stage8a.py` now uses the real Ami art. Only its four extra
Toffi poses are still temporary fixtures.

# Stage 8a · Profiling and pose capacity

[Measurement report](stage8a.md) · [Address limits](memory_map.md) · [Reproduction](../releases/stage8a/)

The regular build generates zero extra poses, so the assembler emits no
additional selection code. The capacity test assembles a separate copy
with 12 Ami and four Toffi fixtures from existing art. Only AMIWALL
grows. The lookup keeps all old IDs stable and switches the guide source
bank on both transitions. A single streamed Ami slot still serves all
poses outside the 84 resident ones. A repeated ID reuses the slot.
The cold loader verifies the larger member before the test calls the
actual drawing routines with explicit IDs. No stage 8b behaviour is active.

The former performance route targeted the walls of Stage 2i3. The current
profiler runs the assembled loop for direct chapter starts using the input
schedules in verify_route.py and verify_trails.py. It executes audio, game
logic, interpolation, cache transfers and rendering. The first viewport
and the transition tick are outside the CPU and DMA windows. Xemu measures
the full journey separately, including the transitions.

The 40 Hz simulation runs on four of every five PAL frames. choosePose
can be called during both simulation and presentation, so it must remain
read-only for a future idle timer. Initialise the timer at spawn, count
eligible simulation ticks once and let input cancel any retained idle pose
even during interpolation. Keep home and basket behaviour independent.

# Stage 7a · A fixed apple image during the warning

[Garden test](stage7a.md) · [Memory map](memory_map.md)

The garden and courtyard each have three automatic sites farther apart
than the 352-pixel projection window. At most one can need the shared
RRB slot. During a warning, drawFruit leaves the map clear and records
the site. After actor projection, drawTrailWarning applies the horizontal
offset to the camera-relative GOTOX. The garden always loads the same
two guarded 8×16 strips. Only the pots use tilt poses.

The apple displacement in pixels over twelve ticks is
`0 1 2 2 1 0 0 -1 -2 -2 -1 0`. The 30-tick warning ends on zero.
The existing fall uses the upright drawing over each new background
until the impact poses. The forest keeps its own warning and timing.

# Stage 7 · Player controls and distribution

[Hardware checklist](stage7.md) · [Player package](../releases/stage7/) · [Memory map](memory_map.md)

The normal build accepts H, 1–4, S, M and X where applicable. Joystick
port 2 handles movement and both fire buttons. The assembler includes
the B comparison and five sample shortcuts only with `AUDIO_TEST_KEYS`.
The test disk has its own ID so it can be distinguished before loading.
The keyboard changes leave the song decoder, samples, world assets,
controls on the title screen and the chapter flow intact.

The release check compares the assembled program, disk, player ZIP and
checksums. It independently reconstructs the D81 with the approved CORE
and LEVEL1 from Stage 6h, and rejects builds with the audition handler.

# Stage 6h – Interactions at section and screen edges

[Four-level test](stage6h.md) · [Memory map](memory_map.md)

The collision tests still operate in world coordinates. When a pickup
can overlap Ami, its left edge lies between `worldX + 18 - 29` and
`worldX + 18` inclusive. Visit both lists if that interval crosses a
512-pixel boundary. Keep `room` for enemy contact. Within 72 pixels of
an edge, also check the adjacent patrols without advancing them twice.
Water recovery sets `room` from the new bank before contact checks.

A foe's 24-pixel canvas has eight blank rows at the top. When its origin
is above the field, skip the hidden source rows and emit only the visible
part of the remaining 16 rows. The VIC handles the fine scroll. The
comparison in verify.py checks both viewport edges and the HUD.

On a voluntary drop, clear a descending garden swing by two pixels.
Horizontal platforms still need one. During the middle garden apple's
warning and first falling poses, cap both vertical camera interpolation
endpoints at 560 so the HUD leaves all 16 pixels of the apple visible.
Once it has dropped one tile, ordinary vertical tracking resumes.

# Stage 6g – Sommerwind

[Garden test](stage6g.md) | [CW6 performance](../assets/audio/sommerwind.cw6) | [Memory map](memory_map.md)

World 4 reads the second demo's garden stream at $8198000. All five
defaults now share the same playback path. The CW6 decoder takes the
bank and page from the song tables and loops on the next PAL tick.
For *Sommerwind* the melody changes from pulse to triangle at tick
1,536 and back at 3,072, counting from zero. The cutoff values are
827 and 925. Voice 3 of each music SID bypasses the filter.

The build checks the 6,853-byte stream against the demo digest and
zero-fills the rest of the original slot. The garden CSV remains in
the source archive only. B selects the earlier row mixes in worlds 2
and 3. Selecting another song clears both comparison flags.

# Stage 6f – Four songs on the dual-SID player

[Test route](stage6f.md) | [Playback](../src/audio.asm) | [Memory map](memory_map.md)

The three newly approved performances share the space vacated by
the former 25 Hz title score. Every CW6 performance starts on a page
boundary. The selected bank supplies byte 2 of the 32-bit pointer.
The decoder adds the start page when reading the eight stream offsets
and at each phrase call. Return addresses already include that page.
The four scores use unfiltered percussion on voice 3 of both SIDs.
Their melody and bass cutoff values come from the original streams.

The armchair and intro share a continuous 50 Hz cursor. Homecoming
starts the tune again. On a change of score the game gates the music
voices and resets both music chips. Effect voice 1 on each of the
other SIDs keeps its own envelope. S freezes the sequencer independently
of sound effects and PCM playback.

The legacy row decoder stays active for the garden and on request
for the courtyards and street. B steps through the 6e score and its
earlier mix, then returns to the default. Only the two row mixes of
one composition can share a cursor. Changing scene clears both flags.

# Stage 6e – Six voices in the forest

[Hardware test](stage6e.md) | [CW6 decoder](../src/cw6.asm) | [Memory map](memory_map.md)

Song 1 uses the two synchronized three-voice parts of the ShooterMega65
arrangement. The build packs the exact [CW6 performance](../assets/audio/moos.cw6)
from the hardware audition. The packer checks its header, SHA-256 and
slot size. The historical Blattlicht CSVs are unused.

Each CW6 header contains the tag, version, tick count and eight relative
16-bit stream offsets. Each SID has one stream per voice and one for
its global registers. Masks update individual bytes. Holds repeat the
previous values for up to 32 ticks. Short calls share phrases with a
single return address per stream. At 50 Hz the player decodes a whole
frame before writing the globals, then each voice with AD/SR before
CTRL. The filter cutoff codes are 817 and 938. Voice 3 on each SID
carries unfiltered percussion.

A zero row stride selects CW6 instead of issuing a row DMA. The first
tick after 4,800 frames rewinds and decodes the next downbeat in the
same call. S gates the voices and freezes the decoder. On leaving
the forest the player clears both music chips before installing the
next profile, including registers only the six-voice player used.
The comparison switch stays available in worlds 2 and 3.

# Stage 6d1 - One optional street fill

The [ending](stage6d1.md) uses the same measured performance in both
mixes. The packer identifies the last fill by its onset at frame 1512.
In its 63 rows, byte 8 uses bit 7 to signal an optional plain saw gate.
Bits 1 through 6 carry the cutoff calculated from the melody alone.
Bit 0 stays clear so the packer skips the two-frame saw restart.

The player decodes the working copy before the register loop. In the
default mix it writes $20 with the gate closed and applies the 6d
filter curve to the melody cutoff. B selects the original $21 gate
and the original shared cutoff in byte 16. Decoding every row lets
the player switch in either direction during the fill.

# Stage 6d - Grüne Welle in the street

[Listening guide](stage6d.md) | [Player](../src/sid_mix.asm) | [Memory map](memory_map.md)

The street and courtyard share a register layout for the first 17
bytes. Byte 2 has room for three independent flags above the four
pulse-width bits. The packer marks the two gate-off frames before
each detached attack, checking across the loop boundary. The last
two street rows prepare the bass that enters on the first frame.

Only song IDs 2 and 3 use the shared mixer. It reads a copy of the
current row, masks the flags in both modes and writes the envelope
before the gate. The street keeps the pulse sweep position across a
one-frame rest. A longer marked rest resets it. The original mode
advances the same phase in the background. S pauses both the sweep
and the music cursor. Scene changes clear the two low pulse registers
and restore the default mix.

In the street, the two melody and saw channels on each side share
the low-pass filter. The bass stays dry. The filter keeps its small
values below 31, subtracts 5 up to 57, then rises by one step per
two input steps from 52 at input 58. The separate snare and kick
use the original register data. See the [6c notes](stage6c.md)
for the source of the two-frame restart technique.

# Stage 6c - Two courtyard mixes from one performance

[Listening test](stage6c.md) | [SID comparison](sid-shooter65.md) | [Memory map](memory_map.md)

The packer marks the two silent frames before each detached attack
in the existing courtyard rows. It checks rests across the loop boundary.
Bits 4, 5 and 6 of pulse width high select the melody, bass transient
and bass respectively. Both mixes strip the flags from the row copy.
Only the new mix clears the selected ADSR pairs during those rests.
The player restores the next envelope before the gate opens.

The same melody gate advances the pulse sweep in both modes. B only
changes which settings reach the SIDs on the next audible frame. S
freezes the playhead and the sweep. Changing scenes resets the selection
and clears both low pulse bytes. Other music, effects and PCM transfers
keep their existing paths.

# Stage 6b and 6b1 - Chapter signs and courtyard warnings

[Card flow](stage6b.md) | [Artwork and test route](stage6b1.md) | [Memory map](memory_map.md)

While a sign is visible the renderer borrows the start of AMIRRB.
It streams Ami's pose separately. It writes the card only to the
display page and restores the borrowed strips before leaving the sign.
The lettering and portraits are part of the compiled maps. Only the
four paw cells change between frames.

Courtyard pots used to switch between two poses at the same location.
During a warning, drawFruit now skips the normal stamp and records the
visible site. The RRB pass uses the street's 12-step rocking motion,
with the courtyard's own height, tiles and remaining warning time.
The guide buffer is idle in the courtyards. The trail data stays live.
As soon as the pot drops the normal fruit renderer takes over.

# Stage 6a - Choosing a starting point

[Title and controls](stage6a.md) | [Memory map](memory_map.md)

The armchair is the title screen. Left and right select the whole
story or one of four chapters. The two help pages remember the selected
chapter. Fire 1 closes help first. Starting play takes a separate press.
The same rule prevents a held start button from skipping the intro.
M resets the selection and discards a run. Keys 1 through 4 still
enter the selected world immediately.

The game transfers a new map only when the page changes. Ami keeps
breathing independently. On the first story frame the game restores
the original room even when the light has yet to change. The final
scene goes directly to the shared cushion without drawing a menu.

On the last life the game waits for a new fire press. The idle branch
must return before the checkpoint restore. Only a retry with a saved
basket may read the checkpoint coordinates.

# Stage 5h - Shared memory during startup and play

[Boot and drawing checks](stage5h.md) | [Memory map](memory_map.md)

The loader uses part of the movement code only while BASIC owns
the screen. The first tile cache slots preserve those bytes until
the loader returns. A separate Attic copy keeps the original loader
available for another RUN after the game replaces its tail with terrain.

During play the cache projects each visible row from a fixed table
in Attic RAM. Toffi and the enemies share a work area. Each actor's
finished tiles are copied out before drawing the next one, so two
overlapping actors can still sample the correct background. Ami's
streamed poses have a separate slot and keep their leading guard tile.

# Stage 5c - Animals and chestnuts

[Listening and play test](stage5c.md) | [Memory map](memory_map.md)

The fourth audio DMA channel carries the land animals. The first
running step after the warning starts the dog, fox or marten sample.
The return trip and recovery from a swat are silent. A small patrol
uses its spare riseTick byte to remember whether it has squeaked this
life. The local encounter loop checks a range of 72 pixels horizontally
and 24 vertically. Hidden rats cannot trigger it. A running predator
has priority if both events coincide.

The first six forest objects are paw targets. Seven more hang from
branches and warn for 30 simulation ticks on an approach below them.
Canopy animation advances on three ticks out of four. Damage is still
checked on every tick. A swat during the warning makes the fall safe.
All thirteen objects keep their own state while sharing six picture
slots. The asset generator checks simultaneous visibility and cache
keys for each pair sharing a slot.

# Stage 5b - Music on the way home

[Listening guide](stage5b.md) | [Memory map](memory_map.md)

The audio player picks the home score while homeMode is nonzero and
otherwise uses the current world. The intro flows on from the title.
The same level music continues through bonus rooms and retries. Changing
worlds while muted selects the new first row without playing a note.

One 24-byte transfer every second PAL frame supplies eight frequency
and control triples. The driver sets the envelopes at startup and moves
the two lead pulse widths in opposite directions. The two percussion
parts are mirrored when present. Two voices remain free for gameplay.

Three one-shot queues carry Ami, birds and scenery. An attacking bird
wins over a pigeon in the same frame and a bridge wins over a ride.
Each event stops only its assigned channel and copies the requested
pages from Attic RAM into that channel's buffer. The bank write commits
the current pointer. The game restores all three channels and the
original 16 KiB on exit. The system mixer stays untouched.

# Stage 5a - Homeward

[Player, controls and hardware test](stage5a.md) | [Memory map](memory_map.md)

The title, intro and four levels share a 48-second SID piece. At startup
the loader verifies the new AUDIO member of CORE. The first 16 KiB hold
the two one-shot cat calls. The rest holds 1,200 rows of music register
data. Gameplay makes no disk requests for sound.

The main loop calls audioTick once per PAL frame before palFrame. The
player transfers one 40-byte row from Attic RAM every other frame.
Each of the eight parts supplies frequency, pulse width, sustain/release
and control. The two percussion parts play on both sides. Game events
have one dedicated voice on each side and a separate frame counter.
Joystick sampling and ADSR writes stay clear of each other's registers.

Sample requests never wait for the end of playback. The game saves
the underlying RAM and channel state before using channel zero. X
silences the SIDs and restores that RAM and the DMA registers before
restoring BASIC. The player leaves mixer coefficients untouched.

# Stage 4f - One street map and a smaller terrain lookup

[Checks and hardware test](stage4f.md) | [Memory map](memory_map.md)

CWLV v7 uses two 48-row bands for the street. The camera, all four
tile maps and their DMA row offsets now agree on 512 columns. The
generator still reads the older patrol and item records so shared
animation indices stay valid. The eastern map, local art bank and
extra collision copy are absent from the disk payload.

Each world has its own dictionary of four-byte groups. A 512-pixel
strip takes eight offsets into this dictionary. A grid of 48 rows by
eight sections selects the strips. The generator expands every map
and checks its contents before packing. At runtime the material query
keeps the X register intact and reads the active map directly from
bank zero. No per-probe DMA is needed.

The title and story use the same addresses for the gameplay records
as in 4e6. Starting the shorter level header 21 bytes later leaves
the full area ahead of the records available for the six falling
objects on the forest, courtyard and garden routes. A player on foot
only needs a lane lookup when testing a grip. While climbing, the
game keeps updating the lane on each movement tick.

# Stage 4e – Ami's journey home

[Story and controls](stage4e.md) · [Address ranges](memory_map.md)

The title and ending share the same six-phase room. The VIC-IV draws
the room as 40×24 full-colour characters. Ami uses her ordinary RRB
animation. The 125 samples in `prologue.bin` supply horizontal position,
foot height, pose and lighting at 25 Hz. The screen refreshes at 50 Hz.
A separate fire edge skips the sequence. Enemies and game time wait
until the first outdoor frame.

The story number is independent of the file format. `worldId` selects
the HUD number, art, map, patrol type and exit. `currentLevel` remains
the CWLV file ID. Loading saves the expanded street once. All four
worlds then use the same DMA destinations for terrain and patrols.
World changes reset the clock, pickups, basket, camera and tile cache.
The running score, hearts and lives belong to the journey.

Edit the three short layouts in `assets/source/trail_layout.py`.
Both the art and collision compiler use that geometry. Patrol and
item positions live in `assets/source/journey.py`. The two woodland
worlds share the existing ground patrol rules with new hedgehog art.
Courtyards use rats. Toffi, loose pots, crows and the cellar belong
to world 3. See [Stage 4e2](stage4e2.md) for the other three rooms,
the local bird strips and the shared platform interactions.

## Stage 4e2 encounters

The outdoor trails use eight ground patrols and four extra fliers.
Slots 8 through 11 hold one flier per 512-pixel section. Both visible
sections share four chip buffers. Clip the candidates before assigning
those buffers. The layout compiler bounds the worst case across all
possible patrol and flight positions in a padded 352-pixel viewport.

The launch height for the bridge is 640, 528, 640 or 584 in story
order. The swat test, visible hinge and collision surface all use
`bridgeRise`. For the short worlds, the eight bridge tiles follow
the four breakaway poses and the spring's recoil tile row.
`trail_props.py` draws them. Keep these coordinates clear of
pickups and climb lanes. Room physics must bypass outdoor springs.
The room atlas and map are selected together on every visit, since
the intro and ending also use the room row copier.

# Stage 4d15 - Reusing the cold loader and balancing street art

[Checks and captures](stage4d15.md) | [Address ranges](memory_map.md)

The loader runs once per RUN. Assemble it for the actor workspace and
append its image to the resident program. The bootstrap first moves
the entire image there by DMA. Once the Attic probe succeeds, preserve
the untouched original in the gap between ACTORS and AMIRRB. Restore
it on X and on disk or validation errors, including errors after the
header and collision copies. A failed probe leaves the original intact.
This keeps RUN usable even when the image extends into those buffers.
No overlay transfer runs in the frame loop or on a title restart.

The street uses the same full-colour 8 by 8 cells as before. Keep the
common set once, then move the minimum number of district-only cells
into unused shared space to minimise the largest of the five banks.
The first feasible limit has room in three banks for the HUD, common
art and all cells above that limit in each district. IDs are assigned
in encounter order and baked into the maps. The generated maps are
decoded back to world pixels in the renderer tests.

# Stage 4d14 - Wall jumps and camera

[Play notes and checks](stage4d14.md). The street clock runs for 390
seconds at 50 Hz. The camera follows the centre of the 24-pixel body
on a 192-pixel playfield below the HUD. A 12-pixel band softens short
airborne changes. Preserve the full landing strip when a long drop
starts at a grate or a high balcony. Keep the EIS warning and manual
look-down independent of normal tracking.

In each alley Toffi first shows the two wall contacts from the deck.
At the left wall he waits for Ami to jump. Repeat on the tall roofs
and finish on the stone cap. The two paths are sampled at 40 Hz.
A single five-byte DMA supplies pose and local X/Y for the active
quarter. Reuse the storefront compositor and its existing glyphs.

# Stage 4d13 - Following Toffi

[Play notes and checks](stage4d13.md). Give Toffi two readable jumps at
each of four stops. The first is triggered by distance. The second waits
for Ami to get high enough nearby. Hold the backward glance until the
destination comes into view. Advance only during street play. Keep the
per-site timers out of the pickup, collision and patrol tables.

Toffi uses the existing 48 colours and 16 original 34 by 26 poses. The
five by four tile compositor borrows enemy scratch before the patrol pass.
It publishes the result in two unused FCM ranges. Clip against the first
visible street row and the 41 street columns before touching any screen
words. Repainting the clean page erases the previous image. Keep the
four-column RRB and the last empty AMISNEAK glyph intact for Ami.

Reuse the 48px roof trajectory on the restored bicycle racks. The EIS
dive travels 136px. Insert half steps in the approach and prolong the
warning with the recovery counter while it is idle. Reset that counter
both on alert and on recovery after a stun. Compare the height of the
bird relative to Ami's feet when she ducks. Defer the look-down survey
through the EIS attack so holding DOWN never freezes the bird.

# Stage 4d12 - Animated rewards and elevated ambushes

[Controls, examples and test plan](stage4d12.md). Give every pickup a
recognisable silhouette throughout the cycle. Use the same positions and
scoring for the plastic coils as for the former yarn. The timer selects
one of four poses at 5 Hz. Restore exposed background pixels from the
exact street beneath that item. Refresh only visible, uncollected slots
on a phase change. All cellar fish share eight atlas cells.

Align the street entrance with a single panel in the cafe plinth. The
interior window meets the highest shelf. Enter and leave there, with the
three rewards on the route down. Rat holes borrow the colours of the
uprights where the patrols turn around.

Give each crow a visible perch directly above the approach it guards.
Use a 48, 104 or 136 pixel height difference. Keep the low point 18
pixels above the attacked surface and return to the exact perch.
Window birds hit beyond the sill drift back over it before landing.

# Stage 4d11 - Alternative paths and a bonus room

[Street interactions and controls](stage4d11.md). Retain the continuous
route and all 46 street pickups. Cartons reward a prompt second jump
but always leave a landing below. Mark every spring lid with two gold
chevrons. The ordinary roof of a delivery van gives a steady approach
to its awning. The pipe and laundry line lead to a high windowsill.
A full crossing earns points once in either direction. A hidden rat
cannot hurt Ami and waits for a clear exit before walking back out.

The first cafe has one bonus room. A fresh down press at the marked
pavement window enters or exits. Share the game clock, score, camera
return position and street state. Suspend patrols while inside. A
retry preserves the gold fish and crossing flags. A new game clears
them. Cartons, lids and rat patrols reset with each life.

# Stage 4d9 - One street

[The continuous route](stage4d9.md) keeps a single clock and a single
basket. The ending belongs at the far east door. The first two alleys
teach two and four kicks. The eastern district repeats both climbs
with different item placements and two additional roadworks barriers.
The eight new crows guard the route above street level. Pigeons
provide movement without causing damage. Every intentional pot release
earns ten points. An automatic fall is still a hazard.

# Stage 4d8 - Hidden biscuits

[Window and rooftop pots](stage4d8.md). Keep a full warning visible
for automatic hazards. Use identical clay pots for rewards and blanks.
Place each above a reachable surface. An impact leaves shards and
unlocks at most one biscuit. A retry preserves broken pots, unclaimed
biscuits and collected flags. A fresh level resets all three.

# Stage 4d7 - Street life

[Street animation and hardware checklist](stage4d7.md). Place effects
at a visible source. The bench carries the pigeons, the cup emits
steam and the street tree sheds leaves. Keep the wash line anchored
to the walls above the folding stair. Leave ledges, hazard warnings
and landings legible. None of these details changes a collision.

# Stage 4d5 - Street animation and signs

[Animation and playtest notes](stage4d5.md). The movement of the pot
itself signals danger. Keep the warning visible above the awning.
Leave harmless clay fragments at the impact point for the rest of the
level. Give the reward biscuit a clear space between the fragments.
Use the sign lettering at native resolution. Vary masonry separately
from shop timber so repeated businesses can occupy different houses.

# Stage 4d4 - Pavement and camera

[Street and playtest notes](stage4d4.md). Keep a continuous dry path
across each door surround. Match the top of furniture to the playable
surface 48px above the pavement. Use reflective red and white planks
and warning lamps on construction sites. Down crouches immediately.
A camera survey requires 20 consecutive simulation ticks of down alone
on a high ledge.

# Stage 4d3 - Rooftops and climbing

[Controls, examples and test plan](stage4d3.md). Run to the higher
neighbouring house or drop through the iron grating to the escape.
Use the fresh fire 1 edge with down to drop one platform. A held up
direction catches a trellis in flight. A fresh jump from a grip uses
the same impulse as a ground jump. Keep the landing under the arrow
visible before the player commits.

# Stage 4d2 - Designing the street

[Design study and playtests](stage4d2.md). The ground floor defines
every canopy from its opening and two piers. Each upper column has
either windows or full-height doors. Intermediate fire escape rests
do not create doors. Keep a 136px storey pitch and test the actual
landing view from each high platform. The low terrace introduces
two wall contacts before the taller four-contact climb.

# Stage 4d1 - Facade features and wall jumps

The [street layout](../assets/source/street_layout.py) owns the house
bounds, the fixed edges and the named features. Art and collision use
the same extents. Awnings start at the shop lintel. Balcony doors and
casements reserve their own bays before decorative windows are placed.
Only the eastern house of the narrow alley has an accessible flat roof.
The 48px passage leaves 24px of lateral travel for Ami. The kick covers
that distance before its 14 ticks of forced travel expire. The two
inside faces provide a timed grip, cancelled by a jump or down input.

Danger pots become spent at the end of the warning, even on a miss.
Only resetStreet clears both flags. The two swattable pots leave
their pickups hidden until they break on the balcony 48px lower.
A retry settles a pending fall without collecting the biscuit.
See [Stage 4d1](stage4d1.md) for the routes and tests.

# Stage 4d - Traversal and sight lines

The [new route](stage4d.md) uses static solids for the piers. The
existing side, ceiling, landing and wall-jump tests therefore agree on
their bounds. The bottles at their feet mark a blocked path. The gaps
between shops still show the moving skyline. Casements selected for
walking have an unobstructed white rim with two brass brackets. Their
decorative cats, lamps and permanent planters are suppressed.

The two fire escapes are the only mutable terrain. A material probe
accepts the horizontal deck once the last animation step is reached.
Earlier frames show it pivoting around its hinge. Drawing uses the
copied foreground page, so a stationary camera also removes the rope.
Cutting the rope and uncovering a biscuit survive a retry independently
of the collection flags. resetLevel restores them. Animated falls end
on respawn. Both pots reuse the enemy compositor. The reward window
cannot share a viewport with the enemy assigned to slot two. The
dangerous pot uses its own twelve cells. Both can appear together.

The elevated camera band is 80 to 108 pixels at the paws. Crouching
moves towards 58. A sustained down input away from a trellis pans
farther to inspect a deep drop. Once the scan begins, enemies and Ami
wait while the clock continues. Releasing returns to the saved origin
before normal input resumes. The RRB emitter suppresses an offscreen
cat during this scan. Ground-level naps and climbing take precedence.

# Stage 4c - Shared graphics and enemy profiles

The build draws both streets before assigning any logical tile numbers.
It intersects the sets of 8 by 8 pixel patterns, keeping first occurrence
order in the first street. The guarded HUD occupies the first 64 slots.
Shared street cells follow, balanced across three Attic banks. The fourth
bank holds patterns used by just the selected level. setupDisplay still
projects the street through the same cache. The existing twelve-bit
index already selects all four banks, so no extra lookup runs per frame.

The backdrop is generated once. CORE also retains Ami, both rat poses,
the dog and crow animations, and the 4b1 HUD. The two maps, collision
data and masked pickup art remain local to each level. The collision
maps happen to match today. Keeping them local permits different routes
in 4d without another format change.

The builder validates absolute enemy coordinates before sharing profiles.
Each enemy slot corresponds to a 256-pixel page. A profile stores its
page within a 512-pixel section, local start, both patrol limits, foot
height within page two and enemy kind. A level chooses one profile per
slot. The CPU expands it once to the existing ten arrays, including a
separate live Y and home Y. It rejects out-of-range IDs and mismatched
page parity. Stun, flight, animation and return code stay unchanged.

The four-byte library ID ties both levels to the generated art and
profile ordering. The loader checks it before reading any level stream.
See [CWLV v2](stage4c.md) and the [memory map](memory_map.md).

# Stage 4b1 - Loading screen

Stage 4b restored BASIC before each level file because the WZ decoder
uses the visible screen as its history. [Stage 4b1](stage4b1.md)
draws three lines with the pinned game font and icons on the idle
clean page instead. The last game frame stays visible during setup.
At the border the VIC switches to 40 columns with an 80-byte stride.
The colour DMA removes all RRB attributes in the game colour area.

restoreIO returns the joystick port, scratch bytes and interrupts to
the KERNAL. The display stays in game mode. CHROUT writes to the
active display, so progress messages run only during cold startup.
currentLevel stays zero until the cold load succeeds. During a warm
switch the old level stays active until all checks pass.

On success setupDisplay restores the usual game layout and builds
the next frame without saving the temporary screen as BASIC state.
On a warm failure ld_show_basic restores the original VIC registers,
palette and I/O before the first error character. X uses the same
original snapshot. See the [memory map](memory_map.md).

# Stage 4b - A run across two levels

The first door enters NEXT_LEVEL. Each PAL frame counts down one of
125 ticks. Ami, the camera, enemies and clock stay still. The HUD shows
the run score and the next destination. M can still abandon the run.
At zero, the main loop requests LEVEL2 through the existing loader.
This keeps disk access out of the simulation and preserves the SYS
return path on error. CORE stays in Attic RAM.

Only NEXT_LEVEL selects the carry path in beginRound. resetLevel clears
pickups and the basket, sets the clock to 300 and spawns Ami at the
entrance. Lives and the 16-bit score survive. The caller saves energy
across spawn and restores it before rendering. Each held control becomes
available on its own first release. The title's POTX calibration survives.

The second door ends the run. Returning to the title, selecting a level
manually and starting again from BASIC all use a fresh run. See the
[transition tests](stage4b.md) and [memory map](memory_map.md).

# Stage 4a1 - Return to level selection

The title shows both levels. The gold score star marks currentLevel.
Number keys use the keyboard queue. On the title a fresh horizontal
joystick edge can also select a file. Both routes switch at the top
of the frame loop so disk errors can still return to BASIC.

Fire on an ending, or M during a round or retry, rebuilds the starting
view with the current level in RAM. The first frame treats left, right
and fire as already down to prevent an immediate start or another load.
The retry with lives remaining still resumes on fire. See the
[hardware checklist](stage4a1.md).

# Stage 4a — Loading a level on demand

The D81 has one executable, one shared CORE and two numbered level
files. [CWLV v1](stage4a.md#cwlv-v1) separates the per-level lengths,
checksums, trellises, pickup lists and enemy data from the engine.
The program owns the DMA addresses. The disk supplies only values
for the known slots. Both the packer and the loader check the records
before play. The build also tests where actors and items stand against
the collision map and verifies map and backdrop tile references.

A cold RUN opens CORE and LEVEL1. The title and both endings accept 1
or 2. A change runs at the top of the frame loop with the SYS stack
intact. Restore the original BASIC display, CIA and interrupts before
calling the KERNAL. Read just the new level over the previous Attic
slots. The 16 KiB decompression ring temporarily overlaps the chip copy
of ACTORS and the collision data, so restore those from Attic and check
all thirteen members before switching the active number. Any error
returns to BASIC with the file name. A subsequent RUN starts at Level 1.

Re-enter the normal display setup to rebuild the tile cache, parallax,
masked pickups and HUD. Render the selected digit from currentLevel on
the title and during play. Each level starts a fresh game under the 3j
rules. Progress between levels belongs to Stage 4b.

# Stage 3j — One level and one clock

The 4,096-pixel route has one start, one optional save and one goal.
The eight 512-pixel regions only narrow the search for nearby actors
and pickups. They never select a respawn, score, timer or HUD number.
The art generator and the game share the midpoint coordinate. Draw the
basket after paving both halves so the join cannot erase its right edge.

A new game starts with three lives, nine hearts and 300 seconds. A valid
hit takes one heart and starts 90 ticks of protection. A biscuit heals
one point up to nine. A retry restores nine hearts and 64 ticks of
protection. It keeps collected flags, points, the midpoint save and any
time still on the clock. Only a retry from zero starts a new five minutes.
The clock advances during play, including sleep, at 40 ticks per second.
Expiration ends the tick before damage or the goal can consume it again.

The first 23 pickup flags use a per-region list generated from the same
positions as the masked art. The legacy score byte counts fish. The
five-digit display reads a separate 16-bit binary total, saturated at
65,535. A fresh dog or crow stun earns 50. Additional swats cannot extend
the three-second stun or score during recovery. Rats disappear after a
hit. The crow can settle on the ledge or pavement and takes a curved
path back to its perch. The stars are part of each pose, so the four
existing enemy buffers suffice.

The loader opens CORE once for common poses and HUD data, then LEVEL1
once for the art, map, collision, parallax and contextual pickup pixels.
Each WZ stream starts a fresh history. The loader checks packed and
expanded lengths and verifies the checksum of each destination. It
expects end-of-input only on the last byte in each physical file.
The matching PRG still holds the member descriptors and local positions.
Stage 4a can move those level-specific records into validated level data.

See [the test disk and hardware checks](stage3j.md) and
[the flowerpot feasibility study](stage3j-pots.md).

# Stage 3i — Four sleeping spots

Keep the first basket as a chance to learn the down hold, then place
one every 1,024 pixels. The zero-based room list in `street_layout.py`
drives both the pavement artwork and the eight-byte `hasBasket` table.
The table is independent of balcony locations. On bare pavement the
timer stays at zero, even inside the former cushion boundaries.

The eight writable flags still record one save per street. A saved
street respawns Ami at local X = 256. Any other street restarts at its
own entrance. The HUD reads the current flag. Previous pickups and points
survive both types of retry. A fresh game clears all saves.

Keep the three item values fixed during this spacing trial. The two
joystick routes in `verify_pickups.py` measure the extra time for the
full collection. See [Stage 3i](stage3i.md) for timings and the hardware
questions.

# Stage 3h1 — Room for engine growth

The 48 rows of collision data contain 16 distinct pages. Keep the first
copy of each page and look up its page number using the world row.
Moving the clean page above this table frees the former live screen
for code. The loader follows the engine. WZ may overwrite resident data
until all streams have been decoded into Attic RAM. The disk still has
thirteen SEQs. See the [layout](memory_map.md) and [tests](stage3h1.md).

# Stage 3h — HUD and scoring

The gold star marks the points earned in the current game. Stage 3h
uses trial values of 50 per paw biscuit, 100 per fish and 200 per ball
of yarn. The harder climb to the yarn earns the most. A biscuit still
earns points at full health. Clearing a street, swatting, sleeping
and losing a life leave the total alone. The goal stays open even
when Ami has collected nothing.

The renderer derives points from the same three persistent counters
used by the icons. The legacy `score` byte still counts fish. Each of
the 24 flags allows exactly one increment. A restart at a basket or
street entrance retains these counts and a new game clears them.
There is no second total to synchronise on a retry.

On a HUD refresh, `drawPoints` computes `4*yarn + 2*score + treats`
in units of 50. With eight streets the largest possible result is 56.
Subtracting 20 at most twice gives the thousands digit. Halving the
remainder gives the hundreds digit and the carry selects 0 or 5 for
the tens. The message supplies the final zero. No decimal mode is
needed. The cached row and its second, guarded span still move
together at all eight camera offsets.

| Zero-based columns | Playing | Retry |
|---|---|---|
| 1 to 3 | Ami and remaining lives | Same |
| 5 to 22 | Hearts, fish, biscuits and yarn | WEITER MIT FEUER from column 7 |
| 24 to 28 | Star and four digits | Same |
| 30 | Active checkpoint crescent | Same |
| 32 to 38 | STR and street number out of eight | Same |

Both final messages show the star in column 12, the score in
columns 13 to 16 and the fire prompt starting at column 19.
The title stays unchanged. See [Stage 3h](stage3h.md).

# Stage 3g1 — Plain wicker baskets

The teal quilt and wicker ends identify a sleeping spot. Drawing ends
with the wickerwork so the left rim and the shop wall behind it remain
visible. The gold crescent belongs to the HUD only. It tells the player
that Ami has already slept in the current street.

The [comparison](stage3g1.md) shows the first basket after Ami wakes.
The eight positions, hold time, sleeping poses and restart rules are
unchanged. Stage 3i will review how often Ami needs a checkpoint.

# Stage 3g — Sleeping spots

Each street has a wicker bed just before its puddle. The 48-pixel
basket is part of the street artwork. It has no collision surface of
its own. Ami can walk through it, jump or sneak past as usual. The
crescent on the rim matches the one beside the street number.

Ami's 24-pixel collision box is centred 12 pixels to the right of
`worldX`. Its centre must lie between local X 256 and 280 inclusive.
The game checks the low byte and bit 8 together so the same low
byte on the other half of the street cannot trigger a nap. The
upstairs awning is excluded by checking pavement height.

Hold straight down on the basket for 32 simulation ticks (0.8 seconds).
Ami crouches first. She then tucks in her paws, closes her eyes and
breathes slowly. Four poses per direction loop every 64 ticks. Each
pose leaves three rows at the bottom for the woven edge. A turn, jump,
swat or release interrupts the hold. A release on a display-only PAL
frame also counts. The simulation continues while Ami sleeps.

On the first completed nap in a street, set its flag, invalidate the
HUD cache and sound a short chime. Subsequent naps only replay the
animation. Sleep leaves energy, lives and the collection unchanged.
The crescent belongs to the current street. It appears during play
and on the retry screen. Walking back restores the previous street's
indicator.

After a lost life, fire 1 reuses the Stage 3f restart. The X coordinate
is `street_index * 512 + saved_flag * 256`, with a zero-based
street index and a flag of 0 or 1. A saved basket brings Ami back
to its centre. Otherwise she starts at the street entrance.
Set both movement endpoints and place
the camera 128 pixels to the left where possible. Retain the eight
flags and 24 pickup flags until a new game or a fresh RUN.

[Hardware checklist and replay](stage3g.md) · [Memory map](memory_map.md)

# Stage 3f — Nine lives

The cat counter includes the current life. Ami starts with nine lives
and three hearts. Water and dangerous enemy contacts share the same
90-tick hit protection. Two simultaneous contacts cost one heart.
Falls onto solid surfaces are safe. A paw biscuit restores one missing
heart and always counts towards the eight biscuits. It cannot grant a
fourth heart or be used twice. Fish and yarn keep their original roles.

| Event | Result |
|---|---|
| A heart remains | Blink and keep playing. |
| Last heart, lives remaining | Decrement the counter once. Hold the scene in state 4 until a fresh fire 1 press. |
| Continue | Restore three hearts. Give Ami 64 protected ticks. Reset enemies and keep the pickup flags and totals. |
| Last heart of the ninth life | Show the loss message in state 3. Fire 1 starts a new game. |
| Heart door | Show the home message in state 2. Fire 1 starts a new game. |

The full reset clears the three totals and all 24 flags before entering
`spawn`. A retry calls `spawn` directly. It places both movement
endpoints at the left edge of the current street, at pavement height.
The camera leaves 128 pixels behind Ami where possible. Both axes
start at the new position with interpolation phase zero. The restart
uses the existing blanked refresh to rebuild the whole view before
enabling the display. Sleeping spots are planned for Stage 3g.

The HUD keeps the three existing heart positions. An eight-pixel
portrait, a multiplication sign and a digit replace the AMI label.
The retry message shares the lives and street fields with the play HUD.
Both new glyphs have the same solid sky guards as the pickup symbols.
The display cache now watches seven consecutive bytes.

[Hardware checklist and replay](stage3f.md) · [Memory map](memory_map.md)

# Stage 3e2 — Fish and yarn on the ledge

The walkable edge of a platform is the first pixel row of its
surface. The last visible row of each fish and ball of yarn now
touches the row directly above that edge.

The generator subtracts the picture height from the platform Y.
For a fish that is eight pixels, for yarn it is sixteen. Both
pictures move down one tile. Inside the yarn picture the ball also
moves down two pixels and the loose end moves down one. Both reach
row 15. The fish keeps its original pixels, including its eye.

The first ball sits 24 pixels farther right on the same awning.
This keeps it outside the starting view, where the HUD would cover
its upper half. All other horizontal positions stay the same.
The new coordinates feed both the tile masks and the pickup checks.
The contact range and all three pickup tones stay the same.

[Comparison and hardware checklist](stage3e2.md) · [Memory map](memory_map.md)

# Stage 3e1 — Transparent collectibles

A street tile replaces the previous foreground cell. A transparent
pixel in that tile reveals the parallax layer, which may be behind a
solid wall. Each item therefore needs the street pixels around its
silhouette as well as a cutout wherever the actual street is open.

The generator now draws the street without the eight dark fish
insets. For each of the 24 fixed pickup locations it copies the local
street pixels through the original colour key. The fish uses index 4,
preserving its index 1 eye. The biscuit and yarn use index 1. Zeros
copied from gaps in the street let the skyline scroll through. The
HUD keeps its original opaque background and guards.

The renderer takes the first tile ID from a table indexed by the
pickup slot. It writes either two or four consecutive FCM words.
There is no extra pixel loop or per-frame DMA. The clean page still
restores the original street on the frame an item disappears.
Moving an item to a new location requires rebuilding its LOOT file.
Each future level needs its own copy.

See the [hardware checklist](stage3e1.md) and [memory map](memory_map.md).

# Stage 3e — A reason to climb

Each street has a paw biscuit on ledge 1 and the original gold fish
on ledge 2. A ball of yarn marks a longer route. It starts on ledge 3
above the bakery and rises one ledge per street, ending on ledge 10.
The player can finish on the pavement, explore just one street, or
collect all 24 in a single trip. [The joystick test](../tools/verify_pickups.py)
takes both extreme routes with the enemies active.

The level generator derives each position from the same ledges as
the collision map. Each ball floats eight pixels above its support so
that the first one stays above the initial view. Ami can collect it
while standing. Relative to the item's top left, Ami's world X must
be between -18 and +11 and her feet between 0 and +29, inclusive.
Both differences use the full 16-bit coordinates. The current street
selects one slot in each group of eight. Each slot can trigger only
once per game. Changing streets and taking damage preserve the flags.
The SID frequency high bytes are 48 for fish, 60 for biscuits and
72 for yarn. These items leave health and the door rule unchanged.

After copying the clean page, the renderer writes the visible items
as FCM cells before drawing the actors. The next copy clears collected
items even at a standstill. The two new pictures each use four tiles.
The HUD uses three smaller symbols with solid sky guards on both
sides. Both spans retain the glyph's high byte so the icons wrap
correctly when the camera moves vertically. The six bytes that
invalidate the cached HUD are state, street, hearts and three counts.

See the [hardware checklist](stage3e.md) and [memory map](memory_map.md).

# Stage 3d1 — Continuous crow flight

[The flight routine](../src/enemies.asm) fixes the approach direction
when the warning begins. The bird commits to one arc regardless of
whether Ami ducks, runs past, reverses direction or takes a hit.
A successful paw swipe still removes it. Moving the camera or
leaving the street does not interrupt flight.

| 40 Hz ticks | Flight |
|---|---|
| 1–12 | Raise wings on the balcony, show the warning |
| 13–42 | Fly 60 pixels across a symmetric parabola at 2 pixels per tick |
| 43–54 | Bank while climbing 35 more pixels, reaching 68 pixels from home |
| 55–84 | Return above the dive, slow the descent and land at the original coordinates |
| 84–115 | Rest on the balcony for 32 ticks, counting the landing tick |

For horizontal distance `x` from the perch, the downward displacement
in the dive is `round(30 - (x - 30)² / 30)`. The bird passes its lowest
point at tick 27. Both sides use one height table and mirrored X steps.
The bank reduces horizontal speed to zero while the crow continues to
rise. Three new views show the head and chest rotating through the turn.
Direction changes once, behind the frontal pose on tick 49. The last
30 samples follow a cubic with a level tangent at touchdown. The
assembler evaluates both curves. The game reads only byte tables.

## Timing at pavement height

The lowest point remains at Y=726, 18 pixels above the ground. A
16-pixel crouch clears the bird by two pixels. The dive reaches the
top pixel of the standing cat at Y=721. The airborne contact check
now includes that pixel, preserving the original 13 ticks of vertical
overlap on the pavement, 21 through 33. Actual contact still needs
horizontal overlap. The original 12-pixel band applies on the balcony.
The new flight lasts longer, so a second attack from the same perch
can start later. The rest interval itself remains 32 ticks.

# Stage 3d — Sleeping dogs and diving crows

The two slots per street now carry a kind, a phase counter and a
last displayed pose. [Enemy logic](../src/enemies.asm) reuses the
world positions, direction and removal marker from
[Stage 2h](stage2h.md). Ten rats continue their original patrols.
In streets 2, 4, 6 and 8 a dog sleeps at X=120 within the street.
In streets 1 and 5 a crow guards the balcony at X=416, Y=696.

## Encounters at 40 Hz

Only Ami's street can start an attack. Each approach zone fits within
one 256-pixel page. The high bytes must match before the engine takes
the horizontal distance. A dog hears ordinary steps, landings and
swats on the pavement within 56 pixels. Quiet movement or stopping
leaves it asleep. A crow notices Ami within 64 pixels when her paws
reach Y=720 or lower on the screen. A perched bird can still hit
Ami on the balcony using the usual contact test.

| Phase | Dog | Crow |
|---|---|---|
| Idle | Sleep with a blue Z | Perch |
| Warning | Ticks 1–12, sit up, show an exclamation mark | Ticks 1–12, raise wings |
| Approach | 13–36, charge 48 pixels | 13–22, move 20 pixels sideways and 30 down |
| Low flight | — | 23–32, hold above the pavement |
| Return | 37–60, retrace the charge | 33–42, climb back to the balcony |
| Rest | 61–92 | 43–74 |

The warning locks the direction. Each active timer advances off screen.
Dogs only hurt Ami during a charge or return. Crouching on the pavement
protects against the crow. Its feet stop 18 pixels above ground,
leaving two pixels clear above a 16-pixel crouch. Only in flight
does contact extend up to 21 pixels above Ami's paws, catching the
ears of a standing cat on the last two steps of the dive. Fire 1
uses the existing directional swat and removes a foe until the next round. The 90-tick damage timer,
three hearts and fish score remain unchanged. A reset restores both
coordinates even during a dive.

## Drawing an encounter

[foes.py](../assets/source/foes.py) draws eight dog and six crow
poses per direction in the existing palette. The loader expands FOES
into Attic RAM. For each visible new actor the renderer copies 384
bytes to $BC00 and composites them before reusing the buffer. Rats
still use their resident frames. All poses leave the first eight
lines of a 24×24 canvas clear. The compositor therefore stores only
the last three tile rows, including room for fine offsets. Four
slots save 1 KiB in total, allowing the two screen pages and the
loader to move up. See the [memory map](memory_map.md).

# Stage 3c — Crouching and sneaking

[Ground input](../src/sneak.asm) gives the existing trellis grip the
first chance to consume a fresh vertical direction. A straight down
press on a platform above a trellis descends. Down with left or
right lets Ami sneak across it. Away from the rails, down on the
ground lowers Ami. Fire 2 or a fresh up takes priority when there
is room to stand. The PAL edge latch catches short diagonal taps
even on the fifth frame. Air steering and wall kicks keep their
usual speed.

## One-pixel steps

Sneaking advances one pixel per 40 Hz tick. The existing camera
and PAL interpolation already accept a one-pixel delta. Normal
movement and trellis centring use a single pixel to leave an odd
coordinate, then return to two-pixel steps. This preserves the
world clamps and avoids overshooting the trellis centre. The side
test checks the leading column as it crosses an 8-pixel boundary.
The walk cycle takes 16 ticks, the low gait 32. Both cover 32 pixels.
A blocked step or stop rests the paws.

## Headroom

The standing box covers 24 by 24 pixels. Its lower 16 pixels
remain occupied while crouched. All walkable rows are tile-aligned,
so two side probes suffice when low. Before restoring the upper
eight pixels, the engine tests the full width of the missing row
against solid cells. An obstructed cat stays low even with the
stick centred. A blocked jump edge is consumed, so holding fire
until the exit cannot cause a late jump. Walking off a ledge ends
the crouch. Rats, fish, puddles and the heart door still use the
same contact rules.

The planter at X=1472–1495 in street 3 retains the original solid
top at Y=720–727. Its recessed legs leave a passage at Y=728–743.
Only the six 8-by-8 squares under the top changed in L1COL. The
street 6 bin remains solid at every height. Both obstacles support
Ami on top.

## Rendering

[The low poses](../assets/source/ami_sneak.py) keep the native eye
and muzzle pixels, lower the ears and fold the legs. Each facing
has a resting pose and eight moving poses. Fire 1 selects a matching
low swat. The 36 frames fit the bottom 16 lines of the regular
32-by-24 canvas. Pose IDs 132–167 select AMISNEAK in the next Attic
bank. Both streamed banks share one 1,088-byte buffer including
the two boundary guards. The displayed pose determines the bank
after PAL interpolation. A repeated pose needs no DMA.

# Stage 3b - Climbing

[Eight trellises](../assets/source/street_layout.py) connect existing
walkable rows. The painter uses their world coordinates to draw cedar
rungs, leaves and flowers and to emit the X, top and bottom tables.
Each street has one 24-pixel-wide lane. The original two-bit terrain
map, both jump walls and all existing routes remain unchanged.

[The grip](../src/climb.asm) is a separate movement state. A fresh
vertical input can catch a trellis from a platform or in flight.
Ami's centre must be strictly inside the rails and her feet within
the vertical span. Up must have room above, down must have room
below. A diagonal approach or a simultaneous fire 2 press leaves
the established jump code in control. A held direction cannot
recapture a trellis as Ami passes it.

On entry, clear the jump, slide, landing and wall timers. Move at
most two pixels towards the centre and two along the rails on each
40 Hz tick. The usual 50 Hz interpolation handles both axes. With
no input Ami keeps her height. The held state bypasses the vertical
sweep through intermediate platforms but still runs fish collection,
patrols, swats, the camera and rendering. At either end, clamp odd
heights from mid-air grabs and run the zero-speed sweep to pick up
the actual surface. Moving sideways releases the grip. Fire 2 or a
fresh diagonal up on release uses the ordinary jump impulse.

[Climbing art](../assets/source/ami_climb.py) shows Ami from behind.
The eight steps include alternating paws, a weight shift and a curled
tail. Four pixels of vertical travel advance one pose. Climbing down
plays them in reverse and resting freezes the current pose. Fire 1
selects a matching swat. The 16 poses follow the original 32 in
AMIWALL and share the existing guarded DMA slot. The original 84
resident poses and the colour palette are unchanged.

# Stage 3a1 — Wall contact and rebound

Stage 3a used the ordinary airborne selector. One pixel of downward
travel plus gravity left the speed at two and the jump flag set,
so Ami held the tucked apex pose throughout a controlled slide.

[The new selector](../src/ami_motion.asm) tracks consecutive blocked
steps separately from the four-tick jump allowance. A fresh contact
has wallTime = 4. As soon as contact lapses, the grip ends, even if
an input can still trigger a rebound. Contact and compression lead
into a three-pose sliding cycle that reverses at the ends. During
the push the remaining kick ticks select three poses. The outgoing
direction determines the facing on the first frame, even when the
player presses jump on the first blocked step. Ordinary flight
resumes with seven forced horizontal steps left.

[The wall art](../assets/source/ami_wall.py) reuses the established
mask and palette at 32 by 24 pixels. Five contact and slide poses and
three rebound poses form one set. Mirroring and adding the claw
marks for fire 1 give four sets. The original 84 poses remain resident.

[The emitter](../src/ami_rrb.asm) selects the pose nearest the PAL
display instant before changing any image data. The WZ loader has
already unpacked AMIWALL in Attic RAM. A new wall pose takes one DMA
transfer into a [fixed slot](memory_map.md). Repeated frames reuse
the slot. Each of four 256-byte columns starts with a blank glyph
followed by three picture glyphs. Copying an extra 64 bytes includes
the following guard, so the bottom row stays transparent at every
vertical offset, including on the last pose in the file.

[Tests and hardware checklist](stage3a1.md)

# Stage 3a — Wall jumps

The [roadmap](roadmap.md) separates jumping from climbing. Stage 3a
lets Ami slow a descent and spring away from a wall. It adds no new
button or climbing state. [The test route](stage3a.md) is optional.

[street_layout.py](../assets/source/street_layout.py) defines two
rectangles for both the artwork and the solid map cells. Each has
a striped one-way landing. The bakery wall projects from the facade.
The second hangs from brackets at the end of street 2. Their lower
edges at Y=648 clear a full jump from the pavement by six pixels.

[checkSide](../src/collision.asm) restores the previous X on a solid
hit. [touchWall](../src/wall_jump.asm) then tests the blocked column
at feet minus 8 and 32 while airborne. The separation excludes the
24-pixel bins. A world limit, one-way awning or decorative facade
cannot grant a jump. The 256-byte metatile rows now map directly to
pages. The reader preserves X for the contact loop.

Holding towards the wall caps downward displacement at one pixel per
tick. Ascent is unchanged. Contact stays valid for four simulation
ticks (100 ms) after the last blocked step. A fresh up or fire 2 edge
can also trigger on the first blocked step. The ordinary jump impulse
of −11 gives 66 pixels of rise. For the next 14 moving ticks the
horizontal input points away from the wall, covering 28 pixels.
Control then returns to the player. The physical button history was
sampled before the override. Fire 1, the 50 Hz input latch, normal
40 Hz physics, camera and the 84 poses retain their previous roles.

The last outward direction blocks another kick on that side until
landing, reset or a kick from an opposing wall. This prevents climbing
a single column by repeatedly pressing jump. No map coordinates are
hard-coded in the motion routines.

# Stage 2j - Smaller disks and less work per frame

The [build](../tools/build.py) produces the original binary assets,
packs each SEQ separately and checks the round trip. The WZ format
comes from [WorldFight65 Stage 10a](https://github.com/Niederrheiner-KKB74/WorldFight65/tree/2407c7c4e731b833a19ee46be30897ecf854874a).
Its [encoder](../tools/lzpack.py) uses a 16 KiB window. The
[decoder](../src/unpack.asm) reads directly from the KERNAL channel
while BASIC is still active. The 16 KiB ring occupies the future
screen and scratch buffers. Overlapping matches copy forward, and
each completed page goes to its final Attic slot by DMA.

The PRG bounds each file independently of its header. The loader
requires EOI on the expected packed byte and checks the WZ signature,
raw size, extended counts, available history and final zero distance.
It rejects a run before writing beyond the output slot. Once all
files are loaded, the existing DMA pass checks the unpacked sums at
their gameplay destinations. The map cache still reads full FCM
tiles from Attic RAM. Gameplay does no decompression or disk I/O.

The title and first frame share the same starting viewport. Starting
play reuses its 984 tiles. A restart from another location still
blanks the screen and rebuilds the viewport. The clean page caches
both HUD spans by game state, street, hearts and fish count. The
mask updates on fine Y changes. The sky and town reuse GOTOX words
when their fine positions match. All 29 rows still get restored to
clear old actor cells, including the guard rows.

The rat compositor reads directly from the two resident poses.
The build derives their common visible band and checks that the
first eight rows are transparent. All fine offsets leave the first
tile row blank, so a rat needs twelve background tile transfers
instead of sixteen. Its collision box and foot position stay fixed.

[Stage 2j measurements](stage2j.md) separate KERNAL byte counts,
estimated Xemu launch times, CPU work in py65 and PAL raster spans.
The [memory map](memory_map.md) lists the buffer lifetimes.

The owner confirmed Stage 2j on a physical MEGA65 on 2026-12-19.
After one game the saved peak was 92 logical PAL lines. Future
rendering changes should recheck the first HUD line on hardware.
The sampler measures elapsed raster lines modulo 312 and records
neither the scene nor the fine scroll position at the peak.

# Stage 2i3 - Align the two physical rasters of each pixel row

The owner observed a black line across the top of the HUD during
vertical motion in Stage 2i2. Its space guard protects the font
addresses, but a fetch one line early still gives a blank row.

The timing model in [verify.py](../tools/verify.py) follows the
[VIC-IV Y counter reset](https://github.com/MEGA65/mega65-core/blob/6c7cae53a41e229df7ab3e75b0313debf3ebc6ee/src/vhdl/viciv.vhdl#L3642-L3679),
[vertical scaling](https://github.com/MEGA65/mega65-core/blob/6c7cae53a41e229df7ab3e75b0313debf3ebc6ee/src/vhdl/viciv.vhdl#L3497-L3527) and
[alternating raster buffers](https://github.com/MEGA65/mega65-core/blob/6c7cae53a41e229df7ab3e75b0313debf3ebc6ee/src/vhdl/viciv.vhdl#L3420-L3438).
It assumes the first fetch at TEXTYPOS minus one, with the result
visible two physical lines later. At scale 1, each source line lasts
two physical rasters. With the old origin of `88 - 2*f`, the first
pair at the top border sampled rows `f-1` and `f` when `f > 0`.
GOTOX subtracts `f`, exposing a solid guard line above the text.

[preparePage](../src/scroll.asm) now sets TEXTYPOS to `87 - 2*f`
with `f = viewY & 7`. The model gives `f, f` at the top and
`199+f, 199+f` at the bottom. [Initialisation](../src/main.asm)
clears both NORRDEL and DBLRR so the buffered renderer updates on
every physical raster. The border, camera, font and GOTOX rows stay
unchanged. [Xemu's V200 renderer](https://github.com/lgblgblgb/xemu/blob/e2a668f809b6e7ab12d689a82d773ff35a0ea002/targets/mega65/vic4.c#L1728-L1755)
copies the preceding line on odd rasters, so it cannot establish
the phase on a physical MEGA65. On 2026-12-19 the owner confirmed
[Stage 2i3](stage2i3.md) in Xemu and on a physical MEGA65. The
first line stays steady as the camera moves vertically.

# Stage 2i2 - Protect the upper edge of the HUD

[Stage 2i2](stage2i2.md) isolates the entire first text row from the
scrolling tile cache. With a negative GOTOX offset of f lines, the
[VIC-IV glyph address calculation](https://github.com/MEGA65/mega65-core/blob/6c7cae53a41e229df7ab3e75b0313debf3ebc6ee/src/vhdl/viciv.vhdl#L4458-L4493)
starts at `64 * glyph - 8 * f`. The top border normally hides the
first f lines. Even a single exposed line matters.

In Stage 2i1 the first glyph ($1600) represented a space. For f = 1..7
the prefix came from $15FF, the last slot of the street cache. In the
third street, map cell (143,31) occupies this slot. Its last eight bytes
are the lower edge of an awning. The HUD could therefore sample the
awning under every space while scrolling.

Now the [message generator](../assets/source/street2b.py) selects
$1601 for a space. $1600 and $1601 both contain solid background
pixels. All other characters retain their even glyph numbers. The
[renderer](../src/main.asm) sets bit zero to select the second row.
This keeps a space at $1601 and advances every other character to
its following background cell. The HUD and its entire prefix stay
inside $58000-$58F7F. No extra DMA or RAM is needed. The street
mask on row 1 and the camera timing are unchanged.

# Stage 2i1 - Fire 2 on press

[Stage 2i1](stage2i1.md) is the hardware-confirmed development baseline.
The owner confirmed that fire 2 now jumps on press.

Stage 2i1 changes the port 2 sample before the PAL
input latch. Stage 2i counted every $D419 reading below $40 as a
press. With a low resting signal, that left bit 5 set while idle.
Pressing cleared it and releasing it created the rising edge.

The title screen records one of two masks, $00 for a low reading and
$20 for a high one. Fire 2 must be released when fire 1 starts play.
The game compares each new mask with the saved mask using XOR. Only
a change away from idle sets bit 5. The existing edge detector fires
once per press and still saves taps across a display-only PAL frame.
Up and fire 1 keep their own bits. Win and loss restarts keep the
saved mask. Returning through BASIC to the title samples it again.

# Stage 2i - The full street

[Stage 2i](stage2i.md) introduced the full-size street.
The owner confirmed vertical tracking during long falls and reported
a separate issue with the fire 2 trigger on release.

Stage 2i keeps the 320 x 200 PAL view and changes the
world scale. Each of the eight streets is 512 pixels wide, or four
128-pixel sections. The twelve houses are 224 to 288 pixels wide.
Their three or four storeys are each 136 pixels high. Ami still uses
a 24 x 24 collision box and 32 x 24 RRB poses. Her jump rises 66 pixels.
The [layout](../assets/source/street_layout.py) gives each ascent ten
or twelve steps of at most 56 pixels. There are four routes, each used
twice. The other eight ledges lead back towards the pavement.

[Facades](../assets/source/facades.py) use aligned brick courses,
shutters and cornices. The [street painter](../assets/source/street2b.py)
draws the climbable surfaces from the same spans as the collision
map. Each 16 x 16 metatile holds four two-bit materials. At 256
metatiles per row the grid uses exactly one page per row. Feet,
patrols, swats and fish comparisons use both bytes of world height.

## Streaming the street

The [loader](../src/stage2_loader.asm) checks nine SEQ files on boot.
The 512 x 96 map uses 98,304 bytes of 16-bit tile IDs. Its two halves
meet on an Attic RAM bank boundary after row 47. The art occupies three
banks with 975, 975 and 974 tiles including 62 HUD and two fish tiles.
The HUD and fish stay resident in separate [chip RAM](memory_map.md)
slots. No disk reads are needed during play.

For map cell (c,r), the [cache](../src/tile_cache.asm) selects FCM
word `$1000 + (c mod 48) * 32 + (r mod 32)`. At most 41 columns and
25 rows are live, so no two cells in view share a slot. The first
map row under the HUD is floor(viewY/8) + 1. At the bottom the cache
needs only 24 rows, at the right edge only 40 columns. The opening
view fills 984 cells. On a diagonal step of one tile, a new row
costs 41 fetches and the new column adds 24 more. For a fine scroll
inside one cell the renderer reuses the same page. Duplicated
projection rows let one DMA copy cross the ring's horizontal seam.

## Camera and parallax

The camera travels from (0,0) to (3776,568). Long falls reach 32 pixels
per simulation tick. If the feet would reach screen line 195 or lower,
the camera catches up to put them on line 188, subject to the world
limit. Horizontal tracking and ordinary jumps retain the Stage 2h1 pace.

The sky stays fixed. The town samples x + floor(viewX/2) modulo 512
and y + floor(viewY/2) - 252. At pavement level this reproduces the
old 32-pixel vertical offset. The plain horizon fills space above the
spires. Screen row 25 now includes the rear plane. The foreground
GOTOX mask on row 1 lets tall houses scroll behind the fixed HUD
without hiding letters. The street moves at full speed on both axes.

# Stage 2h1 - Three depths in one RRB display (historical)

[Stage 2h1](stage2h1.md) is the hardware-confirmed development baseline.
Parallax uses the displayed camera position after PAL interpolation.
The physics, tracking window, rat patrols and collision
grid remain those of [Stage 2h](stage2h.md). An illustration of the
difference is a 16-pixel pan. The sun stays in place, the church spires
move eight pixels and the chimney moves sixteen. This applies on both
axes, including the return journey.

| Plane | Source pixel for screen (x,y) with camera (u,v) |
|---|---|
| Sky and stars | (x, y) |
| Distant town | ((x + floor(u/2)) mod 512, y + floor(v/2)) |
| Houses and ground | (x + u, y + v) |

## Drawing order

The [backdrop painter](../assets/source/backdrop.py) produces the
static sky and a repeating town. They meet in a band of sunset colour
with no detail, so the join can move by seven lines as the VIC scrolls.
They share a single rear span. Screen rows 2 through 6 use the sky.
Rows 7 through 24 use the town. The street covers row 25 wherever it
enters the display. This leaves enough words in each line for the
foreground and all four of Ami's strips.

The [foreground](../assets/source/street2b.py) leaves palette index
zero in the gaps around rooftops and between buildings. Fish and rats
are composited into that plane. The renderer writes its GOTOX token
after the rats have used the left guard cells, then draws Ami on top.
Each of the 31 HUD glyphs has a solid night-sky glyph immediately
after it. Row 1 reads back the missing lines of the HUD, then paints
opaque sky. This clears the old line buffer under moving aerials even
when the vertical offset is zero.

## Camera offsets and transfers

[Parallax code](../src/parallax.asm) places the text origin seven
logical pixels to the left of the visible screen. Each GOTOX can then
request X = 7 minus its plane's fine displacement. The street uses
the original vertical VIC offset f = v mod 8. For rear row r, the
desired source line is 8r - f plus the plane's vertical displacement.
Select the glyph at the next multiple of eight, reading back zero to
seven lines with the token. Adjacent A/B and B/C strips share B.

The six-file loader verifies L1BACK before it enters the game. The
five sky rows are copied once. Each town directory row holds 64
words plus its first 40 again, so even the last starting column has
41 consecutive words. When either coarse town coordinate changes,
18 DMA transfers of 82 bytes rebuild that part of the clean page.
Otherwise the renderer only adjusts its tokens. No additional disk
reads are needed during play. See [memory map](memory_map.md).

# Stage 2h - Terrain and balcony patrols

[Stage 2h](stage2h.md) adds terrain collision to the eight streets of Stage 2g. The camera, 40 Hz simulation, 50 Hz presentation,
jump arc and 84 poses are unchanged.

## One level plan, two maps

The [level plan](../assets/source/street_layout.py) defines each ledge,
puddle, bin and patrol. The [painter](../assets/source/street2b.py)
draws the street and emits the same logical FCM map format as before.
The fifth disk file, L1COL, supplies collision data. Image deduplication
and scrolling cannot change what supports Ami.

Each 16 x 16 metatile takes one byte. Its four 8 x 8 quadrants occupy
bits 0-1, 2-3, 4-5 and 6-7 in reading order. An entry at world (x,y)
is at byte offset (y div 16) * 160 + (x div 16). The 2560 x 264 map
takes 160 x 17 bytes. The unused bottom half of the last row is zero.

| Value | Material | Contact |
|---|---|---|
| 0 | Air | Free motion |
| 1 | Awning or balcony | Supports the centre of the paws on descent only |
| 2 | Solid pavement or bin | Blocks the leading side, head and full foot edge |
| 3 | Puddle | Supports the paws and costs one heart on contact unless protected |

## Movement and combat

The [collision routine](../src/collision.asm) checks the leading
column when Ami's two-pixel step enters a new tile. A blocked move
restores the previous X before the camera and walk cycle run. Four
samples cover each 24-pixel edge, including partial tiles. The vertical
sweep visits crossed 8-pixel boundaries in travel order. This prevents
fast falls from skipping narrow ledges. Zero velocity also rechecks
support, so walking off an edge starts a fall. The underside check
ignores one-way platforms. A solid ceiling stops the rise.

The [world update](../src/world.asm) uses the centre of the feet
for water and one-way surfaces. Bin sides and lids match the drawn
24 x 24 obstacle. There are 28 striped awnings, four balconies,
eight puddles and two bins. A bin begins at local X = 280 in streets
3 and 6. Its lid is at Y = 216 and the pavement at Y = 240.

All 16 patrols still advance off screen. In streets 1, 3, 5 and 7
the second rat turns at the edges of the balcony, keeping all 24
pixels supported. Its feet are at Y = 208, 200, 192 and 152 respectively.
The compositor and collision routine use the same height. A swat
or contact requires the two foot heights to be within 12 pixels.
Horizontal reach, recovery time and persistence are unchanged.
Patrol height remains a byte for this level. A taller map will need
a wider patrol Y and corresponding projection changes.

See the [memory map](memory_map.md) for the resident data and loader.

# Stage 2g - Camera tracking and world coordinates

[Stage 2g](stage2g.md) keeps the eight streets and timing from Stage 2f2 and changes how
the camera follows Ami and how positions are stored.

## World and screen

The [simulation](../src/world.asm) uses unsigned 16-bit pixel positions.
Ami's worldX is the left edge of her 24-pixel collision box and feet
is its lower edge. Her centre for platform tests and camera tracking
is worldX + 12. The 32-pixel RRB art starts four pixels to the left.
A signed vertical velocity updates the entire feet word, including on
the fall from 236 to 256 that lands on the pavement at 240.

The [level generator](../assets/source/street2b.py) emits absolute
platform bounds, fish, puddles and patrol limits in split low and
high byte tables. The street number is derived from worldX for the
HUD and to select nearby objects. The current level keeps all contact
zones inside their street. All 16 patrols run even when invisible.
A removed rat has X = $FFFF. A signed world distance is checked before
using a byte for contact or swat range.

[PAL interpolation](../src/pace.asm) blends the full player and camera
positions. Only the previous low bytes of the camera and feet are
needed because no step reaches 128 pixels. The [renderer](../src/scroll.asm)
selects the two possible visible streets from the viewport. It removes
the coarse camera position before calculating screen addresses. The
VIC-IV supplies the fine offset once, including for the [RRB](../src/ami_rrb.asm).
The left clamp applies after interpolation and the four-pixel art offset.
The fixed HUD still uses its two GOTOX spans.

## Tracking

The [camera](../src/camera.asm) uses the centre of Ami's collision box
for horizontal tracking. The inner area includes X = 112 and X = 192.
A stop or reversal cancels tracking. A short reversal stays inside
this area, so the background remains still. Crossing a threshold starts
tracking in that direction.

| Direction | Trigger | Centre during a sustained run |
|---|---|---|
| Right | X > 192 | X = 144 |
| Left | X < 112 | X = 176 |

The horizontal step is at most four pixels per simulation tick. It
falls to three within 16 pixels of the target and settles at Ami's
two-pixel stride speed. The vertical thresholds are the top of the
pose at Y = 64 and the paws at Y = 152. A descent at eight pixels per
tick or faster adds a lead. Vertical speed is capped at six pixels,
or ten if the paws reach Y = 176 at a fall speed of at least 14.
The camera clamps to 0..2240 horizontally and 0..64 vertically.
The larger 4096 x 768 bounds are exercised in a camera arithmetic
test only. The loaded map remains 2560 x 264.

See the [memory map](memory_map.md) for updated code and scratch ranges.

# Stage 2f2 - Slower play at the PAL display rate

[Stage 2f2](stage2f2.md) keeps the Stage 2f1 art and gameplay rules.
[pace.asm](../src/pace.asm) schedules four simulation ticks per five
PAL frames during play. The title, restart and X exit remain responsive
on every frame. The first play frame after a reset advances immediately.

## Game time and input

Ami moves two pixels per horizontal tick, giving 80 pixels per second
at 40 Hz. Gravity, collisions, patrols, attack, damage immunity, gait
and camera tracking all advance on these ticks. This keeps jump height,
range, rat encounters and platform routes consistent. The SID gate
still runs for six PAL frames.

Each frame samples port 2 and POTX. Rising edges accumulate until a
game tick consumes them. A direction tap that ended during the fifth
frame applies for one tick unless a newer direction is held. The
previous input sample tracks the real buttons, so held fire produces
only one edge. The main loop handles the keyboard before this scheduler.

## Display coordinates

The simulation owns camera, cameraY, rx and feet. For the first four
frames of each group the renderer starts from the new endpoint and
adds a fraction of the distance back to the previous endpoint. Frame
five draws the exact endpoint. All rounding is to the nearest pixel.

| PAL frame | Completed ticks | Display time in ticks | Horizontal travel at full speed |
|---|---:|---:|---:|
| 1 | 1 | 0.8 | 2 px |
| 2 | 2 | 1.6 | 3 px |
| 3 | 3 | 2.4 | 5 px |
| 4 | 4 | 3.2 | 6 px |
| 5 | 4 | 4.0 | 8 px |

The camera uses the same calculation on both axes. The map cache,
fine offsets and HUD use viewX and viewY. The RRB uses viewFeet and a
signed horizontal correction. Since streets are 160 steps wide, the
low two bits of a step still identify its direction across a seam.
The RRB selects the nearest pose in time, retaining the previous pose
on frames 3 and 4. Rat sprites remain on their discrete patrol steps.
A collision or pickup can therefore take effect just before the
interpolated position reaches its endpoint. The [memory map](memory_map.md)
lists the new state and code boundaries.

# Stage 2f1 - Ami's face and movement

[Stage 2f1](stage2f1.md) builds on hardware-confirmed Stage 2f. It
keeps the physics, collision box, camera, attack duration, X exit and
96 KiB street cache. L1MAP, L1GFX and ACTORS match the stable disk.
The PRG and AMIRRB must come from the same build.

## Pose selection

The [art generator](../assets/source/ami_rrb.py) draws a common face
with higher outer eye corners, a level lower rim and a catchlight in
each iris. It moves the face in whole pixels, bends each leg between
the body and its paw, and mirrors the completed 32 x 24 cells.

[ami_motion.asm](../src/ami_motion.asm) advances the gait only on a
grounded step after landing recovery. Each pose lasts two moving ticks.
A stride spans 16 ticks or 32 pixels. A stop resets the stride. The
first step after a turn uses the new orientation. A swat preserves the
current running or airborne pose. On the ground a stationary swat takes
priority over the landing frames while the attack is active.

The pose selector reads the signed vertical speed after gravity. A
flag set on takeoff and cleared on landing distinguishes a jump from
a walk off a ledge. Horizontal displacement selects the extended or
upright pose on each tick.

| Condition | Right-facing poses | Action |
|---|---|---|
| At rest | 0 | Stand |
| Moving on the ground | 1-8 | Alternate support, lift and reach |
| Grounded swat without a step | 9 | Extend one paw |
| Landing counter 4-3, then 2-1 | 10, 11 | Compress and recover |
| vy <= -8 | 12, 13 | Push off |
| vy from -7 to -2 | 14, 15 | Reach upward |
| vy from -1 to 2 during a jump | 16, 17 | Stretch or tuck at the apex |
| vy from 3 to 6, or 0 to 2 after walking off | 18, 19 | Unfold |
| vy from 7 to 11 | 20, 21 | Lower the front paws |
| vy >= 12 | 22 | Brace for a long drop |

Left-facing poses add 23. Airborne swats use 46-56 and 57-67.
Running swats use 68-75 and 76-83. A same-height jump spends 3, 6,
4, 4 and 5 ticks in the first five airborne phases, then two ticks
in each landing pose.

## RRB strip sharing

The 84 poses have 336 columns in total. The generator assigns one
index to each distinct 8 x 24 strip in first-use order. The PRG stores
four tables, each with one byte per pose. AMIRRB contains 214 strips,
each preceded by a transparent glyph, and one final transparent glyph.
The [emitter](../src/ami_rrb.asm) reads strip number n from the table
for column c at pose p. It emits `$0481 + 4*n + r` for row r from 0 to
3, carrying into the high byte at each step. Row 3 uses the following
guard. The Stage 2f GOTOX, clipping, page copy and HUD layout below
still apply. See the [memory map](memory_map.md).

# Stage 2f — RRB Ami and X to BASIC

[Stage 2f](stage2f.md) is the hardware-confirmed baseline.
It keeps the Stage 2e physics, collision
boxes, eight streets, joystick controls and tile cache. L1MAP and
L1GFX match the stable disk byte for byte. ACTORS now contains only
the two original rat poses. The rats still use CPU composition.

## Ami

The [art generator](../assets/source/ami_rrb.py) draws Ami at 32 × 24
using a common 17 × 15 face. The brown markings run from the eyes to
the nose. Short horizontal whiskers, a tan muzzle and a dark chin
separate the face from the chest. The face moves in whole pixels, so
the eyes and mouth keep the same shape at the top and bottom of a jump.
Palette slots 32-47 are dedicated to Ami. Index 0 is transparent.

AMIRRB stores 17 poses per direction, including six airborne attacks.
The generator mirrors the finished poses. Each of four 8-pixel-wide
columns starts with one blank glyph and contains three FCM glyphs in
vertical order. A final blank glyph ends the file. The loader checks
the actual chip copies, including the last 64-byte page fragment.

The [emitter](../src/ami_rrb.asm) writes a GOTOX and four FCM words
per row. For pose p, column c and output row r the word is
`$0481 + 16*p + 4*c + r`. The VIC-IV reads up to seven lines back
into the preceding glyph. The fourth row reads the end of the picture
and the following transparent guard. H320 uses CHRXSCL 120, RRB double
buffering and logical pixel coordinates. Both axes subtract only the
coarse camera position. The VIC-IV already applies fine scrolling.

The centre of the wider pose stays on the original collision box except
at the left stop, where the image clamps to zero. A page copy clears
Ami during damage blinks and before each new frame. The first street
row has room for both the masked HUD continuation and Ami at her highest
jump. Slots 82-86 draw Ami. Slot 87 returns to X=319 and slot 88 draws
one transparent cell. This closes the line through fine X=7 without
clearing the street to Ami's right or leaving stale border pixels.

## BASIC return

After disk I/O, [exit.asm](../src/exit.asm) saves the affected VIC-IV
registers and palette entries, CIA port A and its direction, and the two
scratch bytes. The main loop drains the keyboard queue each frame.
X or x silences the SID, waits for key release, restores the display
and input state, enables IRQs and returns through the original SYS
stack frame. The loader retains its own error return.

A fresh RUN reloads the four SEQ files and resets projection addresses,
cache counters, the RRB colour destination and input history. Fire
after a win or loss still restarts the round with the existing cache.
See the [memory map](memory_map.md) for all ranges.

# Stage 2e — dynamic FCM tile cache (historical)

[Stage 2e](stage2e.md) introduced the street cache.
It keeps the 2,560 × 264 street, controls, game
logic and all four SEQ payloads from [Stage 2d](stage2d.md). The change
is how the renderer turns map entries into visible tiles. The Stage 2d
disk serves as a byte-level reference for the artwork and map.

## From disk to the VIC-IV

The [loader](../src/stage2_loader.asm) stages all four files in Attic
RAM. It verifies the original L1GFX and L1MAP in place via a 256-byte
buffer. Only ACTORS and AMIAIR receive whole-file copies in chip RAM.
The game starts after all four checksums pass. No disk reads occur during
play or on restart.

The [cache](../src/tile_cache.asm) has 1,536 physical FCM slots in
chip RAM. Each slot contains an 8 × 8 tile at one byte per pixel.
The on-disk atlas is still deduplicated. In the cache, repeated uses of
the same logical tile at different positions can occupy different slots.
This trades chip RAM for predictable replacement and direct addressing.
The 96 KiB cache is larger than the current 46,272-byte atlas. Stage 2e
tests the transfer and replacement logic with the existing level.
The loader still limits each SEQ file to a single Attic bank.

## Keeping visible cells intact

The fixed HUD always covers world row zero. The 32 remaining tile rows
fit in each cached column, so a vertical camera movement needs no new
graphics. A view can span 41 columns. The cache holds 48, normally
three extra on the left and four on the right. At either end the spare
columns move to the other side. With zero-based world column x and
world row y from 1 to 32, the renderer uses

- `first = clamp(floor(cameraX / 8) - 3, 0, 272)`
- `slot = (x % 48) * 32 + y - 1`
- `FCM word = $1000 + slot`

Each of the 48 column tags records its absolute world column. On a
horizontal tile crossing the renderer checks the new window. It keeps
all matching columns. For each new column, DMAgic reads 32 logical map
words from Attic RAM. A matching slot ID keeps its existing pixels.
Otherwise one 64-byte transfer fetches the glyph from L1GFX. The new
column tag is published after all 32 cells have been processed. A normal
step replaces at most one column, outside both the old and new views.
A restart after a win or loss hides the playfield until the first frame
has been rebuilt. Valid tags survive the restart.

The [scroll code](../src/scroll.asm) copies physical words from a table
built once during startup. Each row repeats the same 48 slot numbers
twice. This lets one DMA span the wrap from slot column 47 to 0.
The HUD and baked fish overlays stay in dedicated tiles outside the ring.
Ami and the rats still composite onto the restored screen. See the
[memory map](memory_map.md) for all buffers.

# Stage 2d — vertical and diagonal scrolling (historical)

[Stage 2d](stage2d.md) extends
the eight streets of [Stage 2c](stage2c.md) upwards by 64 pixels.
The 320 × 200 viewport travels over a 2,560 × 264 map.
Each section has a fourth one-way awning at roof height. The
[generator](../assets/source/street2b.py) draws all four ledges from the
same geometry used for collisions. The original ground route, fish,
patrols, jump velocities and joystick inputs remain available.

## Camera

[The camera](../src/scroll.asm) keeps the horizontal tracking from
Stage 2c. Both axes update each tick. The vertical origin starts at 64
and can rise to 0. Ordinary jumps from street level keep the camera
still. As the top of Ami's pose passes y=64 the camera follows upwards.
On descent it follows her feet past y=152. For fall speeds above seven
pixels per tick it looks ahead by five times the excess speed. Vertical
travel is capped at six pixels per tick in either direction.

Ami's feet use world pixels with the pavement at y=240. A long jump
off the roof can take the sum of height and velocity past 255. The
falling path checks the carry before comparing the low byte to the
pavement. The uppermost jump places the top of the pose at y=14,
below the fixed HUD. Fish and actor positions use the same vertical
tile origin as the street. Three extra rows hold the ends of actor
blocks that extend past the lower edge.

## VIC-IV display and fixed HUD

The horizontal and vertical fine offsets are the low three bits of each
camera coordinate. In H320/V200 the character origin is
`(80 - 2*fx, 88 - 2*fy)` at $D04C/$D04E. The borders stay fixed.
$D07B = 25 allows the final partial row. The [screen](memory_map.md)
uses a 180-byte pitch, 86 fetched words per row and a three-cell left
margin. Both screen and clean copy contain 29 rows.

The first row contains a GOTOX followed by 40 HUD cells. It cancels
the horizontal shift and subtracts `fy` scanlines from the glyph fetch.
The top border hides the first `fy` lines of the row. This leaves the
first `8 - fy` lines of the text visible. Row 1 draws the street first,
then a second GOTOX and 40 cells with the glyph numbers incremented by
one. The same negative offset reaches back into the previous glyph.
The mask `(1 << fy) - 1` draws just the missing lines over the map.
All HUD glyphs use nonzero colours, including their dark background.

On a tile crossing in either direction one set of DMA copies refreshes
the clean page. At the right and lower limits the last column and row
are omitted to stay within the map. All 723 glyphs and the full map fit
in chip RAM. The larger scrolling world and dynamic tile cache remain
separate milestones.

# Stage 2c — horizontal scrolling (historical)

[Stage 2c](stage2c.md) introduced horizontal scrolling. It keeps the
eight sections and all four data files from Stage 2b in a continuous
2,560 × 200 playfield. The camera moves horizontally only.

## Position and camera

Ami's left edge in world pixels is `320 * room + 2 * rx`. Crossing a
section wraps the local coordinate in 0–159 and updates the HUD counter.
It preserves jump velocity, attack and damage timers. Each of the eight
fish has a collected flag. Each rat has its own position and direction.
Living rats patrol even off screen. Patrol limits keep contact and swat
range within a single section. Restart resets all sections together.

[The camera](../src/scroll.asm) targets `clamp(worldX - 148, 0, 2240)`,
centering the 24-pixel pose. Each tick it moves two pixels toward the
target, slowing to one pixel when the remaining distance is four pixels
or less. The street stops at either end while Ami continues to move.

## Display

The H320 playfield shows 40 columns plus one for fine scrolling. Each
[screen row](memory_map.md) contains three hidden cells on the left,
41 fetched cells and four hidden cells on the right. The VIC-IV uses
$D058 = 96, $D05E = 41 and $D05A = 120. With `fine = camera & 7`,
$D04C is `80 - 2 * fine` and $D05C stays at 80. The first cell of row
zero is a GOTOX to `fine` in logical pixels, followed by 40 HUD glyphs.
$D051 bit 7 stays clear. This offsets the playfield shift for that row.

When the camera enters a new tile column, 24 DMA copies refresh the clean
playfield from bank 5. Each row uses 82 bytes, reduced to 80 at the last
possible column to avoid reading past the map. One 2,400-byte DMA restores
the screen each frame. Rendering projects fish and rats in both visible
sections using signed offsets and rejects offscreen objects before reducing
coordinates to a byte. Hidden cells let partial 4 × 4 actor blocks span
the visible edges. Four rat buffers indexed by patrol number modulo four
keep adjacent sections independent. Ami is composited last. The existing
vertical clipping protects the HUD above the highest awnings.

# Stage 2b · 16-bit FCM street (historical)

[Stage 2b](stage2b.md) established the 16-bit map used by Stage 2c.

One 320 × 25 tile map represents 2,560 × 200 pixels. L1MAP stores a
little-endian VIC-IV character number per cell, with 640 bytes per row.
The character number is its physical address divided by 64. Static
characters begin at $1000 in bank 4. The 48 temporary actor tiles retain
their Stage 2a numbers $01D0–$01FF. See the [memory map](memory_map.md).

On each transition, 25 DMA row copies gather the 40 visible columns into
a 2,000-byte bank-0 buffer. One DMA restores the clean screen per frame.
The HUD uses the reserved font at the start of the atlas. Each fish has
two location-specific words, so removing it restores the exact backdrop.
The rats and Ami copy the pixels behind each 4 × 4 block from the current
screen by DMA before stamping the pose. This preserves earlier actors
under transparent pixels. A jump from the highest awning clips at row 8
without changing physics or writing over the HUD.

The [asset generator](../assets/source/street2b.py) builds the atlas,
map and collision tables from the same geometry, using the existing
32-colour palette and glyphs. The four original platform routes lead to
four new ones. The renderer still advances one view at a time. Pixel
scrolling, a tracking camera, streamed cache slots and the proposed
4,096 × 768 level are future work. [Verification](stage2b.md).

# Stage 2a · disk and memory foundation

Stage 2a established the hardware-confirmed loader used by Stage 2b.
The first scrolling milestone changes storage only. The four Stage 1b
screens and 24×24 poses provide a known reference for the [startup
loader](stage2a.md). It stages the graphics in Attic RAM, then transfers
them to their established bank-0 addresses. There is no disk I/O in the
game loop. The loader is deliberately disposable. A later level-change
loader must run outside the active display buffers.

The Stage 2a plan called for a larger, 16-bit map before adding scrolling. The draft target is a 4096×768
world with 128×128 sections and a 320×200 viewport. Reserve the DOS and
colour windows listed in the [memory map](memory_map.md) before assigning
cache slots. The proposed 96 KiB cache is still a design target.

# Stage 1b · stable jump animations

See [Stage 1b](stage1b.md). The build adds 12 frames and replaces the original jump pair in build/gen. Stage 2a retains these animations.

# Stage 1a · original design

The active game is Ami – Heimweg. It uses 320×200 VIC-IV FCM, a 40×25 character map, 207 static tiles and three software actors composited into 4×4 tile blocks. Each pose occupies 24×24 pixels. Four fixed screens advance to the right. Three hearts, one-way platforms, fish, puddles, two patrolling rats per screen and SID effects are implemented. Port 2 uses $DC00 and $D419. Reset exits.

The following Stage 0 proposal is historical. Future features are undecided.

# Catwalk65 – technical design

Status: Stage 0. Decisions are marked with the stage in which they were made.

## 1. Game
- Genre: side-scrolling jump and run, one player, joystick in port 2 (to be confirmed in Stage 1).
- Style: cute and colourful (owner decision, Stage 0).
- Hero: Ami, a white Ragdoll cat with a light brown mask, chocolate ears, blue eyes and a big fluffy tail,
  modelled on the owner's cat (owner decision, Stage 0).
- Ideas the owner liked (not yet decided in detail): wall jumps and climbing; safe landings, water as the
  danger; sneaking; nine lives; treats and wool balls; naps as checkpoints; worlds: the flat, garden,
  rooftops at night, back yard.

## 2. Platform
- MEGA65, 40.5 MHz, H320/V200 PAL, BASIC's SYS memory map, return to BASIC on exit.
- Toolchain and build as in WorldFight65 (see `CLAUDE.md`).

## 3. Graphics
### 3.1 Ami (Stage 0)
- 32Ã—21 pixels, drawn by `assets/source/ami.py`, 12 colours + transparent.
- Shown as two 16-colour VIC-IV sprites side by side: `$D06B` (16-colour) and `$D057` (8 bytes per row,
  16 pixels) for both; the right half at X+16. Left pixel in the high nibble, nibble 0 transparent.
- Poses: stand, walk1–4 (diagonal leg pairs, body bobs on the passing frames), jump. Facing left is stored
  mirrored (no hardware flip for sprites). 24 blocks Ã— 192 bytes (3Ã—64, so sprite pointers fit).
- Open for the hardware test (Stage 1): whether the upper nibble of `$D027+n` selects the palette bank
  (Ami's colours in entries 16–31) or the sprites always use entries 0–15.

### 3.2 Levels (planned)
- Scrolling tile map; FCM or NCM tiles, possibly a parallax layer for the rooftops.
- Enemies and collectibles as sprites or RRB objects (only 8 hardware sprites; Ami uses 2).

## 4. Roadmap
| Stage | Content |
|---|---|
| 0 | repository, rules, build pipeline, D81 test |
| 1 | Ami on screen: sprites, palette, joystick walking and jumping on a flat floor (palette bank test) |
| 2 | first tiles and a scrolling test level (the flat), collisions with platforms |
| 3+ | enemies, collectibles, lives, HUD, sound, further worlds |
