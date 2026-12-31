# Catwalk65 · Stage 8a · PAL

[CW65-8A.D81](CW65-8A.D81) · [Hardwaretest und Messwerte](../../docs/stage8a.md) · [SHA256SUMS](SHA256SUMS)

Die Diskette entspricht bytegenau [Version 1.0](../v1.0/). Wer diese
schon hat, kann sie direkt für die Messung verwenden. „1.0 RC2“ beim
Laden ist richtig. Die neuen Posen sind nur für eine Speicherprobe mit
vorhandenen Bildern vorgesehen. Sie erscheinen nicht im Spiel.

Lege die D81 in Laufwerk 8 eines PAL-MEGA65 mit Attic-RAM ein.
Joystick an Port 2. Gib `LOAD "CATWALK",8` und dann `RUN` ein.
Die einzelne PRG benötigt CORE und LEVEL1 von dieser Diskette.

1. Drücke am Titelbild **3**. Lass Ami etwa 20 Sekunden stehen.
2. Drücke **X**. Gib in BASIC vor einem erneuten RUN beide Zeilen einzeln ein.

```basic
BANK 0
PRINT PEEK(46592)+256*PEEK(46593)
```

Der Wert ist die bisher größte gemessene Zahl logischer PAL-Zeilen.
Ein neues RUN setzt ihn zurück. Für eine zweite Messung kannst du diesmal
auch laufen, springen und klettern. Notiere den Wert zusammen mit der Route.

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set `KICKASS_JAR` to
the absolute path of KickAss65CE02-5.25.jar. From the repository root run

```sh
python3 tools/build.py
python3 -I tools/package_v1.py
python3 tools/check_stage7.py
cmp build/CATWALK.PRG releases/stage8a/CATWALK.PRG
cmp build/CATWALK65.D81 releases/stage8a/CW65-8A.D81
cmp build/CATWALK65.D81 releases/v1.0/CATWALK65.D81
(cd releases/stage8a && sha256sum -c SHA256SUMS)
(cd build && python3 ../tools/verify_storage.py && python3 ../tools/verify_memory.py)
(cd build && python3 ../tools/verify.py --quick --perf)
```

For the complete routes replace `--perf` with `--perf-full`. Add
`--world 3` to profile the street alone. Run `python3 tools/check_stage7.py --full`
for the gameplay, graphics and loader regressions. Use
`python3 tools/probe_stage8a.py` for the separate temporary build and
the assembled pose tests. Keep assertions enabled.
