# Flowerpots — feasibility after Stage 3j

Both types fit the current renderer with **one moving pot at a time**.
This is a design check. Stage 3j contains no active flowerpot hazard.

## Placement

Use window coordinates from [facades.py](../assets/source/facades.py).
A 16 × 16 pot rests on the sill at the window centre minus 8, with
its top 96 pixels below the storey origin. Exclude windows with cats,
existing planters, trellises or a blocked drop.

The present upper sills are at world Y = 312, 448 and 584. The five
biscuit platforms are at Y = 472, 472, 360, 248 and 192. None lines
up with a sill. Move a biscuit and its landing together when revising
the facades. At ground level the camera starts at Y = 568 and the HUD
covers eight pixels. A pot on the lowest upper sill would have only
its lower half visible. A higher route is a better first test.

- **Random hazard.** One candidate is X = 2792, with a sill at Y = 584
  and a ledge at Y = 640. Check the visible warning and landing from
  both approaches. Roll once as Ami approaches a fully visible site.
  Wobble for about half a second, accelerate downwards and break at the
  first platform. Check the full path since the previous tick, including
  Ami's crouch. Use the existing damage and protection logic for a single
  heart. Protect the start and checkpoint. Rearm only after Ami leaves.
- **Hidden biscuit.** Link a pot to one of the five existing biscuit
  slots. Suppress both display and collection until a facing swat tips
  the pot over the edge. Keep that fall harmless. Reveal the biscuit
  on the reachable ledge and use its ordinary scoring and healing rules.
  Keep separate revealed and collected flags across retries. Reset both
  on a new game. A swat should take priority over a random drop.

## Rendering and disk layout

- The 23 items occupy 72 of 80 pickup cells. The remaining eight cells
  at $57A00–$57BFF fit two stationary pots masked against their own
  backgrounds. The 45-column scrolling cache ends at $567FF. Keep
  static art in LEVEL1's LOOT stream. More locations or wobble frames
  require extra cells or shared artwork. Preserve the font guards.
- Reuse the 24 × 16 enemy compositor for the active pot after the four
  enemy slots and before Ami. One padded pose adds 512 raw bytes to
  CORE's FOES stream and uses its existing 384-byte staging area.
  Append site records after the icons in LEVEL1's LOOT stream. Copy
  those records into working RAM after startup. Update the size checks
  for both members. Keep the two SEQ files.
- A candidate output buffer at $9C00–$9EFF fits twelve 64-byte cells.
  These are FCM $0270–$027B. Select high byte $02 for the pot and $01
  for enemies. Keep the clean page at $9F00 and the WZ ring ending at
  $99FF. Guard the end of L1COL against $9C00 in the generator and
  assembler. That permits 22 distinct rows plus the index, down from
  25. Stage 3j uses 16 and leaves this buffer unallocated.

## What was checked

An isolated CPU and DMA test used the assembled 3j actor routine with
a synthetic masked shape, base page $9B and the FCM high byte changed
only in the test CPU. All 768 bytes matched the reference at four
horizontal sub-tile positions and eight vertical offsets. The source
cells included the enemy buffers, both tile cache banks and pickup art.
The input tiles and the bytes adjacent to the buffer stayed intact.

Each draw added twelve 64-byte copies. Before enabling pots, test on
Xemu and a physical MEGA65 with four enemies, a long fall and camera
reversals. Check the raster peak, the top HUD row, clipping, parallax
and simultaneous damage. Repeat with a fixed random seed and a retry
before and after collection. The CPU test cannot establish raster timing.
