# Stage 8e · Levelauswertung und Auszeichnungen

[CW65-8E.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8e/CW65-8E.D81) · [Testpaket und Build](../releases/stage8e/) · [Prüfsummen](../releases/stage8e/SHA256SUMS)

**[Auf dem MEGA65 bestätigt](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8e-stable) · 84 logische PAL-Rasterzeilen.**

Am Ende jedes Kapitels zeigen Ami und
Toffi, was du gefunden hast. Die Spieluhr hält an. Mit **links** oder
**rechts** wechselst du zwischen den Namen der Medaillen und den Tipps,
wie du sie bekommst. Lass **Feuer 1** los und drücke die Taste erneut,
um zum nächsten Kapitel oder nach Hause zu gelangen.

![Nach dem Straßenkapitel erscheinen drei Pfoten. Ein Druck nach rechts zeigt die Bedingungen für die sechs Medaillen.](img/Catwalk65-Stage-8e-Tipps.gif)

## Was zählt

Die linke Seite zeigt dein Ergebnis für das gerade abgeschlossene Kapitel.
Rechts neben **Heimweg** steht, wie viele der 110 Fundstücke du in diesem
Durchlauf schon gesammelt hast. Die Punktzahl oben enthält wie bisher
auch Punkte für andere Aktionen. Für Auszeichnungen gibt es keine
zusätzlichen Punkte.

| Kapitel | Fische | Spielspiralen | Pfotenbiskuits | Goldfische | Summe |
|---|---:|---:|---:|---:|---:|
| Wald | 16 | 7 | 2 | 3 | 28 |
| Hinterhöfe | 16 | 7 | 2 | 3 | 28 |
| Straße | 10 | 8 | 5 | 3 | 26 |
| Gärten | 16 | 7 | 2 | 3 | 28 |
| **Heimweg** | **58** | **29** | **11** | **12** | **110** |

**Bis zu fünf goldene Pfoten** kannst du pro Kapitel verdienen.
Eine gibt es für das Ziel, je eine weitere für mindestens die Hälfte
der Fundstücke, alle Fundstücke, den Besuch im Geheimraum und ein
Kapitel ohne Verletzung. Goldfische zählen bei beiden Sammelzielen mit.
Auf der Straße liegt die Hälfte bei 13, in den anderen Kapiteln bei 14.

Ein Pfotenbiskuit heilt ein Herz, wenn eines fehlt. Eine frühere
Verletzung bleibt in der Auswertung sichtbar. Auch nach einem neuen
Versuch bleiben die gesammelten Gegenstände und die erlittenen Treffer
erhalten. Wenn die Uhr abläuft, verlierst du ein Leben. Der Zähler
für Verletzungen bleibt dabei unverändert.

## Die sechs Auszeichnungen

| Medaille | Bedingung |
|---|---|
| Samtpfote | Schließe das Kapitel ohne einen Treffer ab. |
| Fischliebhaberin | Sammle im Kapitel alle normalen Fische und alle drei Goldfische. |
| Wirbelwind | Erreiche das Ziel in höchstens 90 Sekunden aktiver Spielzeit. |
| Schatzjägerin | Besuche auf dem Weg vom Wald nach Hause alle vier Geheimräume. |
| Neun Leben | Beende alle vier Kapitel ohne ein Leben zu verlieren. |
| Perfekter Heimweg | Bringe alle 110 Fundstücke bis zum Ende der Gärten. |

Die oberen drei Medaillen gelten für das jeweilige Kapitel. Bei
„Wirbelwind“ zählt auch die Spielzeit vor einem erneuten Versuch.
Du kannst im Geheimraum umkehren, ohne einen Fisch mitzunehmen.
Der Besuch zählt trotzdem und jeder Raum wird nur einmal gewertet.

Für die unteren drei Medaillen beginnst du mit der Geschichte oder
mit **1** im Wald. Ein Direkteinstieg in ein späteres Kapitel eignet
sich zum Üben. Mit **M** kehrst du zum Titel zurück und beginnst einen
neuen Durchlauf. Die Auszeichnungen gelten in Stage 8e für den laufenden
Durchgang. Das dauerhafte Speichern ist für Stage 8f vorgesehen.

![Alle 110 Fundstücke, fünf Pfoten in den Gärten und sechs verdiente Medaillen im vollständigen Xemu-Testlauf](img/Catwalk65-Stage-8e-Perfekt.png)

## Test auf dem MEGA65

1. Starte die D81 in Laufwerk 8 mit `LOAD "CATWALK",8` und `RUN`.
   Verwende den PAL-Modus, Attic-RAM und einen Joystick an Port 2.
2. Drücke am Sessel **3** und lass den Joystick **20 Sekunden** los.
   Beende mit **X**. Lies den Spitzenwert vor dem nächsten `RUN` aus.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Der Vergleichswert von [Stage 8d](stage8d.md) liegt auf echter
   Hardware bei 81 logischen PAL-Rasterzeilen. Stage 8e erreichte 84.
3. Starte erneut. Mit **4** erreichst du die letzte Auswertung und die
   Heimkehr über nur ein Kapitel. Halte beim Zieleinlauf Feuer 1 gedrückt.
   Die Auswertung soll stehen bleiben und die Pfoten sollen nacheinander
   erscheinen. Wechsle zwischen Namen und Tipps und prüfe die Restzeit.
4. Lass die Taste los und drücke erneut. Die Heimkehr zeigt beide Katzen
   auf dem Sessel. Nach dem Direkteinstieg bleiben alle drei Medaillen
   unter „Heimweg“ dunkel.
5. Prüfe bei einem Start im Wald, ob der folgende Kapitelwechsel die
   Punktzahl, Herzen und Leben übernimmt. Die neue Uhr beginnt bei 6:30.

## Prüfergebnisse

Die Abbildungen stammen aus Xemu e2a668f8 mit ROM 920395 im PAL-Modus.
Die Tabelle zeigt die höchsten gemessenen logischen Rasterzeilen im
Stand und auf unveränderten Routen bis X = 4046. Hardware und Emulator
haben unterschiedliche Messwerte.

| Kapitel | 20 s Stand 8d | 20 s Stand 8e | Route 8d | Route 8e |
|---|---:|---:|---:|---:|
| Wald | 31 | 30 | 49 | 49 |
| Hinterhöfe | 29 | 28 | 46 | 46 |
| Straße | 49 | 49 | 69 | 68 |
| Gärten | 32 | 32 | 48 | 48 |

Die Standardroute endet mit **10.760 Punkten und 75 Fundstücken**.
Die vollständige Sammelroute erreicht **18.980 Punkte**, alle vier
Geheimräume und alle sechs Medaillen. Beide enden zu Hause mit neun
Herzen und drei Leben. Die Spitzenwerte liegen bei 78 und 77 Zeilen.
Für die Standardroute kamen gegenüber 8d vier Lesepausen und vier
Tastendrücke hinzu.

- 14 Xemu-Läufe prüfen unter anderem das Halten von Feuer 1 über 252
  PAL-Bilder, das Umschalten der Tipps und den Neustart mit **M**.
- 14.544 Kombinationen aus Fundstücken und Treffern sowie zwölf Fälle
  für die Auszeichnungen des ganzen Heimwegs bestehen den Programmtest.
- 30.516 Spielbilder und 7.554 weitere Bilder in den Wandsprunggassen
  stimmen im Vergleich der Spielzustände mit Stage 8d überein.
- Alle 46 bisherigen Tests bestehen. Die Daten von Stage 8d bleiben in
  ihren 46 komprimierten Blöcken bytegenau erhalten. Die Auswertung
  braucht einen weiteren Block in CORE. Der Lader hat 362 simulierte
  Fehler erkannt. Die Diskette hat 796 freie Blöcke.

[Xemu](stage8e-xemu.csv) · [CPU und DMA](stage8e-py65.csv) · [Speicherplan](memory_map.md) · [Technik](design.md)
