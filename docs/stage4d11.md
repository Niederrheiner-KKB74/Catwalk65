# Stage 4d11 - New ways across the street

Confirmed on a physical MEGA65 on 2026-12-21 at `d792ee09982baeb65b091b6b3b5923386d0cab52`.

[Stable PAL disk](../releases/stage4d11/CATWALK65.D81) | [Build and controls](../releases/stage4d11/README.md) | [Memory map](memory_map.md)

Mount the complete
4d11 image in drive 8. The program, CORE and CWLV v5 LEVEL1 go together.
The original route, midpoint basket and five-minute limit still apply.

## A higher way across the alley

Just beyond the cafe, look for a drainpipe on the left wall of the
alley. Hold up from the pavement or catch it in mid-air. Release the
stick to stop. Climb down, jump off with fire 2 or jump diagonally.
At the top, move right to balance on the laundry line. Ami takes
shorter steps automatically. A complete crossing earns 50 points,
once per line in either direction. Jump right near the far end for
the upstairs windowsill. The folding escape below still works.

![Ami on the laundry line above the folding stair](img/stage4d11-line.png)

## From the bookshop to the stationer

- The small parcel on the bookshop stack starts to buckle when Ami
  lands. Jump again within half a second to use the extra height.
  Wait and Ami settles on the bigger boxes. The parcel stays flat
  for the rest of the life.
- Jump with up or fire 2 from a bin marked with two golden chevrons.
  The lid springs back and sends Ami up 136 pixels. A normal jump
  rises 66 pixels. The single bin reaches the landing by the florist.
- The tea delivery van has a broad roof. Use it as a step to reach
  the awning. It gives the same jump as an ordinary ledge.
- Watch the brick arch by the paired bins. The rat disappears there
  for about a second and waits if Ami blocks its exit. A swatted rat
  stays away for the rest of the life.

![Ami on the tea van below the awning](img/stage4d11-van.png)

![Spring lids and the rat's hiding place](img/stage4d11-mousehole.png)

## One hidden cellar

Descend from the first roof and look between the single spring bin
and the first cafe table. On the pavement in front of the small window,
release the stick and tap down alone. Jump to the three shelves and land
beside each golden fish for 250 points. The clock keeps running while
the street patrols wait. Go back to the window at floor level on the
left and press down again. Ami returns to the same spot with 1.2 seconds
of protection. No disk access is required in either direction.

![The bakery cellar and its three golden fish](img/stage4d11-cellar.png)

Gold fish and line awards survive a lost life. A new game resets both.
The four lines and the cellar together offer 950 extra points. They do
not affect the 46 original street pickups.

## Verification

Two builds produced identical binaries. The PRG occupies 16,021 bytes
including its load word and leaves 2,156 bytes below the collision
dictionary. The disk uses 678 data blocks and leaves 2,482 free.

CPU tests covered all four quarters, both jump controls, line crossings
in both directions, a jump to the high sill, rat contact and safe exits.
The room test compared every background pixel, collected all three fish,
checked a second visit and exercised a timeout. The full route took
4,360 ticks with 12 wall kicks and nine hearts. The collection run ended
with all 46 street pickups and 8,850 points. Collision probes checked
both corners of 98,304 squares. The loader expanded all 17 members and
rejected 250 simulated faults, including 153 invalid headers.

Twelve PAL Xemu runs covered the title, another RUN, exit to BASIC,
the midpoint nap, the goal, the carton, spring jump, delivery van,
hidden rat, drainpipe and line, cellar entry and return with all three
fish. The finish showed 3:11 remaining and nine hearts. All four
screenshots above are from the test disk.

## Physical MEGA65 checklist

1. Enter `LOAD "CATWALK",8` and `RUN`. Check the 4D11 banner and
   the two loads. Start with fire 1 on joystick port 2.
2. Try a quick jump from the bookshop parcel, then wait on another
   stack. Check for a smooth collapse and a safe landing.
3. Jump from a marked lid. Visit the cellar, collect the three fish
   and return. Check the 750-point increase and watch for stray tiles
   or disk activity. Re-enter to confirm the fish stay collected.
4. Climb the pipe, cross the line and turn around. Check the paw
   placement, one 50-point award and the jump to the right sill.
5. Jump from the van to the awning. At the paired bins, wait for the
   rat to hide, guard the hole and move away to let it reappear.
6. Save at the basket, lose a life and check the checkpoint. Reach
   the far door. Test M for the title and X for BASIC.
