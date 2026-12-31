# Stage 8c · Toffi zeigt den Weg

[CW65-8C.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8c/CW65-8C.D81) · [Testpaket und Build](../releases/stage8c/) · [Prüfsummen](../releases/stage8c/SHA256SUMS)

**[Stage 8c](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8c-stable) wurde am 31.12.2026 auf einem echten MEGA65 bestätigt.**
Der Straßentest ergab **76 logische PAL-Rasterzeilen**, fünf weniger als
bei [Stage 8b](stage8b.md). Für den nächsten Hardwaretest gilt 76 als Referenz.

## Die Begrüßung

![Toffi springt vor der Bäckerei zu Ami und schmiegt seine Wange an sie.](img/Catwalk65-Stage-8c-Toffi.gif)

Wähle am Sessel **3** für die Straße. Wenn du eine halbe Sekunde wartest,
kommt Toffi vom Tisch herunter. Ami schließt die Augen, während Toffi
seine Wange zweimal an ihre schmiegt. Nach insgesamt zwei Sekunden sitzt
er wieder auf dem Tisch. Bleibt Ami stehen, beginnt nach vier Sekunden
wie bisher die Pfotenwäsche.

Wer sofort losläuft, überspringt die Begrüßung. Auch währenddessen kannst
du jederzeit springen, laufen, dich ducken oder die Pfote einsetzen.
Toffi schaut dir dann nach. Sein erster Sprung zur Markise bleibt erhalten,
auch wenn Ami schon am Tisch vorbeigelaufen ist.

## Der Weg durch die Straße

- **An den Markisen** schaut Toffi abwechselnd zu Ami zurück und zum
  nächsten Fensterbrett, solange er auf sie wartet.
- **Vor den beiden Wandsprunggassen** miaut er jeweils einmal, bevor er
  die Sprünge vormacht. Ein bereits angefordertes Fauchen hat Vorrang.
- **Am Café** schnuppert er am Lüftungsgitter, springt auf den Tisch
  und blickt zurück. Stelle Ami vor das Gitter und drücke **unten**, um
  in den Keller zu gelangen. Toffi wartet draußen.

![Toffi schnuppert an der Kellerluke und springt auf den Cafétisch.](img/Catwalk65-Stage-8c-Cafe.gif)

Wenn du von oben kommst, ist das Schnuppern im Vorbeilaufen nur kurz
zu sehen. Bleib auf dem kleinen blauen Vorsprung links vom Café kurz
stehen, bis die Kamera die Luke zeigt. Beide GIFs zeigen vergrößerte
Ausschnitte aus Xemu mit dem tatsächlichen PAL-Timing.

## Test auf dem MEGA65

1. Starte die D81 in Laufwerk 8 mit `LOAD "CATWALK",8` und `RUN`.
   Verwende den PAL-Modus, Attic-RAM und einen Joystick an Port 2.
2. Drücke am Titelbild **3** und lass den Joystick etwa 20 Sekunden
   in Ruhe. Prüfe, ob die Köpfchen sich berühren und die Pfoten der
   beiden Katzen beim Anschmiegen an ihrem Platz bleiben.
3. Beende mit **X**. Lies den Spitzenwert vor dem nächsten `RUN` in BASIC aus.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Vergleiche den Wert mit den **81 logischen PAL-Rasterzeilen** von
   Stage 8b auf derselben Hardware. Bei Stage 8a waren es 78.
4. Starte die Straße erneut. Unterbrich die Begrüßung nach ungefähr
   einer Sekunde mit **Feuer 1** oder **Feuer 2**. Ami soll im selben
   Bild reagieren und Toffi die Wange zurückziehen.
5. Prüfe beim Weiterspielen die Blickrichtung auf der Markise, die
   beiden Rufe und den Abstecher in den Keller. Mit **M** kommst du
   zurück zum Sessel.

## Messungen und Prüfungen

Xemu e2a668f8, ROM 920395, PAL. Die Tabelle zeigt den Höchstwert in
logischen Rasterzeilen je Lauf. Die Routen enden bei X = 4046, einen
Spielschritt vor dem Kapitelwechsel.

| Kapitel | 20 s Stillstand 8b | 20 s Stillstand 8c | Route 8b | Route 8c |
|---|---:|---:|---:|---:|
| Wald | 23 | 23 | 43 | 43 |
| Hinterhöfe | 21 | 22 | 45 | 45 |
| Straße | 48 | 48 | 68 | 69 |
| Gärten | 26 | 26 | 45 | 45 |

Bei zwei zusätzlichen PAL-Bildern Wartezeit am Titel stimmte der
Animationszähler mit Stage 8b überein. In diesen beiden Kontrollläufen
lagen die Spitzen wieder bei 21 und 68 Zeilen. Die vollständige Geschichte
erreichte in beiden Versionen 77 Zeilen, 10.760 Punkte, neun Herzen, drei
Leben und dasselbe Schlussbild. Der Xemu-Wert lässt sich nicht direkt
auf den MEGA65 übertragen.

Im py65-Modell blieben die Spielwerte bei 30.516 verglichenen PAL-Bildern
gleich. Dazu gehörten Amis Position, Sprunggeschwindigkeit, Kamera, Punkte,
Energie und Spieluhr. Auf der Straßenroute stieg die Zahl der für Toffi
übertragenen Bilder von 1.047 auf 1.220. Die größte DMA-Datenmenge pro
Bild stieg dort von 25.040 auf 28.665 Bytes.

- Zwei getrennte Builds lieferten identische PRG, D81 und Symboltabellen.
  Alle 188 bisherigen Ami-Posen und 21 bisherigen Toffi-Posen sind erhalten.
  Nur AMIWALL und AMISNEAK wurden erweitert.
- Die neue Prüfung deckt 30 kurze Eingaben in allen fünf PAL-Phasen,
  die sichtbaren Katzenbilder, das Miauen, den Weg zur Markise und die
  Rückkehr aus dem Keller ab. Auch der Pfotenwaschtest aus 8b lief durch.
- Alle 46 bisherigen Prüfungen für Darstellung, Ton und Spielablauf,
  die Kontrolle aller 393.216 Kombinationen von Punktestand und Belohnung
  sowie der separate Audiotest bestanden.
- Der Lader erkannte alle 342 simulierten Fehler, darunter 144 ungültige Levelheader.

[Xemu-Messwerte](stage8c-xemu.csv) · [CPU und DMA](stage8c-py65.csv) · [Speicherplan](memory_map.md) · [Technische Umsetzung](design.md)
