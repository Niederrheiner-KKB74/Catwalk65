# Catwalk65 · Stage 8e · PAL

[CW65-8E.D81](CW65-8E.D81) · [Auszeichnungen und Hardwaretest](../../docs/stage8e.md) · [Prüfsummen](SHA256SUMS)

**Testversion für den PAL-MEGA65 mit Attic-RAM.** Beide D81-Dateien sind
identisch. Die einzelne PRG braucht CORE und LEVEL1 von dieser Diskette.

1. Lege die D81 in Laufwerk 8 ein, schließe den Joystick an Port 2 an
   und starte mit `LOAD "CATWALK",8` und `RUN`. Der Lader meldet
   `CATWALK65 8E - ATTIC OK`.
2. Spiele ab dem Wald, um alle sechs Auszeichnungen erreichen zu können.
   Mit **1** bis **4** am Sessel kannst du ein Kapitel direkt anwählen.
3. Am Ziel erscheint die Auswertung. **Links** oder **rechts** wechselt
   zwischen Namen und Bedingungen der Medaillen. Lass **Feuer 1** los
   und drücke die Taste erneut, um weiterzuspielen. **M** beginnt am
   Titel von vorn und löscht den Fortschritt dieses Durchlaufs.
4. Zum Vergleich mit Stage 8d wähle nach einem frischen Start **3**,
   warte 20 Sekunden ohne Joystickeingabe, beende mit **X** und lies
   in BASIC den Spitzenwert aus.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Auf der bestätigten Diskette von Stage 8d waren es **81**.

## Build und Tests

Benötigt werden Python ab 3.10 mit Pillow und py65, Java und
`KickAss65CE02-5.25.jar`. Setze `KICKASS_JAR` auf den absoluten Pfad
der JAR-Datei. Führe die Befehle im Hauptverzeichnis aus.

```sh
python3 tools/build.py
python3 tools/check_stage8e.py
(cd releases/stage8e && sha256sum -c SHA256SUMS)
```

Der Pakettest prüft die Diskette und vergleicht die 46 bisherigen
Datenblöcke mit Stage 8d. Er testet auch die Auswertung, den kompletten
Heimweg mit allen 110 Fundstücken, die Hintergründe und beide Katzen.
Die längere Prüfung umfasst zusätzlich die bisherigen Regressionstests,
die Punktevergabe und die Fehlerfälle des Laders.

```sh
python3 tools/check_stage8e.py --full
(cd build && python3 ../tools/verify.py --quick --perf-full)
python3 tools/probe_stage8a.py
```

Der zweite Aufruf misst die vier Kapitel im Stand und auf festen Routen.
Der letzte kontrolliert die Posen beider Katzen nach einem Kaltstart.
Verwende Python ohne `-O`.
