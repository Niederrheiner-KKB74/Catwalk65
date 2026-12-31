# Stage 8d · Lebendige Hintergründe

[CW65-8D.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8d/CW65-8D.D81) · [Testpaket und Build](../releases/stage8d/) · [Prüfsummen](../releases/stage8d/SHA256SUMS)

**[Stage 8d](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8d-stable) wurde am 31.12.2026 auf einem echten MEGA65 bestätigt.**
An 99 Stellen in den vier Kapiteln gibt
es 18 neue Motive zu entdecken. Einige Tiere legen unterschiedlich lange
Pausen ein. Alle neuen Bewegungen bleiben im Hintergrund. Ami kann den
Tieren weder schaden noch mit ihnen zusammenstoßen.

![Wald, Hinterhöfe, Straße und Gärten in vier Ausschnitten aus Xemu](img/Catwalk65-Stage-8d-Panorama.gif)

## Wo sich das Warten lohnt

- **1 · Wald** – Am ersten dicken Stamm rechts knabbert ein Eichhörnchen.
  Ein Blatt segelt zu Boden, ein Schmetterling flattert an Ami vorbei.
  Zwischen den Bäumen leuchten Glühwürmchen und Staub tanzt im Sonnenlicht.
- **2 · Hinterhöfe** – Links öffnet sich ein Fenster und der Vorhang weht
  heraus. Aus der Rinne tropft Wasser. Auf der Leine bewegen sich Socken
  und Handtücher. Über den Dächern steigt Rauch auf.
- **3 · Straße** – Die Leuchtreklame an der Backstube flackert kurz.
  Laufe zur blauen Haustür mit der **11** und schau nach rechts. Das Auto
  hinter dem Zaun fährt nur bei Grün. Weiter beim Café siehst du zwischen
  den Häusern Fußgänger mit Einkaufstaschen.
- **4 · Gärten** – Am Anfang fliegt eine Blaumeise aus dem Vogelhaus.
  Eine Biene besucht die Rosen, eine Libelle schwebt über dem Wasser und
  ein Frosch blinzelt auf dem Seerosenblatt. Kurz vor der Levelmitte
  besprüht ein Rasensprenger die Rosen unter dem Holzsteg.

![Eichhörnchen, Ampel und Auto, Fußgänger und Rasensprenger in der Vergrößerung](img/Catwalk65-Stage-8d-Details.gif)

Beide Montagen zeigen getrennt aufgenommene Spielszenen aus Xemu.
Jeder Ausschnitt läuft mit 310 PAL-Bildern in 6,2 Sekunden.

## Vergleich auf dem MEGA65

1. Verwende den PAL-Modus, Attic-RAM und einen Joystick an Port 2.
   Lege die D81 in Laufwerk 8 ein. Starte mit `LOAD "CATWALK",8` und `RUN`.
2. Drücke am Sessel **3** und lass den Joystick **20 Sekunden** los.
   So erfasst die Messung wieder Toffis Begrüßung und Amis Pfotenwäsche.
3. Beende mit **X**. Lies den Spitzenwert vor dem nächsten `RUN` in BASIC aus.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Auf dem echten MEGA65 ergab [Stage 8c](stage8c.md) **76 logische
   PAL-Rasterzeilen**. Stage 8d erreichte **81**, fünf mehr als Stage 8c.
4. Probiere danach die vier Kapitel mit **1** bis **4** aus. Achte beim
   Scrollen auf die Bildränder und darauf, dass Ami, Toffi und die
   beweglichen Plattformen vor den neuen Motiven bleiben. Mit **M**
   geht es zurück zum Sessel.

## Messungen und Prüfungen

Xemu e2a668f8 mit ROM 920395 im PAL-Modus. Die Tabelle enthält die
Spitzenwerte in logischen Rasterzeilen. Die Routen enden bei X = 4046.
Die Messwerte lassen sich nur innerhalb derselben Umgebung vergleichen.

| Kapitel | 20 s Stand 8c | 20 s Stand 8d | Route 8c | Route 8d |
|---|---:|---:|---:|---:|
| Wald | 23 | 31 | 43 | 49 |
| Hinterhöfe | 22 | 29 | 45 | 46 |
| Straße | 48 | 49 | 69 | 69 |
| Gärten | 26 | 32 | 45 | 48 |

Die neun Standardläufe verwenden dieselben Eingaben wie in Stage 8c.
Die komplette Geschichte endet wieder mit **10.760 Punkten, neun Herzen
und drei Leben**. Der Spitzenwert beträgt 73 Zeilen, zuvor 77. Wegen der
geänderten Ladezeit zeigt das Schlussbild eine andere Schlafpose.
Mit 45 zusätzlichen PAL-Bildern Wartezeit am Titel stimmt auch das
Schlussbild bytegenau überein. Dieser zweite Lauf erreicht 78 Zeilen.

- Der Vergleich über 30.516 PAL-Bilder ergibt denselben Spielverlauf
  einschließlich Kamera, Energie, Punkten und Uhr. Weitere 7.554 Bilder
  prüfen beide Wandsprunggassen gegen Stage 8c.
- Der Test liest alle 832 Animationsbilder von der Diskette und vergleicht
  sie mit den Pixelvorlagen. 792 Ansichten prüfen unter anderem Bildränder,
  Zeichenreihenfolge und die reservierten Zeichen der Plattformen.
- Alle 46 bisherigen Tests bestehen. Der Lader liest 46 Datenblöcke aus
  CORE und LEVEL1 und weist 358 simulierte Fehler zurück.
- Die Diskette hat 845 freie Blöcke. Beim Kapitelwechsel kopiert der
  MEGA65 einmalig 632 Bytes aus dem Attic-RAM. Während des Spiels sind
  keine zusätzlichen Diskettenzugriffe nötig.

[Xemu](stage8d-xemu.csv) · [CPU und DMA](stage8d-py65.csv) · [Speicherplan](memory_map.md) · [Technik](design.md)
