# Stage 8h · Catwalk65 1.1 RC1

[Spielpaket (ZIP)](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8h/CATWALK65-1.1-RC1.ZIP) · [CW65-8H.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8h/CW65-8H.D81) · [Spielanleitung (PDF)](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8h/Catwalk65-Spielanleitung.pdf) · [Kurzanleitung](../releases/stage8h/LIESMICH.TXT) · [Prüfsummen](../releases/stage8h/SHA256SUMS)

**Erster Testkandidat für Version 1.1.** Der Test auf dem MEGA65 steht
noch aus. [Stage 8g](stage8g.md) ist mit 85 logischen PAL-Rasterzeilen
auf Hardware bestätigt. [Version 1.0](../releases/v1.0/) bleibt die
offizielle Ausgabe.

![Am Sessel steht oben rechts die Version 1.1 RC1](img/Catwalk65-Stage-8h-Titel.png)

Die Version ist beim Laden und im Titelbild sichtbar. Die animierten
Hintergründe benötigen weniger Rechenzeit. Spielregeln, Steuerung,
Musik und Speicherformat bleiben gegenüber 8g gleich. Im ZIP findest
du außerdem die bebilderte Spielanleitung mit zwölf Seiten und ein
optionales Werkzeug zur Übernahme deiner Rekorde.

## Neu seit Version 1.0

- **[Ami](stage8b.md)** putzt sich nach vier Sekunden Ruhe auf festem
  Boden. Eine Bewegung oder ein Feuerknopf unterbricht das Putzen sofort.
- **[Toffi](stage8c.md)** begrüßt Ami vor der Backstube. Warte dafür
  gleich am Anfang der Straße einen Moment. Am Café zeigt er dir den
  Weg zum Geheimraum.
- **[Die vier Kapitel](stage8d.md)** haben 18 neue Hintergrundmotive
  an 99 Stellen. Achte auf das Eichhörnchen im Wald, die Wäsche in
  den Höfen, das Auto an der Ampel und den Rasensprenger im Garten.
- **[Die Auswertung](stage8e.md)** zählt alle 110 Fundstücke, bis zu
  fünf Pfoten je Kapitel und sechs Medaillen. Am Ziel zeigen **← →**
  die Bedingungen für die Medaillen.
- **[Das Rekordbuch](stage8f.md)** speichert die Top 5, persönliche
  Bestleistungen und Auszeichnungen auf der Spieldiskette. Am Sessel
  öffnest du es mit **R**. Mit **RETURN** änderst du dein Kürzel.
- **[Drei Spielmodi](stage8g.md)** stehen am Sessel zur Wahl. Mit
  **↓** oder **T** wechselst du von **Klassik** zur **Entdeckungstour**
  ohne Zeitlimit und weiter zum **Zeitrennen**. Mit **R**, dann **←**
  siehst du die vier Kapitelrekorde und die Zeit für den ganzen Heimweg.

## Profil übernehmen

Sichere deine bespielte D81 aus Stage 8f oder 8g. Übertrage das Profil
vor dem ersten Spiel auf eine neue Kopie. Die aktuelle D81 enthält ab
Werk keine Rekorde.

**Mit einem D81-Werkzeug** kopierst du die vorhandenen SEQ-Dateien
`CW65-A` und `CW65-B` auf eine frische Kopie von `CW65-8H.D81`.
Falls es erst eine Datei gibt, genügt diese.

**Mit Python ab 3.10** entpackst du das ZIP auf dem PC. Lass
`CW65-8H.D81` und `SHA256SUMS` unverändert. Lege deine bisherige
Diskette als `MEINE8G.D81` daneben. Öffne in diesem Ordner ein Terminal.
Unter Windows erzeugt dieser Befehl eine neue Spieldiskette.

```powershell
py PROFIL.PY MEINE8G.D81 NEU.D81
```

Das Werkzeug prüft die Vorlage und beide gespeicherten Dateien.
Es kopiert die gültigen Einträge und meldet beschädigte. Ohne gültiges
Profil entsteht keine neue D81. Bereits vorhandene Dateien bleiben
unverändert. Lege anschließend `NEU.D81` ein und kontrolliere mit **R**
deine Rekorde. Für das Spielen selbst brauchst du kein Python.

## Hardwaretest

1. Schließe den Joystick an Port 2 an. Lege eine beschreibbare
   Spielkopie in Laufwerk 8 eines PAL-MEGA65 mit Attic-RAM ein.
   Gib `LOAD "CATWALK",8` und `RUN` ein. Der Lader meldet
   `CATWALK65 1.1 RC1 - ATTIC OK`.
2. **Straßentest** – Starte nach dem Laden direkt in **Klassik** mit
   **3**. Warte ab dem Erscheinen der Straße 20 Sekunden ohne Eingabe.
   Toffi begrüßt Ami, anschließend putzt sich Ami. Beende mit **X**
   und lies in BASIC den Spitzenwert aus.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Der Vergleichswert von 8g auf dem MEGA65 ist **85**.
3. **Titel und Spiel** – Starte erneut. Prüfe mit **H** die Hilfe und
   mit **↓** die drei Modi. Achte im Spiel besonders auf das Auto an
   der Ampel und die Fußgänger am Café. Mit **M** kommst du zum Sessel.
4. **Rekorde** – Spiele im Zeitrennen ein Kapitel zu Ende. Kontrolliere
   die Zeit unter **R**, dann **←** und nach einem Kaltstart mit derselben
   Diskette. Bei **NUR IM RAM** prüfe den Schreibschutz. Mit zweimal
   **RETURN** auf der ersten Rekordseite kannst du erneut speichern.

## Messungen

Die Tabelle zeigt **Spitzenwerte in logischen PAL-Rasterzeilen in Xemu**
(e2a668f8, ROM 920395). Die Eingaben waren in beiden Versionen identisch.
Die Routen reichen bis X = 4046, kurz vor dem Kapitelziel. Die Werte des
Emulators und des MEGA65 werden getrennt verglichen.

| Kapitel | 20 s Stand 8g | 20 s Stand RC1 | Route 8g | Route RC1 |
|---|---:|---:|---:|---:|
| Wald | 31 | 30 | 49 | 48 |
| Hinterhöfe | 28 | 28 | 46 | 46 |
| Straße | 49 | **47** | 67 | **64** |
| Gärten | 32 | 32 | 47 | 47 |

Die drei vollständigen Heimwege erreichten jeweils **76** gegenüber
**78** in 8g. Der gesonderte Lauf mit allen Fundstücken erreichte
**77** gegenüber **79**.

Beim Zeichnen einer 8×8-Grafik verarbeitet die CPU jetzt alle acht Pixel
einer Spalte in einem Schleifendurchlauf. Das spart im py65-Modell
280 Takte pro zusammengesetztem Feld. Auf der Straßenroute sank die
Spitze von 120.241 auf 110.840 Takte. Anzahl und Umfang der DMA-Transfers
blieben auf allen acht Messstrecken unverändert.

## Prüfergebnisse

- **23 Xemu-Tests.** Alle drei Modi erreichten auf der Vergleichsroute
  die Heimkehr mit 10.760 Punkten, 75 Fundstücken und neun Herzen.
  Die zwölf gespeicherten Profildateien stimmen bytegenau mit 8g überein.
  Im Zeitrennen ergaben 11.952 PAL-Bilder eine Gesamtzeit von **03:59,04**.
  Auf der Entdeckungstour behielt Ami nach 6:31 in der Straße alle Leben.
- **Vollständiger Sammellauf.** 18.980 Punkte, 110 Fundstücke, vier
  Geheimräume, 20 Pfoten und alle sechs Medaillen. Der Kaltstart und
  die Übernahme der beiden 8g-Profile für Sammellauf und Rennen
  bestätigten die gespeicherten Werte.
- **Grafik und Ton.** In allen 17 Titel- und Hilfevarianten änderten
  sich nur die 80 Pixel der Versionsanzeige. Die acht Zimmeransichten
  blieben pixelgleich. Geprüft wurden auch 792 Spielszenen, 512 Fälle
  für die Hintergrundroutine, fünf Musikstücke und 16 Geräusche.
- **Spiel und Lader.** 46 bestehende Tests, 14.544 Kapitelwertungen,
  393.216 Kombinationen für Auszeichnungen und 362 simulierte Ladefehler
  bestanden die Prüfungen. Die 47 Datenströme ergeben 2.721.960 Bytes.
- **Paket.** Ein sauberer Neubau ergab dieselbe PRG, D81 und mit demselben
  Handbuch auch dasselbe ZIP. Die Übernahmehilfe wurde direkt aus dem
  entpackten ZIP mit beiden Profilformaten, einem beschädigten Eintrag
  und einem bereits vorhandenen Ziel geprüft.

[23 Xemu-Läufe](stage8h-xemu.csv) · [12 Speicherungen](stage8h-seq.csv) · [py65-Messungen](stage8h-py65.csv) · [Build und Tests](../releases/stage8h/) · [Speicherbelegung](memory_map.md)
