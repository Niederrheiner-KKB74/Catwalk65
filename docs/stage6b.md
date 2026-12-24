# Stage 6b - On the way home

[PAL disk](../releases/stage6b/CW65-6B.D81) | [Checksums](../releases/stage6b/SHA256SUMS) | [Memory map](memory_map.md) | [Hardware baseline](stage6a.md)

## Three stops along the way

When Ami leaves the forest, the next scene opens with a tiny clothesline
and a row of lit windows. The striped awning marks the street and a picket
fence marks the gardens. The intro already leads into the forest. Choosing
a chapter at the title or pressing **1** to **4** still starts play immediately.

![Hinterhöfe after leaving the forest](img/stage6b-forest-end.png)
![Straße after crossing the courtyards](img/stage6b-yard-end.png)
![Gärten after the street](img/stage6b-finish.png)

Four small paw prints light up while the music continues. For 100 PAL
frames the world stays still and the new clock stays at 6:30. Lives,
hearts and points carry over. A new press of fire 1 dismisses the card.
A button held at the exit cannot dismiss it. The press used to dismiss
it is consumed, so Ami keeps her paws down on the first step.

## Another try

The picture stays on the last landing. If Ami is high up, the sign
moves below her. The top line keeps the score, remaining lives, time
and fire hint. The card tells you where the next attempt begins.

| What happened | Card | Fire 1 |
|---|---|---|
| Last heart lost | LEBEN VERLOREN | Resume at the start or the saved basket with the remaining time |
| Clock ran out | ZEIT ABGELAUFEN | Resume at the same checkpoint with a fresh 6:30 |
| Last life lost | SPIEL VORBEI | Return to the armchair with Geschichte selected |
| Gardens completed | WIEDER ZU HAUSE | Return to the armchair with Geschichte selected |

![Ami has two lives left and can resume at the start](img/stage6b-retry.png)
![A broken heart after the last life](img/stage6b-loss.png)

## Back together

Ami and Toffi appear on the sign and sleep side by side on the cushion.
Ami's breathing continues. The score stays visible until fire 1 or **M**.

![Ami and Toffi together again](img/stage6b-home.png)

## Display and verification

All nine cards share 616 full-colour character cells. LOFT and ROSE
carry the tiles. REEDS carries the maps and five steps of paw animation.
The renderer writes eight rows to the displayed screen only, leaving
the clean page available for the next frame. It draws Ami's current
pose in her existing streamed frame buffer while the cards use part
of her resident pose bank. Closing a card restores the original strips
from Attic RAM. No extra files are loaded between chapters.

From build/, run `python ../tools/verify_chapters.py` for the controller
and timer, `python ../tools/verify.py --quick --cards` for both card
positions and all eight fine scroll offsets, and
`python ../tools/verify.py --quick --home` for the armchair sequence.
`verify_storage.py` reconstructs all 45 combinations of card and paw
animation from the D81. The Stage 4f comparison checks the pauses
separately before replaying the original gameplay frames.

## PAL hardware check

1. Check the disk ID **6B** and the **CATWALK65 6B - ATTIC OK** message.
   At the title use **H**, then **3**. The street should start immediately.
2. Reach the passage to the gardens. Watch the paws for two seconds.
   Check the starting hearts and score. On another crossing, hold
   fire 1 through the exit, release and press it again to skip.
3. Lose a life on each side of an activated basket. Check that the sign
   names the correct restart point. Try holding down after the last life.
   The view should stay put. Press fire 1 and keep it held at the title.
4. Finish the gardens. Look for both cats on the cushion beneath the
   portraits. Check **M**, then try **X** during a retry and enter
   `RUN` again from BASIC. Check Ami's outlines and the title graphics.

Stage 6b awaits confirmation on a physical MEGA65.
