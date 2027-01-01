# Catwalk65 · Stage 8g · PAL

[CW65-8G.D81](CW65-8G.D81) · [Spielmodi, Speicherstand und Tests](../../docs/stage8g.md) · [Prüfsummen](SHA256SUMS)

**Testversion für den PAL-MEGA65 mit Attic-RAM.** Beide D81-Dateien
sind identisch. Für die PRG brauchst du auch CORE und LEVEL1 von
dieser Diskette.

1. Lege eine beschreibbare Kopie in Laufwerk 8 ein, schließe den
   Joystick an Port 2 an und starte mit `LOAD "CATWALK",8` und `RUN`.
   Die Lademeldung lautet `CATWALK65 8G - ATTIC OK`.
2. Mit **↓** oder **T** wechselst du am Sessel zwischen **Klassik**,
   **Entdeckungstour** und **Zeitrennen**. Mit **← →** wählst du
   Geschichte oder Kapitel. **Feuer 1** startet. Die Tasten **1–4**
   starten ein Kapitel direkt im gewählten Modus.
3. Auf der Entdeckungstour zeigt das Spiel **FREI**. Du kannst in Ruhe
   suchen, musst aber weiter auf Amis Herzen und Leben achten.
4. Im Zeitrennen läuft **ZEIT** aufwärts. Die Restzeit für das Kapitel
   steht rechts daneben. Spiele ab dem Wald bis zum Ziel in den Gärten
   für die Gesamtzeit. **M** bringt dich zum Titel zurück. Öffne dort
   mit **R** und **←** die fünf Rennzeiten.
5. Lade das Spiel von derselben D81 erneut. Vergleiche unter **R**
   die Zeiten und deine klassischen Rekorde. Bei **NUR IM RAM** konnte
   das Spiel die Speicherung nicht bestätigen.

Für die Übernahme deiner Rekorde von einer älteren Diskette gibt es
[eine Anleitung mit lokalem Kopierwerkzeug](../../docs/stage8g.md#profil-aus-stage-8f-übernehmen).

## Build und Prüfung

Du brauchst Python ab 3.10 mit Pillow und py65, Java und
`KickAss65CE02-5.25.jar`. Setze `KICKASS_JAR` auf den absoluten Pfad
der JAR-Datei. Führe die Befehle im Hauptverzeichnis aus.

```sh
python3 tools/build.py
python3 tools/check_stage8g.py
```

Die Paketprüfung vergleicht die unbespielte Diskette mit den
Prüfsummen und den 47 Datenblöcken aus Stage 8f. Dazu kommen
Moduswechsel, Zeitmessung, getrennte Wertungen, Profilübernahme,
Auszeichnungen und ein kompletter Heimweg mit allen 110 Fundstücken.

```sh
python3 tools/check_stage8g.py --full
(cd build && python3 ../tools/verify.py --quick --perf-full)
```

Die ausführliche Prüfung umfasst auch die bisherigen Spieltests,
die Punktevergabe und Fehlerfälle des Laders. Verwende Python ohne
`-O`. Die Tests verändern die D81 im Paket nicht.
