# Catwalk65 · Stage 8f · PAL

[CW65-8F.D81](CW65-8F.D81) · [Rekorde und Hardwaretest](../../docs/stage8f.md) · [Prüfsummen](SHA256SUMS)

**Testversion für den PAL-MEGA65 mit Attic-RAM.** Beide D81-Dateien sind
identisch. Verwende eine beschreibbare Kopie. Die einzelne PRG benötigt
CORE und LEVEL1 von dieser Diskette.

1. Lege die D81 in Laufwerk 8 ein, schließe den Joystick an Port 2 an
   und starte mit `LOAD "CATWALK",8` und `RUN`. Der Lader meldet
   `CATWALK65 8F - ATTIC OK`.
2. Öffne am Sessel mit **R** die Rekorde. Mit **RETURN** beginnst du
   die Eingabe deines Kürzels. Gib bis zu drei Buchstaben oder Ziffern
   ein und bestätige mit **RETURN**. **GESPEICHERT** erscheint nach
   erfolgreichem Rücklesen. **Feuer 1** geht zum Sessel zurück.
3. Starte mit **4** die Gärten. Am Ziel speichert das Spiel neue
   Bestleistungen automatisch. Kehre mit **M** zum Sessel zurück und
   drücke **R**, dann rechts. Vergleiche die Werte nach einem Kaltstart
   mit derselben D81. Für die Top 5 spielst du ab dem Wald bis nach Hause.
4. Zum Vergleich mit Stage 8e wähle nach einem frischen Start **3**,
   warte 20 Sekunden ohne Joystickeingabe, beende mit **X** und lies
   in BASIC den Spitzenwert aus.

   ```basic
   BANK 0
   PRINT PEEK(46592)+256*PEEK(46593)
   ```

   Auf der bestätigten Diskette von Stage 8e waren es **84**.

**NUR IM RAM** bedeutet, dass neue Werte beim Beenden verloren gehen.
Während des Speicherns bleibt die Diskette eingelegt. Die beiden
SEQ-Dateien `CW65-A` und `CW65-B` gehören zur persönlichen Spielkopie.
Nach dem ersten Speichern weicht deren Prüfsumme vom Download ab.

## Build und Tests

Du brauchst Python ab 3.10 mit Pillow und py65, Java und
`KickAss65CE02-5.25.jar`. Setze `KICKASS_JAR` auf den absoluten Pfad
der JAR-Datei. Führe die Befehle im Hauptverzeichnis aus.

```sh
python3 tools/build.py
python3 tools/check_stage8f.py
```

Der Pakettest prüft die unbespielte Diskette und vergleicht alle
47 Datenblöcke mit Stage 8e. Er prüft Speichern und Wiederanlauf,
Eingabe, Top 5, Fortschritt, die vier Auswertungen und einen vollständigen
Heimweg mit 110 Fundstücken, die Hintergründe und beide Katzen.
Die längere Prüfung umfasst auch die bisherigen Spieltests,
die Punktevergabe und die Fehlerfälle des Laders.

```sh
python3 tools/check_stage8f.py --full
(cd build && python3 ../tools/verify.py --quick --perf-full)
```

Verwende Python ohne `-O`. Die Tests verändern die D81 im Paket nicht.
