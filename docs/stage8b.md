# Stage 8b · Ami putzt sich

[CW65-8B.D81](../releases/stage8b/CW65-8B.D81) · [Build und Prüfsummen](../releases/stage8b/) · [Referenzmessung auf dem MEGA65](stage8a.md)

**[Stage 8b](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8b-stable) wurde am 31.12.2026 auf einem echten MEGA65 bestätigt.**
Der Straßentest ergab **81 logische PAL-Rasterzeilen**, drei mehr als
bei Stage 8a. Für die nächste Messung auf Hardware gilt 81 als Referenz.

![Ami setzt sich im Garten, leckt ihre Pfote und streicht sich übers Gesicht.](img/Catwalk65-Stage-8b-Ami.gif)

Der Ausschnitt stammt aus Xemu. Die Wartezeit ist in der Vorschau verkürzt.
Die Bewegung selbst dauert im Spiel und in der Vorschau **2,4 Sekunden**.

## So verhält sich Ami

Nach **vier Sekunden** ohne Eingabe auf festem Boden setzt sich Ami hin.
Sie hebt eine Pfote, schließt die Augen und leckt die Pfote zweimal.
Dann streicht sie über Schnauze und Wange bis zum Ohr und steht wieder
auf. Bleibt der Joystick frei, wartet sie erneut vier Sekunden. Die sechs
Posen gibt es für beide Blickrichtungen.

Eine Richtung oder eine der beiden Feuertasten beendet das Putzen sofort.
Kollisionen, Treffer und die Spieluhr bleiben aktiv. Auf der Schaukel,
beim Klettern, im Keller, während einer Landung und im Schlaf bleibt die
jeweilige normale Bewegung erhalten.

## Auf dem MEGA65 testen

1. Lege die D81 in Laufwerk 8 eines PAL-MEGA65 mit Attic-RAM ein. Schließe
   einen Joystick an Port 2 an. Starte mit `LOAD "CATWALK",8` und `RUN`.
2. Drücke am Sessel **3** für die Straße. Lass den Joystick etwa 20 Sekunden
   in Ruhe. Beobachte Ami und Toffi. Die Pfote soll ruhig zur Wange wandern
   und Amis Standpunkt dabei gleich bleiben.
3. Beende mit **X**. Lies vor dem nächsten `RUN` den Spitzenwert aus.
   Die Bankwahl sorgt dafür, dass BASIC den richtigen Speicher liest.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Der Referenzwert von **Stage 8a auf echter Hardware ist 78**. Vergleiche
   nur Läufe mit demselben Start und derselben Wartezeit.

4. Starte erneut und wähle **4** für die Gärten. Gehe ein paar Schritte
   nach rechts und lass Ami stehen. Drehe sie im nächsten Versuch nach
   links. Prüfe bei verschiedenen Posen kurz **Feuer 1** für den Pfotenhieb,
   **Feuer 2** für den Sprung und die Richtungen. Die Eingabe soll sofort
   wirken. Die Putzbewegung darf dabei nicht zu Ende laufen.
5. Optional kannst du bei einem Körbchen während der Pfotenwäsche **unten**
   halten. Ami soll wie gewohnt einschlafen und den Kontrollpunkt setzen.

## Vergleich mit Stage 8a

Xemu e2a668f8, ROM 920395, PAL. Die Angaben sind Spitzenwerte in
logischen Rasterzeilen. Für die Routen endet die Messung jeweils bei
X = 4046, einen Spieltick vor dem Kapitelwechsel. Alle acht Werte und
die Punkte entsprechen den Messungen von Stage 8a bei gleicher Eingabe.

| Kapitel | 20 s Stillstand | Route | Punkte |
|---|---:|---:|---:|
| Wald | 23 | 43 | 2.620 |
| Hinterhöfe | 21 | 45 | 3.060 |
| Straße | 48 | 68 | 1.790 |
| Gärten | 26 | 45 | 3.290 |

Der vollständige Weg über **Geschichte** endete mit 10.760 Punkten,
neun Herzen, drei Leben und einem Spitzenwert von 77 Zeilen. Bei gleichen
Eingaben blinkte nur das Schlafzeichen im Schlussbild um vier PAL-Bilder
versetzt. Mit vier zusätzlichen Bildern Wartezeit am Titel war das
Schlussbild bytegleich. Die Eingaben ab Spielbeginn blieben gleich.

In einem zusätzlichen Gartentest mit Richtungswechsel lag der Spitzenwert
bei 26 statt 25 Zeilen. Bei gleicher Animationsphase waren es zweimal 25.
Die Xemu-Werte sind keine Vorhersage für echte Hardware.

## Technische Prüfungen

- Zwei getrennte Builds lieferten identische PRG, D81 und Symboltabellen.
  Von 42 komprimierten Datenblöcken hat sich nur AMIWALL geändert.
  Die bisherigen 176 Ami-Posen, Toffi, die Level und der Ton bleiben erhalten.
- Der Test für die Pfotenwäsche prüft zwei Zyklen in jeder Richtung,
  alle zwölf Posen im Bildpuffer und 60 kurze Eingaben in den fünf
  PAL-Phasen. Er prüft auch Treffer, Zeitablauf, Neustart und Kapitelwechsel.
- Ein zusätzlicher Vergleich mit dem früheren Build umfasste 28.240
  PAL-Bilder in py65. In jedem Kapitel begannen je zehn Einzel- und
  Kombinationseingaben pro Blickrichtung während der Pfotenwäsche.
  Alle 30 verglichenen Zustandswerte, darunter Position, Geschwindigkeit,
  Spielzeit, Herzen und Punkte, stimmten in jedem Bild mit Stage 8a überein.
- Alle 46 bisherigen Tests für Spielablauf, Grafik und Ton bestanden.
  Der gesonderte Audiotest und die Speicherprobe mit vier zusätzlichen
  Toffi-Bildern liefen ebenfalls durch. Der Lader erkannte alle 342
  simulierten Fehler, darunter 144 fehlerhafte Levelheader.
- In den 15.948 Bildern der vier Routen und Stillstandstests blieben
  die 72 freien Bytes hinter dem Putz-Zähler unverändert. Im Stillstand
  gab es pro Kapitel 34 Übertragungen für Ami in 1.000 Bildern. Auf den
  vier Spielrouten blieb die Zahl der Bildübertragungen gleich.

[Messdaten aus Xemu](stage8b-xemu.csv) · [CPU- und DMA-Messungen mit py65](stage8b-py65.csv) · [Speicherplan](memory_map.md) · [Ablauf im Spiel](design.md)
