# Stage 8g · Entdeckungstour und Zeitrennen

[CW65-8G.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8g/CW65-8G.D81) · [Testpaket und Build](../releases/stage8g/) · [Prüfsummen](../releases/stage8g/SHA256SUMS)

**[Auf dem MEGA65 bestätigt](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8g-stable) · 85 logische PAL-Rasterzeilen.**

Entdeckungstour und Zeitrennen funktionierten auf dem MEGA65 einwandfrei.

Nach dem Laden beginnt Catwalk65 in **Klassik**. Drücke am Sessel
**↓** oder **T** einmal für die Entdeckungstour und zweimal für das
Zeitrennen. Beim dritten Mal bist du wieder in Klassik.
Die Anzeige über der Kapitelauswahl zeigt den gewählten Modus.

![Entdeckungstour am Sessel, Modus 2 von 3](img/Catwalk65-Stage-8g-Modus.png)

| Am Sessel | Funktion |
|---|---|
| **↓** oder **T** | Nächster Spielmodus |
| **← →** | Geschichte oder Startkapitel wählen |
| **Feuer 1** | Auswahl starten |
| **1–4** | Kapitel im gewählten Modus sofort starten |
| **↑** oder **H** | Hilfe öffnen |
| **R** | Rekorde öffnen, mit **← →** blättern |
| **R**, dann **←** | Direkt zur dritten Seite mit den Rennzeiten |

Mit **M** kehrst du während des Spiels zum Sessel zurück. Der Modus
bleibt ausgewählt. Ein neuer Lauf beginnt bei null. **X** beendet das
Spiel und kehrt zu BASIC zurück.

## Was zählt in welchem Modus?

| Modus | Zeit | Dauerhafte Wertung |
|---|---|---|
| Klassik | 6:30 je Kapitel | Top 5, Zeiten und Punkte pro Kapitel, Pfoten, Räume, Medaillen |
| Entdeckungstour | Unbegrenzt | Abgeschlossene Kapitel, Pfoten, Räume und Medaillen außer Wirbelwind |
| Zeitrennen | Stoppuhr und 6:30 je Kapitel | Vier eigene Kapitelbestzeiten und eine Gesamtbestzeit |

### Entdeckungstour

![Ami im Wald mit FREI anstelle des Countdowns](img/Catwalk65-Stage-8g-Tour.png)

Hier hast du Zeit für Toffis Hinweise und die Geheimräume. **FREI**
steht rechts im HUD. Gegner, Hindernisse, Herzen, Leben und Körbchen
funktionieren wie in Klassik. Alle Fundstücke und Punkte zählen für
den laufenden Versuch. Ein langes Erkunden verändert die klassischen
Punkte und Bestzeiten nicht.

Die Entdeckungstour und Klassik teilen sich den Sammelfortschritt.
Du kannst zum Beispiel einen fehlenden Geheimraum nachholen. Er zählt
beim Zieleinlauf. Hast du das Kapitel bisher nur auf einer Tour beendet,
zeigt das Rekordbuch Striche in den beiden Klassikfeldern. Für
**Wirbelwind** brauchst du in Klassik höchstens 90 Sekunden.

![Fortschritt nach einem Heimweg auf der Entdeckungstour, mit leeren Klassikfeldern](img/Catwalk65-Stage-8g-Fortschritt.png)

### Zeitrennen

![Die laufende Zeit links neben der Restzeit im Wald](img/Catwalk65-Stage-8g-Rennen.png)

Links steht bei **ZEIT** die bisherige Spielzeit des Laufs. Rechts
läuft die verbleibende Zeit für das aktuelle Kapitel herunter. Auch
die Zeit in einem Geheimraum und bei einem Fehlversuch zählt.
Die Uhr ruht während des Vorspanns, auf Zwischentafeln, beim Warten
auf den nächsten Versuch und während der Auswertung. Ein abgelaufenes
Kapitel kostet ein Leben. Der nächste Versuch bekommt wieder 6:30.
Die Stoppuhr behält die bereits gespielte Zeit.

![Die neue Gesamtbestzeit steht oben, die Zeit der Gärten unten links](img/Catwalk65-Stage-8g-Ziel.png)

Am Ziel zeigt **ZEIT** die Kapitelzeit. **BESTE** kennzeichnet eine
neue persönliche Bestzeit. Das Spiel vergleicht die Zeiten auf ein
PAL-Bild genau. Jedes Bild entspricht zwei Hundertstelsekunden.
Bei Gleichstand bleibt die bisherige Zeit gespeichert.

Starte die Geschichte oder beginne direkt im Wald, um eine Gesamtzeit
zu erreichen. Die Zeit für den ganzen Heimweg stammt aus einem
durchgehenden Lauf bis zur Katzenklappe. Bei einem Einstieg in
Kapitel 2–4 kannst du einzelne Kapitelrekorde verbessern. Ein sehr
schneller Abschnitt bleibt auch dann erhalten, wenn du erst später
im Lauf ein Leben verlierst oder das Spiel beendest.

![Vier Kapitel und die Gesamtzeit nach dem Kaltstart](img/Catwalk65-Stage-8g-Bestzeiten.png)

## Profil aus Stage 8f übernehmen

Die neue D81 ist leer, bis du ein Profil übernimmst oder einen Rekord
erzielst. Bewahre deine bisherige Spieldiskette als Sicherung auf.

- **Mit einem D81-Werkzeug** kopierst du die vorhandenen SEQ-Dateien
  `CW65-A` und `CW65-B` von der bespielten 8f-Diskette auf eine frische
  beschreibbare 8g-Kopie. Falls erst eine Datei existiert, genügt diese.
- **Mit Python ab 3.10** kannst du im heruntergeladenen Repository
  [upgrade_stage8g.py](../tools/upgrade_stage8g.py) verwenden. Unter
  Windows lautet der Aufruf mit zwei Beispieldateinamen

  ```powershell
  py tools/upgrade_stage8g.py MEINE8F.D81 MEINE8G.D81
  ```

  Das Werkzeug arbeitet lokal, prüft die gespeicherten Dateien und
  erzeugt die neue Diskette aus dem Original in `releases/stage8g`.
  Die Zieldatei darf noch nicht existieren. Beschädigte Speicherungen
  meldet das Werkzeug. Ohne gültiges Profil erzeugt es keine Datei.

Öffne nach dem Start **R**. Prüfe dein Kürzel, die Top 5 und auf der
zweiten Seite den Fortschritt. Die Rennzeiten sind zunächst leer.
Das reine Laden verändert die Speicherungen nicht. Beim nächsten
Speichern schreibt das Spiel das neue Format in den jeweils anderen
Speicherplatz. Benutze danach die 8g-Kopie. Stage 8f kann das neue
Format nicht lesen.

**NUR IM RAM** bedeutet, dass die Speicherung nicht bestätigt ist.
Lass die Diskette eingelegt und prüfe den Schreibschutz. Mit
**RETURN** auf Seite 1 und erneut **RETURN** kannst du das aktuelle
Profil noch einmal speichern. Siehe auch [Kürzel und Speicherstatus](stage8f.md).

## Test auf dem MEGA65

1. Starte die beschreibbare D81 in Laufwerk 8 mit `LOAD "CATWALK",8`
   und `RUN`. Der Joystick gehört an Port 2. Der Lader meldet
   **CATWALK65 8G**.
2. Wähle **Entdeckungstour**, dann **3**. Lass Ami am Anfang der
   Straße länger als 6:30 stehen. Sie behält ihre Leben. Im HUD
   steht weiterhin **FREI**.
3. Kehre mit **M** zurück, wähle mit **↓** das **Zeitrennen** und
   starte mit **4** die Gärten. Vergleiche die Kapitelzeit am Ziel
   mit **M**, **R**, **←**. Nach einem Neustart von derselben D81
   sollte die Zeit erhalten und der ganze Heimweg noch leer sein,
   sofern noch kein vollständiges Rennen gespeichert wurde.
4. Für den gewohnten Leistungsvergleich starte das Spiel frisch in
   **Klassik**, drücke direkt **3**, warte 20 Sekunden ohne Eingabe
   und beende mit **X**. Lies in BASIC den Spitzenwert aus.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Der Straßentest auf dem MEGA65 ergab **85 logische PAL-Rasterzeilen**,
   eine mehr als bei [Stage 8f](stage8f.md) mit **84**.

## Prüfergebnisse

Auf derselben Route durch alle vier Kapitel kamen Entdeckungstour
und Zeitrennen in Xemu mit 75 Fundstücken, 10.760 Punkten, neun Herzen
und drei Leben ins Ziel. Die Tour speicherte zwölf Pfoten, vier
Abschlüsse und zwei Medaillen. In der Straße blieb Ami auch nach
19.550 PAL-Bildern (6:31) bei drei Leben und neun Herzen. Im Zeitrennen blieben die klassischen
Wertungen unverändert. Nach dem Kaltstart zeigte die dritte Seite
folgende Zeiten.

| Strecke | PAL-Bilder | Zeit |
|---|---:|---:|
| Wald | 2.696 | 00:53,92 |
| Hinterhöfe | 3.022 | 01:00,44 |
| Straße | 3.212 | 01:04,24 |
| Gärten | 3.022 | 01:00,44 |
| Ganzer Heimweg | 11.952 | **03:59,04** |

Ein bespieltes 8f-Profil behielt nach dem Wechsel auf 8g seinen
Topwert von 18.980 Punkten und 100 % Fortschritt. Nach einem direkt
gestarteten Straßenrennen stand nur die Straßenzeit von 01:04,24 auf
Seite 3. Die vorherige 64-Byte-Sicherung blieb bei dieser ersten
Speicherung erhalten.

### Rasterwerte im Vergleich

Die Tabelle zeigt logische PAL-Rasterzeilen aus Xemu e2a668f8 mit
ROM 920395. Die Eingaben waren in beiden Versionen identisch.
Die Routen reichen bis X = 4046, unmittelbar vor dem Ziel.
Die Messung auf dem MEGA65 erfolgt separat.

| Kapitel | 20 s Stand 8f | 20 s Stand 8g | Route 8f | Route 8g |
|---|---:|---:|---:|---:|
| Wald | 30 | 31 | 49 | 49 |
| Hinterhöfe | 29 | 28 | 46 | 46 |
| Straße | 49 | 49 | 67 | 67 |
| Gärten | 32 | 32 | 48 | 47 |

Die drei vollständigen Heimwege in Klassik, Entdeckungstour und
Zeitrennen erreichten jeweils einen Spitzenwert von 78. Die vier
Speicherungen pro Heimweg wechselten zwischen A und B. Alle zwölf
Dateien ließen sich mit korrekter Prüfsumme zurücklesen.

Auch die Wiederholung der Straßenzeit auf ein PAL-Bild genau ließ die
D81 unverändert. Bei einem Versuch mit Schreibschutz zeigte das Spiel
**NUR IM RAM**. Die gespeicherten Werte auf der Diskette blieben
erhalten. Insgesamt bestanden 19 Xemu-Tests.

### Automatische Tests

Alle 46 bisherigen Spiel- und Grafiktests sowie die neuen Tests für
Zeitmessung und Rekordtrennung bestanden. Im vollständigen Sammellauf
mit 110 Fundstücken, vier Geheimräumen und sechs Medaillen erreichte
Ami wieder 18.980 Punkte. Die Anzahl der DMA-Aufträge und die
übertragenen Datenmengen auf allen acht klassischen Messstrecken
blieben gegenüber Stage 8f gleich.

Die Paketprüfung vergleicht 47 Datenblöcke mit Stage 8f. Die
Leveldatei, die Spielgrafiken der vier Welten und die Musikstücke
blieben erhalten. Ein sauberer Neubau ergab dieselbe PRG und D81.
Die unbespielte Diskette hat 730 freie Blöcke.

[Xemu](stage8g-xemu.csv) · [Speicherungen](stage8g-seq.csv) · [CPU und DMA](stage8g-py65.csv) · [Speicherplan](memory_map.md) · [Dateiformat](design.md)
