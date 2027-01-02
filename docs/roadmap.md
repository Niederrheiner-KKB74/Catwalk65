# Catwalk65 roadmap

The owner agreed to this sequence on 2026-12-19. [Stage 8g](stage8g.md)
is the hardware-confirmed baseline. The [memory and disk study](stage3h-memory.md)
led to the RAM layout in [Stage 3h1](stage3h1.md). Stage 3j introduced
the two data files and the revised game rules.

## Stage 3 — Cat movement and game rules

| Stage | Goal |
|---|---|
| 3a | Wall jumps and controlled slides on marked walls |
| 3a1 | Wall contact, sliding and push-off animation |
| [3b](stage3b.md) | Climbing on flowering trellises |
| [3c](stage3c.md) | Crouching and sneaking |
| [3d](stage3d.md) | Enemy behaviour and additional enemy types |
| [3d1](stage3d1.md) | Continuous crow dive, bank and return to the balcony |
| [3e](stage3e.md) | Optional biscuits, fish and yarn in all eight streets |
| [3e1](stage3e1.md) | Transparent pickup backgrounds |
| [3e2](stage3e2.md) | Fish and yarn resting on awnings and balconies |
| [3f](stage3f.md) | Nine lives, damage, healing and street restarts |
| [3g](stage3g.md) | Sleeping spots as checkpoints |
| [3g1](stage3g1.md) | Remove basket badges and keep the active checkpoint indicator in the HUD |
| [3h](stage3h.md) | HUD and scoring for biscuits, fish and yarn |
| [3h1](stage3h1.md) | Share identical collision rows and move the display buffers |
| [3i](stage3i.md) | Trial four sleeping spots in alternate streets and assess the 50/100/200 point values on hardware |
| [3j](stage3j.md) | One level, one basket, 3 lives, 9 hearts, 5 minutes, new pickups, stuns, CORE and LEVEL1 |

## Stage 4 — Multiple levels

| Stage | Goal |
|---|---|
| [4a](stage4a.md) | Test build with two selectable CWLV v1 levels, validated gameplay records and one shared CORE |
| [4a1](stage4a1.md) | Visible level selection, return to title and distinct hearts. Confirmed on hardware |
| [4b](stage4b.md) | Automatic progression to Level 2 with score, lives and hearts. Confirmed on hardware |
| [4b1](stage4b1.md) | Dedicated loading screen for automatic and manual level changes. Confirmed on hardware |
| [4c](stage4c.md) | Shared street tiles, backdrop and enemy profiles in CWLV v2. Confirmed on hardware |
| [4d](stage4d.md) | Blocked streets, wall jumps, window sills, pots, folding escapes and landing visibility. Confirmed on hardware |
| [4d1](stage4d1.md) | Facade-aligned platforms, alley ascent and persistent pots. Previous test |
| [4d2](stage4d2.md) | Storefronts, regular storeys, two graded climbs and visible landings. Previous test |
| [4d3](stage4d3.md) | Walkable roofs, one-platform drops, airborne trellis catches and jumps. Previous test |
| [4d4](stage4d4.md) | Delayed look down, construction barriers, dry entrances and shop-specific furniture. Previous test |
| [4d5](stage4d5.md) | RRB flowerpot, persistent shards, rat gait, masonry and lettering. Previous test |
| [4d6](stage4d6.md) | Rat foot contact tied to patrol distance. Previous test |
| [4d7](stage4d7.md) | Animated street life, shop details and residential facades. Confirmed on hardware |
| [4d8](stage4d8.md) | Eight falling hazards and twelve swattable pots hiding five biscuits per level. Hardware test |
| [4d9](stage4d9.md) | One 8192-pixel street, more birds and ten points per pot. Earlier test |
| [4d10](stage4d10.md) | Compact collision data and loader, 3,668 bytes available for code. Confirmed on hardware |
| [4d11](stage4d11.md) | Cartons, spring lids, drainpipes, laundry lines, delivery vans, rat holes and a bonus cellar. Confirmed on hardware |
| [4d12](stage4d12.md) | Animated fish, biscuits and toy coils, upper cellar window, smaller rat holes and higher crow perches. Confirmed on hardware |
| [4d13](stage4d13.md) | Toffi demonstrates the climbs. Bicycle rack crows return and EIS dives give Ami more time to duck. Confirmed on hardware |
| [4d14](stage4d14.md) | Toffi demonstrates wall jumps in all four alleys. Centred camera and 6:30 clock. Confirmed on hardware |
| [4d15](stage4d15.md) | Reclaim 2 KiB for resident code. Add the tea stalls and refine windows, shops and street details. Confirmed on hardware |
| [4e](stage4e.md) | The glowing cat flap, forest, courtyards, the full street as world 3, gardens and homecoming. Confirmed on hardware |
| [4e1](stage4e1.md) | Keep Ami and diving crows visible. Limit the look down without pausing play. Confirmed on hardware |
| [4e2](stage4e2.md) | Garden passage, portraits on the cat flap, three bird species, springs, breakaway ledges, folding bridges and hidden rooms. Confirmed on hardware |
| [4e3](stage4e3.md) | Garden swing, breakables and ground predators. Confirmed on hardware |
| [4e4](stage4e4.md) | Moving platforms and Toffi in the opening and closing scenes. Confirmed on hardware |
| [4e5](stage4e5.md) | Smoother platform rides and revised routes. Confirmed on hardware |
| [4e6](stage4e6.md) | Four 4,096-pixel worlds with two rides and two paw releases each. Confirmed on hardware |
| [4f](stage4f.md) | Smaller street and terrain maps, compact boot loader and regression tests. Confirmed on hardware |

### Level design pass

The [4d4 hardware checklist](stage4d4.md) covers the mandatory climbs,
optional upper route, pot warnings and both descents. Check whether
the arrow and red knot communicate the required inputs, particularly
when approaching a gate for the first time. Verify the downward scan
and return with both jump controls before laying out additional worlds.

## Stages 5 to 7

| Stage | Goal |
|---|---|
| [5a](stage5a.md) | Four-SID music and effects, two sampled calls for Ami. Confirmed on physical MEGA65 hardware |
| [5b](stage5b.md) | Four world themes, a calmer home theme, animal calls, bridges and moving platforms. Confirmed on physical MEGA65 hardware |
| [5c](stage5c.md) | Quieter calls for Ami, five land animal sounds and seven canopy hazards. Confirmed on physical MEGA65 hardware |
| [5d](stage5d.md) | 50 Hz SID arrangement of *Auf Samtpfoten* in the courtyards. Confirmed on physical MEGA65 hardware |
| [5e](stage5e.md) | 50 Hz SID arrangement of *Grüne Welle* in the street. Confirmed on physical MEGA65 hardware |
| [5f](stage5f.md) | First 50 Hz SID arrangement of *Blattlicht* in the forest |
| [5f1](stage5f1.md) | Lower triangle melody and two sustained harmony parts per side in the forest. Confirmed on physical MEGA65 hardware |
| [5g](stage5g.md) | Redrawn forest canopy and the garden theme *Noch ein Zaun*. Confirmed on physical MEGA65 hardware |
| [5h](stage5h.md) | Make space for presentation and game flow. 2,221 bytes available for resident code. Confirmed on physical MEGA65 hardware |
| [6a](stage6a.md) | Presentation and game flow. Title, chapter selection and two pages of controls and tips. Confirmed on physical MEGA65 hardware |
| [6b](stage6b.md) | Illustrated chapter transitions, retries, game over and homecoming. Confirmed on physical MEGA65 hardware |
| [6b1](stage6b1.md) | Courtyard pot warning, finer lettering and homecoming portraits. Confirmed on physical MEGA65 hardware |
| [6c](stage6c.md) | Revised portraits and live comparison of two courtyard SID mixes. Confirmed on physical MEGA65 hardware |
| [6d](stage6d.md) | Live comparison of the two street mixes of *Grüne Welle*. Superseded by 6d1 |
| [6d1](stage6d1.md) | Remove the high run over the closing street melody. Superseded by 6e |
| [6e](stage6e.md) | Introduce CW6 playback with *Pfoten im Moos* in the forest |
| [6f](stage6f.md) | Six-voice music for the armchair, courtyards and street. Confirmed on physical MEGA65 hardware |
| [6g](stage6g.md) | *Sommerwind* in the gardens completes the five CW6 defaults. Confirmed on physical MEGA65 hardware |
| [6h](stage6h.md) | Four-level quality pass covering contact, rendering, water recovery, swing drops and the apple warning. Confirmed on physical MEGA65 hardware |
| [7](stage7.md) | Version 1.0 RC1, player controls, illustrated German manual and release checks. Superseded by RC2 |
| [7a](stage7a.md) | Version 1.0 RC2, upright garden apples with a two-pixel warning. Confirmed on physical MEGA65 hardware |
| [1.0](../releases/v1.0/) | Final PAL disk from Stage 7a, illustrated German manual, quick start and checksums |

## Stage 8 — Preparing version 1.1

| Stage | Goal |
|---|---|
| [8a](stage8a.md) | Profile the unchanged 1.0 disk across all four chapters. Test extra pose capacity separately. Confirmed on hardware, 78 logical PAL lines in the street test |
| [8b](stage8b.md) | Ami sits, licks her paw and washes her face after four seconds at rest. Immediate input response and basket priority. Confirmed on hardware, 81 logical PAL lines in the street test |
| [8c](stage8c.md) | Toffi greets Ami, looks towards the next sill, calls before wall jumps and sniffs out the café vent. Confirmed on hardware, 76 logical PAL lines in the street test |
| [8d](stage8d.md) | Background activity at 99 locations across all four chapters. Four new CORE banks and a separate PAL clock. Confirmed on hardware, 81 logical PAL lines in the street test |
| [8e](stage8e.md) | Chapter results, up to five paw prints, 110 collectibles and six awards. Hardware confirmed at 84 logical PAL lines |
| [8f](stage8f.md) | Top five with initials, chapter bests, rooms, paw prints and medals. Two alternating SEQ files on drive 8. Hardware confirmed at 84 logical PAL lines |
| [8g](stage8g.md) | Untimed exploration and time trials with separate chapter and journey records. Both modes confirmed on hardware. Classic street test measured 85 logical PAL lines |
| [8h](stage8h.md) | 1.1 RC1 with faster background compositing, a version label, illustrated manual, profile transfer and complete PAL regression runs. Hardware test pending |

[Release history](../README.md) · [Hardware approval](stable-tags.md)
