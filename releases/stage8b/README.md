# Catwalk65 · Stage 8b · PAL

[CW65-8B.D81](CW65-8B.D81) · [Vorschau und Hardwaretest](../../docs/stage8b.md) · [SHA256SUMS](SHA256SUMS)

**Testversion für den MEGA65 mit Attic-RAM.** Beide D81-Dateien sind
identisch. Die einzelne PRG benötigt CORE und LEVEL1 von dieser Diskette.
Verwende alle drei Dateien aus demselben Build.

Lege die D81 in Laufwerk 8 ein, schließe den Joystick an Port 2 an und
starte mit `LOAD "CATWALK",8` und `RUN`. Beim Laden erscheint
`CATWALK65 8B - ATTIC OK`.

Drücke am Titelbild **4** für die Gärten. Gehe einige Schritte nach rechts
und lass den Joystick los. Nach vier Sekunden setzt sich Ami hin und putzt
sich. Versuche währenddessen zu springen oder einen Pfotenhieb auszuführen.
Für die Vergleichsmessung mit Stage 8a wähle beim nächsten Start **3**
und folge der [Anleitung für den Straßentest](../../docs/stage8b.md).

## Build und Tests

Benötigt werden Python ab 3.10 mit Pillow und py65, Java und
`KickAss65CE02-5.25.jar`. Setze `KICKASS_JAR` auf den absoluten Pfad
der JAR-Datei. Führe im Hauptverzeichnis des Projekts folgende Befehle aus.

```sh
python3 tools/build.py
python3 tools/check_stage8b.py
(cd releases/stage8b && sha256sum -c SHA256SUMS)
```

Der zweite Befehl vergleicht Build und Testpaket, prüft die 42 Datenblöcke
gegen Stage 8a und spielt Amis Putzbewegung und ihre Unterbrechungen durch.
Für die zusätzlichen Prüfungen von Spielablauf, Grafik, Ton und Lader
verwende `python3 tools/check_stage8b.py --full`. Lass die Python-Prüfungen
aktiv, also ohne `-O`.

```sh
(cd build && python3 ../tools/verify.py --quick --perf-full)
python3 tools/probe_stage8a.py
```

Der erste Aufruf vergleicht die vier Kapitel im Stillstand und auf den
festen Routen. Der zweite baut vorübergehend vier zusätzliche Testposen
für Toffi ein. Dieser Test ändert die normale Spieldiskette nicht.
