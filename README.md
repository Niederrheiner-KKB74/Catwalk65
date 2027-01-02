# Catwalk65 · Ami – Heimweg

**[Catwalk65 1.0](releases/v1.0/)** · [Spiel mit Anleitung (ZIP)](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/v1.0/CATWALK65-1.0.ZIP) · [Spieldiskette (D81)](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/v1.0/CATWALK65.D81) · [Handbuch (PDF)](releases/v1.0/Catwalk65-Spielanleitung.pdf) · [Kurzanleitung](releases/v1.0/LIESMICH.TXT)

![Ami im Wald, in den Hinterhöfen, auf der Straße und in den Gärten](docs/img/catwalk65-1.0.png)

Hilf Ami, durch Wald, Hinterhöfe, Straße und Gärten zu Toffi zurückzufinden.
Lege die Diskette auf einem PAL-MEGA65 mit Attic-RAM in Laufwerk 8 ein.
Gib `LOAD "CATWALK",8` und dann `RUN` ein. Mit **Feuer 1** am Joystick
in Port 2 beginnt die Geschichte. **H** öffnet die Hilfe.

Die Spieldiskette ist bytegenau der auf einem MEGA65 bestätigte Stand
von [Stage 7a](docs/stage7a.md). Deshalb steht beim Laden weiterhin
„1.0 RC2“. [Prüfsummen der Version 1.0](releases/v1.0/SHA256SUMS)

## Entwicklung für Version 1.1

**[Stage 8h · 1.1 RC1](docs/stage8h.md)** · [Spielpaket (ZIP)](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8h/CATWALK65-1.1-RC1.ZIP) · [CW65-8H.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8h/CW65-8H.D81) · [Spielanleitung (PDF)](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8h/Catwalk65-Spielanleitung.pdf)

Dieser Teststand zeigt **1.1 RC1** beim Laden und oben rechts am Sessel.
Die animierten Hintergründe brauchen weniger Rechenzeit. Im ZIP findest
du neben der Diskette das zwölfseitige Handbuch, eine Kurzanleitung
und ein optionales PC-Werkzeug für [deine Rekorde aus 8f oder 8g](docs/stage8h.md#profil-übernehmen).
Der [Test auf dem MEGA65](docs/stage8h.md#hardwaretest) steht noch aus.

**[Stage 8g · Entdeckungstour und Zeitrennen](docs/stage8g.md)** · [CW65-8G.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8g/CW65-8G.D81) · [Rennzeiten](docs/img/Catwalk65-Stage-8g-Bestzeiten.png)

Am Sessel wechselst du mit **↓** oder **T** von Klassik zur
Entdeckungstour ohne Zeitlimit und weiter zum Zeitrennen.
Mit **← →** wählst du die Geschichte oder ein Kapitel, mit **Feuer 1**
geht es los. **↑** oder **H** öffnet die Hilfe. Die fünf Rennbestzeiten
findest du mit **R** und **←**.
[Beide neuen Modi sind auf dem MEGA65 bestätigt.](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8g-stable)
Der Straßentest in Klassik ergab 85 logische PAL-Rasterzeilen.
[So übernimmst du dein 8f-Profil](docs/stage8g.md#profil-aus-stage-8f-übernehmen).

**[Stage 8f · Rekorde und Bestleistungen](docs/stage8f.md)** · [CW65-8F.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8f/CW65-8F.D81) · [Vorschau](docs/img/Catwalk65-Stage-8f-Fortschritt.png)

Öffne am Sessel mit **R** die Top 5. Mit **RETURN** gibst du dein
Kürzel ein, mit **links** oder **rechts** siehst du die Bestleistungen
pro Kapitel und alle verdienten Medaillen. **Feuer 1** bringt dich
zurück. Neue Rekorde speichert das Spiel auf deiner persönlichen
D81-Kopie in Laufwerk 8. Bei Schreibschutz bleiben sie im RAM.
[Stage 8f ist auf dem MEGA65 bestätigt.](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8f-stable)
Der Straßentest ergab wie bei Stage 8e 84 logische PAL-Rasterzeilen.

**[Stage 8e · Levelauswertung und Auszeichnungen](docs/stage8e.md)** · [CW65-8E.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8e/CW65-8E.D81) · [Vorschau](docs/img/Catwalk65-Stage-8e-Tipps.gif)

Nach jedem Kapitel zeigen Ami und Toffi deine Fundstücke, Verletzungen,
Restzeit und bis zu fünf goldene Pfoten. Sechs Medaillen warten auf dich.
Mit **links** oder **rechts** siehst du die Bedingungen. **Feuer 1** führt
weiter. [Stage 8e ist auf Hardware bestätigt.](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8e-stable)
Der Straßentest ergab 84 logische PAL-Rasterzeilen.

**[Stage 8d · Lebendige Hintergründe](docs/stage8d.md)** · [CW65-8D.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8d/CW65-8D.D81) · [Vorschau](docs/img/Catwalk65-Stage-8d-Panorama.gif)

Im Wald knabbert ein Eichhörnchen an seiner Nuss. In den Hinterhöfen
öffnet sich ein Fenster, hinter dem Zaun der Straße fährt bei Grün
ein Auto vorbei und im Garten flattert eine Blaumeise aus dem Vogelhaus.
[Stage 8d ist auf Hardware bestätigt.](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8d-stable)
Der Straßentest ergab 81 logische PAL-Rasterzeilen.

**[Stage 8c · Toffi zeigt den Weg](docs/stage8c.md)** · [CW65-8C.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8c/CW65-8C.D81) · [Begrüßung](docs/img/Catwalk65-Stage-8c-Toffi.gif) · [Kellerluke](docs/img/Catwalk65-Stage-8c-Cafe.gif)

Wähle am Sessel **3** und lass den Joystick kurz los. Toffi hüpft zu
Ami und die beiden reiben die Köpfchen aneinander. Auf dem Weg durch die
Straße weist er auf den nächsten Sprung und die Kellerluke beim Café hin.
Der Straßentest auf dem MEGA65 ergab **76 logische PAL-Rasterzeilen**.
[Stage 8c ist auf Hardware bestätigt.](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8c-stable)

**[Stage 8b · Amis Pfotenwäsche](docs/stage8b.md)** ist auf einem echten
MEGA65 bestätigt. Nach 20 Sekunden Stillstand in der Straße ergab die
Messung 81 Rasterzeilen. Bei [Stage 8a](docs/stage8a.md) waren es 78.

## Release history

**[Version 1.0 RC2 · Stage 7a stable](releases/stage7a/)** · [Spiel mit Anleitung](releases/stage7a/CATWALK65-1.0-RC2.ZIP) · [CW65-7A.D81](releases/stage7a/CW65-7A.D81) · [Hardware test](docs/stage7a.md)

The [hardware-approved build](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage7a-stable)
keeps the garden apples upright and limits their warning to two pixels
on either side. Version 1.0 uses this disk unchanged.

**[Version 1.0 RC1 · Stage 7](releases/stage7/)** · [Spiel mit Anleitung](releases/stage7/CATWALK65-1.0-RC1.ZIP) · [CW65-7.D81](releases/stage7/CW65-7.D81) · [Hardware test](docs/stage7.md)

Superseded by RC2 after the garden apple report.

**[Stage 6h stable](releases/stage6h)** | [CW65-6H.D81](releases/stage6h/CW65-6H.D81) | [Test route and comparisons](docs/stage6h.md)

Press **4** to check the swing and the apple warning at the greenhouse.
Stage 6h also fixes pickup and hedgehog contact across section boundaries,
recovery after a fall into water and enemy clipping under the HUD.
The four levels and all five songs keep their 6g data. The complete run
passed in Xemu. The owner confirmed
[Stage 6h](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage6h-stable) on a physical MEGA65.

**[Stage 6g stable](releases/stage6g)** | [CW65-6G.D81](releases/stage6g/CW65-6G.D81) | [Garden music test](docs/stage6g.md)

Press **4** at the armchair for *Sommerwind* in the gardens. The lead
softens for the middle 16 bars and returns to the opening sound for
the last eight. All five scenes now play the six-voice versions from
the second music demo. The **B** comparisons remain in worlds 2 and 3.
The owner confirmed [Stage 6g](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage6g-stable) on a physical MEGA65.

**[Stage 6f stable](releases/stage6f)** | [CW65-6F.D81](releases/stage6f/CW65-6F.D81) | [Music and hardware test](docs/stage6f.md)

Listen for *Fensterlicht* at the armchair. Press **2** for
*Dachgeflüster* in the courtyards or **3** for *Ampelsprung* in
the street. **B** cycles through the two previous mixes and back to
the new score. The forest keeps *Pfoten im Moos*. The gardens still
play *Noch ein Zaun*. The owner confirmed [Stage 6f](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage6f-stable) on a physical MEGA65.

**[Stage 6e PAL test](releases/stage6e)** | [CW65-6E.D81](releases/stage6e/CW65-6E.D81) | [Test route](docs/stage6e.md)

Press **1** at the armchair for *Pfoten im Moos*. The new six-voice
forest theme loops after 96 seconds. Try **S** while jumping to
check the separate music and effects. All other scenes retain their
6d1 music. The standalone tune passed its hardware audition. The
integrated game is ready for testing.

**[Stage 6d1 PAL test](releases/stage6d1)** | [CW65-6D1.D81](releases/stage6d1/CW65-6D1.D81) | [Listen through the loop](docs/audio/Catwalk65-6D1-Gruene-Welle.mp3) | [Test route](docs/stage6d1.md)

Press **3** for *Grüne Welle*. The last melody now plays over the
rhythm section without the high sawtooth run. **B** still selects
the 6c mix. Listen from 30 seconds through the return of the bass.

**[Stage 6d](releases/stage6d)** | [CW65-6D.D81](releases/stage6d/CW65-6D.D81) | [Listening guide and test route](docs/stage6d.md)

Press **3** at the armchair for *Grüne Welle*. The new street mix
plays first. Tap **B** for the 6c mix and again to switch back at
the current position. Compare the level-matched recordings of
[6d](docs/audio/Catwalk65-6D-Gruene-Welle.mp3) and
[6c](docs/audio/Catwalk65-6C-Gruene-Welle.mp3).
Stage 6d1 supersedes this test build.

**[Stage 6c stable](releases/stage6c)** | [CW65-6C.D81](releases/stage6c/CW65-6C.D81) | [Screenshots and test route](docs/stage6c.md)

Press **2** at the armchair and tap **B** in the courtyards to compare
the new sound of *Auf Samtpfoten* with the previous mix. The playhead
keeps moving. Listen to the matched [6c](docs/audio/Catwalk65-6C-Samtpfoten.mp3)
and [6b1](docs/audio/Catwalk65-6B1-Samtpfoten.mp3) recordings.
Stage 6c was confirmed on a physical MEGA65.

![Ami and Toffi with round eyes and small smiles above the armchair](docs/img/stage6c-home.png)

**[Stage 6b1 stable](releases/stage6b1)** | [CW65-6B1.D81](releases/stage6b1/CW65-6B1.D81) | [Screenshots and test route](docs/stage6b1.md) | [SID comparison](docs/sid-shooter65.md)

In the courtyards, watch the flowerpot above the far side of the
first moving platform. It rocks sideways before falling. The chapter
signs have new lettering. Two new portraits frame the homecoming.
Stage 6b1 was confirmed on a physical MEGA65.

![Ami and Toffi asleep under their portraits](docs/img/stage6b1-home.png)

**[Stage 6b stable](releases/stage6b)** | [CW65-6B.D81](releases/stage6b/CW65-6B.D81) | [Chapter cards and hardware checks](docs/stage6b.md)

Follow the paw prints into the next chapter. Press **fire 1** to skip
the two-second pause. After a lost life the sign tells you whether
Ami will wake up at the start or at her basket. The final card leaves
both cats in view. Stage 6b was confirmed on a physical MEGA65.

![Ami arrives in the courtyards beneath the Hinterhöfe sign](docs/img/stage6b-forest-end.png)

**[Stage 6a stable](releases/stage6a)** | [CW65-6A.D81](releases/stage6a/CW65-6A.D81) | [Title, controls and hardware checks](docs/stage6a.md)

Press **fire 1** for the story. Move left or right to choose a chapter
at the armchair. Up, down or **H** opens two pages of German controls
and tips. Fire 1 closes the guide and keeps your choice.
Stage 6a was confirmed on a physical MEGA65.

![Ami and Toffi asleep beneath the title, with Geschichte selected](docs/img/stage6a-title.png)

**[Stage 5h stable](releases/stage5h)** | [CW65-5H.D81](releases/stage5h/CW65-5H.D81) | [Memory changes and test route](docs/stage5h.md)

The resident game has 2,221 bytes of room for new code, up from four
in 5g. The data files on both disks are identical. Press **3** at the
armchair to check Toffi, the moving platform and Ami's slide in the
first alley. Use **X** and then **RUN** to check a second start.
Stage 5h was confirmed on a physical MEGA65.

**[Stage 5g stable](releases/stage5g)** | [CW65-5G.D81](releases/stage5g/CW65-5G.D81) | [Stereo recording](docs/audio/Catwalk65-5G.mp3) | [Screenshots and listening guide](docs/stage5g.md)

Press **1** to see the new forest canopy. Look at the leaves around
the first hanging chestnut, then follow Ami past the pond. Press **M**
and **4** to hear *Noch ein Zaun* in the gardens. A quieter voice
answers the melody after nine seconds. The loop lasts 36 seconds.
Stage 5g was confirmed on a physical MEGA65.

**[Stage 5f1 stable](releases/stage5f1)** | [CW65-5F1.D81](releases/stage5f1/CW65-5F1.D81) | [Stereo recording](docs/audio/Catwalk65-5F1.mp3) | [Listening guide](docs/stage5f1.md)

Press **1** at the armchair for the revised *Blattlicht*. Two sustained
voices per side carry the forest harmony across the 36-second loop.
The tune and its echo now sit an octave lower. The earlier
[Stage 5f recording](docs/stage5f.md) is available for comparison.
Stage 5f1 was confirmed on a physical MEGA65.

**[Stage 5e stable](releases/stage5e)** | [CW65-5E.D81](releases/stage5e/CW65-5E.D81) | [Stereo preview](docs/audio/Catwalk65-5E.wav) | [Listening guide](docs/stage5e.md)

Press **3** at the armchair for *Grüne Welle*. The street theme pairs
a pulsing lead with a triangle bass, rapid arpeggios and two percussion
voices on each side. Listen for the longer bends at 14 seconds and the
return of the full beat at 21 seconds. The loop lasts 32 seconds.
Stage 5e was confirmed on a physical MEGA65.

**[Stage 5d stable](releases/stage5d)** | [CW65-5D.D81](releases/stage5d/CW65-5D.D81) | [Stereo preview](docs/audio/Catwalk65-5D.wav) | [Listening guide](docs/stage5d.md)

Press **2** at the armchair for *Auf Samtpfoten*. The courtyard bass
starts alone, then a soft pulse melody joins in after four seconds.
The new 50 Hz SID player follows the timing and bends of the
[listening sketch](docs/audio/entwuerfe/02-Auf-Samtpfoten.wav).
The other four scores and all 16 sampled cues are unchanged.
Stage 5d was confirmed on a physical MEGA65.

**[Stage 5c stable](releases/stage5c)** | [CW65-5C.D81](releases/stage5c/CW65-5C.D81) | [Stereo preview](docs/audio/Catwalk65-5C.wav) | [Forest and sound checks](docs/stage5c.md)

Seven chestnuts now shake in the tree crowns before falling more
slowly. Ami can knock the six on ledges down with her paw. At the
armchair press **S** to pause the music, then **T** five times for
the dog, fox, marten, rat and hedgehog. Use **A** and **F** to hear
Ami's quieter calls. Stage 5c was confirmed on a physical MEGA65.

**[Four music sketches](docs/audio/entwuerfe/README.md)** | [Offline listening comparison](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/docs/audio/entwuerfe/Catwalk65-Hoerprobe.zip)

Extract the ZIP and open `index.html` to compare each proposal with
the current game and try its sound effects. The sketches are audio
previews. The music on the Stage 5c disk is unchanged.

**[Stage 5b stable](releases/stage5b)** | [CW65-5B.D81](releases/stage5b/CW65-5B.D81) | [Stereo preview](docs/audio/Catwalk65-5B.wav) | [Listening guide](docs/stage5b.md)

Each world has its own SID theme. The armchair melody returns when Ami
gets home. Press **S** to hear just the effects. At the armchair, tap
**V** for each bird and **G** for each bridge and platform sound.
**A** and **F** play Ami's quieter meow and hiss. Stage 5b was
confirmed on a physical MEGA65.

**[Stage 5a stable](releases/stage5a)** | [CW65-5A.D81](releases/stage5a/CW65-5A.D81) | [Stereo preview](docs/audio/Catwalk65-5A.wav) | [Music and test notes](docs/stage5a.md)

The four SIDs play *Homeward* and the gameplay effects. Ami meows
when she wakes up and hisses in a fight. Press **S** to pause or
resume the music. At the armchair, **A** plays the meow and **F**
plays the hiss. Both cat calls are replaceable samples.

**[Stage 4f stable](releases/stage4f)** | [CW65-4F.D81](releases/stage4f/CW65-4F.D81) | [Memory savings and route comparison](docs/stage4f.md)

The street now stores only the 4,096 playable pixels. All four worlds
use smaller collision maps. Stage 4f was confirmed
on a physical MEGA65.

**[Stage 4e6 stable](releases/stage4e6)** | [CW65-4E6.D81](releases/stage4e6/CW65-4E6.D81) | [Screenshots and route tests](docs/stage4e6.md)

Each of the four worlds spans 4,096 pixels. Ride two moving platforms
and open two paths with Ami's paw in each world. Watch for chestnuts,
flowerpots and apples shaking overhead. Confirmed on a physical MEGA65.

**[Stage 4e5 stable](releases/stage4e5)** | [CW65-4E5.D81](releases/stage4e5/CW65-4E5.D81) | [Screenshots and route tests](docs/stage4e5.md)

Catch the lilies on both ponds, cross the flooded yard and use the
bookshop cradle to reach the next alley. The three shorter worlds grow
by half. The street loses a quarter of its length. Ami and the camera
now move together on each PAL frame. Confirmed on a physical MEGA65.

**[Stage 4e4 stable](releases/stage4e4)** | [CW65-4E4.D81](releases/stage4e4/CW65-4E4.D81) | [Toffi and the new crossings](docs/stage4e4.md)

Watch Toffi as Ami reaches the flap. Ride two lily pads, a courtyard
platform and a bookshop cradle. Follow the market clock, the taller
scaffold and the green arcade through the eastern shopping street.

**[Stage 4e3 stable](releases/stage4e3)** | [CW65-4E3.D81](releases/stage4e3/CW65-4E3.D81) | [The garden swing](docs/stage4e3.md)

Ride the swing across the garden pool. Cut the web in the forest and
the cord on the garden trellis. Watch for foxes, dogs and martens.
Swat the glinting chestnuts, flowerpots and apples to uncover biscuits.

**[Stage 4e2 stable](releases/stage4e2)** | [CW65-4E2.D81](releases/stage4e2/CW65-4E2.D81) | [New routes, birds and secret rooms](docs/stage4e2.md)

Follow the path through the rose arch at the end of the street.
Look for Ami and Toffi on the flap when you get home. In the other
three worlds, jump on the chevrons, swat the red knot to lower a
bridge and look for a small opening near the basket.

**[Stage 4e1 stable](releases/stage4e1)** | [CW65-4E1.D81](releases/stage4e1/CW65-4E1.D81) | [Camera and crow tests](docs/stage4e1.md)

Hold down to duck under a crow. The bird keeps moving and Ami stays
visible. On other high ledges, holding down for half a second reveals
the landing below. Press 3 at the armchair to try the street directly.

**[Stage 4e stable](releases/stage4e)** | [CW65-4E.D81](releases/stage4e/CW65-4E.D81) | [The four worlds](docs/stage4e.md) | [Intro animation](docs/img/stage4e-prologue.gif)

Ami wakes to a sparkling cat flap. Follow her through the forest,
courtyards, shopping street and gardens. Press fire 1 at the armchair
to play the story. Keys 1–4 start directly in the corresponding world.
The complete street from Stage 4d15 is now world 3.

**[Stage 4d15 stable](releases/stage4d15)** | [CATWALK65.D81](releases/stage4d15/CATWALK65.D81) | [More program space and a closer look at the street](docs/stage4d15.md)

**[Stage 4d14 stable](releases/stage4d14)** | [CATWALK65.D81](releases/stage4d14/CATWALK65.D81) | [Toffi in the alleys, camera and clock](docs/stage4d14.md)

**[Stage 4d13 stable](releases/stage4d13)** | [CATWALK65.D81](releases/stage4d13/CATWALK65.D81) | [Follow Toffi and dodge the EIS crow](docs/stage4d13.md)

**[Stage 4d12 stable](releases/stage4d12)** | [CATWALK65.D81](releases/stage4d12/CATWALK65.D81) | [Animated loot, hidden cellar and elevated crows](docs/stage4d12.md)

**[Stage 4d11 stable](releases/stage4d11)** | [CATWALK65.D81](releases/stage4d11/CATWALK65.D81) | [New routes, street interactions and bonus cellar](docs/stage4d11.md)

**[Stage 4d10 stable](releases/stage4d10)** | [CATWALK65.D81](releases/stage4d10/CATWALK65.D81) | [Program space and hardware checklist](docs/stage4d10.md)

**[Stage 4d9 earlier test](releases/stage4d9)** | [CATWALK65.D81](releases/stage4d9/CATWALK65.D81) | [One continuous street](docs/stage4d9.md)

**[Stage 4d8 earlier test](releases/stage4d8)** | [CATWALK65.D81](releases/stage4d8/CATWALK65.D81) | [Window hazards and hidden biscuits](docs/stage4d8.md)

**[Stage 4d7 stable](releases/stage4d7)** | [CATWALK65.D81](releases/stage4d7/CATWALK65.D81) | [Street life and animations](docs/stage4d7.md)

[Stage 4d6 earlier test](releases/stage4d6) | [CATWALK65.D81](releases/stage4d6/CATWALK65.D81) | [Rat patrol and foot contact](docs/stage4d6.md)

[Stage 4d5 earlier test](releases/stage4d5) | [CATWALK65.D81](releases/stage4d5/CATWALK65.D81) | [Animated pots, rat patrols and shop signs](docs/stage4d5.md)

[Stage 4d4 earlier test](releases/stage4d4) | [CATWALK65.D81](releases/stage4d4/CATWALK65.D81) | [Camera timing, street furniture and roadworks](docs/stage4d4.md)

[Stage 4d3 earlier test](releases/stage4d3) | [CATWALK65.D81](releases/stage4d3/CATWALK65.D81) | [Walkable roofs, drops and trellis jumps](docs/stage4d3.md)

[Stage 4d2 earlier test](releases/stage4d2) | [CATWALK65.D81](releases/stage4d2/CATWALK65.D81) | [Level design research, screenshots and controls](docs/stage4d2.md)

[Stage 4d1 earlier test](releases/stage4d1) | [CATWALK65.D81](releases/stage4d1/CATWALK65.D81) | [Alley, controls and pots](docs/stage4d1.md)

**[Stage 4d stable](releases/stage4d)** | [CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage4d-stable/releases/stage4d/CATWALK65.D81) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/7511023b2a77124990c30890e88d06944fd8db81) | [Route and controls](docs/stage4d.md)

**[Stage 4c stable](releases/stage4c)** | [CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage4c-stable/releases/stage4c/CATWALK65.D81) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/62669636a18533ab5d0c0b7a5d706bed90127629) | [Shared libraries and hardware checklist](docs/stage4c.md)

**[Stage 4b1 stable](releases/stage4b1)** | [CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage4b1-stable/releases/stage4b1/CATWALK65.D81) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/22e58c74ee5cbb16d10c6c81d6d3d34090aac003) | [Loading screen and hardware checklist](docs/stage4b1.md)

**[Stage 4b stable](releases/stage4b)** | [CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage4b-stable/releases/stage4b/CATWALK65.D81) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/8d7475ae26da2fdb541b6f9713716ba0cff5b5c6) | [Level transition and hardware checklist](docs/stage4b.md)

**[Stage 4a1 stable](releases/stage4a1)** | [CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage4a1-stable/releases/stage4a1/CATWALK65.D81) | [Controls and hardware checklist](docs/stage4a1.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/commit/68b9a18201ff5787b50f7f256b9118905cb0385e)

**[Stage 4a test build](releases/stage4a)** | [Download CATWALK65.D81](releases/stage4a/CATWALK65.D81) | [Level selection and hardware checklist](docs/stage4a.md) | [Roadmap](docs/roadmap.md)

**[Stage 3j stable](releases/stage3j)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3j/CATWALK65.D81) | [Game rules and hardware checklist](docs/stage3j.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3j-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3i stable](releases/stage3i)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3i/CATWALK65.D81) | [Checkpoint trial and hardware checklist](docs/stage3i.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3i-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3h1 test build](releases/stage3h1)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/stage3h1/releases/stage3h1/CATWALK65.D81) | [Memory layout and hardware checklist](docs/stage3h1.md) | [Roadmap](docs/roadmap.md)

**[Stage 3h stable](releases/stage3h)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3h/CATWALK65.D81) | [Scoring and hardware checklist](docs/stage3h.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3h-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3g1 stable](releases/stage3g1)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3g1/CATWALK65.D81) | [Screenshot comparison](docs/stage3g1.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3g1-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3g stable](releases/stage3g)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3g/CATWALK65.D81) | [Release notes](docs/stage3g.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3g-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3f stable](releases/stage3f)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3f/CATWALK65.D81) | [Release notes](docs/stage3f.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3f-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3e2 stable](releases/stage3e2)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3e2/CATWALK65.D81) | [Release notes](docs/stage3e2.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3e2-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3e1 stable](releases/stage3e1)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3e1/CATWALK65.D81) | [Release notes](docs/stage3e1.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3e1-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3e stable](releases/stage3e)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3e/CATWALK65.D81) | [Release notes](docs/stage3e.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3e-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3d1 stable](releases/stage3d1)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3d1/CATWALK65.D81) | [Release notes](docs/stage3d1.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3d1-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3d stable](releases/stage3d)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3d/CATWALK65.D81) | [Release notes](docs/stage3d.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3d-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3c stable](releases/stage3c)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3c/CATWALK65.D81) | [Release notes](docs/stage3c.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3c-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3b stable](releases/stage3b)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3b/CATWALK65.D81) | [Release notes](docs/stage3b.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3b-stable) | [Roadmap](docs/roadmap.md)

**[Stage 3a1 stable](releases/stage3a1)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3a1/CATWALK65.D81) | [Release notes](docs/stage3a1.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3a1-stable)

**[Stage 3a stable](releases/stage3a)** | [Download CATWALK65.D81](https://raw.githubusercontent.com/Niederrheiner-KKB74/Catwalk65/main/releases/stage3a/CATWALK65.D81) | [Release notes](docs/stage3a.md) | [Tested commit](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage3a-stable) | [Roadmap](docs/roadmap.md)

Guide Ami home along one continuous street at sunset. Climb the
awnings, follow Toffi up the alley walls and save at the basket
halfway home. The heart door opens with any number of collectibles.

## Stage 4d15 - A stop for tea

Follow Toffi onto a striped market canopy. Look for the teapot,
the new bakery display and the neighbours waving in red cardigans.
The loader now frees another 2 KiB for game code. The street still
loads in one go.

![Ami on the tea stand at dusk](docs/img/stage4d15-tea.png)

[More pictures, controls and hardware checklist](docs/stage4d15.md)

## Stage 4d14 - Wall jumps with Toffi

The clock now starts at 6:30. Ami stays near the middle of the
playfield on ordinary platforms and climbs. At a steep drop the
camera makes room for the landing. Stop in the first alley to see
Toffi wait for Ami, then follow his lead to the roof.

![Toffi shows the first two wall kicks](docs/img/stage4d14-guide-1.gif)

[Controls and hardware checklist](docs/stage4d14.md)

## Stage 4d - Above the street

Climb past six blocked passages in Level 1 and eight in Level 2.
Jump again at the arrow wall, swat the red rope to lower the escape,
and look for a biscuit behind the upper flowerpot. Hold down on a
high platform away from the vines to check the landing.
See the [hardware checklist](docs/stage4d.md).

## Stage 4c - Shared graphics and enemy profiles

Both levels use the same street tile banks, backdrop and enemy library.
The disk saves 150 blocks. Switching to BLUMEN reads 30,162 bytes
instead of 69,299. Startup reads a slightly larger combined payload.
Use the complete 4c disk. Both old and new levels have the same file
names but use different formats. See the [4c test notes](docs/stage4c.md).

## Stage 4b1 - Loading screen

The game shows the destination level while reading from disk. Press
2 on the title to try it, then 1 to return. The same screen appears
after the first heart door. Startup and disk errors still use BASIC.

![Ami Heimweg loading Level 2](docs/img/stage4b1-loading2.png)

## Stage 4b - From BACKSTUBE to BLUMEN

Reach the first heart door to continue automatically. Keep the disk in
drive 8. Level 2 starts with the same lives, hearts and points, a fresh
five-minute clock and a new basket. Release any held controls once.
The second door shows the final score. Choose Level 2 on the title
to practise it with a fresh score and full health.

![Level 1 complete with 700 points](docs/img/stage4b-score-finish.png)

## Stage 4a1 - Choose a level

The owner confirmed Stage 4a1 on a physical MEGA65 on 2026-12-20.

The gold star marks the active level. Press **1** or move left for
**BACKSTUBE**, **2** or right for **BLUMEN**. Fire 1 starts the game.
Press **M** to abandon a round and return to the title. After the last
life or reaching home, press fire 1 to return, release and press again
to start. Each switch reads only the selected level file.

![Ami at the flower shop with Level 2 selected](docs/img/stage4a1-title2.png)

Level 2 reuses the route with different shopfronts, pickups and enemies.
Both levels use the [Stage 3j rules](docs/stage3j.md).

## Stage 3j - One level, one basket, five minutes

![Ami starts with three lives, nine hearts and five minutes](docs/img/stage3j-start.png)

Hold down in the basket beside the ice cream shop to save the midpoint.
A paw biscuit restores one heart. Fish, yarn and biscuits now earn 100,
200 and 300 points. A swat clears a rat or stuns a dog or crow for
three seconds. Each new stun earns 50 points.

The 3j D81 contains **CATWALK, CORE and LEVEL1**. Mount the whole disk
and use `LOAD "CATWALK",8` followed by `RUN`.

[Game rules, Xemu screenshots and hardware checks](docs/stage3j.md) · [Flowerpot feasibility](docs/stage3j-pots.md)

The owner confirmed Stage 3j on a physical MEGA65 on 2026-12-20.

## Stage 3i - Four sleeping spots

In the 3i release Ami can sleep in streets **1, 3, 5 and 7**. Hold down in a basket
for 0.8 seconds. When the crescent appears beside the street number,
Ami will return to that basket after losing a life in that street.
Without a save she returns to the current street entrance. She keeps
her points either way.

[Compare the two retries and see the route times](docs/stage3i.md).
The owner confirmed Stage 3i on a physical MEGA65 on 2026-12-19.

## Stage 3h1 - Room for the next stages

The collision map now takes 4,144 bytes. Moving the display buffers and
placing the loader after the engine leaves 5,642 bytes for code growth.
All eight baskets, the scoring rules and the thirteen SEQs remain in
place. [Test the new layout](docs/stage3h1.md) against the approved 3h disk.

## Stage 3h - The gold star

![Ami collects a biscuit, a fish and a ball of yarn for 350 points](docs/img/stage3h.gif)

Look for the gold star in the top row. A paw biscuit earns 50 points,
a fish 100 and a ball of yarn 200. Collecting all 24 items earns 2,800.
You can still reach home with zero points.

The three item counters and your points carry over when Ami loses
a life. The final score stays on screen until you start a new game.
[See the Xemu screenshots and hardware checklist](docs/stage3h.md).
The owner confirmed Stage 3h on a physical MEGA65 on 2026-12-19.

## Stage 3g1 - Plain wicker baskets

![Ami beside the first basket after waking up](docs/img/stage3g1-after.png)

Look for the teal cushion just beyond the bakery trellis. Stand in the
middle and hold **down** for 0.8 seconds. The gold crescent now appears
only in the HUD, next to the street number, once Ami has saved her spot.
That release kept all eight baskets. Stage 3i tests four.

[Compare both versions in Xemu](docs/stage3g1.md) or
[watch Ami fall asleep and return after a lost life](docs/img/stage3g1.gif).
The owner confirmed Stage 3g1 on a physical MEGA65 on 2026-12-19.

## Stage 3g - A nap before the puddle

![Ami sleeps in a basket and returns to it after losing a life](docs/img/stage3g.gif)

In Stage 3g a gold crescent marked the basket just past the bakery trellis.
Stand in the middle and hold **down** for 0.8 seconds. Ami curls up
and a crescent appears beside the street number. Release the stick
to wake her. If she loses a life in that street, press fire 1 to
return to the basket.

Each of the eight streets remembers its own basket until a new game.
Skipping one keeps the street entrance as the restart point. A nap
leaves hearts and lives unchanged.

[See the Xemu screenshots and hardware checklist](docs/stage3g.md).

On 2026-12-19 the owner confirmed Stage 3g on a physical MEGA65
and approved Ami's sleeping animation.

## Stage 3f - Nine lives

![Ami loses three hearts, waits for fire and returns with eight lives](docs/img/stage3f.gif)

Ami has nine lives with three hearts each. A paw biscuit restores
one missing heart. Try stopping in the first puddle. When the last
heart goes, release fire 1 and press it again to continue at the
start of the street. Collected items stay collected. Enemies return
to their starting positions. After the ninth life, fire 1 starts
a new game.

[See the Xemu screenshots and hardware checklist](docs/stage3f.md).

On 2026-12-19 the owner confirmed in Xemu and on a physical MEGA65
that paw biscuits restore a missing heart and Ami returns to the
start of the current street after losing a life.

## Stage 3e2 - Fish and yarn on the ledge

![Ami collects a biscuit, fish and yarn above the bakery](docs/img/stage3e2.gif)

Fish and balls of yarn now rest on the awnings and balconies.
Look for the first ball beside the lamp, a little farther right
on the third awning. [Compare the screenshots](docs/stage3e2.md#xemu-comparison).

On 2026-12-19 the owner confirmed in Xemu and on a physical MEGA65
that the fish and balls of yarn rest on the awnings and balconies
as intended.

## Stage 3e1 - Transparent collectibles

![Ami collects a biscuit, fish and yarn against the original bakery and sky](docs/img/stage3e1.gif)

The bakery window, sign and scrolling sky now show right up to each
pickup's outline. Look at the blue yarn to the right of the first
trellis. Pick it up, drop back down and check the window once more.
[Compare the Xemu screenshots](docs/stage3e1.md#xemu-comparison).

On 2026-12-19 the owner confirmed the transparent collectibles in
Xemu and on a physical MEGA65.

## Stage 3e - Biscuits, fish and yarn

![Ami collects a paw biscuit, a fish and a ball of yarn above the bakery](docs/img/stage3e.gif)

Try three jumps to the right above the bakery. The first awning has
a paw biscuit, the second has a fish and the third has blue yarn.
Look for the yarn one ledge higher in each new street. The HUD
counts each kind separately, up to eight of each. You can turn
back for anything you missed until you reach the heart door.

On 2026-12-19 the owner confirmed Stage 3e on a physical MEGA65.
The tested build still shows dark rectangles around the pickups.

## Stage 3d1 — A wider turn for the crows

![Ami ducks as the crow dives, banks and glides back to its balcony](docs/img/stage3d1.gif)

After the first puddle, wait for the crow to raise its wings and
hold down. Watch it pass over Ami, climb beyond her, bank and
settle back on the balcony. Try approaching from the right as well.
The warning and the timing for ducking on the pavement are unchanged.

On 2026-12-19 the owner confirmed Stage 3d1 on a physical MEGA65,
including the crow's continuous dive, turn and return to the balcony.

## Stage 3d — Sleeping dogs and diving crows

![Ami sneaks past a sleeping dog, jumps over its charge and ducks under a crow](docs/img/stage3d.gif)

Watch the balcony just beyond the first puddle. When the crow
raises its wings, hold down on the pavement until it flies back.
In front of the flower shop in street 2, look for a blue Z. Hold
diagonally down to sneak past the dog. Try walking up to it again
and jumping as it charges.

On 2026-12-19 the owner confirmed Stage 3d in Xemu and on a physical
MEGA65. Both encounters work as intended. The warning interval and
evasive movement feel right.

## Stage 3c — Crouching and sneaking

![Ami sneaks under the flower stand, swats and jumps back on top](docs/img/stage3c.gif)

Hold down to crouch. Push diagonally down to sneak at half speed.
In street 3, pass the puddle and look for the flower stand under
the first window. Try going underneath, then jumping back on top.
Ami stays low until there is room for her ears. The solid bin in
street 6 still needs a jump.

On 2026-12-19 the owner confirmed Stage 3c in Xemu and on a physical
MEGA65. Crouching, sneaking and the transitions to running and
jumping work as intended.

## Stage 3b — Climbing

![Ami climbs to the balcony, comes back down and steps left for a fish](docs/img/stage3b.gif)

Look for the flowering wooden trellis by the bakery door. Stop in
front of it, then push straight up. Release the stick to hang on.
Climb up to the balcony, then press down to return. Step left at
the striped awning to collect the fish. Each street has a different
climb.

On 2026-12-19 the owner confirmed Stage 3b in Xemu and on a physical
MEGA65. Climbing and the transitions to jumping work as intended.

## Stage 3a1 — Wall animation

![Ami braces against the bakery wall, slides and pushes off](docs/img/stage3a1.gif)

Ami reaches for the wall with her front paws, shifts her weight
during the slide and extends her hind legs to spring away. Try a
short tap and a longer slide on either wall. The Stage 3a jump
window, height and horizontal push are unchanged.

On 2026-12-19 the owner confirmed Stage 3a1 in Xemu and on a physical
MEGA65. The slide and push-off now look much more natural.

## Stage 3a — Wall jumps

From the left end of the first red awning, jump left towards the paw
marks. Release fire 2 while keeping left held. When Ami slides, press
fire 2 again and centre the stick. She rebounds to the green canopy.
Up works too. Try the opposite direction above the last awning in
street 2. Both detours are optional.

On 2026-12-19 the owner confirmed Stage 3a on a physical MEGA65 and
in Xemu. The wall jumps and timing felt right. The feedback on the
[original slide animation](docs/img/stage3a.gif) led to Stage 3a1.

## [Stage 2j stable](releases/stage2j)

The complete game takes 324 of the D81's 3,160 data blocks, down from
1,514. The loader unpacks the nine data files once at startup. Use
the complete disk for this version. The level, artwork and controls
are unchanged. [Stage 2j notes](docs/stage2j.md) cover the loading
times, disk capacity and PAL measurements. On 2026-12-19 the owner
confirmed the build on a physical MEGA65 and reported unchanged
play and a peak of 92 logical PAL lines.

## [Stage 2i3 stable](releases/stage2i3)

On 2026-12-19 the owner confirmed [Stage 2i3](docs/stage2i3.md) in
Xemu and on a physical MEGA65. The top line of the HUD now stays
steady during vertical scrolling. The character generator starts
one physical raster earlier, with the visible border unchanged.

## [Stage 2i1 stable](releases/stage2i1)

**Leave fire 2 released when starting with fire 1.** The game learns
the idle signal on the title screen. Press fire 2 to jump. Holding it
through landing and then letting go should leave Ami on the ground.
On 2026-12-19 the owner confirmed
[build 9e3abb6](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage2i1-stable)
in Xemu and on a physical MEGA65. Fire 2 jumps on press. The owner
also noticed an intermittent stripe at the top during upward jumps.

## [Stage 2i stable](releases/stage2i)

Ami's route now spans 4,096 by 768 pixels. Look for cats in the lit
windows, follow the striped awnings past the upper floors and jump
above the chimneys. The [eight street views](docs/img/stage2i-street.png)
show the new scale. Ami keeps her size, pace and jump height.
On 2026-12-19 the owner confirmed
[build 12c5dc3](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage2i-stable)
in Xemu and on a physical MEGA65, including smooth vertical scrolling
during long falls. All 19 Xemu tests passed. The owner also noticed
that fire 2 jumps on release in Stage 2i. Up jumps on press.

## [Stage 2h1 stable](releases/stage2h1)

Watch the star above the rooftops as Ami runs and jumps. The sky,
stars and setting sun stay fixed. The distant town moves half as far
as the houses in both directions. The camera, movement and collisions
use the confirmed Stage 2h rules. On 2026-12-19 the owner confirmed
[build af25e7a](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage2h1-stable)
on a physical MEGA65. All 19 Xemu tests passed.

## Play

Mount the complete D81 in drive 8 on a PAL MEGA65 with Attic RAM. Enter
`LOAD "CATWALK",8` and then `RUN`. Keep CATWALK, CORE and LEVEL1 together.
All four worlds load at startup. Choose **Geschichte** to watch the
intro and play through the forest, courtyards, street and gardens.
To start at a chapter, use left/right and fire 1 at the title or press
**1** to **4** directly. **M** abandons the current run and returns
to the title. **S** switches the music off or on.

Use joystick **port 2**. Left/right moves, fire 1 starts, swats, continues or returns to the title,
and fire 2 (C64GS POTX) jumps. Release fire 2 before starting.
Up also jumps unless Ami can climb straight up. On a trellis, move
sideways to let go, or press fire 2 to jump away. A fresh diagonal
up also jumps. Press **X** to return to BASIC. Enter `RUN` to play again.

On the ground, hold down to crouch or down with left/right to sneak.
At the midpoint of each world, hold straight down in the basket until the
crescent appears in the HUD.
A fresh straight down press on a trellis still starts a descent when
there is room below. Fire 1 swats even when crouching. Fire 2 jumps
when there is headroom.

Use down and fire 1 to drop through a platform. Swat the knots to
open new paths. Regular fish give 100 points and toy springs give
200. Paw biscuits restore one heart up to a maximum of nine.

## [Stage 2h stable](releases/stage2h)

In streets 1, 3, 5 and 7, one rat patrols an iron balcony. Ami can
pass safely underneath it or jump up and swat. The green bins in
streets 3 and 6 block the pavement. Jump towards a bin and release
the direction above it to stand on its lid.

The [collision map](docs/design.md) gives Ami solid obstacles and
one-way ledges while keeping the speed, camera and all 84 poses from
[Stage 2g](docs/stage2g.md). On 2026-12-18 the owner confirmed
[build 4c03436](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage2h-stable)
in Xemu and on a physical MEGA65. Landings and encounters with rats
worked as intended.

[Stage 2g stable](releases/stage2g) · [Stage 2f2 stable](releases/stage2f2) · [Stage 2f stable](releases/stage2f) · [Stage 2e stable](releases/stage2e) · [Stage 2d stable](releases/stage2d) · [Stage 2c stable](releases/stage2c) · [Stage 2b stable](releases/stage2b) · [Stage 2a stable](releases/stage2a) · [Stage 1b](releases/stage1b) · [Jump animation](docs/stage1b.md) · [Stage 1a](releases/stage1a)

## Build

Install Python 3.10 or later with Pillow and py65, plus Java. Place KickAss65CE02-5.25.jar in tools/bin or set KICKASS_JAR. Run `python3 tools/build.py` from the repository root. Outputs are build/CATWALK.PRG and build/CATWALK65.D81. Run `python3 tools/check_stage8e.py` from the root. See the [build and test notes](releases/stage8e/) for a full replay. No ROM or assembler is distributed.

[Stage 1a tests and art](docs/stage1a.md) · [Design](docs/design.md) · [Memory](docs/memory_map.md) · [Working rules](CLAUDE.md)

Stage 0 tooling, artwork and [disk test](src/stage0.asm) remain available for reference. Continue development from src/main.asm.

## Stable tags

After the owner confirms a physical MEGA65 test, record the approved commit
as described in [Stable releases](docs/stable-tags.md). The [Stable tags
workflow](https://github.com/Niederrheiner-KKB74/Catwalk65/actions/workflows/stable-tags.yml) checks both game files
and creates missing tags. A test build alone does not count as approval.
