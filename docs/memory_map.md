# Stage 8h · 1.1 RC1

[PAL tests](stage8h.md) · [Build](../releases/stage8h/) · [Compositing](design.md)

The following addresses are inclusive. The column loop adds 56 bytes
to the resident program. The six overlays, profile slots, clocks and
performance counters retain their 8g allocations.

| Address | PAL build |
|---|---|
| $2010–$209E | Bootstrap including the new version message |
| $2100–$71F7 | Resident game, 264 bytes before collision data |
| $4D30–$4D31 | Chapter PAL frame counter |
| $6A7F | Mode byte |
| $712F, $714D | Album and record book DMA lists |
| $71F8–$7B5A | Cold loader, relocated to $3000–$3962, 157 bytes free |
| $B600–$B601 | Peak logical PAL lines retained on exit |

The shared atlas uses 815 room cells and 435 title cells with 14 free.
The 47 packed members still expand to 2,721,960 bytes. The disk holds
CATWALK (23,388 bytes), CORE (538,778) and LEVEL1 (54,815) with 729
free blocks before saving.

# Stage 8g · Race clock and overlays

[Controls and tests](stage8g.md) · [Build](../releases/stage8g/) · [Record format](design.md)

Addresses are inclusive. Title and progress share the idle guide area.
Disk I/O and race result formatting share the collision area in that
order. Entering a world restores its collision data. Loading an overlay
requires a DMA transfer from Attic RAM, with no extra disk read.

| Address | PAL build |
|---|---|
| $2100–$71BF | Resident game, 320 bytes before collision data |
| $4D30–$4D31 | Chapter PAL frame counter |
| $6A47 | Mode byte |
| $71C0–$7B22 | Cold loader, relocated to $3000–$3962 |
| $7300–$76FF | Collision data, 1,016-byte disk code or 390-byte time display |
| $7900–$7B5F | 608 bytes of title code, or 513 bytes of progress code at a goal |
| $7BA0–$7BFC | CW6 backup during KERNAL disk access |
| $B4C0–$B4FF | Profile bytes 0–63 including full race time at $B4FB–$B4FD |
| $B5D9–$B5DD | Committed slot, status, previous cumulative score, pending slot |
| $B5DE–$B5E5 | Profile bytes 64–71, four chapter race times |
| $B5E6–$B5E9 | Run minutes, seconds, frames and record flags |
| $B600–$B601 | Peak logical PAL lines, retained on exit |
| $B6B8–$B6FF | Full outgoing profile for readback recovery, no remaining gap |
| $B700–$BDFF | Actor workspace, 1,626-byte album or 1,464-byte records menu |
| $40000–$4A23F | 649 records glyphs during menu display |
| $40000–$4B33F | 717 album glyphs at a chapter goal |
| $816F480–$816F51F | Tour and race title rows, after seven title maps |
| $835C600–$835FDFF | First 224 record glyphs |
| $836B200–$836CFFF | Record I/O, progress, records menu and two original maps |
| $836D000–$836D2FF | Title and prologue |
| $836D300–$836DA7F | Third menu map for race times |
| $836DB00–$836DEFF | Time formatting and labels |
| $837CA00–$837FDFF | Next 208 record glyphs |
| $838C600–$838FC3F | Final 217 record glyphs |
| $8390000–$839D83F | Album, four maps and glyphs |

The 42 CORE and five LEVEL1 members expand to 2,721,960 bytes. Total
Attic use including reservations is 2,750,923 bytes. The clean D81
has 730 free blocks. Each profile slot still uses one data block.

# Stage 8f · Persistent records

[Controls and tests](stage8f.md) · [Build](../releases/stage8f/) · [Record format](design.md)

Inclusive addresses in the PAL build follow. The game keeps only the
profile, generation state and last write between chapters. The three
new overlays execute exclusively at the title or the goal.

| Address | Use |
|---|---|
| $2100–$72DE | Resident game, 33 bytes free before collision data |
| $4C60–$4C70 | Scenery directory DMA descriptor |
| $4C71–$4C74 | PAL clock, shift scratch and seed |
| $7216–$7226 | Album DMA descriptor |
| $7234–$7244 | Records menu DMA descriptor |
| $72DF–$7C41 | 2,403-byte loader, relocated to $3000–$3962 |
| $7300–$76FF | Collision strips in play, 931 bytes of disk code and buffers during file access |
| $7900–$7BFF | Guide image in play, 388 bytes of scoring code and state at the goal |
| $7B00–$7B5C | Temporary backup of 93 CW6 bytes during disk access |
| $B4C0–$B4FF | 64-byte profile between clean screen rows and the BASIC palette |
| $B5D9–$B5DD | Committed slot, status, previous cumulative score, pending slot |
| $B6B8–$B6F7 | Last attempted write, for exact matching after a readback failure |
| $B6F8–$B6FF | Eight unused bytes after loading |
| $B700–$BDFF | Actor workspace, shared by the 1,584-byte album and 1,228-byte menu |
| $40000–$4913F | Records atlas, 581 glyphs while the menu is open |
| $40000–$4ABBF | Album atlas, 687 glyphs at a chapter goal |
| $835C600–$835FDFF | First 224 record glyphs in MOTES |
| $836B200–$836B5FF | Disk overlay in BREEZE, 256 bytes of padding follow |
| $836B700–$836B9FF | Chapter scoring overlay in BREEZE |
| $836BA00–$836C0FF | Menu overlay in BREEZE |
| $836C100–$836CFFF | Two 40 × 24 menu maps in BREEZE |
| $837CA00–$837FDFF | Next 208 record glyphs in LIGHTS |
| $838C600–$838EB3F | Final 149 record glyphs in POLLEN |
| $8390000–$839D0BF | ALBUM including code, four maps and status warning |

The 42 CORE and five level members expand to 2,711,848 bytes.
Attic RAM use including reservations is 2,740,811 bytes. A clean disk
has 743 free blocks. Each new record file takes one data block. The
first 47 descriptors use the same positions as Stage 8e. Neither the
CWLV version nor the original scenery offsets changed.

# Stage 8e · Result screen overlay

[Controls and tests](stage8e.md) · [Build](../releases/stage8e/) · [CPU and DMA](stage8e-py65.csv)

Inclusive addresses in the normal PAL build follow.

| Address | Use |
|---|---|
| $2100–$728F | Resident game, 112 bytes free before $7300 |
| $4C54–$4C64 | Chapter scenery directory DMA descriptor |
| $4C65–$4C68 | PAL clock, shift scratch and seed |
| $4C69–$4C78 | Background rest pattern |
| $71E3–$71F3 | Result overlay DMA descriptor |
| $7290–$7BF2 | 2,403-byte loader image, relocated to $3000–$3962 |
| $37BC–$38B7 | 42 CORE size records in the relocated loader |
| $38B8–$38D5 | Five records filled by the level header |
| $38D6–$3962 | 47 three-byte targets |
| $B700–$BDFF | Actor workspace during play, 1,792-byte overlay at the goal |
| $B700–$BCC2 | Actual overlay including both sets of labels, 317 bytes spare |
| $BE31–$BE32 | Hits and den flag, cleared by resetLevel |
| $BE33–$BE36 | Chapters finished, items, dens, earned medal bits, cleared by reset |
| $BE37–$BE3A | Chapter medals, goldfish, paw count and total items this chapter |
| $40000–$4A8BF | 675 result glyphs in the invalidated viewport cache |
| $8390000–$83906FF | ALBUM code and text including padding |
| $8390700–$83924FF | Four maps, 40 × 24 words each |
| $8392500–$839CDBF | Result atlas, 43,200 bytes |

ALBUM expands to 52,672 bytes and occupies 12,461 compressed bytes.
All streams together expand to 2,666,216 bytes. Attic RAM use including
reservations is 2,695,179 bytes. The D81 has 796 free blocks. The loader
has 157 spare bytes and the audio test profile has 22 free resident
bytes. The CORE size directory now uses 252 of 256 addressable bytes.
A further six-byte record would require a change to the indexing or
reuse of existing bundles.

Bits 0–5 are Samtpfote, Fischliebhaberin, Wirbelwind, Schatzjägerin,
Neun Leben and Perfekter Heimweg. The upper three medals require all
four chapters. The screen shows the lower three for this chapter only.
The cumulative mask and counts belong to the current run in RAM.

# Stage 8d · Chapter scenery

[Stage notes](stage8d.md) · [Build](../releases/stage8d/) · [CPU and DMA](stage8d-py65.csv)

Inclusive addresses in the normal PAL build follow.

| Address | Use |
|---|---|
| $2100–$7291 | Resident game, 110 bytes free before $7300 |
| $4C9D–$4CAD | Chapter directory DMA descriptor |
| $4CAE–$4CB1 | 16-bit PAL animation clock, shift scratch, entry seed |
| $4CB2–$4CC1 | Rest intervals for intermittent activity |
| $67A9 and $67B6 | Instrument profiles |
| $7292–$7BEB | 2,394-byte loader image, relocated to $3000–$3959 |
| $37BC–$38B1 | 41 CORE size records in the relocated loader |
| $38B2–$38CF | Five size records filled by the level header |
| $38D0–$3959 | 46 three-byte targets. The byte index advances by three |
| $8000–$8277 | Seven arrays of 90 sites, last index and first free glyph |
| $8278–$8341 | Pickup, pot, hazard and flock coordinates |
| $8342–$8381 | Row offsets for the map projection |
| $8382–$83EB | Toffi's DMA offsets and two jump curves |
| $83EC–$8403 | All 24 pot drop distances in four-pixel steps |
| $54800–$559FF | 72 transient cells shared by rides and scenery |

| Attic range | CORE member | Expanded bytes | Packed bytes | Sites | Frames | Peak cells / available |
|---|---|---:|---:|---:|---:|---:|
| $8350000–$835C5FF | MOTES | 50,688 | 3,664 | 32 | 224 | 14 / 52 |
| $8360000–$836B1FF | BREEZE | 45,568 | 2,858 | 25 | 144 | 12 / 52 |
| $8370000–$837C9FF | LIGHTS | 51,712 | 5,035 | 18 | 240 | 69 / 72 |
| $8380000–$838C5FF | POLLEN | 50,688 | 6,355 | 24 | 224 | 11 / 11 |

These conservative bounds include all existing street placements.
The garden's first 61 cells stay reserved even when the swing is
off-screen. Banks use offsets $0000–$0277 for the directory, $0300
onward for deduplicated glyphs and $8E00 onward for 64-byte frame lists.
Glyphs above the list area would resume at $CE00.

Expanded assets total 2,613,544 bytes. Including the reserved runtime
areas, 2,642,498 bytes of Attic RAM are in use. The D81 has 845 free
blocks. The loader has 166 bytes of overlay space left. CORE can gain
one more six-byte size record with the present bundle indexing.
The separate AUDIO_TEST_KEYS profile leaves 20 resident bytes.

# Stage 8c · Toffi on the street

[Stage notes](stage8c.md) · [Build](../releases/stage8c/) · [CPU and DMA](stage8c-py65.csv)

Addresses below refer to the normal player build. Endpoints are inclusive.

| Address | Use |
|---|---|
| $2100–$7282 | Resident game. 125 bytes left below collision data at $7300 |
| $679A and $67A7 | Comparison instrument profiles |
| $70D6–$715C | Street encounter clocks and record selection code |
| $7283–$7B8B | 2,313-byte loader in the PRG, relocated to $3000–$3908 at boot |
| $B672 and $B673 | helloTicks and ventTicks reuse the last two alleyTime slots. Spawn clears all eight guide clocks |
| $B6B7 | Ami's idle clock washTicks. The 72 bytes at $B6B8–$B6FF remain free |
| $BF58–$BF99 | Saved DMA audio registers |
| $BF9A–$BFF6 | CW6 decoder state, 93 bytes after loader verification releases the page |
| $831F000–$831F3FF | Ami 188, WALL slot 60. The first cell reuses the old guard |
| $831F400–$831F43F | Final transparent guard for the last 1,088-byte transfer |
| $831F440–$831FE9B | Toffi 21–23, three 884-byte poses |
| $832FD24–$832FD27 | Four padding bytes after the two original wall routes |
| $832FD28–$832FE53 | Greeting, 60 records |
| $832FE54–$832FEA3 | Sniff loop, 16 records |
| $832FEA4–$832FF43 | Jump to the table, 32 records |

The loader still uses 42 records. AMIWALL expands to 65,180 bytes and
AMISNEAK to 65,348. The 16-bit length fields leave 355 and 187 usable
bytes respectively. Neither stream has room for another full pose.
Expanded assets total 2,414,888 bytes. Including runtime reservations,
Attic RAM uses 2,443,761 bytes. There are 916 free disk blocks.

The shared award code saves 104 resident bytes, and moving the CW6 state
saves 93. Only the decoder data is virtual. Its initial contents are
undefined. `cw6Init` clears the countdown and register image, and playback
initialises the track cursors before using them. The diagnostic
AUDIO_TEST_KEYS build leaves 23 resident bytes and puts its comparison
profiles at $6800 and $680D.

# Stage 8b · Grooming

[Stage notes](stage8b.md) · [Build](../releases/stage8b/)

Only the following regions change or gain new users relative to 8a.
Endpoints are inclusive. These addresses describe the player build.

| Address | Use |
|---|---|
| $2100–$7252 | Resident game. The grooming routines and frame table occupy $713D–$71C3 |
| $67A4 and $67B1 | Start addresses of the two comparison instrument profiles |
| $7253–$72FF | 173 bytes available for resident growth after relocation |
| $7253–$7B5B | Loader in the PRG. 420 bytes remain up to $7D00 |
| $3000–$3908 | Relocated loader, 247 bytes left below $3A00. The table still holds 42 records |
| $B6B7 | washTicks, cleared after the WZ loader and on every spawn |
| $B6B8–$B6FF | 72 bytes of free post-load state monitored by the profiler |
| $8310000–$831BFFF | Original WALL slots 0–47, logical poses 84–131 |
| $831C000–$831EFFF | WALL slots 48–59, logical poses 176–187 |
| $831F000–$831F03F | Shared final zero glyph |

AMIWALL now uses 61,504 bytes expanded and 7,972 packed. This leaves
4,031 encodable bytes in the member. AMISNEAK still contains IDs 132–175,
Toffi and the motion records. A changed streamed ID transfers 1,088 bytes
to $59C00–$5A03F. There is no second display slot. Expanded assets total
2,410,668 bytes. The disk has 923 free data blocks.

The separate POSE_PROBE build appends four Toffi fixtures to AMIWALL
at $831F040–$831FE0F. The AUDIO_TEST_KEYS build places the instrument
profiles at $6800 and $680D. Padding before the register list keeps both
profile starts on the same page for the low-byte address patch. The
normal build needs no padding.

# Stage 8a · Capacity before new animations

[PAL measurements](stage8a.md) · [Test disk and build](../releases/stage8a/)

The normal binary matches 1.0. Endpoints below are inclusive.

| Address | Purpose and limit |
|---|---|
| $2100–$71B3 | Resident code and data |
| $71B4–$72FF | 332 bytes available for resident growth after relocation |
| $71B4–$7ABC | Loader image in the PRG. The combined PRG has 579 bytes to $7D00 |
| $3000–$3908 | Relocated loader during boot. Another 247 bytes fit below $3A00 |
| $378F–$388A | 42 loader records of six bytes. A 43rd record exceeds the byte index |
| $7900–$7C73 | Guide image. Its last 116 bytes reuse map scratch. The warning renderer shares this region in other chapters |
| $B600–$B601 | Peak logical PAL lines, little-endian. Read from bank 0 between X and RUN |
| $B690–$B6B6 | Thirteen fruit states, thirteen frames and thirteen hazard flags |
| $B6B7–$B6FF | 73 bytes of post-load working storage. WZ history during boot. The profiler watches this gap every frame |
| $12000–$1F63F | 214 Ami strips plus a 64-byte guard. Toffi's last six glyphs start at $1F640 |
| $59C00–$5A03F | Single streamed Ami display slot including the last guard |
| $8310000–$831C03F | 48 streamed Ami poses plus guard (AMIWALL) |
| $8320000–$832FD23 | 44 low poses, guard, 21 Toffi poses and 224 motion records (AMISNEAK) |

The two loader limits share the same PRG. Only the smaller of the
remaining resident and combined limits applies to resident growth. WZ
outputs are limited to 65,535 bytes per member. The usable headroom
in AMIWALL and AMISNEAK is 16,319 and 731 bytes respectively.

Expanded assets total 2,398,380 bytes. Including four runtime reservations,
Attic RAM uses 2,427,253 bytes of 8 MiB, leaving 5,961,355 bytes in total.
The final contiguous 4,922,240 bytes start at $834E480. Independent disk
space is 932 data blocks. See verify_storage.py for interval and BAM checks.

### Temporary pose test only

| Address | Capacity trial |
|---|---|
| $831C000–$831EFFF | Ami 176–187 in WALL slots 48–59. The first transparent cell reuses the old bank guard |
| $831F000–$831F03F | New final guard |
| $831F040–$831FE0F | Toffi 21–24, four raw 34 by 26 poses |

The trial uses 65,040 bytes of AMIWALL and leaves 495 encodable bytes.
Its loader image moves to $71CF. The 305 resident bytes left exclude
future animation logic. The 27 extra bytes handle addressing and tables.

# Stage 7a · 1.0 RC2 memory map

[Garden test](stage7a.md) · [PAL disk](../releases/stage7a/CW65-7A.D81)

| Address | Use |
|---|---|
| $2100–$71B3 | Resident game. 332 bytes remain before $7300 |
| $307F–$308A | Twelve signed garden warning offsets |
| $61FD and $62A4 | Visible warning site and DMA descriptor |
| $678C and $6799 | Courtyard and street SID attack/decay tables |
| $6952 and $6986 | Ride buffer and swing renderer |
| $6F51–$7124 | CW6 decoder, tables and state |
| $71B4–$7ABC | 2,313-byte cold loader, relocated on startup |
| $7900–$7AFF | Shared guide buffer during play. Courtyard or garden warnings use it in their own chapter |
| $80DB600–$80DB7FF | Upright apple in EXTRAS, immediately after the three pot poses |

The PRG uses 23,230 bytes, CORE 487,533 and LEVEL1 54,815.
The disk has 932 free blocks. The expanded data sizes are unchanged.

# Stage 7 · 1.0 RC1 memory map

[Release checks](stage7.md) · [PAL disk](../releases/stage7/CW65-7.D81)

| Address | Use |
|---|---|
| $2010–$209E | Loader names and messages including the RC1 banner |
| $2100–$7191 | Resident game. 366 bytes remain before $7300 |
| $676A and $6777 | Courtyard and street attack/decay tables on one page |
| $6930 and $6964 | Ride buffer and swing renderer |
| $6F2F–$7102 | CW6 decoder, tables and state |
| $70A6–$7102 | Tick counter, mask, cursors, return addresses, holds and 50 registers |
| $7192–$7A9A | 2,313-byte cold loader, relocated on startup |

The RC1 keyboard profile saves 90 resident bytes. The PRG is 23,196 bytes.
CORE, LEVEL1 and the Attic RAM layout are unchanged from 6h. The disk
uses 2,239 blocks with 921 free. A build with AUDIO_TEST_KEYS retains
the 6h resident layout and uses a different disk label.

# Stage 6h memory map

[Four-level test](stage6h.md) · [PAL disk](../releases/stage6h/CW65-6H.D81)

| Address | Use |
|---|---|
| $2100–$71EB | Resident game. 276 bytes remain before $7300 |
| $2BD7 | Next pickup list on a section boundary, $FF if empty |
| $67C4 and $67D1 | Courtyard and street SID attack/decay tables on the same page |
| $698A and $69BE | Ride buffer and swing renderer, placed after the sound engine |
| $6F89–$715C | CW6 decoder, tables and state |
| $7100–$715C | Tick counter, mask, cursors, return addresses, holds and 50 registers |
| $71EC–$7AF4 | 2,313-byte cold loader, relocated before terrain is loaded |

The PRG grew by 177 bytes to 23,286 bytes. Both data files and all
Attic RAM offsets match 6g. The disk uses 2,239 blocks and has 921 free.

# Stage 6g memory map

[Garden music](stage6g.md) | [PAL disk](../releases/stage6g/CW65-6G.D81)

| Address | Use |
|---|---|
| $F0–$F3 | CW6 read pointer, restored with Z on every tick |
| $2100–$713A | Resident game. 453 bytes remain before $7300 |
| $6ED8–$70AB | CW6 decoder, tables and state |
| $704F–$70AB | Tick counter, mask, cursors, return addresses, holds and 50 registers |
| $713B–$7A43 | 2,313-byte cold loader, relocated before terrain is loaded |
| $804A000–$804AF02 | Fensterlicht, 3,843 bytes |
| $804B000–$804D045 | Dachgeflüster, 8,262 bytes |
| $804D100–$804F06C | Ampelsprung, 8,045 bytes |
| $8180000–$81824F9 | Pfoten im Moos, 9,466 bytes |
| $8187100 and $8190000 | Previous courtyard and street tracks for B |
| $8198000–$8199AC4 | Sommerwind, second demo, 6,853 bytes |
| $8199AC5–$819F787 | Garden slot padding, 23,747 zero bytes |

All three audio banks keep their Stage 6f addresses and expanded
lengths. The five CW6 streams total 36,469 bytes. The new disk has
922 free blocks, 16 more than Stage 6f.

# Stage 6f memory map

[Music tests](stage6f.md) | [PAL disk](../releases/stage6f/CW65-6F.D81)

| Address | Use |
|---|---|
| $F0–$F3 | CW6 read pointer, restored with Z on every tick |
| $2100–$7158 | Resident game. 423 bytes remain before $7300 |
| $6EF6–$70C9 | CW6 decoder, tables and state |
| $706D–$70C9 | Tick counter, mask, cursors, return addresses, holds and 50 registers |
| $7159–$7A61 | 2,313-byte cold loader, relocated before terrain is loaded |
| $804A000–$804AF02 | Fensterlicht, 3,843 bytes |
| $804B000–$804D045 | Dachgeflüster, 8,262 bytes |
| $804D100–$804F06C | Ampelsprung, 8,045 bytes |
| $8180000–$81824F9 | Pfoten im Moos, 9,466 bytes, unchanged |
| $8187100 and $8190000 | Previous courtyard and street tracks for B |
| $8198000 | Garden track, unchanged |

AUDIO retains its original size. The three new streams use 20,150
bytes of the 24,000-byte title slot. Unused bytes through $804FDBF
are zero. The first $A000 bytes of AUDIO and both MUSIC banks are
unchanged. The disk has 906 free blocks.

# Stage 6e memory map

[Forest music](stage6e.md) | [PAL disk](../releases/stage6e/CW65-6E.D81)

| Address | Use |
|---|---|
| $F0–$F3 | CW6 Attic pointer, saved and restored along with Z on every tick |
| $2100–$719B | Resident game. 356 bytes remain before $7300 |
| $6F48–$710C | CW6 decoder, tables and state within the resident game |
| $70B0–$710C | Remaining ticks, mask, cursors, return addresses, holds and 50 register bytes |
| $719C–$7AA4 | 2,313-byte cold loader, relocated before terrain is loaded |
| $D420–$D438 and $D460–$D478 | Two SID register images for the forest |
| $8180000–$81824F9 | MUSIC12 starts with the 9,466-byte forest performance |
| $81824FA–$81870FF | 19,462 bytes of zero padding |
| $8187100 and $818CF00 | Unchanged starts of the courtyard performance and animal sounds |

The forest no longer uses the working row at $BF40. All four other
scores still use their 6d1 addresses. The disk has 933 free blocks.

# Stage 6d1 memory map

[Street ending](stage6d1.md) | [PAL disk](../releases/stage6d1/CW65-6D1.D81)

| Address | Use |
|---|---|
| $2100-$6FDF | Resident game. 800 bytes remain before $7300 |
| $6F31-$6F50 | Street pulse-width table |
| $6FE0-$78E8 | 2,313-byte loader image |
| $8190000-$8197CFF | Same 1,600 street rows, with 63 optional saw controls |

The decoder adds 25 bytes. The mixer state, working row and all
Attic RAM addresses are unchanged. The disk still has 927 free blocks.

# Stage 6d memory map

[Street comparison](stage6d.md) | [PAL disk](../releases/stage6d/CW65-6D.D81)

| Address | Use |
|---|---|
| $2100-$6FC6 | Resident game. 825 bytes remain before $7300 |
| $6DD5-$6DD7 | Original mix flag, held pulse width and sweep position for worlds 2 and 3 |
| $6F18-$6F37 | Street pulse-width table |
| $6FC7-$78CF | 2,313-byte loader image, relocated before terrain is loaded |
| $BF40-$BF53 | Working copy of a street row within the 24-byte SID buffer |
| $8190000-$8197CFF | MUSIC34, 1,600 street rows of 20 bytes shared by both mixes |
| $8197D00-$8197FFF | 768 bytes of padding |
| $8198000-$819F787 | MUSIC34, 1,800 unchanged garden rows |

The resident game grew by 100 bytes. The restart flags use spare
bits in 164 street rows. Attic RAM usage remains 2,427,253 bytes,
leaving 5,961,355 free and 4,922,240 contiguous at the end. The
disk uses 2,233 blocks with 927 free.

# Stage 6c memory map

[Portrait and sound checks](stage6c.md) | [PAL disk](../releases/stage6c/CW65-6C.D81)

| Address | Use |
|---|---|
| $2100-$6F62 | Resident game. 925 bytes remain before $7300 |
| $6DD3-$6DD5 | Original mix flag, held pulse width and sweep position |
| $6F63-$786B | Original 2,313-byte loader image, relocated before terrain is loaded |
| $BF40-$BF50 | Working copy of a courtyard row within the 24-byte SID buffer |
| $12000-$1C9FF | 680 card tiles while a sign is visible. Restore 43,520 bytes on dismissal |
| $8187100-$818CDF7 | MUSIC12, 1,400 courtyard rows of 17 bytes. Both mixes share this space |
| $818CDF8-$818CEFF | 264 bytes of padding before the animal samples |
| $82B8400-$82BFFBF | LOFT, first 495 card tiles |
| $82D8400-$82DB23F | ROSE, remaining 185 tiles |

The portraits add 30 tiles, or 1,920 bytes. Attic RAM holds 2,427,253
bytes with 5,961,355 free, including 4,922,240 contiguous bytes at the
end. The disk uses 2,232 blocks and has 928 free.

# Stage 6b1 memory map

[Art and warning changes](stage6b1.md) | [PAL disk](../releases/stage6b1/CW65-6B1.D81)

| Address | Use |
|---|---|
| $2100-$6E4A | Resident game. 1,205 bytes remain before $7300 |
| $6E4B-$7753 | Original 2,313-byte loader image, relocated before terrain is loaded |
| $7900-$7AFF | GUIDE_IMAGE holds one guarded pot frame during a courtyard warning |
| $12000-$1C27F | 650 card cells. Restore 41,600 bytes from AMIRRB on dismissal |
| $80DB000-$80DB5FF | Three pairs of guarded strips in unused EXTRAS space |
| $82B8400-$82BFFBF | LOFT, first 495 card tiles |
| $82D8400-$82DAABF | ROSE, remaining 155 tiles |

The map and paw offsets in REEDS stay as in 6b. HOME uses 815 room
and 384 title cells with 65 spare. Attic RAM holds 2,425,333 bytes
with 5,963,275 free, including 4,922,240 contiguous bytes at the end.
The D81 uses 2,227 blocks and has 933 free.

# Stage 6b memory map

[Chapter and result cards](stage6b.md) | [PAL disk](../releases/stage6b/CW65-6B.D81)

| Address | Use |
|---|---|
| $2100-$6D98 | Resident game. 1,383 bytes remain before $7300 |
| $6D99-$76A1 | Original 2,313-byte loader image, relocated before terrain is loaded |
| $12000-$1B9FF | 616 card cells only while a card is on screen. The first four cells animate |
| $59C00-$5A03F | Current Ami pose and final guard. Also used for the normally resident poses during cards |
| $814C000-$814D67F | REEDS, nine maps of 320 little-endian screen words |
| $814E000-$814E4FF | REEDS, five steps of four paw tiles. The path still starts at $814FC00 |
| $82B8400-$82BFFBF | LOFT, first 495 card tiles after the courtyard pickups |
| $82D8400-$82DA23F | ROSE, last 121 card tiles after the garden pickups |
| $8302000-$830F63F | Original AMIRRB, unchanged. The renderer restores the borrowed 39,424 bytes in one transfer |

The two new tails bring Attic use to 2,423,157 bytes. Of the 5,965,451
bytes free, 4,922,240 are contiguous at the end. The disk uses 2,206
data blocks and has 954 free. CORE and LEVEL1 keep their existing
directory entries and the CWLV v7 structure.

# Stage 6a memory map

[Title and chapter selection](stage6a.md) | [PAL disk](../releases/stage6a/CW65-6A.D81)

| Address | Use |
|---|---|
| $2100-$6B5B | Resident game. 1,956 bytes remain before $7300 |
| $6B5C-$7464 | Original 2,313-byte loader image. The last 357 bytes overlap terrain |
| $40000-$4BFBF | First 767 tiles of the original room |
| $4BFC0-$4DFBF | Next 128 tiles from the end of HOME |
| $4DFC0-$4FFFF | 129 title tiles from RAIL |
| $50000-$53BFF | 240 slots from FERRY, 127 used |
| $80BDFC0-$80BFFBF | First 128 extra tiles, part of the existing HOME transfer |
| $813C000-$813FBFF | POND, eight unchanged room maps |
| $815C000-$815E03F | RAIL, second block of title tiles |
| $816C000-$816F47F | CRADLE, seven 40 by 24 maps of 16-bit screen words |
| $817C000-$817DFBF | FERRY, final 127 tiles. Zero padding to $817FBFF |

During play the tile cache takes back the room and title addresses.
The ride position tables still start at offset $FC00. All Attic
allocations retain their 5h sizes. The disk uses 2,158 data blocks
and leaves 1,002 free.

# Stage 5h memory map

[Loader, rendering and verification](stage5h.md) | [PAL disk](../releases/stage5h/CW65-5H.D81)

| Address | Use |
|---|---|
| $2100-$6A52 | Resident game. The loader temporarily occupies $3000-$3908 during SYS |
| $6A53-$735B | Original loader image in the PRG. The last 92 bytes overlap the start of terrain |
| $6A53-$72FF | 2,221 bytes for future resident code. The loader image moves with the end of the game |
| $7300-$76FF | Active collision dictionary, strips and index |
| $7700-$78FF | World data. The 431-byte CWLV header starts at $7715 and its records at $774C |
| $7900-$7C73 | One 884-byte Toffi pose, after the last map read |
| $7C00-$7CFF | Temporary map row. The next read replaces the shared 116 bytes |
| $7D00-$7FFF | Resident HUD, Ami tables and palette |
| $8000-$BFFF | 16 KiB decompressor history until loading completes |
| $B700-$BBFF | Temporary 20-cell guide or 12-cell enemy composite during play |
| $BC00-$BD7F | 24 by 16 visible pixels of one enemy pose |
| $40000-$40908 | Displaced program bytes until the loader returns. Then part of the 41 by 32 tile cache |
| $59000-$59BFF | Four finished enemy composites, 768 bytes each |
| $59C00-$5A03F | Ami's streamed pose, including one guard glyph |
| $5A480-$5A7FF, $1F640-$1F7BF | Toffi's 14 and 6 finished glyphs |
| $8259000-$825A47F | 32 rows of 41 duplicated 16-bit screen words |
| $8300800-$8301108 | Backup of the original 2,313-byte loader for error recovery and X |

The loader can grow another 247 bytes in its 2,560-byte window.
Both limits allow the resident game to grow to the byte before $7300.
The loader image must end before $7D00. The [5g](stage5g.md) scenery,
samples and music keep their existing addresses.

The projection uses 5,248 additional bytes of Attic RAM. Of 8,388,608
bytes, 2,383,733 are occupied and 6,004,875 are free. The contiguous
tail still measures 4,922,240 bytes. The disk uses 2,129 data blocks
and leaves 1,031 free.

# Stage 5g memory map

[Forest canopy and garden music](stage5g.md) | [PAL disk](../releases/stage5g/CW65-5G.D81)

| Address | Use |
|---|---|
| $2100-$69F2 | Resident game. 13 bytes remain before terrain |
| $69F3-$72FB | Cold loader in the PRG. Four bytes remain before the boot area |
| $8050000-$805FFBF | FORESTA, 1,023 forest tiles |
| $8060000-$806FFBF | FORESTB, 1,023 forest tiles |
| $8070000-$80766BF | First 411 tiles of YARDA, used by the forest |
| $80766C0-$807FFBF | Remaining 612 tiles of YARDA, used by the courtyard |
| $8080000-$808A9FF | YARDB, 680 courtyard tiles |
| $8190000-$8197CFF | MUSIC34, 1,600 street rows of 20 bytes |
| $8197D00-$8197FFF | 768 bytes of padding |
| $8198000-$819F787 | MUSIC34, 1,800 garden rows of 17 bytes |

Both scenery maps use physical tile addresses. The last 64-byte slot
in a full graphics bank is unavailable because the loader stores lengths
in 16 bits. Each compressed member must decode to less than 65,536 bytes.
MUSIC34 has room for 2,167 additional bytes under that limit.

The three audio members use 191,048 bytes unpacked and 69,271 bytes
in CORE. The game uses 2,378,485 bytes of Attic RAM and leaves
6,010,123 free, including 4,922,240 contiguous bytes at the end.
The D81 uses 2,128 blocks and leaves 1,032 free. Reclaim PRG space
before growing the player or game logic.

# Stage 5f1 memory map

[Forest music](stage5f1.md) | [PAL disk](../releases/stage5f1/CW65-5F1.D81)

| Address | Use |
|---|---|
| $2010-$20A2 | Disk filenames and loader messages, one byte free before the profiles |
| $2100-$69E5 | Resident game. 26 bytes remain before terrain |
| $69E6-$72EE | Cold loader in the PRG. 17 bytes remain before the boot area |
| $BF40-$BF57 | Shared SID row buffer. The forest uses the first 16 bytes |
| $8180000-$818707F | 1,800 forest rows at 50 Hz |
| $8187080-$81870FF | 128 padding bytes |
| $8187100-$818CDF7 | 1,400 courtyard rows at 50 Hz, unchanged |

The three audio members use 189,248 bytes before compression and
66,884 bytes in CORE. Attic RAM still has 6,038,291 bytes free.
The D81 uses 2,078 blocks and leaves 1,082 free.

# Stage 5f memory map

[Forest music](stage5f.md) | [PAL disk](../releases/stage5f/CW65-5F.D81)

| Address | Use |
|---|---|
| $2100-$69EF | Resident game. 16 bytes remain before terrain |
| $69F0-$72F8 | Cold loader in the PRG. 7 bytes remain before the boot area |
| $BF40-$BF57 | Shared SID row buffer. The forest uses the first 14 bytes |
| $8180000-$818626F | 1,800 forest rows at 50 Hz |
| $8186270-$81870FF | 3,728 padding bytes before the courtyard |
| $8187100-$818CDF7 | 1,400 courtyard rows at 50 Hz, unchanged |

The three audio members use 189,248 bytes before compression and
68,121 bytes in CORE. Attic RAM still has 6,038,291 bytes free.
The D81 uses 2,083 blocks and leaves 1,077 free.

# Stage 5e memory map

[Street music](stage5e.md) | [PAL disk](../releases/stage5e/CW65-5E.D81)

| Address | Use |
|---|---|
| $2100-$69EF | Resident game. 16 bytes remain before terrain |
| $69F0-$72F8 | Cold loader in the PRG. 7 bytes remain before the boot area |
| $BF40-$BF57 | Shared SID row buffer. The street uses the first 20 bytes |
| $8190000-$8197CFF | 1,600 street rows at 50 Hz |
| $8197D00-$8197FFF | 768 padding bytes |
| $8198000-$819F07F | 1,200 garden rows at 25 Hz, unchanged |

The three audio members use 189,248 bytes before compression and
64,987 bytes in CORE. Attic RAM still has 6,038,291 bytes free.
The D81 uses 2,071 blocks and leaves 1,089 free.

# Stage 5d memory map

[Courtyard player](stage5d.md) | [PAL disk](../releases/stage5d/CW65-5D.D81)

| Address | Use |
|---|---|
| $2100-$69DB | Resident game, including both music formats. 36 bytes remain before terrain |
| $69DC-$72E4 | Cold loader in the PRG. 27 bytes remain before the boot area |
| $BF40-$BF57 | Shared SID row buffer. Only the first 17 bytes are used in the courtyards |
| $8187100-$818CDF7 | 1,400 courtyard rows at 50 Hz |
| $818CDF8-$818CEFF | 264 padding bytes before the five animal calls |

All other addresses match 5c. The three audio members use 189,248
bytes before compression and 60,507 bytes in CORE. Attic RAM still has
6,038,291 bytes free. The D81 uses 2,053 blocks and leaves 1,107 free.

# Stage 5c memory map

[Animal sounds and forest](stage5c.md) | [PAL disk](../releases/stage5c/CW65-5C.D81)

The game has **131 bytes** before terrain and the complete PRG has
**122 bytes** before the boot area. The loader still has 247 bytes
before the actors. Its directory uses 252 of the 255 indexable bytes.

| Address | Use |
|---|---|
| $1400-$1FFF | Physical RAM for channel 3, land animals, saved before play |
| $2100-$697C | Resident game, audio driver, DMA descriptors and installer |
| $697D-$7285 | Cold loader image in the PRG |
| $7300-$7C08 | Boot overlay during initial loading |
| $8410-$847F | Seven columns of 16 PCM parameters, installed from DENS before the first frame |
| $9C00-$9D03 | Trail palette, 13 object records and padding. Home and street load their own overlays here |
| $B602-$B68A | Loot, scenery, guides and bonus state after WZ decompression |
| $B690-$B6B6 | Thirteen object states, picture cache and damage flags |
| $BF40-$BF57 | One SID row |
| $BF58-$BF99 | Four saved channel register sets, opposite levels and master control |
| $C000-$FFFF | Physical buffers for Ami, birds and scenery, unchanged from 5b |
| $8040000-$804FDBF | Eleven original samples and the armchair theme |
| $8180000-$818707F and $8187100-$818CEBF | Forest and courtyard themes |
| $818CF00-$818F4FF | Five land animal clips in the remaining space of MUSIC12 |
| $8190000-$8195DBF and $8198000-$819F07F | Street and garden themes |
| $8240000-$8244BFF | Backup of the four physical sample buffers for BASIC |
| $82A8400-$82AC9FF | Ten precomposited pictures per canopy chestnut in TREE |

The three audio members use 189,248 bytes before compression and
60,868 bytes on disk. The D81 uses 2,055 blocks and leaves 1,105 free.
Attic RAM uses 2,350,317 bytes and leaves 6,038,291 free, including
4,922,240 contiguous bytes at the end.

# Stage 5b memory map

[Listening guide](stage5b.md) | [PAL disk](../releases/stage5b/CW65-5B.D81)

The resident game has **138 bytes** before terrain. The complete PRG
has **129 bytes** before the boot area. The loader has 247 bytes before
the actors. Its six-byte table uses 252 bytes for 37 CORE and five
LEVEL1 members. A further member would overflow the eight-bit index.

| Address | Use |
|---|---|
| $2100-$6975 | Resident game, audio driver, DMA descriptors and installer |
| $6976-$727E | Cold loader image in the PRG |
| $7300-$7C08 | Boot overlay during initial loading |
| $BF40-$BF57 | One SID row after the WZ history is retired |
| $BF58-$BF88 | Three saved channel register sets, opposite levels and master control |
| $C000-$E5FF | Channel 0, Ami |
| $E600-$F4FF | Channel 1, birds |
| $F500-$FFFF | Channel 2, bridges and rides |
| $8040000-$8049FFF | Eleven page-aligned signed PCM samples with zero tails |
| $804A000-$804FDBF | Home score |
| $8180000-$818707F and $8188000-$818DDBF | Forest and courtyard scores |
| $8190000-$8195DBF and $8198000-$819F07F | Street and garden scores |
| $8240000-$8243FFF | Backup of the physical 16 KiB sample area for BASIC |
| $8300800-$8301108 | Pristine loader image for X and error recovery |

The three audio members total 183,296 bytes before packing and 53,092
bytes on disk. The D81 uses 1,999 blocks and leaves 1,161 free.
Attic RAM uses 2,323,117 bytes and leaves 6,065,491 free, with
4,922,240 contiguous bytes at the end.

# Stage 5a memory map

[Music, effects and hardware test](stage5a.md) | [PAL disk](../releases/stage5a/CW65-5A.D81)

Stage 5a retains the 4f terrain and actor addresses. The player uses two
banks freed by the street reduction. There are **639 bytes** left before
the active terrain and 265 bytes between the boot overlay and the actors.
The loader holds 35 CORE and five LEVEL1 descriptors.

| Address | Use |
|---|---|
| $2100–$6780 | Resident game, audio driver, DMA descriptors and installer |
| $6781–$7077 | Cold loader image in the PRG |
| $7300–$7BF6 | Boot overlay during initial loading |
| $BF40–$BF67 | One SID row after the WZ history is retired |
| $BF68–$BF76 | Saved channel 0 state, right level and master control |
| $C000–$FFFF | Physical bank-zero RAM underneath CPU mapping. F018A transfers with the I/O bit clear |
| $8040000–$8043FFF | Signed 8-bit calls, zero tails and padding |
| $8044000–$804FB7F | 1,200 rows of 40 bytes. The pointer wraps at $FB80 |
| $8240000–$8243FFF | Backup of the physical 16 KiB sample area for BASIC |
| $8300800–$83010F6 | Pristine loader image for X and error recovery |

The D81 uses 1,869 blocks and leaves 1,291 free. Attic RAM uses
2,204,187 bytes and leaves 6,184,421 free. The contiguous block at
the end remains 4,922,240 bytes. Audio adds 64,384 bytes of data and
16,384 bytes for the RAM backup. The loader backup grows by nine bytes.

# Stage 4f memory map

[Comparison with 4e6](stage4f.md) | [PAL test disk](../releases/stage4f/CW65-4F.D81)

There are **1,397 bytes** available for resident code. Growing the
resident program moves the installer image, so also check the end of
the PRG against $7300. The boot overlay can grow by 274 bytes before
it touches the actor data at $7D00.

| CPU address | Use in Stage 4f |
|---|---|
| $2001–$200C | BASIC stub for SYS 8448 |
| $2010–$20A1 | Loader strings and filenames |
| $20A4–$20F4 | Trusted profiles |
| $2100–$648A | Resident game and installer |
| $648B–$6D78 | Temporary loader image in the PRG, copied before reading the disk |
| $6A00–$6AFF | Active terrain dictionary of up to 64 four-byte groups |
| $6B00–$6C5F | 44 strips, each with eight byte offsets into the dictionary |
| $6C60–$6C7F | Padding |
| $6C80–$6DFF | Strip indices for 48 rows of eight strips |
| $6E00–$6E4B | Trail object data during play. At load time the 431-byte CWLV v7 header starts at $6E15 |
| $6E4C–$6FC3 | Level records, patrol IDs and checksum |
| $7000–$7BFF | Actor workspace during play |
| $7300–$7BED | Boot overlay before the actor workspace is used |
| $8000–$BFFF | Boot-only WZ history. The last page doubles as the probe and readback buffer outside decompression |
| $9AC0–$9BFF | Active patrol data after loading |

Each terrain byte describes four 8×8 quadrants of a 16×16 metatile.
The CPU reads the active material directly, independently of the tile
cache. The street uses all 64 groups and 44 strips. The forest uses
52 groups and 42 strips, the courtyards 55 and 44, the gardens 61
and 43. The generator rejects a map that exceeds either bound.

The 39 members use 234 bytes for lengths and checksums and 117 bytes
for trusted destinations. CORE supplies 34 members. LEVEL1 supplies
LOCAL, L1MAP, L1LOW, L1COL and LOOT. Keep the 21-byte gap before
the disk header so that level records still start at $6E4C.

| Attic RAM address | Use in Stage 4f |
|---|---|
| $8000000, $8010000, $8020000, $8030000 | Street graphics and HUD. The busiest bank holds 1,014 tiles |
| $8200000, $8210000 | Street rows 0–47 and 48–95, each band 48 KiB |
| $8230000 | Original 1 KiB street terrain |
| $8260000, $8270000, $8290000 | WOOD, COURT, GROVE. Rows 48–95 use offsets $0000–$BFFF, followed by three padding pages |
| $826C300, $827C300, $828C300, $829C300 | World snapshots in story order. Terrain and records occupy $C300–$C8FF within each bank, patrols $C900–$CA3F |
| $82A0000, $82B0000, $82D0000 | TREE, LOFT, ROSE. Upper map and four pickup frames as in 4e6 |
| $8300800–$83010ED | Pristine loader for return to BASIC and recovery after a failed read |

The retired street graphics and maps leave $8040000, $8240000 and
$8250000 available. REEDS no longer contains a second street collision
map. Attic RAM uses 2,123,410 bytes including the street snapshot and
loader backup. It leaves 6,265,198 free, with 4,922,240 contiguous
bytes at the end. The D81 uses 1,785 blocks and leaves 1,375 free.

# Stage 4e6 memory map

[Routes and rides](stage4e6.md) | [Hardware baseline](stage4e5.md)

The resident game leaves **230 bytes** before collision data. Moving
the history buffer up one page leaves **215 bytes** after the boot
overlay. The 42 six-byte descriptors occupy 252 bytes. CORE supplies
34 members and LEVEL1 supplies eight. All worlds load at startup.

| Range | Use in Stage 4e6 |
|---|---|
| $20A4-$20F4 | Trusted profiles |
| $2100-$6619 | Resident game and installer |
| $661A-$6F42 | Cold loader image in the PRG |
| $6700-$6DFF | Street collision for the playable half of the original map |
| $7000-$7928 | Boot overlay, reused for actors |
| $7A00-$B9FF | WZ history during boot |
| $8480-$84FF | Active motion table after boot |
| $55A00 | Shared pickup, hazard and bridge cells |
| $8130000-$817FFFF | POND, REEDS, RAIL, CRADLE and FERRY banks |
| $8260000, $8270000, $8290000 | WOOD, COURT, GROVE. Rows 48-95 occupy offsets $0000-$BFFF. Metadata starts at $C000 |
| $82A0000, $82B0000, $82D0000 | TREE, LOFT, ROSE. Rows 32-47 occupy offsets $0000-$3FFF. Four pickup frames start at $4000, $5100, $6200 and $7300 |

Each trail row has 512 two-byte cells. Rows 0-31 share the sky at row
32. The forest uses 2,041 unique tiles, the courtyards 1,292 and the
gardens 2,024. The street keeps the original CWLV container layout.
Only its western 4,096 pixels are playable. Both work cradles borrow
the retired eastern fish slots 20-39. The street refreshes the pickup
and bridge cells when switching back from a trail.

On trails, the shared cells hold fish at 0-31, web pieces at 32-39 and
72-79, biscuits at 40-47, falling objects at 48-71, coils at 80-107 and
props at 108-151. The six object sites use 75 bytes of level header
space. Their animation and hit state stay separate from the artwork.

The D81 uses 1,860 data blocks and leaves 1,300 free. Attic RAM uses
2,258,765 bytes and leaves 6,129,843 free, including 4,922,240 contiguous
bytes at the end.

# Stage 4e5 memory map

[Routes and rides](stage4e5.md) | [Hardware baseline](stage4e4.md)

The resident game leaves **455 bytes** before collision data. The boot
overlay has **7 bytes** before WZ history. CORE has 30 members and LEVEL1
has eight. All four worlds still load together.

| Range | Use in Stage 4e5 |
|---|---|
| $20A4-$20ED | Trusted profiles |
| $2100-$6538 | Resident game and installer |
| $6539-$6E31 | Cold loader image in the PRG |
| $6700-$6DFF | Active collision map. The street changes banks at X=4096, independently of its basket at X=3072 |
| $7000-$78F8 | Boot overlay, reused for actors |
| $8480-$84FF | Active ride, 64 centre X bytes and 64 top Y bytes |
| $54800-$559FF | Street ambience or moving cells for ponds, courtyard and swing |
| $55A00-$55EFF | Ten western fish images, reused for the eastern cradle and invalidated on use |
| $8130000, $8140000, $8150000, $8160000 | POND, REEDS, RAIL and CRADLE. Each bank starts with 80 lists of 128 bytes at offsets $0000-$27FF. Each list references up to 20 tiles in the dictionary at $2800-$BFFF |
| $813C000-$813FBFF | Eight room maps |
| $814C000-$814C6FF | Eastern street collision map. The western map is still in the snapshot at $828C000 |
| $FC00-$FC7F in each carrier bank | Motion table for the simulation |

WOOD, COURT and GROVE use 384 columns of two-byte tile IDs. Rows 0-31
share the identical sky at row 32. The 64 stored rows through row 95
occupy 48 KiB, so metadata still starts at $C000. The forests, courtyards
and gardens use 1,959, 1,504 and 2,009 unique tiles respectively.
The street retains the two original 4,096-pixel banks on disk. Its last
2,048 pixels are cleared and outside the camera and goal limits. There
are 2,923 shared street tiles plus 996 western and 781 eastern tiles.

The disk uses 1,804 blocks and leaves 1,356 free. Attic RAM uses
2,134,301 bytes, leaving 6,254,307 free including a contiguous 4,922,240
bytes at the end. No additional disk reads occur during play.

# Stage 4e4 memory map

[Toffi and the crossings](stage4e4.md) | [Hardware baseline](stage4e3.md)

The resident game leaves **611 bytes** before collision data. The loader
has **7 bytes** before WZ history. Its write descriptor now lives in
resident memory. The two tables hold 30 CORE and eight LEVEL1 entries.

| Range | Use in Stage 4e4 |
|---|---|
| $2100–$649C | Resident game and installer |
| $649D–$6D95 | Cold loader image in the PRG |
| $7000–$78F8 | Boot overlay, reused for actors |
| $7731–$7814 and $7815–$78F8 | Sizes and checksums, then DMA destinations |
| $6700–$6DFF | Active collision strips and directory. A street probe beyond the basket selects the matching half |
| $8480–$84FF | Active ride, 64 centre X bytes and 64 top Y bytes |
| $54800–$559FF | Street ambience, or moving cells for ponds, courtyard and swing |
| $55A00–$55EFF | Ten western fish images, reused for the eastern cradle and invalidated on use |
| $80B2000–$80BFFBF | HOME atlas with room for 895 cells, 767 used |
| $8130000, $8140000, $8150000, $8160000 | POND, REEDS, RAIL and CRADLE. Each stores 32 frames at stride $600 |
| $813C000–$813FBFF | Eight room maps, 960 words per map |
| $814C000–$814C6FF | Eastern street collision map. The original west map is in the snapshot at $828C000 |
| $FC00–$FC7F in each new bank | Motion table, two ticks per pose on the half cycle |

The disk uses 1,720 blocks and leaves 1,440 free. Attic RAM uses
2,119,069 bytes including the street snapshot and the loader backup.
6,269,539 bytes remain free, including 4,922,240 contiguous bytes at
the end. No extra reads are needed during play.

# Stage 4e3 memory map

[Garden swing](stage4e3.md) | [Hardware baseline](stage4e2.md)

The resident game has **922 bytes** free before collision data. Moving
the progress printer and three DMA lists out of the boot overlay leaves
**38 bytes** before WZ history. CORE has 26 members and LEVEL1 has eight.

| Range | Use in Stage 4e3 |
|---|---|
| $2100–$6365 | Resident game and overlay installer |
| $6366–$6C3F | Cold loader image in the PRG |
| $7000–$78D9 | Boot overlay, reused for actors after loading |
| $7742–$780D and $780E–$78D9 | 34 size and checksum records, then their DMA destinations |
| $6E00–$6E4B | Street header or three sets of breakable coordinates, art pages and heights |
| $8000–$847F | Street scenery and object tables, installed after cold loading |
| $8480–$84FF | 64 seat X and 64 seat Y low bytes |
| $9C00–$9DF3 | Intro motion while at home, street pot buffer during play |
| $9E00–$9E7F | Swing cell coordinates in the garden, street list elsewhere |
| $54800–$559FF | Street ambience buffer, reused for the garden swing |
| $55F00–$562FF | Trail slots 20–35, web or cord |
| $56600–$568FF | Trail slots 48–59, three 2×2 breakable objects |
| $80CF000–$80CF6FF | DENS extension for intro, street tables and seat path |
| $80E0000–$80EFFBF | TRICKS, fox and marten, web, cord and nine breakable sites |
| $80F0000–$812FFBF | SWINGA–D, 16 poses per bank, stride $1000, final 64 bytes omitted per bank |

The two legacy static rat frames are replaced in RAM after the loader
checks ACTORS. Animated rats still use FOES. Cold boot reads the same
two SEQs. The disk uses 1,589 data blocks and leaves 1,571 free.
Attic RAM uses 1,863,870 bytes including the street snapshot and loader
backup. 6,524,738 bytes are free, including 4,922,240 contiguous bytes.

# Stage 4e2 memory map

[New interactions](stage4e2.md) | [Hardware baseline](stage4e1.md)

The resident program leaves **446 bytes** before collision data. The
cold loader leaves **3 bytes** before WZ history. The size and target
tables each contain 21 CORE and eight LEVEL1 descriptors. The checksum
error message now lives at $6531 in the resident area.

| Range | Use in Stage 4e2 |
|---|---|
| $2100-$6541 | Resident game and overlay installer |
| $6542-$6E3E | PRG copy of the cold loader before relocation |
| $7000-$78FC | Loader at boot, then actor buffers |
| $77A1-$784E | Boot only, 29 size and checksum records |
| $784F-$78FC | Boot only, 29 DMA destinations |
| $57300-$57DFF | Trail slots 100..143. Four breakaway frames, recoil, folding bridge. Street pickups reuse these slots |
| $57E00-$57FFF | Eight permanent street fire escape tiles |
| $80C0000-$80CEFFF | DENS, three rooms at $5000 intervals. Each has 288 FCM cells and 960 map words |
| $80D0000-$80D8FFF | EXTRAS bird poses. Each species uses 23 poses of 512 bytes, with a $3000 stride |
| $80D9000-$80DCBFF | EXTRAS props. 44 cells per trail starting at $9000, $A000 and $C000 within the bank |

The disk uses 1,381 data blocks and leaves 1,779 free. Attic RAM uses
1,524,705 bytes including the street snapshot and the loader backup.
6,863,903 bytes remain free, including 4,922,240 contiguous bytes at
the end. No extra reads are needed during play.

# Stage 4e1 memory map

[Stage 4e1](stage4e1.md) moves the end of resident code to $6391.
The cold loader now occupies $6392–$6C87 in the PRG. This leaves 878
resident bytes below $6700. The boot, Attic and gameplay buffers are
unchanged from Stage 4e.

# Stage 4e memory map

[Four worlds and the room](stage4e.md) · [Hardware baseline](stage4d15.md)

There are **869 resident bytes free** below collision RAM. Only 10 bytes
remain in the boot overlay. Keep 4d15's backup and restore sequence.
The on-disk overlay now crosses into the collision buffer on every RUN.

| Range | Use in Stage 4e |
|---|---|
| $2100–$639A | Code, state, prologue samples and overlay installer |
| $639B–$6C90 | Cold loader in the PRG, reusable after its backup |
| $6700–$6FFF | 1,792 bytes of collision data followed by map records and padding |
| $7000–$78F5 | Cold loader at boot, then actor buffers |
| $77A1–$7842 | Boot only, 27 six-byte size and checksum records |
| $7843–$78E4 | Boot only, 27 six-byte DMA destinations |
| $7900–$B8FF | WZ history during decompression |
| $9AC0–$9BFF | 320 bytes of active patrol data during play |
| $40000–$4B2BF | First 715 slots of the shared atlas while at home |
| $8050000–$80AFFFF | Two FCM banks per trail in forest, yard and garden order |
| $80B0000–$80B1FFF | 16 hedgehog poses |
| $80B2000–$80BD2BF | Home atlas, 713 used cells plus two spare cells |
| $80BD2C0–$80BFFBF | Six 40×24 home maps |
| $8260000, $8270000, $8290000 | Forest, yard and garden data, $FC00 bytes each |
| $828C000–$828CA3F | Original street collision, records and expanded patrols |
| $8300800–$83010F5 | Preserved loader for return to BASIC |

In each trail bank, $0000–$BFFF holds the 256×96 map, $C000–$C8FF
holds terrain and records, $C900–$CA3F holds patrols and $CA40–$CA63
holds three 12-byte colour planes. Four packed pickup frames of 3,072
bytes each begin at $CC00, $D800, $E400 and $F000. The active renderer
continues to use the original chip RAM slots. Palette indices 48–59
are specific to the current trail. X restores all 60 palette entries.

The 27 streams expand to 1,396,452 bytes. Reserving the street backup
and the 2,294-byte loader backup brings usage to 1,401,370 of 8,388,608
bytes in Attic RAM. 6,987,238 bytes remain free, including a contiguous
4,922,240-byte tail. The D81 uses 1,272 of its 3,160 data blocks.

# Stage 4d15 memory map

[Stage 4d15](stage4d15.md) leaves 2,295 contiguous bytes available
for resident code. The PRG still includes the cold loader. Its position
on disk differs from its execution address.

| Address | Purpose and lifetime |
|---|---|
| $2100-$5DAE | Resident game through BASIC return |
| $5DAF-$5DB0 | Requested and current level |
| $5DB1-$5E08 | Install and restore routines, two DMA descriptors |
| $5E09-$66FF | Available for resident growth. This PRG carries its 2,174-byte loader image at $5E09-$6686 |
| $6700-$6DFF | Collision strips and directory after loading |
| $6E00-$6FC3 | CWLV header including level records |
| $7000-$787D | Boot overlay with descriptors at $77A1-$786C. Reused for actor and guide buffers during play |
| $7900-$B8FF | 16 KiB decompression ring until the last member ends. Probe before the ring and verification after it use $7C00 |
| $8300000-$830077F | CORE actor data |
| $8300800-$830107D | Copy of the PRG tail saved after the Attic probe and before the first read |
| $8302000-$830F63F | Ami strips, unchanged |
| $8330000-$833FBBF | Enemy and scene art, 64,448 bytes |

The 17 unpacked members total 832,740 bytes. Including the loader copy,
834,914 bytes of 8 MiB Attic RAM are in use. The remaining 7,553,694
bytes include the unchanged 4,922,240-byte tail. The five FCM banks at
$8000000 through $8040000 contain 997, 997, 997, 994 and 997 cells.
Each cell occupies 64 bytes. The first bank includes all 64 HUD and
guard cells.

# Stage 4d14 memory map

[Stage 4d14](stage4d14.md) uses 833,892 bytes in 17 Attic streams.
7,554,716 bytes remain free, including the contiguous 4,922,240-byte tail.
AMISNEAK now occupies 64,804 bytes, leaving 732 bytes in that bank.
The five new poses and two routes add 5,540 bytes. The two guide
glyph ranges and temporary buffers stay at their 4d13 addresses.

| Address | Purpose |
|---|---|
| $2100-$6608 | Game and loader, including descriptors at $652C-$65F7 |
| $3E6B, $3FEC | Vertical tracking and EIS warning check |
| $5473-$547A | Four shop and four alley timers |
| $547B-$548E | Guide coordinates and clipping state |
| $548F, $5500 | Storefront and alley updates |
| $5561-$5571 | Five-byte sample fetch descriptor |
| $5572, $5669 | Select a wall-jump sample and draw the guide |
| $599D-$59C7 | Pose fetch and two FCM copy descriptors |
| $6609-$66FF | 247 bytes free before collision data |
| $8320000-$832B03F | Ami's poses and final guard |
| $832B040-$832F8C3 | 21 guide poses, 884 bytes each |
| $832F8C4-$832FAA3 | Low roof, 96 samples |
| $832FAA4-$832FD23 | High roof, 128 samples |

# Stage 4d13 memory map

[Stage 4d13](stage4d13.md) uses 828,352 bytes in the same 17 Attic streams.
7,560,256 bytes are free, including the contiguous 4,922,240-byte tail.
Toffi adds 14,144 bytes after the last guard of AMISNEAK. The 24 new
shared facade glyphs use another 1,536 bytes. CWLV v6 and the three
filenames stay the same. Use the matching program, CORE and LEVEL1.

| Address | Purpose |
|---|---|
| $2100-$64DD | Game and loader, including descriptors at $6401-$64CC |
| $3FEA | Window crow check shared by the camera and look-down control |
| $5276-$52F5 | Two 64-byte paths for the 48px and 136px height differences |
| $52F6-$5313 | 30 half steps for the longer window attack |
| $5471-$5474 | Four independent guide timers |
| $5475-$5488 | Start and awning coordinates, pose, position and clipping state |
| $5489, $5562 | Move and draw Toffi |
| $5872-$589C | Pose fetch and two FCM copy descriptors |
| $64DE-$66FF | 546 bytes remaining below collision data |
| $7000-$74FF | Temporary 5 by 4 tile composite before drawing enemies |
| $7500-$7873 | One unpacked 34 by 26 guide pose during composition |
| $1F640-$1F7BF | Six guide glyphs $07D9-$07DE after Ami's guard |
| $5A480-$5A7FF | Fourteen guide glyphs $1692-$169F after the 32 projection rows |
| $8320000-$832B03F | Existing 44 Ami poses and final 64-byte guard |
| $832B040-$832E77F | Sixteen guide poses, 884 bytes each |

The two temporary ranges overlap the enemy buffers by design. On a
street frame, the guide reads the current background and writes both
glyph ranges before patrols use $7000. Enemy tiles can then sample the
finished guide. The clean page restores all cells on the next frame.
No guide data reaches the reserved $1F800 region or a ROM bank.

# Stage 4d12 memory map

[Stage 4d12](stage4d12.md) uses 812,672 bytes in 17 Attic streams.
7,575,936 bytes remain free, including a contiguous 4,922,240-byte tail.
The table lists changes to 4d11. Both screens, the 41-column cache,
actor buffers and the chip RAM addresses of the pickup slots are unchanged.

| Address | Purpose |
|---|---|
| $2100-$6043 | Game and loader, including descriptors at $5F67-$6032 |
| $34E5-$34F9 | Carton, lid and laundry line state |
| $3669 | Rat hiding routine |
| $36C4-$36CB | Cellar flag, three gold fish flags, saved position and camera X |
| $36CC-$36ED | Cellar DMA descriptors |
| $385A, $3946 | Render gold fish and store first glyph index |
| $4CA6-$4CD3 | Resident pose for each of the 46 pickup slots |
| $4CD4-$4CDB | Four LOOT frame offsets, low then high bytes |
| $4CDC-$4CEC | DMA descriptor for a 128 or 256 byte pickup |
| $4CED, $4CF8 | Initialise and refresh pickup slots |
| $5077, $50AD | Crow target height and full 16-bit Y update |
| $51EE-$52AD | Three 64-byte dive and recovery paths |
| $52BA-$52E3 | Shared turn and glide back to the perch |
| $6044-$66FF | 1,724 bytes available for code |
| $6E00-$6FC3 | CWLV v6 header |
| $55A00-$57DFF | Same 144 pickup glyphs, now updated on demand |
| $8340000-$83428FF | Base pickup poses, escape and HUD icons |
| $8342900-$8346EFF | 280 cellar background slots |
| $8346F00-$83470FF | Four pairs of golden fish tiles |
| $8347100-$834787F | 24 rows of 40 cellar screen words |
| $8347880-$8349C7F | Second street pose, 144 glyphs |
| $8349C80-$834C07F | Third street pose, 144 glyphs |
| $834C080-$834E47F | Fourth street pose, 144 glyphs |
| $834E480-$87FFFFF | Free contiguous Attic tail |

The complete LOOT stream occupies 58,496 bytes. The base and alternate
frames use identical slot offsets, with the 20 fish first, then ten
biscuits and 16 coils. The room uses screen words $1118 through $111F
for its fish. They are never referenced by permanent background cells.

# Stage 4d11 memory map

[Stage 4d11](stage4d11.md) uses 785,536 bytes in 17 Attic streams.
7,603,072 bytes remain free, including a contiguous 4,949,888-byte tail.
The table lists changes to 4d10. Screen, patrol, scratch and RRB buffers
keep their previous ranges.

| Address | Purpose |
|---|---|
| $2100-$5E93 | Program, game data and loader, including descriptors at $5DB7-$5E82 |
| $34DC-$34EF | Four carton phases, four timers, eight lid timers and four line awards |
| $34F0 | End of the current line first reached |
| $3660 | Rat hide and release routine, using the existing ratHi array |
| $36BB-$36C2 | Cellar flag, three gold fish flags, saved world X and camera X |
| $36C3-$36E4 | Cellar DMA descriptors |
| $5E94-$66FF | 2,156 bytes available for code |
| $6700-$6C7F | 44 shared collision strips |
| $6C80-$6DFF | 384 relative strip IDs |
| $6E00-$6FC3 | CWLV v5 header |
| $40000-$447FF | Temporary cellar atlas inside the 41-column street cache |
| $8230000-$82306FF | 1,792 bytes of L1COL |
| $8330000-$8338DFF | 71 poses with two scene glyphs in each unused tail of poses 31 through 65 |
| $8338E00-$833B7BF | 167 frame lists |
| $833B7C0-$833FCFF | Remaining 277 scene glyphs |
| $8340000-$83428FF | Existing LOOT and icons |
| $8342900-$83470FF | 288 cellar glyphs appended to LOOT |
| $8347100-$834787F | 24 rows of 40 screen words |
| $8347880-$87FFFFF | Free contiguous Attic tail |

Only the first 384 bytes of each affected 512-byte pose are actor art.
The scene uses 347 unique glyphs in total. The worst visible combination
needs 65 of 72 temporary cells. The cellar loads its own atlas on entry
and copies 80 bytes per row to the clean screen. Returning to the street
invalidates both cached axes and restores all visible columns.

# Stage 4d10 memory map

[Stage 4d10](stage4d10.md) keeps the 4d9 Attic addresses. The 17 streams
occupy 764,800 bytes of 8 MiB. Of 7,623,808 free bytes, 4,970,240 are
contiguous at the end. L1COL now occupies $8230000-$82306BF.

| Chip address | Purpose |
|---|---|
| $2001-$200C | BASIC stub |
| $2010-$20A3 | Filenames and loader messages |
| $20A4-$20DF | Eight trusted profiles and library ID |
| $2100-$58AB | Game, data and loader including 17 descriptors at $57CF-$589A |
| $58AC-$66FF | 3,668 bytes available for program growth |
| $6700-$6C3F | 42 shared strips of 32 collision bytes |
| $6C40-$6DBF | 48 rows of eight relative strip IDs |
| $6E00-$6FC3 | CWLV v4 header, records and patrol IDs |
| $7000-$7BFF | Four enemy buffers |
| $7C00-$7CFF | DMA scratch |
| $7D00-$847F | HUD, Ami column table, palette and rat poses |
| $8500-$9ABF | Visible screen, 29 rows of 192 bytes |
| $9AC0-$9BFF | Ten patrol arrays for 32 foes |
| $9C00-$9DFF | Two RRB pot strips |
| $9E00-$9EBF | Temporary scene list and glyphs |
| $9F00-$B4BF | Clean screen, 29 rows of 192 bytes |

During initial loading the 16 KiB WZ ring reuses $7000-$AFFF. The
Attic probe precedes decompression and verification follows it. The
loader restores the actors and expands patrols after the last stream.
The header and program survive the entire operation. Higher chip RAM
and the other Attic slots retain the 4d9 layout below.

# Stage 4d9 memory map

[Stage 4d9](stage4d9.md) loads 17 streams into non-overlapping Attic
slots. The 452-byte CWLV v3 header stays in chip RAM. The combined
payload uses 768,496 of 8,388,608 bytes. Of the 7,620,112 free bytes,
4,970,240 are contiguous above the last occupied byte. The rest are
gaps between allocations. Run verify_storage.py from build/ to remeasure.

| Address | Purpose |
|---|---|
| $20A4-$20DF | Eight trusted patrol profiles and library ID before SYS |
| $2100-$59DE | Game and loader, 33 bytes remaining before $5A00 |
| $8500-$9A2F | 21 shared collision pages and row index |
| $9A30-$9BF3 | CWLV header including pickup chains and patrol IDs |
| $9C00-$9DFF | Two RRB pot strips |
| $9E00-$9EBF | Temporary scene list and glyphs |
| $BE00-$BE30 | Collectible flags, two spare slots and saved basket |
| $BE40-$BF3F | Eight mutable arrays for 32 foes |
| $40000-$547FF | 41 columns of 32 FCM glyphs |
| $54800-$559FF | 72 transparent composites |
| $55A00-$57FFF | 144 masked pickup glyphs and eight escape glyphs |
| $8000000, $8010000, $8020000 | Three shared art banks |
| $8030000, $8040000 | West and east local glyph banks |
| $8200000, $8210000, $8240000, $8250000 | Four 48 KiB bands of 24 complete map rows |
| $8220000, $8230000 | Backdrop and collision data |
| $8330000 | 63,744 bytes of FOES and street animations |
| $8340000-$83428FF | Combined LOOT and icons |
| $8342900-$87FFFFF | Contiguous free Attic tail |

# Stage 4d8 memory map

[Stage 4d8](stage4d8.md) ends at $5979. The 14,715-byte PRG includes
the load address and leaves 134 bytes before the screen. The chip RAM
cache, temporary composites and RRB buffers keep their 4d7 addresses.

| Address | Purpose |
|---|---|
| $2B1F-$2CBE | 52 scene entries, including 12 swattable pots |
| $2CBF-$2CC8 | Five biscuit to pot indices per level |
| $2CC9-$2D08 | Swat positions and hazard trigger bounds |
| $2D0C-$2D15 | Danger phase, site and eight spent flags |
| $2D16-$2D25 | Twelve covers, flight phase, site, direction and dust |
| $2E0F, $2EA9, $2EF7, $30B4 | Paw interaction, clay stamp, hazard step and RRB output |
| $8330000-$8338DFF | Actor and flowerpot poses 0..70 |
| $8338E00-$833B4BF | 155 frame lists |
| $833B4C0-$833F83F | 270 unique transparent tiles |

# Stage 4d7 memory map

[Stage 4d7](stage4d7.md) ends at $587F. The 14,465-byte PRG includes
the load word and leaves 384 bytes before the screen at $5A00.

| Address | Purpose |
|---|---|
| $44DC-$461B | Eight placement arrays for 40 sites |
| $461C-$461D | Pigeon timers, one per half |
| $4625, $4636, $4654 | Frame list, transparent cell and result DMA jobs |
| $4661, $46AD, $4711, $4790 | Trigger, projection, frame and cell routines |
| $4A91, $4B8A, $4BE9 | Actor pose, RRB setup and Ami |
| $9E00-$9EBF | 64-byte list, source and background scratch cells |
| $40000-$557FF | 43 columns of 32 cached FCM glyphs |
| $55800-$567FF | 64 temporary street composites |
| $56800-$57BFF | Existing pickup and fire escape cells |
| $59000-$5A57F | 32 rows of 172 bytes for the projection cache |
| $8330000-$8338DFF | Existing FOES poses 0..70, including RRB pot strips |
| $8338E00-$833B2FF | 148 frame lists, 64 bytes each |
| $833B300-$833EFBF | 243 transparent FCM glyphs |

# Stage 4d6 memory map

[Stage 4d6](stage4d6.md) ends at $5536. The PRG includes its load
word and occupies 13,624 bytes. There are 1,225 bytes free before
the screen at $5A00. The chip RAM buffers are unchanged from 4d5.

| Address | Purpose |
|---|---|
| $4748, $476C, $477D | Actor pose, fetch and DMA descriptor |
| $4841, $489B, $48A0 | RRB setup, five colour tag steps, Ami |
| $8330000-$83363FF | FOES 0..49, dogs, crows, reward pot |
| $8336400-$83383FF | FOES 50..65, eight right and eight left rat poses |
| $8338400-$8338DFF | FOES 66..70, five guarded RRB pot poses |

# Stage 4d5 memory map

[Stage 4d5](stage4d5.md) ends at $5530. The PRG includes its load
word and occupies 13,618 bytes. There are 1,231 bytes free before
the screen at $5A00. See build/main.sym for all relocated labels.

| Address | Purpose |
|---|---|
| $2B16-$2B17, $2B18, $2B19 | Escape steps, scatter countdown, danger pot phase |
| $2B1A-$2B1D, $2B1E-$2B21, $2B22-$2B2D | Spent and covered pairs, reward state and half, falling offsets |
| $2B2E, $2B47, $2BFD, $2C6A | Reset street, settle on retry, reward pot, danger pot |
| $2D27, $2E1C, $2E6E | Street overlays, pot site selection, reward compositor |
| $2E9F-$2EA3, $2EA4, $2EB5, $2EC1 | Site, token, part and clip, DMA, displacement table, RRB emitter |
| $3981, $4748, $4766, $4777 | Street tokens, actor pose, pose fetch, actor DMA |
| $483B, $4895, $489A | RRB setup, five colour tag steps, Ami |
| $5A00 + 192r + 172..177 | Screen words 86..88, pot GOTOX and two columns for rows 1..25 |
| $9C00-$9DFF | Two 256-byte guarded FCM strips, first picture glyphs $271 and $275 |
| $BC00-$BD7F | Shared CPU compositor input for enemies and reward pot |
| $8000000, $8010000, $8020000 | Shared FCM banks of 858 cells including font and padding |
| $8030000 | Local bank of 942 or 859 cells |
| $8330000-$8337DFF | 63 poses at 512-byte intervals. Dogs and crows 0..46, reward 47..49, rats 50..57, RRB hazard 58..62 |

# Stage 4d4 memory map

[Stage 4d4](stage4d4.md) ends at $53F0. The PRG with load word is
13,298 bytes and leaves 1,551 bytes before $5A00. The following
addresses replace the corresponding entries in the Stage 4d table.
The full symbol list is generated in build/main.sym.

| Address | Purpose |
|---|---|
| $2010-$20A2, $2100, $2270 | Loader text, SYS and main loop |
| $2367, $2386, $242C, $253F, $2595, $274A | Reset, spawn, PAL frame, tick, update, terrain lookup |
| $2B16-$2B17, $2B18, $2B19-$2B1A, $2B1B-$2B1C | Escape steps, hazard phase, spent flags and reward covers |
| $2B1D-$2B20, $2B21-$2B2C | Reward phase, direction, X and half, falling offsets |
| $2B2D, $2B46, $2B5C, $2B74, $2BF9, $2C66 | Street reset, settle, pickup filter, actions, reward, danger |
| $2D0E-$2D15, $2D16, $2DC5, $2E06, $2EA7 | Scratch, overlay, ladder cell, pot pair, pot |
| $2ED8-$2EDC, $2EEF | Wall time, direction, last wall, kick ticks, grip ticks, jump |
| $2F96-$2F98, $2F99, $2FBA | Climbing, grab lock, pending drop, input and drop routines |
| $3010, $31CD | Trellis movement and ground input |
| $3374, $34C9-$34CC, $34D5-$34D8, $34D9 | Y tracking, camera X/Y, scan state and code |
| $3894, $3A50, $3C6B | Frame, title and actor drawing |
| $3DC7-$3DD6, $3DD7-$3DF9, $3DFA-$3DFD | CWLV prefix, descriptors, library ID |
| $3DFE-$3E2D, $3E2E-$3E4C, $3E4D-$3EA8 | Trellises, pickup chains, pickup positions |
| $3EA9-$3EB8, $3EB9-$3EBA, $3EBB-$3F5A | Patrol IDs, header sum, expanded patrols |
| $3F5B-$3F84, $3F85-$3F88, $3F89-$4033, $4034-$410F | Profiles, expected ID, messages and offsets, ladder data |
| $4627, $4638, $4B26, $4B28, $4B2C, $4B2D-$4B31 | Pose fetch and DMA, state, hearts, lives, points and clock |
| $4B32-$4B35, $4B62, $4B96, $4BB1, $4C55 | X and feet Y, POTX idle, warm load, cold load, restore BASIC |
| $50BF-$50C0, $50C1-$50D0, $50D1, $51FF, $52C6 | Level IDs, prefix, header, collision and patrol checks |
| $530E-$5394, $5395-$53DF, $53E0-$53F0 | CORE and level descriptors, checksum error |
| $8500-$99FF, $9A00-$9A2F, $9C00-$9EFF | 21 terrain pages, directory and danger pot buffer |
| $8000000, $8010000, $8020000 | Shared FCM banks with 904 cells each including font and padding |
| $8030000, $8230000-$823152F | Local bank of 412 or 368 cells, collision data |
| $8330000-$83365FF | 51 poses with 512-byte stride, shard pose 50 |

# Stage 4d3 memory map

[Stage 4d3](stage4d3.md) ends at $53EE. The PRG with load word is
13,296 bytes and leaves 1,553 bytes before $5A00. The following
addresses replace the corresponding entries in the Stage 4d table.
The full symbol list is generated in build/main.sym.

| Address | Purpose |
|---|---|
| $2010-$20A2, $2100, $2270 | Loader text, SYS and main loop |
| $2367, $2386, $242C, $253F, $2595, $274A | Reset, spawn, PAL frame, tick, update, terrain lookup |
| $2B16-$2B17, $2B18, $2B19-$2B1A, $2B1B-$2B1C | Escape steps, hazard phase, spent flags and reward covers |
| $2B1D-$2B20, $2B21-$2B2C | Reward phase, direction, X and half, falling offsets |
| $2B2D, $2B46, $2B5C, $2B74, $2BF9, $2C66 | Street reset, settle, pickup filter, actions, reward, danger |
| $2D0E-$2D15, $2D16, $2DC5, $2E06, $2EA7 | Scratch, overlay, ladder cell, pot pair, pot |
| $2ED8-$2EDC, $2EEF | Wall time, direction, last wall, kick ticks, grip ticks, jump |
| $2F96-$2F98, $2F99, $2FBA | Climbing, grab lock, pending drop, input and drop routines |
| $3010, $31CD | Trellis movement and ground input |
| $3374, $34C2-$34C5, $34CE-$34D1, $34D2 | Y tracking, camera X/Y, scan state and code |
| $3892, $3A4E, $3C69 | Frame, title and actor drawing |
| $3DC5-$3DD4, $3DD5-$3DF7, $3DF8-$3DFB | CWLV prefix, descriptors, library ID |
| $3DFC-$3E2B, $3E2C-$3E4A, $3E4B-$3EA6 | Trellises, pickup chains, pickup positions |
| $3EA7-$3EB6, $3EB7-$3EB8, $3EB9-$3F58 | Patrol IDs, header sum, expanded patrols |
| $3F59-$3F82, $3F83-$3F86, $3F87-$4031, $4032-$410D | Profiles, expected ID, messages and offsets, ladder data |
| $4625, $4636, $4B24, $4B26, $4B2A, $4B2B-$4B2F | Pose fetch and DMA, state, hearts, lives, points and clock |
| $4B30-$4B33, $4B60, $4B94, $4BAF, $4C53 | X and feet Y, POTX idle, warm load, cold load, restore BASIC |
| $50BD-$50BE, $50BF-$50CE, $50CF, $51FD, $52C4 | Level IDs, prefix, header, collision and patrol checks |
| $530C-$5392, $5393-$53DD, $53DE-$53EE | CORE and level descriptors, checksum error |
| $8500-$99FF, $9A00-$9A2F, $9C00-$9EFF | 21 terrain pages, directory and danger pot buffer |
| $8000000, $8010000, $8020000 | Shared FCM banks with 809, 809 and 808 cells including font and padding |
| $8030000, $8230000-$823152F | Local bank of 363 or 338 cells, collision data |
| $8330000-$83365FF | 51 poses with 512-byte stride, shard pose 50 |

# Stage 4d2 memory map

[Stage 4d2](stage4d2.md) ends at $52AA. The PRG with load word is
12,972 bytes and leaves 1,877 bytes before $5A00. The following
addresses replace the corresponding entries in the Stage 4d table.
The full symbol list is generated in build/main.sym.

| Address | Purpose |
|---|---|
| $2010-$20A2, $2100, $2270 | Loader text, SYS and main loop |
| $2367, $2386, $2426, $2539, $258F, $2739 | Reset, spawn, PAL frame, tick, update, terrain lookup |
| $2B05-$2B06, $2B07, $2B08-$2B09, $2B0A-$2B0B | Escape steps, hazard phase, spent flags and reward covers |
| $2B0C-$2B0F, $2B10-$2B1B | Reward phase, direction, X and half, falling offsets |
| $2B1C, $2B35, $2B4B, $2B63, $2BE8, $2C55 | Street reset, settle, pickup filter, actions, reward, danger |
| $2CFD-$2D04, $2D05, $2DB4, $2DF5, $2E96 | Scratch, overlay, ladder cell, pot pair, pot |
| $2EC7-$2ECB, $2EDE | Wall time, direction, last wall, kick ticks, grip ticks, jump |
| $326B, $338B-$338E, $3397-$339A, $339B | Y tracking, camera X/Y, scan state and code |
| $374E, $390A, $3B25 | Frame, title and actor drawing |
| $3C81-$3C90, $3C91-$3CB3, $3CB4-$3CB7 | CWLV prefix, descriptors, library ID |
| $3CB8-$3CE7, $3CE8-$3D06, $3D07-$3D62 | Trellises, pickup chains, pickup positions |
| $3D63-$3D72, $3D73-$3D74, $3D75-$3E14 | Patrol IDs, header sum, expanded patrols |
| $3E15-$3E3E, $3E3F-$3E42, $3E43-$3EED, $3EEE-$3FC9 | Profiles, expected ID, messages and offsets, ladder data |
| $44E1, $44F2, $49E0, $49E2, $49E6, $49E7-$49EB | Pose fetch and DMA, state, hearts, lives, points and clock |
| $49EC-$49EF, $4A1C, $4A50, $4A6B, $4B0F | X and feet Y, POTX idle, warm load, cold load, restore BASIC |
| $4F79-$4F7A, $4F7B-$4F8A, $4F8B, $50B9, $5180 | Level IDs, prefix, header, collision and patrol checks |
| $51C8-$524E, $524F-$5299, $529A-$52AA | CORE and level descriptors, checksum error |
| $8500-$99FF, $9A00-$9A2F, $9C00-$9EFF | 21 terrain pages, directory and danger pot buffer |
| $8000000, $8010000, $8020000 | Shared FCM banks with 804, 804 and 802 cells including font and padding |
| $8030000, $8230000-$823152F | Local bank of 363 or 338 cells, collision data |
| $8330000-$83365FF | 51 poses with 512-byte stride, shard pose 50 |

# Stage 4d1 memory map

[Stage 4d1](stage4d1.md) ends at $5267. The PRG with load word is
12,905 bytes and leaves 1,944 bytes before $5A00. The following
addresses replace the corresponding entries in the Stage 4d table.
The full symbol list is generated in build/main.sym.

| Address | Purpose |
|---|---|
| $2010-$20A2, $2100, $2270 | Loader text, SYS and main loop |
| $2367, $2386, $2426, $2539, $258F, $2739 | Reset, spawn, PAL frame, tick, update, terrain lookup |
| $2B05-$2B06, $2B07, $2B08-$2B09, $2B0A-$2B0B | Escape steps, hazard phase, spent flags and reward covers |
| $2B0C-$2B0F, $2B10-$2B1B | Reward phase, direction, X and half, falling offsets |
| $2B1C, $2B35, $2B4B, $2B63, $2BE8, $2C55 | Street reset, settle, pickup filter, actions, reward, danger |
| $2CFD-$2D04, $2D05, $2DB4, $2DF5, $2E96 | Scratch, overlay, ladder cell, pot pair, pot |
| $2EC7-$2ECB, $2EDE | Wall time, direction, last wall, kick ticks, grip ticks, jump |
| $326B, $3348-$334B, $3354-$3357, $3358 | Y tracking, camera X/Y, scan state and code |
| $370B, $38C7, $3AE2 | Frame, title and actor drawing |
| $3C3E-$3C4D, $3C4E-$3C70, $3C71-$3C74 | CWLV prefix, descriptors, library ID |
| $3C75-$3CA4, $3CA5-$3CC3, $3CC4-$3D1F | Trellises, pickup chains, pickup positions |
| $3D20-$3D2F, $3D30-$3D31, $3D32-$3DD1 | Patrol IDs, header sum, expanded patrols |
| $3DD2-$3DFB, $3DFC-$3DFF, $3E00-$3EAA, $3EAB-$3F86 | Profiles, expected ID, messages and offsets, ladder data |
| $449E, $44AF, $499D, $499F, $49A3, $49A4-$49A8 | Pose fetch and DMA, state, hearts, lives, points and clock |
| $49A9-$49AC, $49D9, $4A0D, $4A28, $4ACC | X and feet Y, POTX idle, warm load, cold load, restore BASIC |
| $4F36-$4F37, $4F38-$4F47, $4F48, $5076, $513D | Level IDs, prefix, header, collision and patrol checks |
| $5185-$520B, $520C-$5256, $5257-$5267 | CORE and level descriptors, checksum error |
| $8500-$99FF, $9A00-$9A2F, $9C00-$9EFF | 21 terrain pages, directory and danger pot buffer |
| $8000000, $8010000, $8020000 | Three shared banks of 738 FCM cells each, including font and padding |
| $8030000, $8230000-$823152F | Local bank of 93 or 138 cells, collision data |
| $8330000-$83365FF | 51 poses with 512-byte stride, shard pose 50 |

# Stage 4d memory map

[Stage 4d](stage4d.md) adds six unique collision pages, three streamed
poses and a 768-byte pot buffer. The PRG including the load word is
12,764 bytes, ending at $51DA with 2,085 bytes free before $5A00.
The zero page, display pages, WZ workspace, BASIC snapshot and loaded
HUD retain the 4c layout.

| Address | Purpose |
|---|---|
| $2001-$200C, $2010-$20A1 | BASIC stub, file names and loader messages |
| $2100, $210C, $2120, $212F | SYS, switch level, cold entry, shared display setup |
| $2270, $22EC, $230E, $2329 | Frame loop, selection, title, beginRound |
| $2357-$2359, $235A, $2367, $2386 | Menu, mask and delay, reset run, level and spawn |
| $2426, $2539, $258F, $2715 | PAL frame, tick, update, terrain lookup |
| $2AE1-$2AE2, $2AE3, $2AE4-$2AE5 | Escape steps, danger phase and biscuit covers |
| $2AE6-$2AE9, $2AEA-$2AF5 | Reward phase, direction, X and half, falling offsets |
| $2B06, $2B0F, $2B27, $2BA9, $2C08 | Reset falls, item filter, actions, reward, falling pot |
| $2CBD-$2CC4, $2CC5, $2D74, $2DB5, $2E37 | Draw scratch, action pass, ladder cell, pot pair, pot |
| $31DE, $32BB-$32BE, $32C7-$32CA, $32CB | Y tracking, camera X/Y, scan mode, delay and origin, scan code |
| $3450, $367E, $383A, $3A55 | Section, frame, title and actor drawing |
| $3BB1-$3BC0, $3BC1-$3BE3, $3BE4-$3BE7 | CWLV v2 prefix, descriptors, library ID |
| $3BE8-$3C17, $3C18-$3C36, $3C37-$3C92 | Trellises, pickup chains, pickup positions |
| $3C93-$3CA2, $3CA3-$3CA4, $3CA5-$3D44 | Patrol IDs, header sum, expanded patrols |
| $3D45-$3D6E, $3D6F-$3D72 | Seven shared profiles and expected library ID |
| $3D73-$3D9A, $3D9B-$3E06, $3E07-$3E1D | Door message, loading rows, item tile offsets |
| $3E1E-$3E8B, $3E8C-$3EF9 | X and Y offsets for 11 ladder angles, ten cells each |
| $4411, $4422, $475C, $4795, $47F4, $4813 | Pose fetch and DMA, keyboard, exit, I/O restore, loading |
| $4910, $4912, $4916, $4917-$4918, $4919-$491B | State, hearts, lives, points and clock |
| $491C-$491F, $494C | World X and feet Y, POTX idle |
| $4980, $499B, $4A3F | Warm load, cold load, restore BASIC on error |
| $4EA9-$4EAA, $4EAB-$4EBA, $4EBB, $4FE9, $50B0 | Requested and active levels, prefix, header, collision and patrol checks |
| $50F8-$517E, $517F-$51C9, $51CA-$51DA | CORE and level descriptors, checksum error |
| $7600-$78FF | Enemy slot two doubles as reward pot when that enemy is out of view |
| $8500-$9AFF, $9B00-$9B2F | 22 terrain pages and 48 absolute page IDs |
| $9C00-$9EFF | Hazard compositor, FCM $0270-$027B, before clean page at $9F00 |
| $57A00-$57BFF | Eight escape cells in LOOT, FCM $15E8-$15EF |

| Attic range used | Payload |
|---|---|
| $8000000-$800E83F, $8010000-$801E83F, $8020000-$802E83F | Three banks of 929 shared FCM cells each |
| $8030000-$803477F or $8030000-$803493F | Local bank, 286 or 293 cells |
| $8230000-$823162F | Active collision stream |
| $8330000-$83363FF | 50 poses with 512-byte stride, pots at indices 47 to 49 |
| $8340000-$83416FF | LOOT including the escape in the former eight spare cells |

All other Attic destinations follow the [4c map](#stage-4c-memory-map).

# Stage 4c memory map

[Stage 4c](stage4c.md) uses the fourth logical FCM bank in Attic RAM.
No new chip buffer or zero-page slot is needed. The 11,376-byte PRG
includes the load word and ends at $4C6E with 3,473 bytes before $5A00.

| Address | Purpose |
|---|---|
| $2001-$200C, $2010-$20A1 | BASIC stub, file names and loader messages |
| $2100, $210C, $2120, $212F | SYS, switch level, cold display entry, shared display setup |
| $2270, $22EC, $230E | Frame loop, stick selection, return to title |
| $2329, $2357-$2359 | beginRound, menu request, held control mask and delay |
| $235A, $2367, $2383 | Reset run, reset level, spawn |
| $241A, $252D, $2583 | PAL frame, tick, simulation update |
| $3208, $33C1 | Render, draw title |
| $372F-$373E, $373F-$3761 | CWLV v2 prefix and five member descriptors |
| $3762-$3765 | Library ID from disk |
| $3766-$3795, $3796-$37B4, $37B5-$3810 | Climbing lanes, pickup chains and coordinates |
| $3811-$3820, $3821-$3822 | Patrol IDs and header checksum |
| $3823-$38C2 | Expanded patrol arrays, mutable ratY at $3883 and foeKind at $38B3 |
| $38C3-$38F2, $38F3-$38F6 | Eight profiles in six arrays and expected library ID |
| $38F7-$391E, $391F-$398A, $398B-$39A1 | Door message, loading rows and pickup tile offsets |
| $41F0, $4229, $4288, $42A7 | Keyboard poll, BASIC restore, KERNAL I/O restore, loading screen |
| $43A4, $43A6, $43AA, $43AB-$43AC | State, energy, lives and points |
| $43AD-$43AE, $43AF, $43E0 | Remaining seconds, subsecond counter, POTX idle value |
| $4414, $442F, $44D3 | Warm selection, cold load, restore BASIC on error |
| $493D-$493E, $493F-$494E | Requested and active levels, expected prefix |
| $494F, $4A7D, $4B44 | Header reader, collision page validation and patrol expansion |
| $4B8C-$4C12, $4C13-$4C5D | Nine CORE and five level descriptors |
| $4C5E-$4C6E | Checksum error message |

The WZ history, clean loading page and game colour area retain the
[4b1 layout](#stage-4b1-memory-map). All file destinations are fixed
by the executable. The fourth bank is reused on every switch.

| Attic range used | Lifetime and contents |
|---|---|
| $8000000-$800E1FF | CORE bank 0, including the guarded HUD |
| $8010000-$801E1FF | CORE bank 1 |
| $8020000-$802E1BF | CORE bank 2 |
| $8030000-$8033F7F or $8030000-$803437F | Level 1 or 2 local bank 3 |
| $8204000-$820FFFF, $8210000-$821BFFF | Active map halves |
| $8220000-$82254FF | CORE backdrop copied to $5A800-$5FCFF |
| $8230000-$823102F | Active collision map copied to $8500-$952F |
| $8300000-$830077F, $8302000-$830F63F | CORE actors and resident Ami strips |
| $8310000-$831C03F, $8320000-$832B03F | CORE wall and sneak strips |
| $8330000-$8335DFF | CORE dog and crow poses |
| $8340000-$83416FF | Active pickup cutouts and guarded icons |

# Stage 4b1 memory map

[Stage 4b1](stage4b1.md) reuses the clean page and the existing game
colour RAM during level changes. The 11,416-byte PRG includes its
load address. It ends at $4C96 with 3,433 bytes free before $5A00.

| Address | Purpose |
|---|---|
| $2001-$200C, $2010-$20A2 | BASIC stub, file names and loader messages |
| $2100, $210C, $2120, $212F | SYS, switch level, cold display entry, shared display setup |
| $2270, $22EC, $230E | Frame loop, stick selection, return to title |
| $2329, $2357-$2359 | beginRound, menu request, held control mask and delay |
| $235A, $2367, $2383 | Reset run, reset level, spawn |
| $241A, $252D, $2583 | PAL frame, tick, simulation update |
| $3208, $33C1 | Render, draw title |
| $372F-$373E, $373F-$3776 | CWLV prefix and member descriptors |
| $3777-$37A6, $37A7-$37C5 | Climbing lanes and pickup chains |
| $37C6-$3821 | Pickup coordinates |
| $3822-$38B1, $38B2-$38C1 | Enemy coordinates, limits and kinds. Mutable ratY at $3882 |
| $38C2-$38C3, $38C4-$38EB | Header checksum and next level message |
| $38EC-$390F, $3910-$3933, $3934-$3957 | Title, destination and wait text, each 18 FCM words |
| $3958-$396E | Pickup tile offsets |
| $41BD, $41F6, $4255 | Keyboard poll, full BASIC restore, KERNAL I/O restore |
| $4274-$4313 | Display the loading screen |
| $4371, $4373, $4377, $4378-$4379 | State, energy, lives and points |
| $437A-$437B, $437C, $43AD | Remaining seconds, subsecond counter, POTX idle value |
| $43E1, $43FC, $44A0 | Warm selection, cold load, restore BASIC on error |
| $490A-$490B, $490C-$491B | Requested and active levels, expected prefix |
| $491C-$4BC2 | Header reader and validation, collision check at $4A6C |
| $4BC3-$4C0D, $4C0E-$4C85 | Five CORE and eight level descriptors |
| $4C86-$4C96 | Checksum error message |
| $5A00-$99FF | WZ history during loading, including the former visible screen |
| $9F00-$A6FF | 2,048 bytes of the clean page. The visible 40 by 25 cells end at $A6CF |
| $FF82000-$FF835BF | Existing game colour area cleared before showing the page |

# Stage 4b memory map

[Stage 4b](stage4b.md) keeps the 4a1 chip and Attic slots, CWLV files
and zero-page usage. The 11,100-byte PRG includes its load address.
It ends at $4B5A, leaving 3,749 bytes before $5A00.

| Address | Purpose |
|---|---|
| $2001-$200C, $2010-$20A1 | BASIC stub, file names and loader messages |
| $2100, $210C, $2115 | SYS, switch level, initialise graphics |
| $2265, $22E1, $2303 | Frame loop, stick selection, return to title |
| $231E | beginRound chooses between a new run and automatic entry |
| $234C, $234D, $234E | Menu request, held control mask, PAL frames until switch |
| $234F, $235C, $2378 | Reset run, reset level, spawn |
| $240F, $2522, $2578 | PAL frame, tick, simulation update |
| $31FD, $33B6 | Render, draw title |
| $3724-$3733, $3734-$376B | CWLV prefix and member descriptors |
| $376C-$379B, $379C-$37BA | Climbing lanes and pickup chains |
| $37BB-$3816 | Pickup coordinates |
| $3817-$38A6, $38A7-$38B6 | Enemy coordinates, limits and kinds. Mutable ratY at $3877 |
| $38B7-$38B8, $38B9-$38E0, $38E1-$38F7 | Header checksum, next level message, pickup tile offsets |
| $4146, $417F | Keyboard poll and return to BASIC |
| $425A, $425C, $4260, $4261-$4262 | State (5 during transition), energy, lives and points |
| $4263-$4264, $4265, $4296 | Remaining seconds, subsecond counter, POTX idle value |
| $42CA, $42E2 | Warm selection and cold load |
| $47CE-$47CF, $47D0-$47DF | Requested and active levels, expected prefix |
| $47E0-$4A86 | Header reader and validation, collision check at $4930 |
| $4A87-$4AD1, $4AD2-$4B49 | Five CORE and eight level descriptors |
| $4B4A-$4B5A | Checksum error message |

# Stage 4a1 memory map

[Stage 4a1](stage4a1.md) keeps the 4a CWLV format and all chip and
Attic buffers. The PRG includes its load address and measures 10,942
bytes. It ends at $4ABC with 3,907 bytes free before $5A00.

| Address | Purpose |
|---|---|
| $2010-$20A2 | File names and loader messages |
| $2100, $2107, $2110 | SYS, switch level, initialise graphics |
| $22D3, $22F5, $2313 | Stick selection, return to title, menu request byte |
| $2338, $3199, $3342 | Spawn, render, draw title marker |
| $36B0-$36BF, $36C0-$36F7 | CWLV prefix and member descriptors |
| $36F8-$3727, $3728-$3746 | Climbing lanes and pickup chains |
| $3747-$37A2 | Pickup coordinates |
| $37A3-$3832, $3833-$3842 | Enemy coordinates, limits and kinds. Mutable ratY at $3803 |
| $3843-$3844, $3845-$385B | Header checksum and pickup tile offsets |
| $40AA, $40E3 | Keyboard poll and restore BASIC |
| $422C, $4244 | Warm selection and cold load |
| $4730-$4731, $4732-$4741 | Requested and active levels, expected prefix |
| $4742-$49E8 | Header reader and validation, collision check at $4892 |
| $49E9-$4A33, $4A34-$4AAB | Five CORE and eight level descriptors |
| $4AAC-$4ABC | Checksum error message |

Font cell 60 ($58F00-$58F3F) holds the heart. Cells 59 and 61 remain
solid sky. The title reuses cell 28 for the star and the existing icon
bank for the two lower-case letters.

# Stage 4a memory map

[Stage 4a](stage4a.md) uses the same fixed chip and Attic slots as
[3j](#stage-3j-memory-map). Only one level occupies them at a time.
The 10,873-byte PRG includes its two-byte load address and ends at
$4A77. There are 3,976 bytes free before the history ring at $5A00.

| Address | Purpose |
|---|---|
| $2010-$20A1 | CORE and mutable LEVELn file names, 4A loader messages |
| $2100, $2107, $2110 | SYS, switch level, initialise graphics |
| $22DD, $3141, $32EA | Spawn, render, draw title with active level |
| $3679-$3688 | CWLV v1 prefix |
| $3689-$36C0 | Eight seven-byte member descriptors |
| $36C1-$36F0 | Eight climbing lanes |
| $36F1-$370F | Eight pickup heads and 23 next indices |
| $3710-$376B | Four 23-byte arrays of pickup coordinates |
| $376C-$37FB | Nine enemy arrays with 16 entries each, including mutable ratY at $37CC |
| $37FC-$380B | 16 enemy types |
| $380C-$380D | Header checksum at load time |
| $380E-$3824 | Pickup tile offsets in type order |
| $4073, $409E | Keyboard poll and restore BASIC |
| $41E7, $41FF | Warm selection and cold load |
| $46EB-$46EC | Requested and active level numbers |
| $46ED-$46FC | Expected prefix with requested ID |
| $46FD-$49A3 | CWLV reader and checks, including the collision directory check at $484D |
| $49A4-$49EE | Five fixed CORE descriptors |
| $49EF-$4A66 | Eight level descriptors, 15 bytes each. Only the last six bytes change |
| $4A67-$4A77 | Checksum error message |

The loader reads directly into the 405-byte area at $3679. Its checksum
covers the first 403 bytes on disk. A moving crow can change ratY during
play. Each new load replaces the entire area. No second resident map,
additional DMA buffer or zero-page allocation is needed.

# Stage 3j memory map

[Stage 3j](stage3j.md) keeps the [3h1 display and collision areas](#stage-3h1-memory-map).
The 9,904-byte PRG includes its two-byte load address. All ranges are
inclusive. CORE and LEVEL1 keep the same thirteen Attic destinations.
The FOES stream grows to 47 poses and uses the existing 384-byte staging
area at $BC00. The proposed [pot buffer](stage3j-pots.md) is unallocated.

| Address | Purpose |
|---|---|
| $2010-$2091 | Two KERNAL names and 3J messages |
| $2100-$4126 | Game engine. Spawn at $22C9, material at $2628 |
| $2C23 and $2C24 | Nap timer and update routine |
| $312D | Render entry |
| $3225 and $3235 | Start clock and consume a simulation tick |
| $325B-$32C6 | Add points for a stun, fish, yarn or biscuit |
| $32C7-$3321 | Five score digits and decimal conversion scratch |
| $3322-$335C | Minutes and seconds |
| $335D-$3367 | Cached state through the high byte of timeLeft |
| $364D-$3682 | Eight search heads, 23 next indices and 23 first tile IDs |
| $3683-$36DE | Four 23-byte coordinate arrays |
| $39A4-$39D6 | Font, pickup and icon DMA descriptors |
| $3A09 | Paw strike against a rat, dog or crow |
| $3CA7-$3CB7 and $3F29-$3F39 | Enemy and Ami DMA descriptors |
| $40B7-$40BD | State, spatial index, hearts, fish, biscuits, yarn and lives |
| $40BE-$40BF | Binary score, low byte first |
| $40C0-$40C1 and $40C2 | Seconds remaining and elapsed ticks in the current second |
| $40D0 | Protection timer |
| $40F4-$4126 | PAL sampler |
| $4127-$46AE | Loader with descriptors for CORE at $45DB and LEVEL1 at $4626 |
| $46AF-$59FF | 4,945 bytes free for code |
| $BE00-$BE16 | Collected flags for ten fish, five biscuits and eight balls of yarn |
| $BE17 and $BE18 | Reserved pickup byte and one level-wide save flag |
| $BE19-$BE1F | Seven unused bytes before the original enemy arrays |
| $BE20-$BE6F | Enemy X low/high, facing, phase and pose |
| $BE70-$BE9F | Return tick, displacement and step accumulator for 16 enemy slots |
| $56800-$579FF | 72 masked pickup glyphs |
| $57A00-$57BFF | Eight reserved glyphs at the end of the LOOT copy |
| $5FD00-$5FFFF | Guarded v, l, colon, cat and multiplication glyphs |
| $8330000-$8335DFF | FOES, 47 slots of 512 bytes, including 16 stun poses |

The live screen remains at $5A00 and the clean page at $9F00. Decode
both files into Attic RAM before installing resident data. The WZ ring
still spans $5A00-$99FF during startup. The 48 collision indices follow
sixteen pages at $9500. The guard before the clean page is unchanged.

# Stage 3i memory map

[Stage 3i](stage3i.md) keeps the [Stage 3h1](#stage-3h1-memory-map)
buffers, sixteen collision pages, row index and loader order. The sleep
gate adds five bytes of code and the generated table adds eight bytes.
The 9,220-byte PRG includes its load address. Addresses are inclusive.

| Address | Purpose |
|---|---|
| $2010-$20FC | Filenames and 3I messages |
| $2100-$3E9B | Engine, including the $25EF material lookup |
| $2BDC and $2BDD | Nap timer and update routine |
| $30FE | Render entry |
| $3212-$3244 and $3245-$324B | Draw points and cache HUD values |
| $3501-$3508 | Read-only hasBasket flags for streets 1 through 8 |
| $3539-$3598 | Four 24-byte pickup coordinate arrays |
| $385E-$3890 | Font, pickup and icon DMA descriptors |
| $3A5E-$3A6E and $3CA3-$3CB3 | Enemy and Ami DMA descriptors |
| $3E31-$3E37 and $3E45 | Game state through lives, then protection timer |
| $3E69-$3E9B | PAL sampler |
| $3E9C-$4402 | Loader, including file table at $432F |
| $4403-$59FF | 5,629 bytes free for code |
| $BE18-$BE1F | Eight saved flags, indexed by street as before |

The street now uses 2,965 FCM tiles. Banks L1GFX, L1GFX2 and L1GFX3
hold 63,296, 63,296 and 63,168 bytes at the same Attic addresses.
The 24 removed tiles save 1,536 bytes of raw art.

# Stage 3h1 memory map

[Stage 3h1](stage3h1.md) uses layout A from the [memory study](stage3h-memory.md).
Addresses are inclusive. The 9,207-byte PRG includes its load address.
The loader now follows the engine, so use the generated symbols when
changing code. Other allocations remain as in [3h](#stage-3h-memory-map).

| Address | Purpose |
|---|---|
| $2010-$20FD | Filenames and 3H1 messages |
| $2100-$3E8E | Engine including material lookup at $25EF, renderer at $30F9 and sampler at $3E5C |
| $320D-$323F | Convert item totals into HUD digits |
| $3240-$3246 | Cached HUD values |
| $352C-$358B | Pickup coordinates |
| $3851-$3883 | Font, pickup and icon DMA descriptors |
| $3A51-$3A61 and $3C96-$3CA6 | Enemy and Ami DMA descriptors |
| $3E24-$3E2A and $3E38 | Game state through lives, then protection timer |
| $3E8F-$43F5 | Loader, including file table at $4322 |
| $43F6-$59FF | 5,642 bytes for engine and loader growth |
| $5A00-$6FBF | Live screen, 29 rows of 192 bytes |
| $7000-$847F | Four enemy buffers, scratch and ACTORS |
| $8500-$94FF | Sixteen distinct collision pages |
| $9500-$952F | 48 absolute page numbers, one per world metatile row |
| $9530-$9EFF | 2,512 bytes of collision growth reserve |
| $9F00-$B4BF | Clean background page, 29 rows of 192 bytes |
| $B500 and $B600 | BASIC snapshot start and PAL peak counter |

During loading only, WZ history occupies $5A00-$99FF. Restore the resident
copies after all streams have been decoded into Attic RAM. This includes
ACTORS and L1COL. L1COL starts at $8230000 in Attic RAM. The page index
immediately follows the distinct rows and moves if their count changes.
The generator rejects more than 25 pages. The assembler checks alignment,
the directory, both display buffers, the loader and the BASIC snapshot.

# Stage 3h memory map

Changes from [Stage 3g1](#stage-3g1-memory-map), with inclusive addresses.
The PRG still occupies 9,208 bytes. The engine has two bytes left
before the loader. Any substantial extension needs to free space first.
See the [Stage 3h memory and disk study](stage3h-memory.md) for two
experimental layouts. The following addresses describe the approved build.

| Address | Purpose |
|---|---|
| $2010-$20FC | File names and 3H loader messages |
| $2100-$3E8D | Engine, state, renderer, exit and PAL sampler |
| $30F8 | Render entry |
| $320C-$323E | Convert item totals into HUD digits |
| $323F-$3245 | Cached state, street, hearts, three item totals and lives |
| $352B-$358A | Four 24-byte pickup coordinate arrays |
| $3850-$3882 | Font, pickup and icon DMA descriptors |
| $3A50-$3A60 | Enemy pose DMA descriptor |
| $3C95-$3CA5 | Ami pose DMA descriptor |
| $3E23-$3E29 | State, street, hearts, fish, biscuits, yarn and lives |
| $3E37 | Remaining protection in simulation ticks |
| $3E5B-$3E8D | PAL sampler |
| $3E8E-$3E8F | Free before the loader |
| $3E90-$43F6 | Loader |
| $7D00-$7D9F | Four 40-byte message rows |
| $7DA0-$7DA9 | Ten digit glyph IDs |
| $7DAA-$7DD1 | Retry row |
| $7DD2-$7DF1 | 32 enemy compositor column offsets moved from the PRG |
| $7DF2-$7DFF | Unused tail of the ACTORS header |
| $58700-$5873F | Gold star, FCM $161C |

The two final prompts now share the same wording. This releases the C
glyph for the star. The sky guards on both sides, the crescent at
$163E, all 12 icon cells, the 192-byte screen pitch and the 45-column
cache stay in place. Total unpacked size is unchanged at 496,512 bytes.

# Stage 3g1 memory map

The [Stage 3g map](#stage-3g-memory-map) still applies. The 3G1 banner
and file names end at $20FD. The engine still starts at $2100.
Removing the badges exposes more of the individual facades. The street
now uses 2,989 FCM tiles including the unchanged 64-cell header.

| Bank | Tiles | Unpacked bytes |
|---|---:|---:|
| L1GFX | 997 | 63,808 |
| L1GFX2 | 997 | 63,808 |
| L1GFX3 | 995 | 63,680 |

The HUD still uses $163E and $163F for the crescent and sky guard.
The thirteen streams expand to 496,512 bytes in their existing banks.

# Stage 3g memory map

Changes from [Stage 3f](#stage-3f-memory-map), with inclusive addresses.
The 9,208-byte PRG still fits below the WZ history area. Moving writable
arrays to the old pickup buffer frees 104 bytes in the engine. A new
game clears the 32 collection and checkpoint flags. Every spawn
reinitialises the five 16-byte enemy arrays.

| Address | Purpose |
|---|---|
| $2010-$20FC | File names and 3G banner |
| $2100-$3E71 | Engine, state, renderer, exit and PAL sampler |
| $2BA6 | Entry for low and sleeping poses |
| $2BDB | Hold duration and breathing phase |
| $2BDC | Nap check and first activation |
| $2F63-$2F77 | Pickup row writer |
| $2F78-$2F8F | Low bytes of pickup glyph indices |
| $3203-$3209 | Last displayed state, street, hearts, three totals and lives |
| $34EF-$354E | Four 24-byte pickup coordinate arrays |
| $3814-$3824 | DMA descriptor for all 64 font cells |
| $3825-$3835 | DMA descriptor for the 80 masked pickup tiles |
| $3836-$3846 | DMA descriptor for the twelve HUD cells |
| $3A14-$3A24 | Enemy pose DMA descriptor |
| $3C59-$3C69 | Ami pose DMA descriptor |
| $3E07-$3E0D | State, street, hearts, fish, biscuits, yarn and lives |
| $3E1B | Remaining protection in simulation ticks |
| $3E3F-$3E71 | PAL sampler |
| $3E72-$3E8F | 30 bytes free before the loader |
| $3E90-$43F6 | Loader |
| $BC00-$BD7F | Streamed enemy pose, unchanged |
| $BE00-$BE17 | 24 collection flags |
| $BE18-$BE1F | Eight independent basket flags, 0 or 1 |
| $BE20-$BE3F | Enemy X coordinates, low bytes then high bytes |
| $BE40-$BE6F | Enemy directions, encounter phases and displayed poses |
| $58000-$58F7F | Existing font and sky guards |
| $58F80-$58FFF | Crescent and sky guard, FCM $163E and $163F |
| $8320000-$8328FFF | Existing 36 low poses |
| $8329000-$832AFFF | Eight new sleeping poses |
| $832B000-$832B03F | Shared final zero glyph |

AMISNEAK expands to 45,120 bytes in its original 64 KiB bank.
The street uses 2,986 FCM tiles including the 64-cell header.
The three tile banks contain 996, 996 and 994 glyphs respectively.
The moon and its sky guard occupy the original header's two unused
fish cells. The visible fish still use the masked tiles from LOOT.
Collision data, cache dimensions and screen pitch are unchanged.

# Stage 3f memory map

Changes from [Stage 3e2](#stage-3e2-memory-map), with inclusive addresses.
The 45-column cache, 80 masked pickup tiles and 192-byte screen pitch
are unchanged. The two new pairs fill the last 256 bytes of bank 5.

| Address | Purpose |
|---|---|
| $2010-$20FC | File names and 3F banner |
| $2100-$3E41 | Engine, state, renderer, exit and PAL sampler |
| $2ED5-$2EE9 | Pickup row writer |
| $2EEA-$2F01 | Low bytes of pickup glyph indices |
| $316B-$3171 | Last displayed state, street, hearts, three totals and lives |
| $3457-$34B6 | Four 24-byte pickup coordinate arrays |
| $378D-$379D | DMA descriptor for the 80 masked tiles |
| $379E-$37AE | DMA descriptor for the twelve HUD cells |
| $399C-$39AC | Enemy pose DMA descriptor |
| $3BE1-$3BF1 | Ami pose DMA descriptor |
| $3D8F-$3D95 | State, street, hearts, fish, biscuits, yarn and lives |
| $3D96-$3DAD | 24 collection flags retained on retry |
| $3DBB | Remaining protection in simulation ticks |
| $3E0F-$3E41 | PAL sampler |
| $3E42-$3E8F | 78 bytes free before the loader |
| $3E90-$43F6 | Loader |
| $7D00-$7DA9 | Four 40-byte messages followed by ten digits |
| $7DAA-$7DD1 | Retry message in the ACTORS text page |
| $5FD00-$5FEFF | Sky guards and the three existing pickup icons |
| $5FF00-$5FF7F | Cat head and sky guard, FCM $17FC and $17FD |
| $5FF80-$5FFFF | Multiplication sign and sky guard, FCM $17FE and $17FF |
| $8340000-$83416FF | LOOT in Attic RAM, 5,120 bytes of art then 768 HUD bytes |

The two LOOT transfers run once during cache initialisation.
The last guard ends exactly at the bank boundary. The assembler
checks the icon strip against both the backdrop and $60000.

# Stage 3e2 memory map

The [Stage 3e1 layout](#stage-3e1-memory-map) is unchanged. The new
coordinates occupy the same four arrays at $33E0-$343F. The updated
fish and yarn use their existing FCM words at $56800-$56BFF and
$57400-$57BFF. LOOT still unpacks to 5,632 bytes at $8340000.
The disk payload for LOOT grew from 1,870 to 1,925 bytes. Both
versions occupy eight disk blocks.

# Stage 3e1 memory map

Changes from [Stage 3e](#stage-3e-memory-map), with inclusive addresses.

| Address | Purpose |
|---|---|
| $2010-$20FD | Loader names and 3E1 banner |
| $2100-$3DC7 | Engine, state, renderer, exit and PAL sampler |
| $2E74-$2E88 | Pickup row writer |
| $2E89-$2EA0 | First FCM word per pickup, low byte only |
| $30F5-$30FA | Last displayed state, street, hearts and three totals |
| $33E0-$343F | Four 24-byte coordinate arrays |
| $3716-$3726 | DMA descriptor for all 80 pickup cells |
| $3727-$3737 | DMA descriptor for the protected HUD strip |
| $3925-$3935 | Enemy pose DMA descriptor |
| $3B6A-$3B7A | Ami pose DMA descriptor |
| $3D16-$3D1B | State, street, hearts and three totals |
| $3D1C-$3D33 | Collection flags |
| $3D95-$3DC7 | PAL sampler |
| $3DC8-$3E8F | 200 bytes free before the loader |
| $3E90-$43F6 | Loader, unchanged layout |
| $BE00-$BFFF | Former pickup tiles, now unused |
| $40000-$567FF | 45 columns of 32 street tiles, FCM $1000-$159F |
| $56800-$56BFF | Eight fish, two tiles each, FCM $15A0-$15AF |
| $56C00-$573FF | Eight biscuits, four tiles each, FCM $15B0-$15CF |
| $57400-$57BFF | Eight balls of yarn, four tiles each, FCM $15D0-$15EF |
| $57C00-$57FFF | Unused before the font |
| $58000-$58F7F | Original guarded HUD font |
| $58F80-$58FFF | Former fish tiles, now unused |
| $59000-$5A67F | 32 projection rows, two copies of 45 words per row |
| $5FD00-$5FEFF | Guarded HUD symbols as in Stage 3e |
| $8340000-$83415FF | Unpacked LOOT, 5,120 bytes of art then 512 HUD bytes |

The cache slot is `(x % 45) * 32 + y % 32`. The viewport needs at most
41 columns and 25 street rows. The projection stride is 180 bytes.
Screen and clean page still use 192 bytes per row. The map split at
row 48 is unchanged.

# Stage 3e memory map

Changes from [Stage 3d1](#stage-3d1-memory-map), with inclusive addresses.

| Address | Purpose |
|---|---|
| $2010-$20FC | Names and startup messages including LOOT and the 3E banner |
| $2100-$3DE6 | Engine, state, renderer, exit and PAL sampler |
| $2744-$27A7 | Pickup checks and three SID frequency bytes |
| $2E70-$2EA4 | Tile row writer and three eight-byte tile lists |
| $30F9-$30FE | Last displayed state, street, hearts and three totals |
| $33E4-$3443 | Four 24-byte arrays of X and Y coordinates, low and high bytes |
| $3735-$3745 | DMA descriptor for biscuit and yarn tiles |
| $3746-$3756 | DMA descriptor for guarded HUD symbols |
| $3944-$3954 | Enemy pose DMA descriptor |
| $3B89-$3B99 | Ami pose DMA descriptor |
| $3D35-$3D37 | State, street and hearts |
| $3D38-$3D3A | Fish, biscuit and yarn totals |
| $3D3B-$3D52 | Three sets of eight collection flags in the same order |
| $3DB4-$3DE6 | PAL sampler |
| $3DE7-$3E8F | 169 bytes free before the loader |
| $3E90-$43F6 | Loader with thirteen descriptors at $4323-$43E5 |
| $43F7-$43FF | Nine bytes free before the WZ history and screen |
| $7D28-$7D4F | Updated 40-byte play message in ACTORS |
| $BE00-$BFFF | Two 16 by 16 pictures, FCM words $02F8-$02FF |
| $5FD00-$5FEFF | Guarded icons, FCM words $17F4-$17FB |
| $8340000-$83403FF | Unpacked LOOT in Attic RAM |

Two 512-byte startup transfers split LOOT between banks 0 and 5.
The icons use $17F6, $17F8 and $17FA. The surrounding cells contain
sky. The original fish at $58F80, the street cache and the actor
buffers keep their previous addresses.

# Stage 3d1 memory map

Changes from [Stage 3d](#stage-3d-memory-map), with inclusive addresses.

| Address | Purpose |
|---|---|
| $2010–$20F5 | Loader names and messages including the 3D1 banner |
| $2100–$3CFD | Engine, state, renderer, exit and PAL sampler |
| $36A2–$36D1 | Existing enemy kinds, counters and displayed poses |
| $37A0–$37CC | Crow flight control |
| $37CD–$37D8 | Twelve horizontal step flags for the turn |
| $37D9–$3820 | 72 signed vertical offsets relative to the perch |
| $3821–$38F3 | Contact checks, enemy pose selection and DMA job at $386D–$387D |
| $3AB1–$3AC2 | Cached Ami pose and DMA descriptor |
| $3CCB–$3CFD | PAL sampler |
| $3CFE–$3E8F | 402 bytes free before the loader |
| $8330000–$83337FF | Original 28 FOES poses, unchanged |
| $8333800–$8333DFF | Three new 512-byte records for the turn |

The loader still begins at $3E90. The two display pages, all actor
buffers and the 384-byte staging slot at $BC00 are unchanged. The
turn uses the existing per-enemy timer and facing byte.

# Stage 3d memory map

Changes from [Stage 3c](#stage-3c-memory-map), with inclusive addresses.

| Address | Purpose |
|---|---|
| $2010–$20F4 | KERNAL names including FOES and startup messages |
| $2100–$3C94 | Engine, state, renderer, exit and PAL sampler |
| $28E1–$2970 | Wall jump state, checks and offsets |
| $2971–$2AAD | Trellis grip and movement |
| $2AAE–$2AAF | Horizontal step size and ducked flag |
| $3333–$3362 | Trellis X and Y tables |
| $33E3–$3412 | Enemy feet, high bytes and original low bytes for reset |
| $36A2–$36B1 | Kind per slot, 0 rat, 1 dog, 2 crow |
| $36B2–$36C1 | Encounter counter per slot |
| $36C2–$36D1 | Last rendered FOES pose per slot |
| $36D2–$388A | Enemy logic, pose selection and DMA descriptor at $3821–$3831 |
| $3A48–$3A59 | Cached Ami pose and DMA descriptor |
| $3C62–$3C94 | PAL sampler |
| $3C95–$3E8F | 507 bytes free |
| $3E90–$43E7 | Loader, twelve descriptors at $4323–$43D6 and checksum error text |
| $43E8–$43FF | 24 bytes free before the startup window |
| $4400–$83FF | 16 KiB WZ history during disk input only |
| $4400–$59BF | Visible screen after startup, 29 rows of 96 words |
| $5A00–$6FBF | Clean page after startup |
| $7000–$7BFF | Four 768-byte actor buffers, FCM words $01C0–$01EF |
| $7C00–$7CFF | Probe and checksum page, then projection scratch |
| $7D00–$847F | Resident ACTORS data after all twelve reads |
| $8500–$B4FF | Collision map |
| $B600–$B601 | Peak logical PAL line count |
| $B700–$BB3F | Shared wall, trellis and low Ami pose |
| $BC00–$BD7F | One enemy pose, 24 by 16 pixels |
| $8330000–$83337FF | Expanded FOES, 28 records of 512 bytes |

The history ring crosses $8000 and wraps at $8400. The probe occurs
before decoding. The loader installs ACTORS and uses the checksum page
only after the last stream has been expanded. All eleven earlier Attic
slots and their contents are unchanged.

# Stage 3c memory map

Changes from [Stage 3b](#stage-3b-memory-map), with inclusive addresses.

| Address | Purpose |
|---|---|
| $2010–$20FD | KERNAL names and loader messages including AMISNEAK |
| $2100–$3A6B | Engine, state, renderer, exit and PAL sampler |
| $28AD–$293C | Wall state, jump, contact and offsets |
| $293D–$2A79 | Trellis grip flag and movement |
| $2A7A–$2A7B | Horizontal step size and ducked flag |
| $2A7C–$2AFD | Ground input, headroom check and low pose selection |
| $304C–$304F | HUD state cache |
| $3052 | Wall contact age |
| $3305–$3334 | Trellis X, top and bottom as six tables of eight bytes |
| $3821 | Current streamed pose ID |
| $3822–$3832 | DMA descriptor, source bank selected per pose |
| $3A39–$3A6B | PAL sampler |
| $3A6C–$3ABF | 84 bytes free |
| $3AC0–$3FEF | Loader with eleven descriptors at $3F4B–$3FEF |
| $3FF0–$3FFF | 16 bytes free before the startup window |
| $7C00–$7CFF | Startup scratch, first 192 bytes reused for projection |
| $7D00–$7DA9 | Four 40-byte HUD messages and ten digit glyph IDs |
| $7DAA–$7DFF | 86 bytes of padding |
| $7E00–$847F | Resident strip indices, palette, padding and rat poses as in Stage 3b |
| $B700–$BB3F | Shared DMA slot for the wall, trellis and low poses |
| $8000000–$800F97F | Expanded L1GFX, 63,872 bytes |
| $8010000–$801F97F | Expanded L1GFX2, 63,872 bytes |
| $8020000–$802F8FF | Expanded L1GFX3, 63,744 bytes |
| $8300000–$830077F | Expanded ACTORS, 1,920 bytes copied to $7D00–$847F |
| $8310000–$831C03F | AMIWALL, 48 KiB of poses plus one guard |
| $8320000–$832903F | AMISNEAK, 36 KiB of poses plus one guard |

The extra HUD page reuses WZ history only after all eleven streams
have been unpacked into Attic RAM. Checksum scratch stops immediately
before it. The collision map stays at $8500–$B4FF and the peak raster
span at $B600–$B601. The 2,992 FCM tiles occupy 998, 998 and 996 slots.

# Stage 3b memory map

Changes from [Stage 3a1](#stage-3a1-memory-map), with inclusive addresses.

| Address | Purpose |
|---|---|
| $2010-$20F1 | KERNAL names and loader messages |
| $2100-$3A55 | Engine, state, renderer, exit and PAL sampler |
| $289A-$2929 | Wall state, jump, contact and offsets |
| $292A | Grip flag |
| $292B-$2A65 | Catch, centre, climb and release |
| $2FB4-$2FB7 | HUD state cache |
| $2FBA | Wall contact age |
| $32FE-$332D | X, top and bottom as six tables of eight bytes |
| $380B | Displayed wall or climbing pose in the DMA slot |
| $380C-$381C | DMA descriptor for a single pose |
| $3A23-$3A55 | PAL sampler |
| $3A56-$3ACF | 122 bytes free |
| $3AD0-$3FF0 | Loader with ten descriptors at $3F5B-$3FF0 |
| $3FF1-$3FFF | 15 bytes free before the startup window |
| $7C00-$7CFF | Startup scratch, first 192 bytes reused for projection |
| $7E00-$7F4F | Four tables of 84 resident Ami strip indices |
| $7F50-$7FDF | Three palette planes of 48 bytes |
| $7FE0-$7FFF | 32 padding bytes |
| $8000-$847F | Original two rat poses |
| $B700-$BB3F | Shared 1,088-byte wall and climbing pose including guards |
| $8000000-$800F8FF | Expanded L1GFX, 63,744 bytes |
| $8010000-$801F8FF | Expanded L1GFX2, 63,744 bytes |
| $8020000-$802F87F | Expanded L1GFX3, 63,616 bytes |
| $8300000-$830067F | Expanded ACTORS, 1,664 bytes copied to $7E00-$847F |
| $8310000-$831C03F | Expanded AMIWALL, 48 KiB of poses plus one guard |

The WZ decoder uses $4000-$7FFF until all ten files are in Attic RAM.
Only then does the resident copy pass install ACTORS and its new
512-byte prefix. The collision map stays at $8500-$B4FF and the
peak PAL line count at $B600-$B601. The 2,986 FCM tiles occupy
996, 996 and 994 slots in the three banks.

# Stage 3a1 memory map

The [Stage 3a bank assignments](#stage-3a-memory-map) are unchanged
apart from the following additions and shifts. Addresses are inclusive.

| Address | Purpose |
|---|---|
| $2010-$20F2 | KERNAL names and messages including AMIWALL |
| $2100-$3AA7 | Engine, state, renderer, exit and PAL sampler |
| $2E6D-$2E70 | Cached HUD mode, street, hearts and fish count |
| $2E73 | Animation age for uninterrupted wall contact |
| $367D | Pose currently in the wall buffer, zero before the first transfer |
| $367E-$368E | DMA descriptor for one wall pose |
| $369A-$37E9 | Four original tables of 84 strip indices |
| $3A75-$3AA7 | PAL sampler |
| $3AA8-$3ACF | 40 bytes free |
| $3AD0-$3FF0 | Loader, including ten file descriptors at $3F5B-$3FF0 |
| $3FF1-$3FFF | 15 bytes free before the startup window |
| $B700-$BB3F | One wall pose including guards, FCM $02DC-$02EC |
| $8310000-$831803F | AMIWALL in Attic RAM, 32 frames plus one guard |

The PAL counter remains at $B600-$B601. The new buffer stays clear
of the BASIC snapshot and ends below $C000. AMIRRB remains at
$12000-$1F63F. No additional zero-page or colour RAM is used.

# Stage 3a memory map

The [Stage 2j memory map](#stage-2j-memory-map) still applies outside
the following ranges. Each of the 48 collision rows occupies one
aligned page. Computing the row address replaces two 48-byte tables.

| Address | Purpose |
|---|---|
| $2100-$3A3F | Engine, including the wall code and data below |
| $288C-$288F | Contact time, rebound direction, previous kick direction and remaining forced steps |
| $2890-$291B | Clear, jump, wall contact and two vertical probe offsets |
| $2E6A-$2E6D | Cached HUD mode, street, hearts and fish count |
| $3A0D-$3A3F | PAL sampler |
| $3A40-$3A7F | 64 bytes free before the loader |
| $8000000-$800F73F | Expanded L1GFX, 63,296 bytes |
| $8010000-$801F73F | Expanded L1GFX2, 63,296 bytes |
| $8020000-$802F73F | Expanded L1GFX3, 63,296 bytes |

The loader still occupies $3A80-$3F91. The 2,967 tiles fit in three
banks of 989 glyphs. The collision map remains at $8500-$B4FF and
the peak line count at $B600-$B601.

# Stage 2j memory map

The [Stage 2i file destinations](#stage-2i-memory-map) and the
[Stage 2i3 display registers](#stage-2i3-memory-map) are unchanged.
All lengths in RAM describe expanded data. The nine 15-byte descriptors
store a packed length at offsets 13 and 14 after the raw length and sum.

| Bank 0 | Purpose |
|---|---|
| $2001-$200C | BASIC stub for SYS 8448 |
| $2010-$20E6 | KERNAL filenames and progress/error messages |
| $2100-$3A05 | Engine, RRB, state, exit and PAL sampler |
| $2E30-$2E33 | Cached HUD mode, street, hearts and fish count inside the engine |
| $39D3-$3A05 | Raster sampler inside the engine |
| $3A06-$3A7F | 122 bytes free |
| $3A80-$3F91 | Loader including WZ decoder at $3C42-$3DDE and file table at $3F0B-$3F91 |
| $3F92-$3FFF | 110 bytes free |
| $4000-$7FFF | 16 KiB WZ history during disk input only |
| $7C00-$7CFF | Probe before unpacking and checksum scratch after unpacking |
| $4000-$55BF | Visible screen after startup |
| $5600-$6BBF | Clean page, including both cached HUD spans, after startup |
| $6C00-$7BFF | Rat compositor after startup, four 1 KiB banks |
| $7C00-$7CBF | Projection and map scratch during gameplay |
| $8000-$847F | Both unmodified 24 by 24 rat poses. The compositor reads rows 10 through 22 |
| $8500-$B4FF | Collision grid |
| $B500-$B5B4 | BASIC snapshot |
| $B600-$B601 | Peak logical raster span in PAL lines, little-endian. Cleared on RUN |

The WZ window can overlap the screen because the loader finishes
before display setup. Each completed page goes to Attic RAM before
the ring wraps. The decoder never reads ahead into another file.
No additional Attic or zero-page locations are needed.

# Stage 2i3 memory map

All [Stage 2i2 addresses](#stage-2i2-memory-map) are unchanged.
The PRG differs at three bytes, the mask at $219B, the origin at
$2A9B and the loader version at $3E8B. Raster counts are decimal.

| VIC-IV register | Active PAL display |
|---|---|
| $D048/$D049, $D04A/$D04B | First visible raster 88, first bottom border raster 488 |
| $D04E/$D04F | TEXTYPOS = 87 - 2 * fineY, set before enabling the display and on each frame |
| $D051 bits 7 and 6 | NORRDEL and DBLRR clear for buffered output updated every raster |
| $D05B | CHRYSCL = 1 for two physical rasters per source row |

# Stage 2i2 memory map

The [Stage 2i1 addresses](#stage-2i1-memory-map) are unchanged.
All numbers below are hexadecimal. Each FCM glyph holds 64 bytes.

| Address | Usage at the upper screen edge |
|---|---|
| $2DAF-$2DDE | HUD continuation, section calls and one byte of padding |
| $3025-$30C4 | Four 40-byte message tables. Spaces now use index 1 |
| $57FC0-$57FFF | Final street cache slot $15FF, excluded from HUD reads |
| $58000-$5803F | Solid sky $1600 preceding the space |
| $58040-$5807F | Solid sky $1601 used for spaces on both rows |
| $58080-$58F7F | Remaining 30 text glyphs and their sky guards |

# Stage 2i1 memory map

Only the input routine, idle byte and loader version change the
[Stage 2i layout](#stage-2i-memory-map). All other engine addresses,
chip RAM buffers and Attic RAM slots stay in place.

| Bank 0 | Purpose |
|---|---|
| $2274-$227C | Apply the idle mask before the PAL input latch |
| $3945-$3947 | Keys, pending edges and previous keys |
| $3986-$3996 | POTX threshold and title-screen sampling |
| $3997 | Idle mask, either $00 or $20 |
| $3998-$3AFF | 360 bytes free before the loader |
| $3B00-$3F75 | Loader including nine descriptors at $3F01-$3F75 |
| $3F76-$3FFF | 138 bytes free before the screen |

# Stage 2i memory map

All ranges are inclusive. SYS 8448 starts the checked loader. The 96 KiB
street cache has the same physical size as Stage 2h1. Its slots now
wrap vertically as well as horizontally.

| Bank 0 | Purpose |
|---|---|
| $FA-$FB | Indirect pointer saved on entry and restored on exit |
| $2001-$200C | BASIC SYS stub |
| $2100-$3985 | Engine, RRB and exit routines, palette, descriptors and state |
| $3B00-$3F74 | Loader with nine descriptors at $3F00-$3F74 |
| $4000-$55BF | 29 screen rows of 96 words |
| $5600-$6BBF | Clean page with inactive RRB entries |
| $6C00-$7BFF | Four rat buffers, FCM words $01B0-$01EF |
| $7C00-$7E3F | Shared scratch for loader, projection, map words and rat poses |
| $8000-$847F | Two 24 x 24 rat poses |
| $8500-$B4FF | L1COL, 256 x 48 metatiles, one byte each |
| $B500-$B5B4 | 144 palette bytes, 33 VIC bytes, CIA port and direction, $FA-$FB |

The collision grid occupies the former tile tags and BASIC snapshot.
The snapshot now follows the grid and remains below $C000. There are
378 bytes between the engine and loader and 139 before the screen.

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800F3BF | Streamed, includes HUD and fish | 62,400 |
| L1GFX2 | $8010000-$801F3BF | Streamed | 62,400 |
| L1GFX3 | $8020000-$802F37F | Streamed | 62,336 |
| L1MAP | $8204000-$820FFFF | Upper 48 rows streamed | 49,152 |
| L1LOW | $8210000-$821BFFF | Lower 48 rows streamed | 49,152 |
| ACTORS | $8300000-$830047F | $8000-$847F | 1,152 |
| AMIRRB | $8302000-$830F63F | $12000-$1F63F | 54,848 |
| L1COL | $8230000-$8232FFF | $8500-$B4FF | 12,288 |
| L1BACK | $8220000-$82254FF | $5A800-$5FCFF | 21,760 |

L1MAP and L1LOW form a contiguous range in Attic RAM. No single row
transfer straddles the 64 KiB boundary. Logical graphics IDs start at
$1000, $1400 and $1800. Only the low 12 bits select source data.
The cache translates those IDs into physical FCM words.

| Chip RAM | Purpose |
|---|---|
| $12000-$1F63F | 214 Ami strips plus a guard, FCM $0480-$07D8 |
| $40000-$57FFF | 48 x 32 street tiles, FCM $1000-$15FF |
| $58000-$58F7F | 31 HUD glyphs with 31 solid sky guards, FCM $1600-$163D |
| $58F80-$58FFF | Two pinned fish glyphs, FCM $163E-$163F |
| $59000-$5A7FF | 32 projection rows of 96 words each |
| $5A800-$5C2FF | Five sky and 22 town directory pages |
| $5C300-$5FCFF | 232 background glyphs, FCM $170C-$17F3 |
| $5FD00-$5FFFF | 768 bytes free |

Screen, clean page and colour RAM (offsets $2000-$35BF) use the
[Stage 2h1 layout](#stage-2h1-memory-map-historical). Row 25 now has
a full rear span. Row 1 slot 44 uses colour bytes $98 and a scanline
mask at offsets $2118-$2119 to protect the last lines of the HUD.
Blank cells still read FCM $16A3 from the spare directory space.

| Bank 0 | Purpose |
|---|---|
| $231D, $237E | PAL scheduler and interpolation |
| $2419-$2425 | Phase, previous coordinates, pose and display state |
| $254C-$25AB | 48 collision row pointers |
| $25AC-$25B1 | Probe coordinates, support material and index scratch |
| $25B2, $2607 | Material lookup and side check |
| $267E, $26F5 | Downward and upward sweeps |
| $28E2 | Camera tracking |
| $2A3A-$2A42 | Camera X and Y, limits and horizontal direction |
| $2BF0, $2C10 | Sky setup and rear page update |
| $2CFE | Foreground token writer |
| $2D1B-$2D20 | Street X, town offsets and previous source coordinates |
| $2D21-$2D2D | Rear span DMA descriptor |
| $2D2E, $2FDE | Renderer entry and foreground mask data |
| $314F-$316E | Low and high foot heights for 16 patrols |
| $318F, $31FD, $32C8 | Cache setup, window and row fill |
| $33AB-$33AC | Tile transfer counter, wraps at 65,536 |
| $35BD-$370C | Four 84-byte Ami strip tables |
| $3937-$393A | World X and feet Y |
| $393F-$3940 | Previous world X |
| $394C-$396B | Rat positions, low and high byte arrays |
| $396C-$397B | Patrol directions |

# Stage 2h1 memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. The game uses
the original 96 KiB street cache and puts Ami's RRB strips in bank 1.

| Bank 0 | Purpose |
|---|---|
| $FA-$FB | Indirect pointer, saved on entry and restored on exit |
| $2001-$200C | BASIC SYS stub |
| $2100-$38FD | Engine, RRB and exit routines, palette, descriptors and state |
| $3B00-$3F31 | Loader and transfer descriptors |
| $4000-$55BF | 29 screen rows of 96 words, starting at $4000 |
| $5600-$6BBF | Clean page with inactive RRB entries |
| $6C00-$7BFF | Four rat buffers, FCM words $01B0-$01EF |
| $7C00-$7E3F | Shared scratch for loader, projection setup and one rat pose |
| $8000-$847F | Two 24 × 24 rat poses |
| $8500-$8F9F | L1COL, 160 x 17 metatiles, one byte each |
| $9700-$A2FF | 1,536 cached logical tile IDs |
| $A300-$A35F | 48 world column tags |
| $A360-$A3FF | Padding cleared with the tag pages |
| $A400-$A4B4 | 144 palette bytes, 33 VIC bytes, CIA port and direction, $FA-$FB |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800ACBF | Streamed into the cache | 44,224 |
| L1MAP | $8200000-$820527F | Streamed one map word at a time | 21,120 |
| ACTORS | $8300000-$830047F | $8000-$847F | 1,152 |
| AMIRRB | $8302000-$830F63F | $12000-$1F63F | 54,848 |
| L1COL | $8210000-$8210A9F | $8500-$8F9F | 2,720 |
| L1BACK | $8220000-$82254FF | $5A800-$5FCFF | 21,760 |

The engine leaves 514 bytes before the loader and the loader ends
206 bytes before the screen. The loader, projection setup and rat
renderer use the same scratch area at different times.

| Bank 0 | Purpose |
|---|---|
| $2318, $2379 | PAL scheduler and interpolation |
| $2414-$2420 | Phase, previous coordinates, pose and display state |
| $2556-$2577 | Seventeen row pointers into L1COL |
| $2578-$257D | Probe coordinates, support material and index scratch |
| $257E, $25D3 | Material lookup and side check |
| $264A, $26BA | Downward and upward sweeps |
| $288F | Camera tracking |
| $29DD-$29E5 | Camera position, limits and horizontal direction |
| $2BAB, $2BC8 | Sky setup and rear page update |
| $2C9A | Foreground token writer |
| $2CB7-$2CBC | Street X, town offsets and last source column and row |
| $2CBD-$2CC9 | Rear span DMA descriptor |
| $2CCA | Renderer entry |
| $30C0-$30CF | Foot heights for the 16 patrols |
| $3525-$3674 | Four 84-byte Ami strip tables |
| $38AF-$38B2 | World X and feet Y |
| $38B7-$38B8 | Previous world X |
| $38C4-$38E3 | Rat positions, low and high byte arrays |
| $38E4-$38F3 | Patrol directions |

| Chip RAM | Use |
|---|---|
| $12000-$1F63F | 214 Ami strips plus a guard, FCM $0480-$07D8 |
| $40000-$57FFF | 48 x 32 street tiles, FCM $1000-$15FF |
| $58000-$58F7F | 31 HUD glyphs with 31 solid sky guards, FCM $1600-$163D |
| $58F80-$58FFF | Two pinned fish glyphs, FCM $163E-$163F |
| $59000-$5A7FF | 32 projection rows of 96 words each |
| $5A800-$5C2FF | Five sky and 22 town directory pages |
| $5C300-$5FCFF | 232 background glyphs, FCM $170C-$17F3 |
| $5FD00-$5FFFF | 768 bytes free |

Each of the 29 rows occupies 192 bytes in the screen, clean page
and colour RAM (offsets $2000-$35BF). The HUD starts with a GOTOX
at $4000 and continues at $40C0. Colour attributes use $90, $00.
The H320 origin is seven logical pixels before the left border.

| Word slots in rows 1-25 | Purpose |
|---|---|
| 0-41 | GOTOX plus HUD tail in row 1, sky in 2-6, town in 7-24 and padding in 25 |
| 42-44 | Left guard for the rat compositor. Slot 44 becomes the street GOTOX |
| 45-85 | 40 or 41 foreground glyphs |
| 86-88 | Right guard |
| 89-93 | Ami GOTOX and four strip words |
| 94-95 | Closing GOTOX and transparent glyph |

Blank cells use FCM $16A3. The first directory page uses just 82
bytes, leaving $5A880-$5A8FF zero. The second of those two zero
glyphs stays clear at every Y offset. This also keeps shifted padding
reads away from DOS RAM below $12000. See [Stage 2h1 design](design.md).

# Stage 2h memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. The game uses
the original 96 KiB street cache and puts Ami's RRB strips in bank 1.

| Bank 0 | Purpose |
|---|---|
| $FA-$FB | Indirect pointer, saved on entry and restored on exit |
| $2001-$200C | BASIC SYS stub |
| $2100-$3938 | Engine, RRB and exit routines, palette, descriptors and state |
| $3B00-$3F19 | Loader and transfer descriptors |
| $4000-$54D7 | 29 screen rows, 184 bytes each. Visible start at $4006 |
| $5500-$69D7 | Clean page with inactive RRB entries |
| $6C00-$7BFF | Four rat buffers, FCM words $01B0-$01EF |
| $7C00-$7E3F | Shared scratch for loader, projection setup and one rat pose |
| $8000-$847F | Two 24 × 24 rat poses |
| $8500-$8F9F | L1COL, 160 x 17 metatiles, one byte each |
| $9700-$A2FF | 1,536 cached logical tile IDs |
| $A300-$A35F | 48 world column tags |
| $A360-$A3FF | Padding cleared with the tag pages |
| $A400-$A4B4 | 144 palette bytes, 33 VIC bytes, CIA port and direction, $FA-$FB |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800CABF | Streamed into the cache | 51,904 |
| L1MAP | $8200000-$820527F | Streamed one map word at a time | 21,120 |
| ACTORS | $8300000-$830047F | $8000-$847F | 1,152 |
| AMIRRB | $8302000-$830F63F | $12000-$1F63F | 54,848 |
| L1COL | $8210000-$8210A9F | $8500-$8F9F | 2,720 |

The engine leaves 455 bytes before the loader and the loader ends
230 bytes before the display. The loader, cache projection setup
and rat renderer reuse the aligned scratch area at different times.
L1COL stays in bank 0 during play. The loader verifies the copy and
the assembler checks both ends against the rat poses and tile tags.

| Bank 0 | Purpose |
|---|---|
| $240A | PAL scheduler entry |
| $2506-$2512 | Phase, previous low bytes, pose, scratch and display coordinates |
| $2648-$2669 | Seventeen low and high byte pointers into L1COL |
| $266A-$266F | Probe X and Y, support material and index scratch |
| $2670 | Material lookup entry |
| $26C5 | Side collision check |
| $273C, $27AC | Downward and upward sweeps |
| $2981 | Camera tracking entry |
| $2ACF-$2AD2 | Camera X and Y in world pixels |
| $2AD3-$2AD6 | Camera limits of 2240 and 64 |
| $2AD7 | Horizontal tracking direction |
| $30CA-$30D9 | Foot height for each of the 16 patrols |
| $3560-$36AF | Four 84-byte Ami strip tables |
| $38EA-$38ED | Ami's world X and feet Y, both 16-bit words |
| $38F2-$38F3 | Previous world X |
| $38FF-$391E | Sixteen rat positions in separate low and high byte arrays |
| $391F-$392E | Patrol directions |

AMIRRB stores 214 pages of 256 bytes plus one 64-byte guard. The build
and assembler check the generated size against the $1F800 boundary.
There are 448 unused bytes before the colour window.

Ami occupies FCM words $0480-$07D8. The final $07D8 is a transparent
guard. This keeps the DOS area $10000-$11FFF, colour window
$1F800-$1FFFF and ROM banks $20000-$3FFFF clear.

| Chip RAM | Use |
|---|---|
| $40000-$57FFF | 48 × 32 street tiles, FCM words $1000-$15FF |
| $58000-$587FF | 32 pinned HUD and font entries |
| $58800-$58A7F | 10 pinned fish glyphs |
| $59000-$5A7FF | 32 projection rows of 96 words each |

The visible width is 89 words after three hidden guard words. The
first HUD entry is at $4006 and the wrapped HUD entry is at $4110.
Ami's first possible GOTOX is at $4162. Colour RAM offsets $2000-$34D7
hold the attributes. The two HUD tokens use $2000 and $210A. Rows
1-25 each have GOTOX attributes at offsets 164 and 174 from the
start of the visible row. See [Stage 2h design](design.md).

# Stage 2g memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. The game uses
the original 96 KiB street cache and puts Ami's RRB strips in bank 1.

| Bank 0 | Purpose |
|---|---|
| $FA-$FB | Indirect pointer, saved on entry and restored on exit |
| $2001-$200C | BASIC SYS stub |
| $2100-$38D9 | Engine, RRB and exit routines, palette, descriptors and state |
| $3B00-$3F03 | Loader and transfer descriptors |
| $4000-$54D7 | 29 screen rows, 184 bytes each. Visible start at $4006 |
| $5500-$69D7 | Clean page with inactive RRB entries |
| $6C00-$7BFF | Four rat buffers, FCM words $01B0-$01EF |
| $7C00-$7E3F | Shared scratch for loader, projection setup and one rat pose |
| $8000-$847F | Two 24 × 24 rat poses |
| $9700-$A2FF | 1,536 cached logical tile IDs |
| $A300-$A35F | 48 world column tags |
| $A360-$A3FF | Padding cleared with the tag pages |
| $A400-$A4B4 | 144 palette bytes, 33 VIC bytes, CIA port and direction, $FA-$FB |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800B4BF | Streamed into the cache | 46,272 |
| L1MAP | $8200000-$820527F | Streamed one map word at a time | 21,120 |
| ACTORS | $8300000-$830047F | $8000-$847F | 1,152 |
| AMIRRB | $8302000-$830F63F | $12000-$1F63F | 54,848 |

The loader moved up to make room for the world and camera code.
The engine leaves 550 bytes before the loader and the loader ends
252 bytes before the display. The loader, cache projection setup
and rat renderer reuse the aligned scratch area at different times.

| Bank 0 | Purpose |
|---|---|
| $240A | PAL scheduler entry |
| $2506-$2512 | Phase, previous low bytes, pose, scratch and display coordinates |
| $2866 | Camera tracking entry |
| $29B4-$29B7 | Camera X and Y in world pixels |
| $29B8-$29BB | Camera limits of 2240 and 64 |
| $29BC | Horizontal tracking direction |
| $3501-$3650 | Four 84-byte Ami strip tables |
| $388B-$388E | Ami's world X and feet Y, both 16-bit words |
| $3893-$3894 | Previous world X |
| $38A0-$38BF | Sixteen rat positions in separate low and high byte arrays |
| $38C0-$38CF | Patrol directions |

AMIRRB stores 214 pages of 256 bytes plus one 64-byte guard. The build
and assembler check the generated size against the $1F800 boundary.
There are 448 unused bytes before the colour window.

Ami occupies FCM words $0480-$07D8. The final $07D8 is a transparent
guard. This keeps the DOS area $10000-$11FFF, colour window
$1F800-$1FFFF and ROM banks $20000-$3FFFF clear.

| Chip RAM | Use |
|---|---|
| $40000-$57FFF | 48 × 32 street tiles, FCM words $1000-$15FF |
| $58000-$587FF | 32 pinned HUD and font entries |
| $58800-$58A7F | 10 pinned fish glyphs |
| $59000-$5A7FF | 32 projection rows of 96 words each |

The visible width is 89 words after three hidden guard words. The
first HUD entry is at $4006 and the wrapped HUD entry is at $4110.
Ami's first possible GOTOX is at $4162. Colour RAM offsets $2000-$34D7
hold the attributes. The two HUD tokens use $2000 and $210A. Rows
1-25 each have GOTOX attributes at offsets 164 and 174 from the
start of the visible row. See [Stage 2g design](design.md).

# Stage 2f2 memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. The game uses
the original 96 KiB street cache and puts Ami's RRB strips in bank 1.

| Bank 0 | Purpose |
|---|---|
| $FA-$FB | Indirect pointer, saved on entry and restored on exit |
| $2001-$200C | BASIC SYS stub |
| $2100-$36B0 | Engine, RRB and exit routines, palette, descriptors and state |
| $3700-$3B04 | Loader and transfer descriptors |
| $3C00-$3E3F | Shared scratch for loader, projection setup and one rat pose |
| $4000-$54D7 | 29 screen rows, 184 bytes each. Visible start at $4006 |
| $5500-$69D7 | Clean page with inactive RRB entries |
| $6C00-$7BFF | Four rat buffers, FCM words $01B0-$01EF |
| $8000-$847F | Two 24 × 24 rat poses |
| $9700-$A2FF | 1,536 cached logical tile IDs |
| $A300-$A35F | 48 world column tags |
| $A360-$A3FF | Padding cleared with the tag pages |
| $A400-$A4B4 | 144 palette bytes, 33 VIC bytes, CIA port and direction, $FA-$FB |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800B4BF | Streamed into the cache | 46,272 |
| L1MAP | $8200000-$820527F | Streamed one map word at a time | 21,120 |
| ACTORS | $8300000-$830047F | $8000-$847F | 1,152 |
| AMIRRB | $8302000-$830F63F | $12000-$1F63F | 54,848 |

The frame scheduler starts at $23F8. Its phase, previous coordinates,
previous pose, arithmetic scratch and displayed coordinates occupy
$24E2-$24EC. The four 84-byte strip tables are at $32EC-$343B.
There are 79 bytes left between the engine and the loader.

AMIRRB stores 214 pages of 256 bytes plus one 64-byte guard. The build
and assembler check the generated size against the $1F800 boundary.
There are 448 unused bytes before the colour window.

Ami occupies FCM words $0480-$07D8. The final $07D8 is a transparent
guard. This keeps the DOS area $10000-$11FFF, colour window
$1F800-$1FFFF and ROM banks $20000-$3FFFF clear.

| Chip RAM | Use |
|---|---|
| $40000-$57FFF | 48 × 32 street tiles, FCM words $1000-$15FF |
| $58000-$587FF | 32 pinned HUD and font entries |
| $58800-$58A7F | 10 pinned fish glyphs |
| $59000-$5A7FF | 32 projection rows of 96 words each |

The visible width is 89 words after three hidden guard words. The
first HUD entry is at $4006 and the wrapped HUD entry is at $4110.
Ami's first possible GOTOX is at $4162. Colour RAM offsets $2000-$34D7
hold the attributes. The two HUD tokens use $2000 and $210A. Rows
1-25 each have GOTOX attributes at offsets 164 and 174 from the
start of the visible row. See [Stage 2f2 design](design.md).

# Stage 2f1 memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. The game uses
the original 96 KiB street cache and puts Ami's RRB strips in bank 1.

| Bank 0 | Purpose |
|---|---|
| $FA-$FB | Indirect pointer, saved on entry and restored on exit |
| $2001-$200C | BASIC SYS stub |
| $2100-$3593 | Engine, RRB and exit routines, palette, descriptors and state |
| $3700-$3B04 | Loader and transfer descriptors |
| $3C00-$3E3F | Shared scratch for loader, projection setup and one rat pose |
| $4000-$54D7 | 29 screen rows, 184 bytes each. Visible start at $4006 |
| $5500-$69D7 | Clean page with inactive RRB entries |
| $6C00-$7BFF | Four rat buffers, FCM words $01B0-$01EF |
| $8000-$847F | Two 24 × 24 rat poses |
| $9700-$A2FF | 1,536 cached logical tile IDs |
| $A300-$A35F | 48 world column tags |
| $A360-$A3FF | Padding cleared with the tag pages |
| $A400-$A4B4 | 144 palette bytes, 33 VIC bytes, CIA port and direction, $FA-$FB |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800B4BF | Streamed into the cache | 46,272 |
| L1MAP | $8200000-$820527F | Streamed one map word at a time | 21,120 |
| ACTORS | $8300000-$830047F | $8000-$847F | 1,152 |
| AMIRRB | $8302000-$830F63F | $12000-$1F63F | 54,848 |

The engine includes the four 84-byte strip tables at $31CF-$331E.
AMIRRB stores 214 pages of 256 bytes plus one 64-byte guard. The build
and assembler check the generated size against the $1F800 boundary.
There are 448 unused bytes before the colour window.

Ami occupies FCM words $0480-$07D8. The final $07D8 is a transparent
guard. This keeps the DOS area $10000-$11FFF, colour window
$1F800-$1FFFF and ROM banks $20000-$3FFFF clear.

| Chip RAM | Use |
|---|---|
| $40000-$57FFF | 48 × 32 street tiles, FCM words $1000-$15FF |
| $58000-$587FF | 32 pinned HUD and font entries |
| $58800-$58A7F | 10 pinned fish glyphs |
| $59000-$5A7FF | 32 projection rows of 96 words each |

The visible width is 89 words after three hidden guard words. The
first HUD entry is at $4006 and the wrapped HUD entry is at $4110.
Ami's first possible GOTOX is at $4162. Colour RAM offsets $2000-$34D7
hold the attributes. The two HUD tokens use $2000 and $210A. Rows
1-25 each have GOTOX attributes at offsets 164 and 174 from the
start of the visible row. See [Stage 2f1 design](design.md).

# Stage 2f memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. The game uses
the original 96 KiB street cache and puts Ami's RRB strips in bank 1.

| Bank 0 | Purpose |
|---|---|
| $FA-$FB | Indirect pointer, saved on entry and restored on exit |
| $2001-$200C | BASIC SYS stub |
| $2100-$33D0 | Engine, RRB and exit routines, palette, descriptors and state |
| $3700-$3B03 | Loader and transfer descriptors |
| $3C00-$3E3F | Shared scratch for loader, projection setup and one rat pose |
| $4000-$54D7 | 29 screen rows, 184 bytes each. Visible start at $4006 |
| $5500-$69D7 | Clean page with inactive RRB entries |
| $6C00-$7BFF | Four rat buffers, FCM words $01B0-$01EF |
| $8000-$847F | Two 24 × 24 rat poses |
| $9700-$A2FF | 1,536 cached logical tile IDs |
| $A300-$A35F | 48 world column tags |
| $A360-$A3FF | Padding cleared with the tag pages |
| $A400-$A4B4 | 144 palette bytes, 33 VIC bytes, CIA port and direction, $FA-$FB |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800B4BF | Streamed into the cache | 46,272 |
| L1MAP | $8200000-$820527F | Streamed one map word at a time | 21,120 |
| ACTORS | $8300000-$830047F | $8000-$847F | 1,152 |
| AMIRRB | $8302000-$830A83F | $12000-$1A83F | 34,880 |

Ami occupies FCM words $0480-$06A0. The final $06A0 is a transparent
guard. This keeps the DOS area $10000-$11FFF, colour window
$1F800-$1FFFF and ROM banks $20000-$3FFFF clear.

| Chip RAM | Use |
|---|---|
| $40000-$57FFF | 48 × 32 street tiles, FCM words $1000-$15FF |
| $58000-$587FF | 32 pinned HUD and font entries |
| $58800-$58A7F | 10 pinned fish glyphs |
| $59000-$5A7FF | 32 projection rows of 96 words each |

The visible width is 89 words after three hidden guard words. The
first HUD entry is at $4006 and the wrapped HUD entry is at $4110.
Ami's first possible GOTOX is at $4162. Colour RAM offsets $2000-$34D7
hold the attributes. The two HUD tokens use $2000 and $210A. Rows
1-25 each have GOTOX attributes at offsets 164 and 174 from the
start of the visible row. See [Stage 2f design](design.md).

# Stage 2e memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. The 96 KiB ring
occupies bank 4 and the lower half of bank 5. The VIC-IV reads the
same screen layout used in Stage 2d.

| Bank 0 | Purpose |
|---|---|
| $FA-$FB | Tile tag pointer during refill and screen pointer during composition |
| $2001-$200C | BASIC SYS stub |
| $2100-$35A8 | Engine, cache code and descriptors, tables, palette and apex poses at $3129-$35A8 |
| $3700-$3AF7 | Loader and transfer descriptors |
| $3C00-$3E3F | First 256 bytes for loading, then first 192 for projection setup, then 576 for poses |
| $4000-$5463 | Screen, VIC-IV start $4006, HUD at $4008 and $4116 |
| $5500-$6963 | Clean page, street cells at $5506 + 180 × row |
| $6C00-$7BFF | Four rat buffers, words $01B0-$01EF |
| $7C00-$7FFF | Ami's buffer, words $01F0-$01FF |
| $8000-$967F | ACTORS poses |
| $9700-$A2FF | 1,536 little-endian logical tile IDs |
| $A300-$A35F | 48 little-endian world column tags |
| $A360-$A3FF | Padding initialised to $FF with the tag pages |
| $A800-$BE7F | AMIAIR poses |

| SEQ file | Attic RAM | Use | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800B4BF | Source for glyph DMA | 46272 |
| L1MAP | $8200000-$820527F | 320 × 33 logical words | 21120 |
| ACTORS | $8300000-$830167F | Copied to $8000 | 5760 |
| AMIAIR | $8302000-$830367F | Copied to $A800 | 5760 |

| Chip RAM | Use |
|---|---|
| $40000-$57FFF | 48 columns × 32 rows × 64 bytes, FCM words $1000-$15FF |
| $58000-$587FF | 32 pinned atlas entries for text and HUD wrap, words $1600-$161F |
| $58800-$58A7F | 10 pinned fish glyphs from atlas entries 713–722, words $1620-$1629 |
| $59000-$5A7FF | 32 projection rows, each 96 words or 192 bytes |

For a world cell (x, y), DMA reads the logical word at
`$8200000 + 640*y + 2*x`. The source glyph is at
`$8000000 + 64*(word - $1000)`. Its physical destination is
`$40000 + 2048*(x % 48) + 64*(y - 1)` for y in 1–32.
No glyph crosses a bank. The two 16-bit counters `columnLoads` and
`tileLoads` count fills and actual ring transfers modulo 65,536.

Colour RAM offsets $2000-$3463 hold the screen attributes. The two
GOTOX attributes remain at $2000 and $210E. The DOS area $10000-$11FFF,
colour window $1F800-$1FFFF and ROM $20000-$3FFFF remain reserved.
See [cache design](design.md) and [Stage 2e tests](stage2e.md).

# Stage 2d memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. The screen and
clean copy each use 29 rows of 90 words. The VIC-IV reads 86 words per
row starting three words into the buffer. Rows 26–28 protect the lower
edge of partially visible actor blocks.

| Bank 0 | During startup | During play |
|---|---|---|
| $FA-$FB | System | Screen pointer |
| $2001-$200C | BASIC SYS stub | Unused |
| $2100-$332A | Engine, camera, tables and palette | Resident including apex poses at $2EAB-$332A |
| $3700-$3AE2 | Loader and descriptors | Unused |
| $3C00-$3CFF | KERNAL and DMA buffer | Pose scratch extends through $3E3F |
| $4000-$5463 | Free | Screen, VIC-IV start $4006, HUD at $4008 and $4116 |
| $5500-$6963 | Free | Clean page, street cells at $5506 + 180 × row |
| $6C00-$7BFF | Free | Four 16-tile rat buffers, words $01B0-$01EF |
| $7C00-$7FFF | Free | Ami's 16 tiles, words $01F0-$01FF |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$800B4BF | $40000-$4B4BF | 46272 |
| L1MAP | $8200000-$820527F | $50000-$5527F | 21120 |
| ACTORS | $8300000-$830167F | $8000-$967F | 5760 |
| AMIAIR | $8302000-$830367F | $A800-$BE7F | 5760 |

L1GFX holds 723 FCM glyphs, words $1000-$12D2. L1MAP has 33 rows of
320 little-endian words. Screen row r starts at
`$50000 + 640 * (floor(cameraY / 8) + r) + 2 * floor(camera / 8)`.
Rows 1–25 use 82 bytes each. At cameraY = 64 only rows 1–24 are copied.
At camera = 2240 each row uses 80 bytes. At the lower right the last
byte read is $5527F.

Colour RAM offsets $2000-$3463 hold the screen attributes. The first
GOTOX at $4006 uses $90,$00. The second at $4114 uses $98 and a row
mask at colour offsets $210E-$210F. The DOS area $10000-$11FFF,
colour window $1F800-$1FFFF and ROM $20000-$3FFFF remain reserved.
See [display details](design.md) and [Stage 2d tests](stage2d.md).

# Stage 2c memory map (historical)

All ranges are inclusive. SYS 8448 starts the loader. Only its transfer
buffer is reused by the game. The two screen buffers have a 96-byte pitch.

| Bank 0 | During startup | During play |
|---|---|---|
| $FA-$FB | System | Screen pointer |
| $2001-$200C | BASIC SYS stub | Unused |
| $2100-$313A | Engine, camera, tables and palette | Resident, including apex poses at $2CBB-$313A |
| $3700-$3AE2 | Loader and descriptors | Unused |
| $3C00-$3CFF | KERNAL and DMA buffer | Pose scratch extends through $3E3F |
| $4000-$495F | Free | 48 × 25 screen words, VIC-IV start $4006, HUD text $4008 |
| $4A00-$535F | Free | Clean copy, map data at $4A06 + 96 × row for rows 1–24 |
| $6C00-$7BFF | Free | Four 16-tile rat buffers, words $01B0-$01EF |
| $7C00-$7FFF | Free | Ami's 16 tiles, words $01F0-$01FF |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000–$800A47F | $40000–$4A47F | 42112 |
| L1MAP | $8200000–$8203E7F | $50000–$53E7F | 16000 |
| ACTORS | $8300000–$830167F | $8000–$967F | 5760 |
| AMIAIR | $8302000–$830367F | $A800–$BE7F | 5760 |

The four SEQ files and their addresses are unchanged from Stage 2b.
The atlas holds 658 FCM glyphs, words $1000-$1291. The first map byte
for playfield row r is $50000 + 640r + 2 × floor(camera / 8). At the
right limit the last copy ends exactly at $53E7F.

Colour RAM offsets $2000-$295F cover 2,400 bytes starting at the first
displayed cell. The first attribute pair is $90,$00 for the HUD GOTOX.
The DOS area $10000-$11FFF, colour window $1F800-$1FFFF and ROM
$20000-$3FFFF remain reserved. See [Stage 2c tests](stage2c.md).

# Stage 2b memory map (historical)

Addresses are inclusive. SYS 8448 starts the one-shot loader. It checks all four
transfers, then the first frame reclaims the loader area.

| Bank 0 | During startup | During play |
|---|---|---|
| $FA–$FB | System | Screen pointer |
| $2001–$200C | BASIC SYS stub | Unused |
| $2100–$2EA6 | Engine, tables, palette and two apex poses | Resident |
| $3000–$33E2 | Loader overlay | Screen $3000–$37CF (40 × 25 words) |
| $3C00–$3CFF | KERNAL and DMA buffer | Pose scratch $3C00–$3E3F |
| $4000–$47CF | Free | Clean copy of the current view |
| $7400–$7FFF | Free | Rat 0, rat 1 and Ami, 16 tiles each |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000–$800A47F | $40000–$4A47F | 42112 |
| L1MAP | $8200000–$8203E7F | $50000–$53E7F | 16000 |
| ACTORS | $8300000–$830167F | $8000–$967F | 5760 |
| AMIAIR | $8302000–$830367F | $A800–$BE7F | 5760 |

L1GFX holds 658 FCM glyphs, words $1000–$1291. L1MAP consists of 25 rows
of 320 little-endian words. The first byte of column 40n in row r is at
$50000 + 640r + 80n. Each copy stays within a single bank. The loader
sets the chip bank on both destination and checksum source, including
the switch back to bank 0 for the two pose files.

Colour RAM offsets $2000–$27CF hold the 1,000 attribute pairs. The DOS
area $10000–$11FFF, colour window $1F800–$1FFFF and ROM $20000–$3FFFF
remain reserved. No cache eviction or mid-game loading is needed.

# Stage 2a memory map (historical)

All ranges are inclusive. SYS 8448 starts the one-shot loader with KERNAL
services available. Only after validation does the game reclaim the overlay.

| Bank 0 | During startup | During play |
|---|---|---|
| $FA-$FB | Reserved for system | Screen pointer |
| $2001-$200C | BASIC SYS stub | Unused |
| $2100-$2F0E | Entry, game code, tables, palette and two apex frames | Resident game |
| $3000-$33D5 | Loader, descriptors, strings and expected checksums | Screen extends through $37CF |
| $3800-$3BE7 | Free | Current street map |
| $3C00-$3CFF | 256-byte KERNAL and DMA buffer | Pose buffer extends through $3E3F |
| $7400-$7FFF | Free | Composited rat and cat tiles |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$80033BF | $4000-$73BF | 13248 |
| L1MAP | $8200000-$8200F9F | $9800-$A79F | 4000 |
| ACTORS | $8300000-$830167F | $8000-$967F | 5760 |
| AMIAIR | $8302000-$830367F | $A800-$BE7F | 5760 |

Colour RAM offset $2000-$27CF holds 1,000 FCM attribute pairs.
Keep $10000-$11FFF (DOS), $1F800-$1FFFF (colour window) and
$20000-$3FFFF (ROM) out of the allocation plan. Stage 2a does not
use banks 1, 4 or 5. The proposed scrolling cache must respect these
exclusions when it is implemented.

The original disk test below is historical.

# Memory map (Stage 0)



All addresses are 28-bit physical addresses. As in WorldFight65 and ShooterMega65, the program keeps

BASIC's SYS memory map (RAM below `$C000`, I/O at `$D000`, KERNAL above) and returns to BASIC.

BASIC's screen RAM, colour RAM `$0000â€“$0FFF` and RAM below `$2000` are never written.

`$20000â€“$3FFFF` is ROM and never a data target.



## Bank 0



| Address | Use |

|---|---|

| `$2001â€“$2010` | BASIC stub `BANK 0:SYS 8224` |

| `$2020â€“$20B2` | Stage 0 code and texts (guard: below `$A000`) |



## Planned (not used yet)



| Area | Use |

|---|---|

| bank 0, 64-byte aligned | Ami's sprite blocks: 24 Ã— 192 bytes = 4,608 bytes (`build/gen/ami_sprites.inc`) |

| palette entries 16â€“31 | Ami's 16 sprite colours (0 = transparent), if the hardware test confirms the palette bank |

| chip RAM banks 4/5 | level tiles, screen and colour buffers |

| attic RAM | levels, music |
