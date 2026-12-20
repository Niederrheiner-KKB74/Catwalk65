# Catwalk65 roadmap

The owner agreed to this sequence on 2026-12-19. [Stage 4c](stage4c.md)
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
| 4d | Redesign the route, integrate platforms with buildings and test [flowerpots](stage3j-pots.md) |
| 4e | Additional worlds |
| 4f | Memory optimisation and hardware tests |

### Level design pass

Lay out the route and the buildings together. Put awnings above shop
fronts, balconies at doors and kick walls against solid masonry. Each
wall jump needs a visible destination and a reason to take that path.
Test each descent from the point where the player must commit.

Ami's feet can settle at screen Y = 152. A landing 56 pixels lower then
starts at Y = 208, outside the 200-pixel frame. Test the actual camera
after arriving from either direction. Show a safe landing edge before
takeoff by moving the platform or previewing the lower route. Keep a
visible path home even when optional high rewards are skipped.

Prototype one warning and falling pot at a visible window. Also test a
pot that can be swatted to uncover one of the five biscuits. Keep the
start and midpoint safe. See [placement and rendering limits](stage3j-pots.md).

## Stages 5 to 7

| Stage | Goal |
|---|---|
| 5 | Music and sound |
| 6 | Presentation and game flow |
| 7 | Final testing and release of version 1.0 |

[Release history](../README.md) · [Hardware approval](stable-tags.md)
