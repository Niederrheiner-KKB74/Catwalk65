# Stage 4f - More room for the game

[CW65-4F.D81](../releases/stage4f/CW65-4F.D81) | [Build and controls](../releases/stage4f/README.md) | [Memory map](memory_map.md) | [Stage 4e6 routes](stage4e6.md)

Stage 4f is ready for PAL MEGA65 testing. Stage 4e6 remains the
hardware-confirmed baseline. The four routes, their 6:30 clocks,
two rides and two paw releases per world are unchanged.

## Space recovered

| Resource | 4e6 | 4f | Gain |
|---|---:|---:|---:|
| Space before active terrain | 230 B | 1,397 B | 1,167 B |
| Usable resident growth including PRG placement | 189 B | 1,397 B | 1,208 B |
| Space after the running loader | 215 B | 274 B | 59 B |
| Active terrain | 1,792 B | 1,024 B | 768 B |
| CATWALK.PRG | 20,292 B | 19,834 B | 458 B |
| CORE and LEVEL1 on disk | 451,686 B | 433,029 B | 18,657 B |
| Raw WZ inputs | 2,253,796 B | 2,119,268 B | 134,528 B |
| Free D81 blocks | 1,300 | 1,375 | 75 |
| Free Attic RAM | 6,129,843 B | 6,265,198 B | 135,355 B |

The first two rows measure overlapping limits. The loader image follows
the resident program inside the PRG, and both must fit below the boot
overlay. The contiguous block at the end of Attic RAM remains 4,922,240
bytes. Most of the newly available Attic space is in earlier banks.

The disk now stores just the playable 4,096 pixels of the street.
The 3,991 unique tiles and 64 HUD cells fit in four banks. Two bands
of 512 columns replace the old double-width map. The original slot
numbers for patrols and pickups keep saved positions and animations
consistent. All four worlds still load together at startup.

All worlds share the same 1 KiB terrain format. Repeated groups of
four metatiles share one entry. Climbing only probes for grips when
needed. The guide and other actors share more code, and the loader
uses the actor workspace until play starts. Keep CATWALK, CORE and
LEVEL1 together on the same disk because the CWLV format is now v7.

## Comparison with Stage 4e6

A separate build of the hardware baseline reproduced its published
disk. The comparison validates the reference D81 hash and uses each
build's own symbols, disk reader and assembled routines. Decoding the
maps produced identical pixels and terrain for all 196,608 playable
8×8 cells across the four worlds.

Replaying the same joystick input for 11,952 PAL frames matched the
recorded game state in every comparison window, including Ami's pose
and position, the view, rides, enemies, health, time and score. The
run reached home with three lives, nine hearts and 10,760 points.
The test also checks the intro and return to the title.

| World | 4e6 py65 cycles | 4f py65 cycles | Change |
|---|---:|---:|---:|
| Forest | 10,828,192 | 10,759,075 | −0.64% |
| Courtyards | 12,095,115 | 12,022,156 | −0.60% |
| Street | 16,470,827 | 16,146,165 | −1.97% |
| Gardens | 11,724,991 | 11,668,065 | −0.49% |

The counts cover simulation and projection calls in py65. Rendering,
DMA timing and the real PAL frame budget require separate checks.

The cold-start harness simulates KERNAL and DMA, reads all 39 members
and rejects 144 malformed headers. Separate tests cover 13 malformed
WZ streams, missing Attic RAM, a missing CORE, a truncated LEVEL1
header and a bad checksum. The SYS return test covers both cases of X
in five states, including held keys.

### Repeat the comparison

Set KICKASS_JAR to an absolute path as described in the build notes.
From the Stage 4f repository root, use a separate worktree for 4e6.

```sh
git worktree add --detach ../Catwalk65-reference stage4e6-stable
(cd ../Catwalk65-reference && python3 tools/build.py)
python3 tools/build.py
cd build
python3 ../tools/verify_4f.py ../../Catwalk65-reference/build
python3 ../tools/verify_memory.py
python3 ../tools/verify_storage.py
python3 ../tools/verify_collision.py
python3 ../tools/verify_exit.py
```

## PAL MEGA65 checklist

1. Mount CW65-4F.D81 in drive 8. Check the directory for CATWALK65 4F
   and ID 4F. After `LOAD "CATWALK",8` and `RUN`, check for
   `CATWALK65 4F - ATTIC OK` and the sleeping cats.
2. Start the story with fire 1 on joystick port 2. Check the glowing
   flap, Toffi waking up, and the first chestnut in the forest.
3. In both halves of each world, board a moving platform, ride it
   without steering and open a path with the paw. Try climbing directly
   from a jump, jumping off and grabbing again. Check downward views,
   ducking under a bird and landing after a drop.
4. Save at a basket and retry. Visit a hidden room, collect an item
   and return. Check the pickups, broken objects and score.
5. Cross from the courtyards to the street, follow Toffi on both
   climbs and watch for missing tiles or wrong colours near the
   midpoint and the far exit. Continue to the gardens and return home.
6. Use M and the keys 1 to 4 at the armchair to revisit the worlds
   out of order. Check that the street still has its own graphics.
7. Press X during play. From BASIC, enter `RUN` again with the same
   disk mounted. Repeat from the armchair and check for a clean start.
