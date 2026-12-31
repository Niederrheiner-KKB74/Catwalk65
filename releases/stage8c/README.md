# Catwalk65 · Stage 8c · PAL

[CW65-8C.D81](CW65-8C.D81) · [Beide Szenen und Hardwaretest](../../docs/stage8c.md) · [SHA256SUMS](SHA256SUMS)

**Testversion für den MEGA65 mit Attic-RAM.** Die beiden D81-Dateien sind identisch.
Wer die einzelne PRG verwendet, braucht auch CORE und LEVEL1 von dieser Diskette.

1. Lege die D81 in Laufwerk 8 ein und schließe den Joystick an Port 2 an.
2. Starte mit `LOAD "CATWALK",8` und `RUN`. Der Lader meldet
   `CATWALK65 8C - ATTIC OK`.
3. Wähle am Sessel **3** für die Straße. Lass den Joystick zwei Sekunden
   in Ruhe. Toffi springt zu Ami hinunter. Die beiden reiben kurz ihre
   Köpfchen aneinander.
4. Probiere beim nächsten Start während der Begrüßung **Feuer 1** für den
   Pfotenhieb oder **Feuer 2** für den Sprung. Mit **M** kehrst du zum
   Titel zurück, mit **X** zu BASIC.

[Die Anleitung](../../docs/stage8c.md) zeigt auch, wo Toffi den Weg zur
Kellerluke weist und wie du die Messung mit Stage 8b vergleichst.

## Build und Tests

Benötigt werden Python ab 3.10 mit Pillow und py65, Java und
`KickAss65CE02-5.25.jar`. Setze `KICKASS_JAR` auf den absoluten Pfad
der JAR-Datei. Führe die folgenden Befehle im Hauptverzeichnis aus.

```sh
python3 tools/build.py
python3 tools/check_stage8c.py
(cd releases/stage8c && sha256sum -c SHA256SUMS)
```

Der Pakettest prüft die PRG, die Diskette und alle 42 Datenblöcke gegen
den [bestätigten Vorgänger](../stage8b/). Anschließend spielt er die
Begegnungen mit Toffi und die Pfotenwäsche samt Unterbrechungen durch.

```sh
python3 tools/check_stage8c.py --full
(cd build && python3 ../tools/verify.py --quick --perf-full)
python3 tools/probe_stage8a.py
```

`--full` ergänzt die Punkteprüfung, die 46 bisherigen Tests für Spielablauf,
Grafik und Ton sowie die Fehlertests des Laders. Der zweite Aufruf misst
die vier Kapitel im Stillstand und auf festen Routen. Die frühere
Speicherprobe kontrolliert jetzt die echten Posen beider Katzen direkt
auf der normalen Diskette. Verwende Python ohne `-O`.
