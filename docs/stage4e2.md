# Stage 4e2 · The garden path

[CW65-4E2.D81](../releases/stage4e2/CW65-4E2.D81) · [Hardware checklist](../releases/stage4e2/README.md) · [Memory map](memory_map.md)

Confirmed on a physical MEGA65 at `398716e1dd0d4fcedeff4f68a1a62efaff081955`.
The hardware test revealed black rectangles left by fish in the orangery.

## Two landmarks on the way home

At the end of the street, the path between the roses leads through
an open gate into the gardens. Reach the passage at pavement height
to continue. The heart door is gone.

![Ami approaching the rose arch at the end of the street](img/stage4e2-passage.png)

Look for the portraits on the cat flap at the end of the gardens.
Ami has blue eyes. Toffi is a little larger with a darker mask and
light green eyes. The same portraits appear [inside after Ami returns](img/stage4e2-home.png).

![Ami and Toffi on the garden door](img/stage4e2-garden-flap.png)

## From a running jump to a paw strike

| World | New flier | Spring | Breakaway ledge | Secret room |
|---|---|---|---|---|
| Forest | Owl | Spotted mushroom | Split log | [Root hollow](img/stage4e2-forest-den.png) |
| Courtyards | Magpie | Sprung cushion | Slatted fruit crate | [Bicycle workshop](img/stage4e2-yard-den.png) |
| Gardens | Jay | Curled leaf | Bundle of twigs | [Orangery](img/stage4e2-garden-den.png) |

Each of these worlds has four birds in addition to the eight ground
patrols. Watch for the warning and duck while the bird sweeps past.
A paw strike stuns it for three seconds and awards 50 points. The
bird then returns to its perch. The camera keeps following the rules
from [4e1](stage4e1.md).

Jump from the double chevrons for extra height. A cracked ledge
starts giving way as soon as Ami lands. The top stops supporting her
after half a second and the fragments settle below.

After the basket, approach the red knot from the left. Face it,
swat it with fire 1 and jump when the bridge lies flat. The deck
spans 80 pixels. The three bridges sit at different heights, with
timber rungs in the forest, metal in the courtyards and green slats
in the gardens.

![Ami crossing the folding bridge in the forest](img/stage4e2-forest-deck.png)

## A detour for three golden fish

Search at ground level just past the basket. Press down alone at the
small opening. Entering a room pauses the outside patrols. The clock
keeps running. Collect three animated gold fish worth 250 points each
and climb back to the opening at the top right. Press down again to
return. Collected fish stay collected on a second visit and after
a retry in the same world.

![Ami in the bicycle workshop in the courtyards](img/stage4e2-yard-den.png)

## Verification

Run the following checks from `build/` after `python tools/build.py`
at the repository root.

- `verify_trails.py` follows a continuous joystick replay through the
  intro, all four worlds, the three new decks and the return home.
  It finishes with 10,610 points, three lives and nine hearts. The
  landing strip is visible before each of the 90 descents.
- `verify_trail_actions.py` checks the spring edges, screen words for
  all four breakaway poses, the ten bridge steps, the two approach
  directions for each dive, contact, ducking, swats and all 69 poses.
- `verify_hideouts.py` checks the openings, atlas, 24 rows, Ami's RRB
  pose, fish animation and score, return, re-entry and timeout.
- `verify_storage.py` reconstructs all 172,032 map cells from the disk.
  `verify_loader.py` exercises cold boot, malformed headers, stream
  errors and recovery. `verify_exit.py` checks BASIC return.
- The images here are separate PAL Xemu captures. Use `--passage`,
  `--garden-flap`, `--forest-deck`, `--forest-den`, `--yard-den` and
  `--garden-den` with `tools/xemu_smoke.py` to reproduce them. The
  continuous replay uses CPU emulation with simulated DMA.
