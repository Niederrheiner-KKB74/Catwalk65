# Catwalk65 · Stage 8d · PAL

[CW65-8D.D81](CW65-8D.D81) · [Vorschau und Hardwaretest](../../docs/stage8d.md) · [Prüfsummen](SHA256SUMS)

**Testversion für den MEGA65 mit Attic-RAM.** Beide D81-Dateien sind identisch.
Verwende die komplette Diskette. Die einzelne PRG braucht CORE und LEVEL1
von genau dieser Version.

1. Lege die D81 in Laufwerk 8 ein, schließe den Joystick an Port 2 an und
   starte mit `LOAD "CATWALK",8` und `RUN`. Der Lader meldet
   `CATWALK65 8D - ATTIC OK`.
2. Am Sessel öffnen **1** bis **4** die vier Kapitel. Im Wald knabbert
   rechts am Baum ein Eichhörnchen. In den Hinterhöfen öffnet sich links
   ein Fenster. In den Gärten fliegt eine Blaumeise aus dem Vogelhaus.
3. Wähle für den Vergleich mit Stage 8c die **3** und lass den Joystick
   20 Sekunden los. Beende mit **X**. Lies den Spitzenwert wie im
   [Testprotokoll](../../docs/stage8d.md) beschrieben in BASIC aus.
4. Wähle beim nächsten Start die Straße und laufe bis zur Haustür mit
   der Nummer **11**. Rechts hinter dem Zaun fährt bei Grün ein Auto
   vorbei. Mit **M** kehrst du zum Titel zurück.

## Build und Tests

Benötigt werden Python ab 3.10 mit Pillow und py65, Java und
`KickAss65CE02-5.25.jar`. Setze `KICKASS_JAR` auf den absoluten Pfad
der JAR-Datei. Führe die Befehle im Hauptverzeichnis aus.

```sh
python3 tools/build.py
python3 tools/check_stage8d.py
(cd releases/stage8d && sha256sum -c SHA256SUMS)
```

Der Pakettest vergleicht den Build mit der Diskette und dem bestätigten
Vorgänger. Er prüft die neuen Animationen, die Begegnungen mit Toffi und
Amis Pfotenwäsche. Die vollständige Prüfung schließt die Punktevergabe,
die 46 bisherigen Tests und die Fehlerfälle des Laders ein.

```sh
python3 tools/check_stage8d.py --full
(cd build && python3 ../tools/verify.py --quick --perf-full)
python3 tools/probe_stage8a.py
```

Der zweite Aufruf misst die vier Kapitel im Stand und auf festen Routen.
Der letzte kontrolliert die Posen beider Katzen nach einem Kaltstart.
Verwende Python ohne `-O`.
