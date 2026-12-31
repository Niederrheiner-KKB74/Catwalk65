# Stage 8a · Speicher und Laufzeit vor Version 1.1

[Spieldiskette und Build](../releases/stage8a/) · [Speicherplan](memory_map.md) · [Xemu-Messdaten](stage8a-xemu.csv) · [CPU und DMA](stage8a-py65.csv)

**Der normale Build entspricht Version 1.0 bis zum letzten Byte.**
Diese Diskette eignet sich als Vergleich für die kommenden Animationen.
[Stage 8a](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8a-stable) wurde am 31.12.2026 auf einem echten MEGA65 bestätigt.
Der Besitzer hat beim Straßentest **78 logische PAL-Rasterzeilen** gemessen.
Der vergleichbare Xemu-Direktstart ergab 48. Für spätere Vergleiche auf
echter Hardware ist 78 der Referenzwert für diesen Test.

## Kurzer Test am MEGA65

1. Starte die [Testdiskette](../releases/stage8a/CW65-8A.D81) oder die vorhandene
   Version 1.0 mit `LOAD "CATWALK",8` und `RUN` im PAL-Modus.
2. Wähle am Sessel mit **3** die Straße und bewege den Joystick an Port 2
   für etwa 20 Sekunden nicht. Toffi sollte zu sehen sein.
3. Beende mit **X** und gib die beiden BASIC-Zeilen nacheinander ein.

```basic
BANK 0
PRINT PEEK(46592)+256*PEEK(46593)
```

Notiere den Wert. Die Bankwahl ist wichtig. Auf ROM 920395 las BASIC ohne
sie nach dem Ausstieg die falschen Bytes. Ein erneutes `RUN` löscht den
Messwert. Optional kannst du bei einem zweiten Lauf bis zur ersten Gasse
gehen, an den Wänden hochspringen und erneut messen. Wenn die Bildrate
sichtbar einbricht oder es flackert, ist die genaue Stelle hilfreich.

## PAL-Messung in Xemu

Xemu e2a668f8, ROM 920395, PAL. Jede Tabellenzelle stammt aus einem eigenen
Start mit demselben Diskettenabbild. Der Zähler enthält auch den Weg über
den Titel. „Route“ endet einen Spieltick vor dem Kapitelwechsel bei X = 4046.

| Kapitel | 20 s Stillstand | Route | PAL-Bilder der Route | Spielticks | Punkte |
|---|---:|---:|---:|---:|---:|
| Wald | 23 | 43 | 2.695 | 2.156 | 2.620 |
| Hinterhöfe | 21 | 45 | 3.021 | 2.417 | 3.060 |
| Straße | 48 | 68 | 3.211 | 2.569 | 1.790 |
| Gärten | 26 | 45 | 3.021 | 2.417 | 3.290 |

Die ersten beiden Messspalten zeigen jeweils den Spitzenwert in logischen
Rasterzeilen. Beim vollständigen Durchspielen über **Geschichte** stieg
der Wert beim Wechsel von der Kapitelkarte zur Straße von 51 auf **77**.
Bis zum Schluss blieb es bei 77. Ami erreichte Toffi mit 10.760 Punkten,
neun Herzen und drei Leben. Das Schlussbild stimmt mit dem Stage-7a-Lauf überein.

Die Spieluhr und die Interpolationsphase entsprachen bei allen vier
Direktstarts dem Verhältnis von 40 Spielticks zu 50 PAL-Bildern pro
Sekunde. Die Messung beginnt in Zeile 249, endet nach der Bildausgabe
und zählt modulo 312. Sie erfasst weder den Kaltstart noch ausgeblendete
Neustarts. Eine ganze verpasste Bildperiode könnte unbemerkt bleiben.
Daher lässt sich aus dem Spitzenwert keine garantierte CPU-Reserve ableiten.

In der Xemu-Tabelle stehen `longidle1–4` für 1.000 Bilder ohne Eingabe,
`finish1–4` für die vier Routen und `story` für die vollständige Geschichte.
`street-1`, `street0` und `street1` grenzen den ersten Straßenbildaufbau ein.
`eventRows` enthält auch die Eingaben bis zum Titel. Die Direktwahl erfolgt
nach 3.200 Replay-Schritten. Die Route beginnt mit dem nächsten Bild.

## Was kostet ein Bild?

Die folgenden Werte stammen aus dem assemblierten Spiel im py65-Modell.
CPU-Werte dienen nur dem relativen Vergleich. DMA-Jobs und Bytes zählen
die expliziten Kopier- und Füllaufträge über $D705. VIC-Zugriffe, laufende
Samplewiedergabe und Wartezeiten auf den Bus sind darin nicht enthalten.
Die Tabelle zeigt Mittelwert und Maximum je Bild auf den vier Routen.
Maxima in derselben Zeile können in verschiedenen Bildern auftreten.

| Kapitel | py65-Zyklen | DMA-Jobs | DMA-Bytes | Ami-Transfers gesamt | Toffi-Transfers gesamt |
|---|---:|---:|---:|---:|---:|
| Wald | 30.431 / 73.125 | 42 / 186 | 8.912 / 19.436 | 51 | 0 |
| Hinterhöfe | 28.402 / 71.547 | 46 / 199 | 9.172 / 23.788 | 76 | 0 |
| Straße | 55.522 / 119.323 | 86 / 271 | 12.441 / 25.040 | 36 | 1.047 |
| Gärten | 30.910 / 67.915 | 40 / 185 | 9.952 / 23.788 | 88 | 0 |

Am Start der Straße werden selbst bei stehender Ami **1.000 Toffi-Bilder
in 1.000 PAL-Bildern** übertragen. Die Rohbilder allein machen 884.000 Bytes
aus. Ein unveränderter Bildindex reicht als Kriterium zum Überspringen
der Kopie nicht aus. Die letzten 116 Bytes des Puffers teilt sich Toffi
mit der Kartenprojektion. Auch der Hintergrund kann sich ändern.

## Qualitätssicherung

Zwei Builds von Stage 8a ergaben dieselbe PRG, Symboltabelle und D81.
Die normale D81 stimmt mit der veröffentlichten Version 1.0 überein.
Alle 46 Tests für Spielablauf, Darstellung und Ton bestanden. Der Lader hat
342 simulierte Fehler erkannt, darunter 144 ungültige Levelheader.
Die Messreihen für vier Kapitel, zwei Eingabearten und zwei Messdauern
lieferten bei Wiederholung dieselben Werte. Die 73 Bytes zwischen
Spielzustand und Zeichenpuffer behielten in allen 17.956 ausgewerteten
Bildern ihr Prüfmuster. Der Rastertest deckt alle 312 Zeilen mit je
sieben unterschiedlichen vorherigen Höchstwerten ab.

## Platz für neue Posen

Von 42 Einträgen in der Ladetabelle belegt jeder sechs Bytes. Ein 43.
Eintrag würde den Ein-Byte-Index überfordern. Daher nutzt die Probe
den freien Teil des vorhandenen Blocks AMIWALL. Die regulären 176
Ami-Posen und 21 Toffi-Posen behalten ihre Nummern.

| Ressource | Spielversion 1.0 / Stage 8a | Isolierte Speicherprobe |
|---|---:|---:|
| Freier Platz für residenten Code | 332 Bytes | 305 Bytes |
| Größe von AMIWALL nach Entpacken | 49.216 Bytes | 65.040 Bytes |
| Größe von AMIWALL auf Diskette | 5.829 Bytes | 8.463 Bytes |
| Freie Diskettenblöcke | 932 | 922 |
| Ladeeinträge | 42 | 42 |

Die Probe verwendet vorhandene Bilder als Testdaten für **zwölf weitere
Ami-Posen und vier Toffi-Posen**. Die Bankumschaltung kostet 27 Bytes.
Neue Zeichnungen können sich anders komprimieren. Hinzu kommt später
der Programmcode für das Verhalten der beiden Katzen.

Der Kaltstart der Probe hat alle 42 Blöcke geprüft. Nur AMIWALL hat sich
unter den komprimierten Daten geändert. Der Test hat 864 Übertragungen
für Ami, 864 Wiederholungen ohne erneute Kopie und 432 Darstellungen
von Toffi geprüft. Er kontrolliert die Bildpunkte, die transparenten
Ränder und die Rückkehr zur ursprünglichen Bank. Die Probe wird in einem
temporären Verzeichnis gebaut. Sie ist kein spielbarer Animationsstand.

## Empfehlung für Stage 8b

Beginne mit sechs Bildern für das Putzen der Pfote und ihren Spiegelbildern.
Der Zähler läuft mit 40 Hz und wird nach dem Laden explizit initialisiert.
Jede Eingabe soll Ami sofort wieder steuern, auch im fünften PAL-Bild
ohne Spieltick. Körbchen, Klettern, Sprünge, Treffer, Intro und Kapitelkarten
behalten Vorrang. Prüfe zuerst die Straße mit Toffi im Bild und anschließend
alle vier Kapitel mit denselben Routen.
