# Stage 4d9 - One street from the bakery to home

[Test disk](../releases/stage4d9/CATWALK65.D81) · [Controls and reproduction](../releases/stage4d9/README.md)

Ami can cross the old district boundary in either direction. A single
basket outside the florist marks the midpoint. Hold down on the cushion
for 32 game ticks to save. The crescent in the HUD confirms the save.
The eastern door at X=8144 ends the run. The whole street has five minutes.

![Midpoint outside the florist in Xemu](img/stage4d9-seam.png)

## Birds and pots

Four low crows still dive towards the pavement. Eight former rat slots
now hold four roof crows and four window crows. Those birds react at
perch height and skim the ledge. A swat stuns a crow for three seconds.

![Crow and clay pots on the first roof in Xemu](img/stage4d9-roof.png)

Twenty pigeons share sixteen independent timers. Each quarter has two
on a bench, two at windows and one on a clothesline. Birds wait briefly
before lifting off. A flight frame lasts four ticks, twice as long as
in 4d8. The second bench bird waits an extra twelve ticks.

![A pigeon at the line anchor above the fire escape in Xemu](img/stage4d9-garden.png)

All forty pots can be swatted. Each deliberate release gives ten points
once. Sixteen window pots can also fall on their own. Swat them before
release, including during the warning, to prevent damage. Automatic falls
award no points. The ten hidden biscuits are among the other 24 pots.
They appear at impact and are worth 300 points and one heart each.
Broken pots, unlocked biscuits and collected items survive a retry.

## Implementation and tests

The D81 holds CATWALK, CORE and LEVEL1. The source districts still build
separately. The packer interleaves their rows, remaps their pickup chains
and combines the collision layouts. The two eastern barriers are tested
against the source map at build time. A 41-column cache reads across the
join in one row operation. Both districts use the same object arrays.
See the [memory map](memory_map.md) for addresses and free space.

The PAL route reached the door after 4,360 simulation ticks with nine
hearts and 3:11 remaining. The separate collection route reached home
with 46 pickups and 8,850 points on one life. Tests covered both travel
directions, a retry at the basket, all sixteen warning sites, the ten
rewards, every empty pot, score saturation, all 98,304 map cells and
the ascent and return of the new crows. Two builds matched byte for byte.
Ten Xemu runs covered the title, starting, pigeons, roof, reward,
clothesline, boundary, nap, finish and exit to BASIC. The nap run
stopped at X=4108 with the crescent lit. The finish run reached
X=8144 with nine hearts. The hardware check remains open.

## Physical MEGA65 checklist

- [ ] Start with fire and check that only CORE and LEVEL1 load.
- [ ] Watch the pair at the bookshop and the clothesline above the escape.
- [ ] Approach a roof or window crow from either side and swat it.
- [ ] Swat a shaking pot, then let another fall. Compare the score and damage.
- [ ] Walk back and forth at the florist and check the background and HUD.
- [ ] Sleep in the basket, lose a life and check the saved position and shards.
- [ ] Reach the final door. Check the return to title with fire and BASIC with X.
