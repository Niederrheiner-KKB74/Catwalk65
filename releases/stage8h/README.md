# Catwalk65 · 1.1 RC1 für den PAL-MEGA65

[Spielpaket](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8h/CATWALK65-1.1-RC1.ZIP) · [Spieldiskette](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/releases/stage8h/CW65-8H.D81) · [Spielanleitung](Catwalk65-Spielanleitung.pdf) · [Kurzanleitung](LIESMICH.TXT) · [Prüfsummen](SHA256SUMS)

**Stage 8h ist der erste Testkandidat für Version 1.1.** Für den
[Hardwaretest](../../docs/stage8h.md#hardwaretest) dient Stage 8g als Referenz.

## Spielen

1. Entpacke das ZIP. Falls du schon ein Profil aus Stage 8f oder 8g
   hast, kannst du [vor dem ersten Spiel deine Rekorde übernehmen](../../docs/stage8h.md#profil-übernehmen).
2. Lege eine beschreibbare Kopie von `CW65-8H.D81` in Laufwerk 8
   eines PAL-MEGA65 mit Attic-RAM ein. Der Joystick gehört an Port 2.
3. Gib `LOAD "CATWALK",8` und dann `RUN` ein. Im Titelbild steht
   rechts oben **1.1 RC1**. **Feuer 1** startet die Geschichte.
   **↓** oder **T** wechselt den Modus. **H** zeigt die Hilfe und
   **R** öffnet das Rekordbuch.

Die beiden D81-Dateien in diesem Verzeichnis sind identisch.
`CATWALK.PRG` benötigt die Dateien `CORE` und `LEVEL1` von derselben
Diskette. Das ZIP enthält eine D81, das Handbuch, die Kurzanleitung,
`PROFIL.PY` für den PC und eigene Prüfsummen für die entpackten Dateien.

## Bauen und prüfen

Du brauchst Python ab 3.10 mit Pillow und py65, Java und
`KickAss65CE02-5.25.jar`. Setze `KICKASS_JAR` auf den absoluten Pfad
der JAR-Datei. Starte im Hauptverzeichnis ohne Python-Option `-O`.

```sh
python3 tools/build.py
python3 tools/check_stage8h.py
```

Der Test prüft die Auslieferungsdateien, den Profiltransfer aus dem
entpackten ZIP, die Titelgrafik, die sechs Overlays und die Spielfunktionen
seit Stage 8b. Mit `--package-only` beschränkst du ihn auf das Paket,
den Vergleich mit der 8g-Diskette und die Profilübernahme. Für die
vollständige Prüfung einschließlich älterer Spieltests und Ladefehler
sowie die getrennte Laufzeitmessung verwende

```sh
python3 tools/check_stage8h.py --full
(cd build && python3 ../tools/verify.py --quick --perf-full)
```

## Paket vor der Hardwarefreigabe erstellen

`python3 tools/package_stage8h.py` prüft das Paket gegen den aktuellen
Build. Nur mit `--pack` ersetzt das Werkzeug die PRG, beide D81-Dateien,
das ZIP und die Prüfsummen in diesem Verzeichnis. Es verwendet das
vorhandene PDF und die Kurzanleitung. Das Spielpaket enthält keine
persönlichen Rekorde. Bewahre nach der Freigabe den geprüften Stand
unverändert auf.

[Messwerte, Änderungen und Tests](../../docs/stage8h.md) · [Speicherbelegung](../../docs/memory_map.md)
