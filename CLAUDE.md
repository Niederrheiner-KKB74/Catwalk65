# Stage 8h · Catwalk65 1.1 RC1, awaiting hardware

The last hardware reference is Stage 8g at 85 logical PAL lines.
Keep every approved release intact. Test writable copies of CW65-8H.D81.
Do not package personal profiles or infer approval from emulator results.

Build with `python3 tools/build.py` and run `python3 tools/check_stage8h.py`.
Use `--full` for the older suites and loader fault injection. The RC check
compares all 17 title variants and eight room scenes to the approved 8g
disk. Keep all six overlays with the PRG and symbols during testing.
Only repack a changed candidate before hardware approval. See
releases/stage8h/README.md and docs/stage8h.md for the player ZIP, profile
transfer, build checks and MEGA65 test.

# Stage 8g · Three game modes, hardware approved

Both new modes passed on the MEGA65. The 20-second street test in
classic mode measured 85 logical PAL lines, up from 84 in Stage 8f.
Use 85 as the new hardware reference. Keep releases through stage8g
intact. See docs/stage8g.md for controls and profile migration.

Run `python3 tools/build.py` and `python3 tools/check_stage8g.py`.
Add `--full` for the older regression and loader tests. Keep all six
overlay binaries with the PRG and symbols during tests. Changes to
the title, profile and results share two regions of RAM. Consult
docs/memory_map.md before editing. The full outgoing 72 bytes must
survive failed save verification. Never publish personal disk images.

# Stage 8f · Records on drive 8, hardware approved

The 20-second street test on the MEGA65 measured 84 logical PAL lines,
unchanged from Stage 8e. Keep releases through stage8f intact.
Use `python3 tools/build.py` and
`python3 tools/check_stage8f.py` or add `--full`. See docs/stage8f.md,
docs/design.md and docs/memory_map.md. Test with writable copies of
the D81. Never package personal CW65-A or CW65-B files.

Keep book.bin, progress.bin, recordio.bin and results.bin with their
matching PRG and symbols during tests. The loader still has 42 CORE
entries. The last part of BREEZE carries the three new overlays and
maps. MOTES, LIGHTS and POLLEN carry the extra atlas. In the audio
comparison build, disk updates and the records shortcut are disabled.

# Stage 8e · Results and medals, hardware approved

The 20-second street test on the MEGA65 measured 84 logical PAL lines.
Keep the released archives through releases/stage8e intact. See docs/stage8e.md.

Use `python3 tools/build.py` and `python3 tools/check_stage8e.py`. Add
`--full` for the previous regression suite, score checks and loader faults.
The normal build now assembles twice. Keep results.bin with its matching
PRG and symbols during testing. The ALBUM code is already on the disk
inside CORE. Use verify_results.py for award cutoffs and verify_perfect.py
for a continuous 110-item playthrough.

Read docs/memory_map.md before allocating memory. During the result
screen chapterFrames is $FF. The overlay executes in the actor workspace.
A new actor render can replace the overlay immediately on dismissal.
Only the four run bytes at $BE33 through $BE36 carry across chapters.
The loader has room for 42 CORE entries and all 42 are now in use.

# Stage 8d stable · Animated backgrounds

Stage 8d is hardware-approved. The 20-second street test on the MEGA65
measured 81 logical PAL lines, up from 76 in Stage 8c. Use 81 as the
reference for the next test. Preserve releases/stage8d and older
archives. See docs/stage8d.md for the test route.

Build with `python3 tools/build.py` and check with
`python3 tools/check_stage8d.py`. Add `--full` for the regression suite,
score checks and loader faults. The package check targets Stage 8d.
Read docs/memory_map.md before adding any code, glyphs or CORE members.
The garden has no spare cells in the conservative bound. Keep potDrop
separate from sceneDelay. The 90 directory slots are replaced at chapter
entry, while the rest of the DENS tables stay resident.

# Stage 8c stable · Toffi on the street

Stage 8c is hardware-approved. The 20-second street test on the MEGA65
measured 76 logical PAL lines, down from 81 in 8b. Use 76 as the reference
for the next hardware test. Keep releases/stage8c and earlier archives
intact.

Read docs/stage8c.md. Build with `python3 tools/build.py` and run
`python3 tools/check_stage8c.py`. Add `--full` for score saturation,
regressions and loader faults. `tools/probe_stage8a.py` now tests the
real poses on the normal build. The separate AUDIO_TEST_KEYS profile
has only 23 bytes free before $7300.

Keep the greeting responsive on all five PAL phases. Toffi and the
wall-jump demonstrations share the guide slot. Clock bytes $B672 and
$B673 are part of the spawn reset. CW6 mutable data uses the space after
savedAudio during play. See docs/memory_map.md before changing that page.

# Stage 8b stable · 81 PAL lines on hardware

Stage 8b is hardware-approved. The 20-second street test on the MEGA65
measured 81 logical PAL lines, up from 78 in 8a. Use 81 as the reference
for the next hardware test. Keep releases/stage8b and earlier archives intact.
Read docs/stage8b.md for controls and measurements. Build with
`python3 tools/build.py` and check with `python3 tools/check_stage8b.py`.
Add `--full` for the regression and loader tests. The older check_stage7
package check targets the archived RC2 binary.

Keep washTicks on the 40 Hz simulation clock. Cancel on every 50 Hz input
sample before capturing fromPose. The 12 new IDs occupy WALL slots 48–59.
The normal build has 173 bytes of resident space and 72 bytes of post-load
state free. Verify the separate AUDIO_TEST_KEYS and POSE_PROBE builds if
changing table positions or adding guide frames.

# Stage 8a stable · 78 PAL lines on hardware

The normal build still matches the published 1.0 PRG and disk. Keep both
release archives intact. See docs/stage8a.md for raster readings, routes
and the hardware check. After python3 tools/build.py, run
python3 tools/probe_stage8a.py from the root for the temporary pose build.
POSE_PROBE is a test fixture. Never ship it as the player disk.
Run python3 ../tools/verify.py --quick --perf-full from build/ to compare
all worlds. Keep postLoadFree above any newly allocated state. Initialise
new bytes after the loader. Do not assign new IDs in the low pose bank.

# Catwalk65 1.0

The final distribution in releases/v1.0 contains the hardware-approved
Stage 7a disk unchanged, including its RC2 label and loader message.
Run `python3 -I tools/package_v1.py` from the root to verify the disk,
manual, quick start, player ZIP and both manifests without rebuilding.
Treat releases/v1.0 and releases/stage7a as archives. For a new release,
use a new directory and keep the original version and stable tags intact.

# Stage 7a stable · 1.0 RC2

Stage 7a is the hardware-confirmed baseline.
Keep the garden warning upright and within two pixels of centre. See
docs/stage7a.md for the test route.
Use the normal build and python3 tools/check_stage7.py from the root.
The --full option includes the loader regression suite. AUDIO_TEST_KEYS
is only for internal sound tests. See docs/stage7.md for both profiles.
Keep the candidate separate from a final version tag.

# Stage 6h stable

Stage 6h is the hardware-confirmed baseline. See docs/stage6h.md
for the four-level test, comparisons and checks to run from build/.
Stage 6h keeps CORE and LEVEL1 byte-identical to 6g. The resident
program has 276 bytes left. Keep the SID envelope tables on their
checked page when changing the module order.

# Stage 6g stable

All five default songs use CW6. Keep the approved second version of
Sommerwind in MUSIC34 at $8198000. Only B in worlds 2 and 3 can select
row playback. Run verify_audio.py, verify_storage.py, verify_sound_events.py
and verify_exit.py from build/. See docs/stage6g.md. Stage 6g is now
the hardware-confirmed baseline.

# Stage 6f stable

The four approved CW6 performances cover song IDs 0 through 3.
Stage 6f retained Noch ein Zaun for the gardens.
B selects the 6e score in worlds 2 and 3, then the original mix of
that score, then the new CW6 song. Preserve the two comparison digests.
Run the storage, audio, sound event and exit checks from build/.
See docs/stage6f.md. Stage 6f is the hardware-confirmed baseline.

# Stage 6e PAL test

Use the approved WALD65 performance for the forest. The zero stride
in song 1 selects src/cw6.asm. Keep the two effects SIDs and DMA
channels independent. Preserve the existing music in all other scenes
until separate approval. See docs/stage6e.md for checks. Run the
register, sound event and exit tests before auditioning on hardware.
Stage 6c remains the last confirmed full game.

# Stage 6d1 PAL test

The street mix omits the final sawtooth run. Preserve the 6c
comparison via B. Decode the optional fill before writing either
SID control register. Run verify_audio.py and check --street-music
and --street-original through the wrap. See docs/stage6d1.md.

# Stage 6d comparison

Stage 6c remains the hardware baseline. Keep the 17-byte courtyard
and 20-byte street rows. Both players strip the restart flags from
byte 2 in src/sid_mix.asm. B selects the earlier mix of the current
scene. Preserve both the 6b1 courtyard and 6c street reference digests.
Run the 6c checks, including the three passes per comparison in
verify_audio.py. Compare --street-music and --street-original on
separate Xemu runs and test the courtyard routes as well.
See docs/stage6d.md and releases/stage6d.

# Stage 6c stable

Stage 6c is the hardware baseline. The courtyard player masks the
flags in byte 2 before writing pulse width. Keep the 17-byte stride
and the 6b1 reference available for B. Run verify_audio.py,
verify_sound_events.py and verify_exit.py from build/ and the 6b1
graphics checks. Compare --yard-music with --yard-original in Xemu.
Check both --retry and --home for portraits. See docs/stage6c.md.

# Stage 6b1 stable

Stage 6b1 is the hardware baseline. Keep GUIDE_IMAGE available
for the warning in world 2. Only one automatic pot can be visible
there. The street uses the same motion and its own strip buffer.
Run the 6b checks plus verify_fruit.py, verify_storage.py and the
Xemu routes --yard-pot, --yard-rail, --shake, --pot and --miss.
See docs/stage6b1.md and releases/stage6b1.

# Stage 6b stable

Stage 6b is the hardware baseline. The new postcard renderer
temporarily borrows the start of AMIRRB. Restore it before normal
play, title and BASIC. Keep the 84 resident poses reproducible from
Attic RAM, with the extra zero guard after the fourth strip.

Run the Stage 6a checks plus verify_chapters.py and verify.py with
--quick --cards. In Xemu check --forest-end, --yard-end, --finish,
--score-finish, --chapter-skip, --retry, --exit-retry and --exit-loss.
See docs/stage6b.md and releases/stage6b.

# Stage 6a stable

Stage 6a is the hardware baseline. The title uses spare HOME
tiles and the gaps before the path tables in RAIL, CRADLE and FERRY.
Keep the POND and CRADLE map offsets identical. The room replaces the
title on the first intro frame. Leave ACTORS unchanged for CWLV v7.

Run the Stage 5h checks plus verify.py --quick --home and
verify_lives.py from build/. Test --loss, --loss-title and --restart.
Use Xemu for the default title, --chapters, --help-page, --help-key, --tips,
--choose, --intro, --skip, --watch, --menu and --home. Check that
the screen and controls return after M or the ending. See
docs/stage6a.md and releases/stage6a.

# Stage 5h stable

Stage 5h is the hardware baseline. Keep the loader's save, install
and restore descriptors outside $3000-$39FF. The borrowed game code
must be back before initCache or a return to BASIC, even on errors.
Only the on-disk loader image may overlap terrain. Append new resident
modules before the stage2_loader import to preserve the SID table pages.

After changes to the layout run verify_loader.py, verify_storage.py,
verify_memory.py and verify.py from build/. Compare verify_4f.py and
verify_wall_timing.py against a separate Stage 4f build. Repeat the
Stage 5g routes plus --bakery, --alley, --slide, --wall, --exit-play
and --rerun. See docs/stage5h.md and releases/stage5h.

# Stage 5g stable

Stage 5g is the hardware baseline. The forest shares YARDA with the
courtyard. Keep their tile ranges disjoint and run verify_storage.py,
verify_fruit.py and verify_4f.py after changes to either atlas. The
garden uses 1,800 rows of 17 bytes at $8198000. Preserve the street
data below that address. Check the program size before adding code.
Only four bytes remain before the boot area.

Run the Stage 5f1 checks plus --garden-music, --garden-swing,
--garden-cord, --garden-clear and --home. Record --garden-music
alone. See docs/stage5g.md and releases/stage5g.

# Stage 5f1 stable

Stage 5f1 is the hardware baseline. The forest uses 1,800 PAL frames
of 16 bytes each. The two pad gates stay open across the wrap. Preserve
the $8187100 courtyard and $818CF00 animal offsets and the right pad's
two-unit frequency offset. The instrument profiles and register maps
have assembly-time page checks. Run the Stage 5f checks below with
the 5f1 disk and banner. See docs/stage5f1.md and releases/stage5f1.

# Stage 5f hardware test

Stage 5e is the hardware baseline. The forest uses 1,800 PAL frames of
14 bytes each. The last byte controls the cutoff. Keep the courtyard
at $8187100 and the animal calls at $818CF00. Run the Stage 5e checks
plus --forest, --forest-music, --forest-end, --lily and --forest-web.
Record --forest-music alone. See docs/stage5f.md and releases/stage5f.

# Stage 5e stable

Stage 5e is the hardware baseline. The street uses the first 32,000
bytes of MUSIC34. Keep the garden at $8198000. Each street row uses
the 17 courtyard registers and three kick registers at 50 Hz.
Run the Stage 5d checks plus --duck-crow and --street-music. Use a
separate Xemu instance for the recording. See docs/stage5e.md and
releases/stage5e.

# Stage 5d stable

Stage 5d is the hardware baseline. The courtyard uses 1,400 PAL
frames of 17 bytes in MUSIC12. Preserve the animal bank at $818CF00.
The remaining four scores still use 24-byte rows every other frame.
Run the Stage 5c checks below plus Xemu --yard-music, --yard-rail
and --yard-end. Record --yard-music alone when exporting audio.
See docs/stage5d.md and releases/stage5d.

# Stage 5c stable

Stage 5c is the hardware baseline. Build with tools/build.py.
The release images are in releases/stage5c. See docs/stage5c.md and
docs/memory_map.md. Build the cue tables before packing DENS.
After decompression, the game reuses part of the WZ history for
per-level arrays. Keep those arrays clear of the BASIC snapshot.

Run verify_audio.py, verify_sound_events.py, verify_fruit.py,
verify_memory.py, verify_storage.py, verify_trails.py and verify_exit.py
from build/. Include --animals, --calls, --effects, --quiet, --alarm,
--chestnut, --chestnut-hit and --chestnut-ledge in the Xemu checks.
Use --audio with an isolated disk driver. Leave the system mixer alone.

# Stage 5b stable

Stage 5b is the hardware baseline. Build with tools/build.py. The new
disk and PRG are in releases/stage5b. See docs/stage5b.md and the first
section of docs/memory_map.md. The six-byte loader table uses 252 of
255 indexable bytes. CORE ends with AUDIO, MUSIC12 and MUSIC34.
Keep the five LEVEL1 members together. Check the program and loader
bounds before extending either part.

From build/ run verify_audio.py, verify_sound_events.py, verify_exit.py
and verify_storage.py. Include Xemu --effects and --calls in the PAL
checks. Capture through SDL's isolated disk driver. Leave system audio
settings unchanged.

# Stage 5a stable

Stage 5a is the hardware baseline. See docs/stage5a.md and the first
section of docs/memory_map.md. Build with tools/build.py. The new AUDIO
member is last in CORE. Keep all five LEVEL1 members in their previous
order. Use the same PRG and disk from releases/stage5a.

Run verify_audio.py, verify_exit.py and verify_storage.py from build/.
Use verify_4f.py and verify_wall_timing.py with a separate 4f build.
For Xemu test --calls, --audio --intro, --audio --exit-play and
--audio --rerun. Audio tests use an isolated SDL file output. Keep
the user's mixer and system audio settings untouched.

# Stage 4f stable

Stage 4f is the hardware baseline. See docs/stage4f.md and the first
section of docs/memory_map.md. Build with tools/build.py. The release
disk uses CWLV v7 with 34 CORE members, five LEVEL1 members, and a
431-byte header. Keep the 16-slot gameplay record layout for now.
All four worlds have 512 tile columns. Terrain takes four pages at
$6A00 and the trusted loader runs at $7300 before the game starts.

Run verify_memory.py, verify_storage.py, verify_loader.py, verify_collision.py,
verify_climb.py, verify_trails.py, verify_route.py and verify_pickups.py
from build/. Compare to the separate 4e6 build using verify_4f.py as
described in docs/stage4f.md. Check Toffi on both street climbs and
test X followed by RUN with the same disk.

# Stage 4e6 stable

Stage 4e6 is the hardware baseline. See docs/stage4e6.md and the first
section of docs/memory_map.md. Both 4e6 disk images must match. Every
world has 4,096 playable pixels, a basket near the midpoint, two rides
and two independently released bridges. The street uses one collision
bank. Its second legacy bank is outside the playable area. Check the
upper map banks on the other three routes and restore the street art
when reusing the pickup cells. Keep the loader below $7A00.

From build/ run verify_trails.py, verify_route.py, verify_pickups.py,
verify_trail_actions.py, verify_fruit.py, verify_floats.py, verify_swing.py,
verify_storage.py, verify_loader.py and verify.py --quick --cradle.
In Xemu check --chestnut, --chestnut-hit, --yard-return, --garden-rail,
--cradle, --forest-end, --yard-end, --nap, --finish and --home.

# Stage 4e5 stable

Stage 4e5 is confirmed on a physical MEGA65. See docs/stage4e5.md and the
first section of docs/memory_map.md. Keep the two 4e5 disk images identical.
Run verify_trails.py, verify_route.py, verify_pickups.py, verify_floats.py,
verify_swing.py, verify_facades.py, verify_storage.py and verify.py --quick
--cradle in build/. Check Xemu --forest-end, --yard-end, --nap, --finish
and --home. Read fromAmi before the ride and prevX after it. The street
basket is independent of the collision bank switch. The three shorter
worlds use a shared sky row above the 384-column map. The loader still
has just seven bytes before the WZ history buffer.

# Stage 4e4 stable

Stage 4e4 is confirmed on a physical MEGA65. The owner reported jerky movement when riding and optional detours with little payoff. See docs/stage4e4.md and
docs/memory_map.md. Keep the two disks in releases/stage4e4 identical.
Test verify_floats.py, verify_swing.py, verify_route.py, verify_pickups.py,
verify_trails.py, verify_storage.py and verify.py --quick --home from
build/. Check Xemu --watch, --lily, --yard-rail, --cradle, --market and
--home. The street uses two independent collision banks. Changes to the
eastern platforms require rebuilding both CORE and LEVEL1. The loader
has only seven bytes left before the WZ ring.

# Stage 4e3 stable

See docs/stage4e3.md and docs/memory_map.md. Stage 4e3 is confirmed on a physical MEGA65.
Run verify_swing.py, verify_hunters.py, verify_fruit.py, verify_hideouts.py,
verify_trail_actions.py and verify_trails.py in build/ after changing the
trails. Check Xemu --garden-swing, --garden-den and --home. Keep both
disk names byte-identical. The 64 seat positions and the drawn poses
come from swing.pack. The old static rat frames now hold runtime data.

# Stage 4e2 stable

See docs/stage4e2.md and docs/memory_map.md. Stage 4e2 was confirmed
on a physical MEGA65 with a known fish background issue in the orangery. CORE now includes
DENS and EXTRAS. The 29 loader descriptors leave just three bytes in
the overlay. Run verify_trail_actions.py, verify_hideouts.py and
verify_trails.py from build/ after editing a trail. Check the bridge
in all three outdoor worlds, including its clip at Y=512. Keep both
disk filenames in releases/stage4e2 byte-identical.

# Stage 4e1 stable

Stage 4e1 is confirmed on a physical MEGA65. See docs/stage4e1.md.
Keep lookDown in followY after the enemy update. The camera must never
stop simulation. Run verify_dodge.py, verify_mobility.py, verify_enemies.py,
verify_route.py and verify_trails.py in build/. Check Xemu --roof-dodge,
--roof-safe, --eis, --eis-return and --scan. Keep the two 4e1 disk names
byte-identical and include them in SHA256SUMS.

# Stage 4e stable

Stage 4e is confirmed on a physical MEGA65. See docs/stage4e.md.
Use worldId for story order and keep the CWLV v6 street ID and filename.
Preserve the 27 pairs of six-byte loader records in the same order.
The boot overlay has 10 bytes free, the resident game has 869.
Run verify_trails.py, verify_storage.py, verify_loader.py, verify_exit.py
and verify.py --quick --home from build/. Test Xemu --forest-end,
--yard-end, --finish, --home and --rerun alongside the street checks.

# Stage 4d15 stable

Stage 4d15 is confirmed on a physical MEGA65. See docs/stage4d15.md.
Keep the resident program below $6700. The PRG tail following loaderImage
may cross that boundary because it executes at $7000 only during loading.
Preserve the backup at $8300800 and the WZ ring at $7900-$B8FF. Test
verify_loader.py, verify_exit.py and Xemu --rerun after loader changes.
Use verify.py --quick --residents for the windows and the legacy Xemu
--van route for the tea stall. Keep the four stand tops walkable.

# Stage 4d14 stable

Stage 4d14 is confirmed on a physical MEGA65. See docs/stage4d14.md. Keep the
21 guide poses followed by 224 five-byte records in the same DMA bank.
Do not place any more code at $6700 or above. Test --toffi, --guide
and --perches separately with verify.py. Run verify_camera.py,
verify_route.py, verify_mobility.py and verify_lives.py from build/.
In PAL Xemu check --alley, --hatch, --roof, --garden and --trellis-top.

# Stage 4d13 stable

Stage 4d13 is confirmed on a physical MEGA65. See docs/stage4d13.md for the
joint Toffi and crow test. Preserve the final 64-byte guard after the
44 Ami poses in AMISNEAK. Toffi starts at offset $B040 in that stream.
Run verify.py with --toffi and --perches separately, verify_enemies.py
and the complete route and pickup tests. In PAL Xemu check --bakery,
--eis and --duck-crow. Keep the two reference photos outside the repo.

# Stage 4d12 stable

Stage 4d12 is confirmed on a physical MEGA65. See docs/stage4d12.md. Keep the
base art, room atlas and three alternate pickup poses together in
CWLV v6 LOOT. Preserve the 144-cell stride of the street poses and
the last eight cells of the room atlas for the golden fish. Run
verify.py --loot, --cellar and --perches separately from build/.
Keep the crow's home height independent of its moving Y page.
Run verify_enemies.py and the complete route and pickup tests.

# Stage 4d11 stable

Stage 4d11 is confirmed on a physical MEGA65. See docs/stage4d11.md. Keep the
first 24 scene slots for pots. Keep the carton and lid frame numbers
in sync with src/street_play.asm. Poses 31 to 65 use 384 bytes each.
Their unused tails now hold scene tiles. The cellar temporarily owns
the start of the street atlas. Always invalidate the cache on return.
Use the matching CWLV v5 disk. Run verify_street_play.py,
verify_mousehole.py and verify.py with --cellar and --props separately
from build/ as well as the existing route and memory tests.

# Stage 4d10 stable

Stage 4d10 is confirmed on a physical MEGA65. See docs/stage4d10.md and
docs/memory_map.md. The program has 3,668 free bytes below $6700.
Keep the CWLV v4 header outside the $7000-$AFFF WZ ring. Expand
patrols only after the last stream. The strip directory uses relative
IDs. The screen ends immediately before the patrol arrays. Check
verify_memory.py against the 4d9 release for this memory-only change.

# Stage 4d9 earlier test

Stage 4d7 remains the hardware baseline. See docs/stage4d9.md and
releases/stage4d9/README.md. The two districts are now a single CWLV v3
street loaded at startup. Keep the 41-column cache and 72 temporary
cells in sync. The first 24 scene entries are swattable pots. Before
adding another mechanic, allow for the 33 bytes left below the screen
and the 255-byte loader table. Preserve both directions at the basket.

# Stage 4d8 hardware test

Stage 4d7 is the hardware baseline. See docs/stage4d8.md.
Keep source positions, impact surfaces and reward slots together in
assets/source/street_layout.py. Run verify_pots.py and verify_pickups.py
from build/ as well as verify.py --pots, --preview and --ambience. The first 12 scene entries
are interactive. Preserve the 71 FOES poses before the frame lists.

# Stage 4d7 stable

Stage 4d7 is confirmed on a physical MEGA65. See docs/stage4d7.md.
Keep the first 71 FOES poses intact. The ambience frame lists and
transparent glyphs share the same 64 KiB bank. Check the 43-column
cache, temporary cells and clip limits with tools/verify.py --ambience
and --preview from build/ after changing street art or placement.

# Stage 4d6 previous test

Stage 4d remains the hardware baseline. See docs/stage4d6.md.
Rat steps follow actual travel. Check fixed paw contacts with
tools/verify.py --preview from build/ after patrol or art changes.
FOES now has 71 slots. Keep the final five RRB strips in sync
with the hazard renderer and both display checks.

# Stage 4d5 previous test

Stage 4d remains the hardware baseline. See docs/stage4d5.md.
Keep screen words 86 through 88 reserved for the RRB hazard after
the street actors and before Ami. Check the wrapped HUD on the
first shop and both edges of the pot with tools/verify.py --preview.
Build both streets together and check the local tile counts.

# Stage 4d4 previous test

Stage 4d remains the hardware baseline. See docs/stage4d4.md.
Keep entrances free of water and furniture. Update the shared surface
geometry, patrols, street_props.py and the two replay routes together.
Check the pre-roof pot warning and the views after the roofs. Preserve
the half-second hold before a camera survey.

# Stage 4d3 previous test

Stage 4d remains the hardware baseline. Read docs/stage4d3.md.
Keep the marked grates aligned with the fire escape and the solid
roof continuation. Check the camera framing for both roof heights
when editing the street. Run verify_mobility.py, verify_climb.py,
verify_route.py and the display tests from build/.

# Stage 4d2 previous test

Stage 4d remains the hardware baseline. Read docs/stage4d2.md.
Define ground-floor openings in STOREFRONTS and upper windows and
doors in COLUMNS before adding independent structures. Run
verify_facades.py from build/ alongside the route and pickup replays.
Keep the lower first roof distinct from the second challenge.

# Stage 4d1 previous test

Stage 4d remains the hardware baseline. See docs/stage4d1.md. Update
FRONTS, FEATURES, EDGES and their checks together. Moving an alley or
pot also requires updating the assembly probes and both replay routes.
Keep each release intact. The collision directory now ends at $9A2F.

# Stage 4d stable

Stage 4d (7511023) is the owner-confirmed hardware baseline. Keep the four files of each
release together. Read docs/stage4d.md for the two different routes,
the fixed action sites, loader checks and the PAL and Xemu replays.
Update street_layout.py, the assembler probes and their tests together
when moving any pier, window pot or fire escape. The collision directory
ends at $9B2F. Preserve the pot buffer and the clean page above it.

# Stage 4c stable (historical)

Stage 4c (6266963) was the owner-confirmed hardware baseline.
Keep the four files of each release together. CWLV v2 references three shared FCM banks, one local
bank and the shared enemy profiles. See docs/stage4c.md for the format,
tests and the 4b1 comparison. Changes to the library require rebuilding
both level files and the executable. Preserve earlier releases.

# Stage 4b1 stable (historical)

Stage 4b1 (22e58c7) was confirmed on a physical MEGA65.

Keep the original BASIC snapshot through all warm switches. Preserve
the independent loading screen during disk access and restore BASIC
before any error output. Test both directions, the automatic transition
and failure paths as described in docs/stage4b1.md.

# Stage 4b stable (historical)

Stage 4b (8d7475a) was confirmed on a physical MEGA65. Preserve both manual starts.
Only the first heart door carries points, hearts and lives into Level 2.
Run verify_progression.py from build and the CPU and Xemu checks in
docs/stage4b.md. Keep the disk mounted during both levels.

# Stage 4a1 stable (historical)

Stage 4a1 (68b9a18) was confirmed on a physical MEGA65.
Keep all released files intact. Follow docs/stage4a1.md for menu controls
and tests, including --stick-back, --menu2, --loss-title and --reselect.
Both endings return to the title on a fresh fire press. Preserve the
ordinary retry and the two sky columns between adjacent hearts.

# Stage 4a test build (historical)

Keep the two
CWLV v1 files interchangeable within their slots. Load CORE once per
RUN and only the selected level on a switch. Check both versions of
the street with verify_storage.py, verify_loader.py, verify_pickups.py,
verify_enemies.py, verify_exit.py and verify.py --preview. Include the
3j regressions below and the Xemu selection tests in docs/stage4a.md.
Keep release directories intact. Stage 4b covers progress between levels.

# Stage 3j stable (historical)

The owner confirmed Stage 3j (6f31862) on a physical MEGA65.
The disk contains CATWALK, CORE and LEVEL1. Keep all thirteen internal
WZ streams bounded, and preserve the 3h1 memory layout. The eight
sections are spatial indices only. Keep the single checkpoint, clock,
paw-hit and pickup rules in docs/stage3j.md. See docs/stage3j-pots.md
for the proposed flowerpots. Reserve their gameplay and the platform
redesign for the level design pass. Run verify_loader.py,
verify_storage.py, verify_naps.py, verify_lives.py, verify_pickups.py,
verify_enemies.py and verify.py --preview. Include Xemu --start,
--timeout, --nap-collect, --stun-dog, --return-dog, --stun-crow and
--return-crow. Preserve the existing release directories.

# Stage 3i stable (historical)

The owner confirmed Stage 3i (a9c1232) on a physical MEGA65.
This release builds on the 3h1 memory layout. For the spacing trial keep baskets on
streets 1, 3, 5 and 7 only. BASKET_ROOMS controls the art and hasBasket
table together. Keep the 32-tick hold and 50/100/200 score values.
See docs/stage3i.md. Check verify_naps.py, verify_pickups.py,
verify.py --preview and Xemu --empty-spot, --nap-collect and --nap-third.
The 3h1 disk has no separate hardware confirmation.

# Stage 3h1 test build

Stage 3h1 uses indexed
collision pages and the relocated live and clean screens. Read
docs/stage3h1.md and docs/memory_map.md. The loader follows the engine
and the WZ history overlaps ACTORS and L1COL during boot. Finish decoding
all thirteen SEQs before installing their resident copies. Run
verify_loader.py and verify_collision.py after any change to these regions.

# Stage 3h stable

Use Stage 3h (ba62436) as the hardware-confirmed baseline.
See docs/stage3h.md.
The gold star labels 50 points per paw biscuit, 100 per fish and 200
per ball of yarn. The three persistent counters drive the whole score.
Keep the legacy score byte as the fish count. Preserve both HUD spans
and the crescent. The ACTORS header now includes the compositor column
table. There are only two bytes free before the loader.
Run verify_pickups.py, verify.py --preview and the Xemu --collect,
--nap-collect, --retry, --score-finish, --loss and --restart routes.

# Stage 3g1 stable (historical)

The owner confirmed Stage 3g1 (e8f42cd) on a physical MEGA65.
Keep the wicker baskets free of badges. Only the HUD shows a crescent
when the current street has a saved checkpoint. See docs/stage3g1.md.
Run verify.py --preview against the approved Stage 3g disk and compare
the Xemu --wake screenshots.

# Stage 3g stable (historical)

In Stage 3g (374a1b0) the owner approved Ami's sleeping animation
on a physical MEGA65. Keep the eight baskets until the balancing pass
in Stage 3i. See docs/stage3g.md.
Sleep requires 32 consecutive down ticks on a pavement basket. A
release during the fifth PAL frame must also interrupt the hold.
Keep the eight checkpoint flags after a lost life and clear them on
a new game. The 24 pickup flags and the eight checkpoint flags are
adjacent in the former pickup tile buffer. Clear both on warm RUN.
The moon uses the final two font cells. Keep the sky guards.
Run verify_naps.py, verify_lives.py, verify.py --preview and the Xemu
--nap, --nap-retry, --checkpoint, --nap-collect and --exit-nap routes.

# Stage 3f stable (historical)

In Stage 3f (fcb77e6) the owner confirmed healing with paw biscuits
and the street restart after a lost life in Xemu and on a physical
MEGA65. See docs/stage3f.md.
Lives include the one in play. Only a new game clears the collection.
Use spawn for the protected street restart and reset for a new game.
Keep the fire edge and the X exit working on the retry screen.
Run verify_lives.py, verify_pickups.py, verify_exit.py and verify.py
--preview. In Xemu check --heal, --retry, --respawn, --exit-retry
and --exit-loss. The last route plays through nine lives.

# Stage 3e2 stable (historical)

In Stage 3e2 (121021b) the owner confirmed the placement of fish
and yarn in Xemu and on a physical MEGA65. See docs/stage3e2.md
for the comparison.
The lower fin, the ball and the loose thread sit
directly above the walkable pixel row. Keep the first ball clear of
the HUD at spawn. Run verify_pickups.py, verify.py --preview and the
Xemu --restart, --trellis-top and --collect routes after placement
or artwork changes.

# Stage 3e1 stable (historical)

In Stage 3e1 (3970424) the owner confirmed the transparent pickups
in Xemu and on a physical MEGA65.
See docs/stage3e1.md.
Build the street and LOOT together. The pickup silhouettes are masked
against the street at their actual coordinates. Preserve the fish eye,
the holes that reveal the skyline and the separate sky guards in the HUD.
The tile cache now has 45 columns and the projection uses 180 bytes
per row. Keep the 192-byte screen pitch and the map split at row 48.
Run verify.py --preview and the Xemu --collect, --trellis-top and
--awning tests after changes.

# Stage 3e stable (historical)

In Stage 3e (b108c58) the owner confirmed the game on a physical MEGA65
and reported dark rectangles around the pickups. See docs/stage3e.md
for the three-jump route and tests. Ship all thirteen packed SEQs
together. LOOT contains the biscuit and yarn tiles plus three guarded
HUD symbols. Keep the 24 pickup flags in three groups of eight. The
first group and score still represent fish. Run verify_pickups.py,
the --pickup-preview replay and Xemu --collect after changing items
or the HUD. The heart door remains independent of all three counts.

# Stage 3d1 stable (historical)

In Stage 3d1 (084e9c8) the owner approved the revised crow flight
on a physical MEGA65. Preserve the
12-tick warning and ticks 21–33 of the pavement danger window.
The crow now flies through its dive, banks, then returns above the
outbound path. See docs/stage3d1.md for the two mirrored approaches.
FOES now contains 31 poses. Run verify_enemies.py, the --crow-preview
replay and the Xemu --duck-crow route when changing this flight.

# Stage 3d stable (historical)

In Stage 3d (992324a) the owner confirmed both encounters, the warning
interval and evasive movement in Xemu and on a physical MEGA65. See
docs/stage3d.md for the two encounters, tests and hardware checks.
Build all twelve packed SEQs and the PRG together. Stage 3d introduced
28 dog and crow poses. Preserve the one-page movement bounds, the
warning interval, the ground-only duck rule and the reset of both axes.
Run verify_enemies.py and the Xemu --quiet, --alarm and --settle
routes after changing enemy logic or the compositor.

# Stage 3c stable (historical)

In Stage 3c (7de70fd) the owner
confirmed in Xemu and on a physical MEGA65 that crouching, sneaking
and the transitions to running and jumping work as intended.
See docs/stage3c.md for the street 3 planter and port 2 controls.
Preserve the fresh straight-down trellis grab, one-pixel sneaking
and the clearance check before standing or jumping. Keep the bin in
street 6 solid. Run verify_sneak.py, verify_climb.py and the Xemu
--duck and --sneak routes after changing movement.

Stage 3c used eleven packed SEQs. ACTORS starts
at $7D00 with one page of HUD text and padding. AMISNEAK and AMIWALL
share the same guarded pose buffer. Keep both DMA source banks in sync.

# Stage 3b stable (historical)

In Stage 3b (c46f8ea) the owner confirmed in Xemu and on a physical
MEGA65 that climbing and the transitions to jumping work as intended.
See docs/stage3b.md for the trellis routes, setup and tests. The
24px climbing lanes come from TRELLISES in assets/source/street_layout.py.
Keep the painter and input tables in sync. Preserve the separate wall jump
input window and both POTX polarities. Run verify_climb.py and
the Xemu --trellis and --trellis-top routes after movement changes.

Build the ten packed SEQs and the PRG together. ACTORS now starts
at $7E00 after unpacking finishes. AMIWALL contains 32 wall and 16
climbing poses using the same single guarded buffer at $B700.

# Stage 3a1 stable (historical)

In Stage 3a1 (bd8f0c9) the owner confirmed in Xemu and on a physical
MEGA65 that the wall slide and rebound look much more natural.
Preserve the Stage 3a jump timing. See
docs/stage3a1.md for the two-build timing comparison, the Xemu --slide
test and the hardware checklist. Keep the ten packed SEQs together.
AMIRRB still contains the original 84 poses. AMIWALL supplies 32 more
via one 1,088-byte buffer at $B700. Preserve both guard glyphs.

# Stage 3a stable (historical)

The owner confirmed both wall jumps and the timing in Stage 3a
(098d8d3) in Xemu and on a physical MEGA65.
See docs/roadmap.md for the agreed sequence and docs/stage3a.md for
reproduction and test instructions. Keep the 40 Hz kick, the PAL
edge latch and both POTX polarities under test. Run verify_wall.py,
verify_collision.py and the Xemu --wall route after movement changes.

# Stage 2j stable (historical)

Stage 2j (4ed18f0) introduced disk packing. The owner
reported a peak of 92 logical PAL lines after a game on a physical
MEGA65. The Xemu tests peaked at 29 on their own routes.
Build the PRG and all nine WZ streams together. Only the disk payloads
are compressed. The decoder uses $4000-$7FFF before video setup.
Retain input length, EOI, distance, output and DMA read-back checks.
The HUD uses the clean page and the rat compositor reads the original
poses directly. Keep the 50 Hz display and 40 Hz simulation separate.
See docs/stage2j.md for space, timing and regression tests.

# Stage 2i3 stable (historical)

The owner confirmed in Xemu and on a physical MEGA65 that the top
HUD line stays steady during vertical scrolling. See docs/stage2i3.md.
Keep $D051 bits 7 and 6 clear, $D048 at 88 and the active display
origin at 87 - 2 * fineY. Xemu duplicates odd physical lines.
Preserve the Stage 2i2 space at $1601, its guard at $1600 and the
row 1 mask. Run the street 3 awning test when changing the HUD.

# Stage 2i1 stable (historical)

Stage 2i1 (9e3abb6) fixed fire 2. On port 2, sample the idle side of the
$D419 threshold on the title screen. Keep keys bit 5 active on press
for both polarities. Preserve the independent up and fire 1 edges.
See docs/stage2i1.md and the raw POTX tests in tools/verify.py.

# Stage 2i stable (historical)

In Stage 2i (12c5dc3), long falls
scroll correctly. The owner observed fire 2 jumping on release.
See docs/stage2i.md and docs/memory_map.md. Keep the nine
SEQ files with their matching PRG. The shared 4096 x 768 layout drives
both the facades and the collision grid. The 48 x 32 tile cache in
src/tile_cache.asm wraps on both axes. Preserve the HUD mask on row 1
and the long-fall camera correction when changing the renderer.

# Stage 2h1 stable (historical)

Use hardware-confirmed Stage 2h1 (af25e7a) as the development baseline.
Keep the 40 Hz simulation, 50 Hz PAL interpolation, camera, fire 2 jump,
84 Ami poses and X return to BASIC. The shared layout in
assets/source/street_layout.py feeds both art and collision data.
Use src/collision.asm for terrain and src/world.asm for actors.
In Stage 2h1, src/parallax.asm uses the interpolated viewport for the
fixed sky, half-speed town and full-speed street. Keep the matching PRG
and six SEQ files together, including L1COL and L1BACK. Preserve releases
through Stage 2h1. See docs/stage2h1.md for test results.
Keep ROM, local SD images, emulator binaries and RAM dumps outside Git.

# Stage 1b decisions

Preserve releases/stage1a and releases/stage1b. The game uses joystick port 2 ($DC00 and $D419), FCM software actors, three hearts and four street screens. These decisions supersede conflicting Stage 0 plans below. The artwork workflow is documented in docs/stage1a.md and docs/stage1b.md.

# Working rules for Catwalk65

These rules are taken from WorldFight65 (which took them from ShooterMega65 Stage 19) and adapted.
They apply to every change.

1. **Toolchain.** Use KickAssembler 65CE02 5.25 (`KickAss65CE02-5.25.jar`, SHA-256
   `5d8544280dae2d018c79151d8c7b877eca1fb994096e54ca380b26d0cd79f847`) with `.cpu _45gs02`.
   Build only through `python3 tools/build.py`. The jar and the MEGA65 ROM are never committed
   (`*.jar`, `*.rom` and `tools/bin/` are git-ignored; the owner keeps both in the repository root).
2. **Hardware before XEMU.** XEMU is not authoritative for RRB/GOTOX scaling, RRB timing, glyph flipping,
   sprites or audio DMA. Graphics and sound changes count as confirmed only after the owner has tested them
   on real MEGA65 hardware. Rules inherited from Vyper, ShooterMega65 and WorldFight65 (confirmed there on
   hardware):
   - H320 with `CHRXSCL $D05A = 120`, GOTOX in logical 320-px coordinates.
   - RRB double buffering: `$D051` bit 7 = 0.
   - GOTOX token: screen `X lo, (X hi & 3) | $10 | yoffset<<5`, colour `$90,$00`; NCM glyph colour `$08, pal`.
   - Audio DMA: write `$D72A/$D72B` before `$D72C`; test `$D711` bit 7 only.
   - KERNAL I/O: `SETBNK ($FF6B)` before `SETNAM`.
   - `$20000–$3FFFF` is ROM, never a data target.
   - Catwalk65 uses joystick port 2 at `$DC00`. Button 2 uses POT X at `$D419` with
     the idle level captured by the game. See src/main.asm and src/hw.asm.
   Not yet confirmed anywhere: 16-colour VIC-IV sprites (`$D06B`, `$D057`) and which palette entries they use
   (`$D027+n` selects the transparent nibble; whether its upper nibble selects the palette bank is open).
3. **Memory.** Check `docs/memory_map.md` before using any address and update it in the same change.
   Guard regions with assembler checks (`.errorif` / `.if … .error`).
4. **Stages.** Every test stage ships PRG, D81 and reproducible build instructions in `releases/stageN/`
   and a `docs/stageN.md` with a hardware checklist. When the owner confirms a stage on hardware, it is
   tagged `stageN-stable` and its release folder is not changed again.
   Follow docs/stable-tags.md. After explicit owner confirmation, record the tested commit in
   `.github/stable/stageN` on main and verify the resulting tag. Never move an existing tag.
5. **Reports.** Keep these separate: assembled, emulator smoke test, owner-confirmed on hardware.
   Never claim hardware success without the owner's confirmation.
6. **Diagnosis first.** Find the cause before making large changes; prefer small, traceable commits.
7. **Reuse.** Port proven modules from `Niederrheiner-KKB74/WorldFight65` and `Niederrheiner-KKB74/ShooterMega65`
   (RRB pixie emitter, system save/restore and exit, audio DMA, sound engine, loader, unpacker, D81 code) and,
   where they came from, `Niederrheiner-KKB74/Vyper_for_Mega65`, into clean modules here. Note the source
   repository and stage in a comment.
8. **Artwork.** Claude draws the player character, levels and screens with scripts in `assets/source/`;
   `tools/make_assets.py` runs them into `build/gen/`. Ami is modelled on the owner's Ragdoll cat:
   white fur, light brown mask with a dark centre, chocolate ears, blue eyes, tinted legs with white paws,
   big fluffy tail. Style: cute and colourful. Reference photos stay outside the repository.
9. **Scope.** A side-scrolling jump and run with a cat (Ami) as the player character. Ideas the owner liked:
   wall jumps and climbing, safe landings (water is the danger instead of falls), sneaking past sleeping
   enemies, nine lives, treats/wool balls to collect, naps as checkpoints; levels from the flat (furniture
   seen from a cat's height) via garden and rooftops to a back yard.
10. **Docs.** Keep `docs/design.md` (architecture and decisions) and `docs/memory_map.md` current.
