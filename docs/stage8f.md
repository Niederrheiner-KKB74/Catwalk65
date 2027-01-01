# Stage 8f · Rekorde und persönliche Bestleistungen

[CW65-8F.D81](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8f/CW65-8F.D81) · [Testpaket und Build](../releases/stage8f/) · [Prüfsummen](../releases/stage8f/SHA256SUMS)

**[Auf dem MEGA65 bestätigt](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage8f-stable) · 84 logische PAL-Rasterzeilen.**

Nimm eine beschreibbare Kopie der D81 und
lass sie in Laufwerk 8. Das Spiel speichert neue Rekorde beim Zieleinlauf
und liest sie beim nächsten Start wieder ein. Du kannst direkt mit dem
Kürzel **AMI** losspielen oder vor dem Start dein eigenes Kürzel eingeben.

## Am Sessel

| Taste oder Joystick | Funktion |
|---|---|
| **R** | Top 5 öffnen |
| **RETURN** auf Seite 1 | Eingabe beginnen |
| **A–Z**, **0–9** | Ein bis drei Zeichen eingeben |
| **DEL** | Letztes Zeichen löschen |
| **ESC** | Eingabe verwerfen und bisheriges Kürzel behalten |
| **RETURN** während der Eingabe | Kürzel bestätigen und Profil speichern |
| **Links** oder **rechts** | Zwischen Top 5 und Bestleistungen blättern |
| **Feuer 1** | Zurück zum Sessel |

Während der Eingabe zählen auch M, S und X als Buchstaben. Mit einer
leeren Eingabe und **RETURN** speicherst du unter dem bisherigen Kürzel
erneut. **GESPEICHERT** erscheint erst, wenn das Spiel die Datei wieder
gelesen und Byte für Byte geprüft hat.

![Top 5 mit dem Eintrag AMI und 18.980 Punkten nach einem Kaltstart](img/Catwalk65-Stage-8f-Rekorde.png)

## Was zählt

Die **Top 5** sind für vollständige Heimwege vom Wald bis in die Gärten.
Starte die Geschichte mit **Feuer 1** oder wähle **1**. Bei gleicher
Punktzahl bleibt der frühere Eintrag vorn. Ein identisches Ergebnis
mit demselben Kürzel belegt nur einen Platz.

Auch ein **Direkteinstieg** mit **2**, **3** oder **4** zählt für die
Bestleistungen und erreichbaren Medaillen. Erst der Zieleinlauf übernimmt
das Kapitel. Die beste Zeit, die meisten Punkte und die höchste Pfotenzahl
können aus verschiedenen Versuchen stammen. Die Zeit schließt frühere
Versuche nach einem Lebensverlust ein. Das Spiel vergleicht auf 1/50
Sekunde genau und zeigt volle Minuten und Sekunden an. Die Punktespalte
enthält nur die im jeweiligen Kapitel verdienten Punkte.

![Alle vier Kapitel, zwanzig Pfoten, vier Räume und sechs Auszeichnungen nach dem Neustart](img/Catwalk65-Stage-8f-Fortschritt.png)

Der **Gesamtfortschritt** zählt vier Kapitelabschlüsse, bis zu zwanzig
Pfoten, vier Geheimräume und sechs Auszeichnungen. Von diesen 34 Zielen
zählt jedes einmal. Die Anzeige rundet auf volle Prozent ab. Für
„Perfekter Heimweg“ brauchst du weiterhin alle 110 Fundstücke auf
demselben Heimweg. [Alle Bedingungen aus Stage 8e](stage8e.md#was-zählt)

Jede Diskettenkopie enthält **ein gemeinsames Profil**. Ein neues Kürzel
ändert den Namen für künftige Einträge. Vorhandene Namen und die
Bestleistungen bleiben erhalten. Mit **M** beginnt ein neuer Durchlauf.
Der Korb ist weiterhin ein Rücksetzpunkt im laufenden Spiel. Nach einem
Neustart beginnt Ami wieder am Sessel.

## Sicherung und Schreibschutz

Die erste Speicherung legt eine kleine SEQ-Datei an. Bei weiteren
Änderungen wechseln sich `CW65-A` und `CW65-B` ab. Beim Start wählt das
Spiel die neueste gültige Kopie. Ist diese beschädigt, kann es auf die
vorherige zurückgreifen. Halte beide Namen für Catwalk65 frei.

**NUR IM RAM** bedeutet, dass das Spiel den letzten Schreibvorgang
nicht bestätigen konnte. Du kannst weiterspielen. Prüfe den Schreibschutz
und den freien Platz auf derselben Diskette. Mit **R**, **RETURN**,
**RETURN** am Sessel kannst du es erneut versuchen. Bei einem Fehler
können neue Ergebnisse beim Beenden verloren gehen.

![Die Auswertung auf einer schreibgeschützten D81 zeigt NUR IM RAM](img/Catwalk65-Stage-8f-Schreibschutz.png)

Sichere deine bespielte D81, bevor du sie durch einen neuen Download
ersetzt. Mit einem Diskettenwerkzeug kannst du die vorhandenen
`CW65-A` und `CW65-B` als SEQ-Dateien auf eine frische kompatible Kopie
übernehmen. Die Prüfsummen im Testpaket gelten für die leere Spieldiskette.

## Test auf dem MEGA65

1. Starte die D81 mit `LOAD "CATWALK",8` und `RUN` auf einem PAL-MEGA65
   mit Attic-RAM und Joystick in Port 2. Der Lader meldet **CATWALK65 8F**.
2. Drücke **R**, dann **RETURN**, gib ein Kürzel ein und bestätige mit
   **RETURN**. Warte auf **GESPEICHERT**. Drücke **Feuer 1**.
3. Wähle **4**, erreiche das Ziel in den Gärten und drücke **M**.
   Öffne mit **R** die Rekorde und drücke rechts. Die Gärten sollten
   jetzt Werte haben. Die Top 5 bleiben nach diesem Einzelkapitel leer.
4. Beende mit **X**. Starte den Rechner mit derselben D81 neu und
   vergleiche Kürzel, Zeit, Punkte, Pfoten und Medaillen.
5. Für den gewohnten Vergleichstest drücke nach einem frischen Start
   am Sessel **3**, warte **20 Sekunden** ohne Joystickeingabe, beende
   mit **X** und lies den Spitzenwert aus.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Stage 8f erreichte im Straßentest auf dem MEGA65 **84 logische
   PAL-Rasterzeilen**, genauso wie [Stage 8e](stage8e.md).

## Prüfergebnisse

Die Bilder stammen aus Xemu e2a668f8 mit ROM 920395 im PAL-Modus.
Der vollständige Sammellauf erreichte 18.980 Punkte, alle 110 Fundstücke,
vier Geheimräume, 20 Pfoten und sechs Medaillen. Beim Kaltstart blieben
sämtliche Werte erhalten. Die Standardroute endete mit 10.760 Punkten.
Beide Läufe endeten mit neun Herzen und drei Leben.

## Vergleich der Rasterwerte

Alle Werte in der Tabelle sind logische PAL-Rasterzeilen aus Xemu.
Die Routen reichen bis X = 4046, unmittelbar vor der Auswertung.
Auf dem MEGA65 kann der Wert deutlich abweichen. Beim Vergleich auf
echter Hardware gilt der bestätigte Wert **84** aus Stage 8f.

| Kapitel | 20 s Stand 8e | 20 s Stand 8f | Route 8e | Route 8f |
|---|---:|---:|---:|---:|
| Wald | 30 | 30 | 49 | 49 |
| Hinterhöfe | 28 | 29 | 46 | 46 |
| Straße | 49 | 49 | 68 | 67 |
| Gärten | 32 | 32 | 48 | 48 |

Die 17 Xemu-Tests liefen mit der veröffentlichten D81 oder bespielten
Kopien davon. Beide vollständigen Heimwege erreichten im Emulator
einen Spitzenwert von 78. Diskettenzugriffe zählen bei der Messung
nicht als Spielbilder. Auf beiden Routen wurden die vier Speicherungen
einzeln gelesen und geprüft. Die Reihenfolge war A, B, A, B.

Nach einem Direkteinstieg in die Straße blieb die Top 5 leer.
Gespeichert wurden 1.790 Punkte, 3.212 PAL-Bilder, drei Pfoten und
zwei Medaillen. Nach dem Neustart zeigte die Übersicht 1:04 und 17 %.
Mit Schreibschutz blieb dieselbe Diskette unverändert. Nach dem Beenden
mit **X** nahm BASIC wieder Eingaben an.

Die Paketprüfung vergleicht alle 47 Datenblöcke mit Stage 8e. Die
Leveldatei, die Spielphysik der getesteten Routen und alle Musikstücke
blieben erhalten. Der neue Speicherbereich nutzt freie Teile bestehender
Datenblöcke. Auf der unbespielten D81 sind 743 Blöcke frei.

[Xemu](stage8f-xemu.csv) · [Speicherungen](stage8f-seq.csv) · [CPU und DMA](stage8f-py65.csv) · [Speicherplan](memory_map.md) · [Dateiformat und Technik](design.md)
