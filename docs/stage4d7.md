# Stage 4d7 - Street life

Confirmed on a physical MEGA65 on 2026-12-20 at `94744b6aa2087d0dc2d048c9df3b5ce8418b6e76`.

[Stable disk](../releases/stage4d7/CATWALK65.D81) · [Controls and build instructions](../releases/stage4d7/README.md)

From the first awning, watch the bench outside the bookshop. Two
pigeons take off six simulation ticks apart. They also react to Ami
approaching from the right. Passing high overhead leaves them alone.
Each bench stays empty until the next life or level start.

![Approach to the bookshop](img/stage4d7-pigeons.gif)

## Where to look

- At the bakery, steam curls above the cup. A butterfly visits the
  flower shop. In Level 2 the first shop sells flowers.
- Watch the lamps at the red and white barriers. A loose newspaper
  tumbles along the bookshop pavement. Look for a neighbour waving
  through a window over the shop.
- On the roof, look for dishes and aerials by the roof hatch. Walk
  down past the framed posters beside the iron stair.
- Climb high near the cafe. A shirt, a towel and another shirt flutter
  on a line across the alley. A leaf drifts from the street tree.
- Look for enamel house numbers, letter boxes, doorbells, curtains,
  blinds, rain gutters and downpipes. The warm lamps, street signs,
  manhole covers and poster columns sit along the lower route.

![Four fixed cameras in Level 1](img/stage4d7-street.gif)

The first preview follows joystick input at PAL speed. The four views
above are separate fixed-camera tests. Only the ambient clock advances
in those views. Both previews read the assembled display through the
CPU and VIC-IV display model.

## Rendering

The shared FOES data retains the 71 actor and flowerpot poses. An
additional 148 short lists reference 243 unique transparent tiles.
The renderer copies each affected background cell and paints only
nonzero pixels. The next screen refresh starts from the clean page.
This keeps moving scenery behind pickups, enemies and Ami. The scenery
uses no extra RRB columns or hardware sprites.

The [memory map](memory_map.md) reserves 64 temporary cells. The build
checks all 472 possible horizontal tile positions in both levels.
Even allowing each effect its largest frame and ignoring all vertical
clipping, at most 49 cells are needed. Both levels share 2,993 static
street tiles with 999 and 939 additional local tiles respectively.

## Verification

Run `python ../tools/verify.py --ambience` from build for the previews,
independent pigeon clocks, reset, high pass and transparent cell checks.
The ordinary `--preview` run also tests these composites during climbing,
camera motion, pot impacts and the unfolding escape.

The level records at header offsets 55 through 241 match 4d6 byte
for byte. The existing routes reach both doors in 2,168 ticks each
with nine hearts. The clean build matches both release hashes.
The disk still uses CATWALK, CORE, LEVEL1 and LEVEL2. Both collision
streams, the pickup graphics, Ami and all 71 original FOES poses match
the previous disk. A reverse pass across each bench checked the live
screen against the clean page and expected overlays, then checked
that spawning Ami reset both clocks.

The loader rejected all 182 simulated errors. All 16 Xemu checks
passed. The full campaign ended with nine hearts
and three lives. The following captures show the cafe climb in Level 1
and the start of Level 2.

![Washing above the folding stair in Xemu](img/stage4d7-garden.png)

![Level 2 flower shop in Xemu](img/stage4d7-level2.png)

## Physical MEGA65 checklist

- [ ] Check the 4D7 banner and both levels on the same disk.
- [ ] Watch the pigeons and paper while moving left and right.
- [ ] Look for trails, flicker or slowdown at the bookshop and alley.
- [ ] Check the moving laundry and leaves while moving vertically.
- [ ] Verify rat feet, pot warnings, landings and the life restart.
