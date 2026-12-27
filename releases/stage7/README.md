# Catwalk65 · Ami – Heimweg · 1.0 RC1

[Player ZIP with German manual](CATWALK65-1.0-RC1.ZIP) · [PAL disk](CW65-7.D81) · [Hardware checklist](../../docs/stage7.md) · [Checksums](SHA256SUMS)

**Stage 7 is a release candidate.** [Stage 6h](https://github.com/Niederrheiner-KKB74/Catwalk65/tree/stage6h-stable)
is the hardware-confirmed baseline.

## Spielen

Entpacke das ZIP. Es enthält die Spieldiskette, eine vierseitige deutsche
Spielanleitung, eine Kurzanleitung und die Prüfsummen. Lege **CW65-7.D81**
in Laufwerk 8 eines PAL-MEGA65 mit Attic-RAM ein. Schließe den Joystick
an Port 2 an und lass beide Feuerknöpfe beim Start los.

```basic
LOAD "CATWALK",8
RUN
```

Drücke auf dem Titelbild **Feuer 1** für die Geschichte oder **H** für
die Hilfe. **1–4** startet direkt im jeweiligen Kapitel. **S** schaltet die
Musik um, **M** kehrt zum Titel zurück und **X** beendet das Spiel.

## Reproduce the game

Use Python 3.10 or later, Pillow, py65 and Java. Set `KICKASS_JAR` to the
absolute path of KickAss65CE02-5.25.jar. The release build uses the
standard assembler digest check and no extra symbols. From the root run

```sh
python3 tools/build.py
python3 tools/check_stage7.py
```

The check compares the new PRG and disk against the release copies and
the disk inside the player ZIP. It also checks the manifests and the two
data files against 6h. The ZIP includes the illustrated manual as a finished
document. Building the game does not regenerate the manual or ZIP.

For the full CPU regression suite use `python3 tools/check_stage7.py --full`.
The last test simulates loader faults and can take several minutes.
Both release D81 names contain the same bytes. The separate PRG requires
CORE and LEVEL1 from this disk.
