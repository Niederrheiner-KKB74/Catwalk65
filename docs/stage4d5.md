# Stage 4d5 - A loose flowerpot

[Hardware test disk](../releases/stage4d5/CATWALK65.D81) · [Controls and build instructions](../releases/stage4d5/README.md)

## Above the first door

Approach the left edge of the awning above the first door. Stop before
walking under the flowerpot. It rocks three times over 36 simulation
ticks (0.9 seconds). The rim tips and the whole pot moves one pixel
per tick, up to three pixels in either direction. The warning beep
and the accelerating fall keep their original timing.

![Slow replay of the first near miss](img/stage4d5-pot.gif)

A hit still costs a single heart. The pot continues down to the
awning. A short spray of clay and leaves gives way to harmless
fragments. They stay if Ami walks away or loses a life. A new level
or a fresh game restores the pots.

![Clay and leaves on the awning in Xemu](img/stage4d5-miss.png)

The higher pot still requires a swat. The biscuit appears at impact.
The two pieces on either side remain in place after collection.

![The biscuit is clear of the fragments in Xemu](img/stage4d5-reward.png)

## Shopfronts

Eight masonry palettes alternate along the two streets. The shop
determines the timber, panel and sign colours. The signwriter's
alphabet uses native pixels, proportional spacing and a common
baseline. Compare the capital B, the dots over the ü and the café
accent on the physical display.

![Bookshop in Xemu](img/stage4d5-books.png)

![Florist and café in Xemu](img/stage4d5-flowers.png)

Rats alternate planted and passing steps. The back rises a pixel,
the ear shifts and the tail follows the stride. Four poses per
direction cover one stride in 16 simulation ticks. The patrols,
collision bounds and swat timing are unchanged.

![The first rat on patrol](img/stage4d5-rats.gif)

## Display and checks

The hazard has its own raster rewrite buffer strip behind Ami.
The street still uses 41 cells. After the actors have finished,
the renderer reclaims three guard words for one GOTOX and two
vertically guarded FCM columns. It clips the left column, restores
inactive rows and protects the HUD wrap. See the [memory map](memory_map.md).
Both pot types and the rats share the existing FOES disk member.

Run `python ../tools/verify.py --preview` from build. The reference
checks the emitted words and pixels through the fall, both sites on
retry, all HUD offsets, the clipped left edge and all eight walking
poses. The GIFs are replays from the assembled code in the CPU model.
The pot replay is slowed slightly and pauses on the fragments.
The stills are Xemu captures.

Windows Xemu stops include `--shake`, `--miss`, `--pot` and `--reward`.
The warning check matches a complete tilted or upright pose because
the screenshot and RAM read can be a frame apart.

![Warning on the sill in Xemu](img/stage4d5-shake.png)

The clean rebuild matched both release hashes. All 16 Xemu runs
passed, including a continuous playthrough of both levels with
three lives and nine hearts at the end. The loader test rejected
182 simulated errors. Physical MEGA65 confirmation is pending.

## Physical MEGA65 checklist

- [ ] Check the 4D5 banner, both level choices and the first patrol in both directions.
- [ ] Watch the sill as the camera moves. Check for stray pixels along the HUD and borders.
- [ ] Let the pot miss. Return after a retry and check the awning for fragments.
- [ ] Start fresh, take the hit and check that only one heart is lost.
- [ ] Swat the upper pot and collect the biscuit. Check the clay on both sides.
- [ ] Check sign legibility, especially Bücher, Café and Backstube.
