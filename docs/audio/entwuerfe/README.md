# Catwalk65 · Vier Wege nach Hause

**[Catwalk65-Hoerprobe.zip](https://github.com/Niederrheiner-KKB74/Catwalk65/raw/main/docs/audio/entwuerfe/Catwalk65-Hoerprobe.zip)** ·
[Stage 5c auf dem MEGA65](../../stage5c.md) · [Zurück zum Spiel](../../../README.md)

ZIP vollständig entpacken und `index.html` lokal im Browser öffnen.
Mit **1–4** die Szene auswählen und auf **▶** drücken. Der Schalter
**Stage 5c** spielt jeweils sechs Sekunden derselben Spielwelt aus Xemu.
Mit **Entwurf** geht es zurück zum Anfang der Skizze. Tierlaute und
Umgebungsgeräusche lassen sich jederzeit einzeln dazuschalten.

Die vier Entwürfe zeigen, wie sich Amis Weg musikalisch erzählen lässt.
Es sind bearbeitete Stereoaufnahmen, noch keine spielbaren SID-Stücke
oder fertigen Schleifen. Nur die Vergleichsausschnitte und die Geräusche
im Player stammen aus dem laufenden Spiel. Die Mischung im Browser
ist eine Hörhilfe. Die D81 und die Musik für Intro und Heimkehr bleiben
unverändert.

| Szene | Entwurf | Dauer | Hörprobe | Bisher in 5c |
|---|---|---:|---|---|
| Wald | Blattlicht | 36 s | [WAV](01-Blattlicht.wav) · [MP3](01-Blattlicht.mp3) | Homeward |
| Hinterhöfe | Auf Samtpfoten | 28 s | [WAV](02-Auf-Samtpfoten.wav) · [MP3](02-Auf-Samtpfoten.mp3) | Tiptoe |
| Straße | Grüne Welle | 32 s | [WAV](03-Gruene-Welle.wav) · [MP3](03-Gruene-Welle.mp3) | Rush Hour |
| Gärten | Noch ein Zaun | 36 s | [WAV](04-Noch-ein-Zaun.wav) · [MP3](04-Noch-ein-Zaun.mp3) | In Bloom |

## Vier Szenen, vier musikalische Aufgaben

### 1 · Wald — Blattlicht

Ami ist gerade aus dem Wohnzimmer verschwunden. Was sie zwischen den
Bäumen hört, soll fremd und verlockend klingen. Die lange Melodie steigt
über eine gleichmäßige Begleitung, sinkt um **0:18** wieder ab und lässt
ein leises Echo zurück. Hier einmal die Eule zuschalten.

Für den SID würde ich mit einer weichen Pulswelle beginnen. Während eines
langen Tons verändert sich langsam die Pulsbreite. Eine leisere
Dreieckstimme greift nur die letzten Töne auf. Das ergibt einen räumlichen
Eindruck auch ohne Hallgerät. Beim Aufstieg hellt ein Tiefpass die
Begleitung allmählich auf. Am Ende des ersten Durchlaufs soll die Antwort
einmal ausbleiben, damit die Rückkehr des Themas auffällt.

### 2 · Hinterhöfe — Auf Samtpfoten

Der Bass macht ein paar Schritte, hält inne und läuft weiter. Bei
**0:04** kommt die freche Oberstimme dazu. Um **0:11** bleibt fast nur
das leise Ticken übrig. Dort lässt sich gut hören, wie sich die Ratte
von der Musik abhebt. Das wäre mein erster Kandidat für einen SID-Test.

Für den gezupften Bass schließt sich der Tiefpass nach dem Anschlag
rasch über einer Sägezahnwelle. Die Oberstimme darf bei einzelnen
Sprüngen in den Zielton gleiten. Die kurzen, federnden Schritte entstehen
durch abwechselnd längere und kürzere Zeitabstände. Bei rund 120 BPM und
50 PAL-Bildern pro Sekunde ergeben vier Schritte von 8, 5, 7 und 5
Bildern zusammen genau einen Viertelschlag. Das ist ein Ausgangspunkt
für den Spieler, keine Transkription der Aufnahme.

### 3 · Straße — Grüne Welle

Hier bekommt Ami Rückenwind. Tiefer Bass, markante Schlagzeugakzente
und kurze, schnelle Tonfolgen treiben die Szene an. Um **0:14** tritt das
Schlagzeug zurück. Die Melodie zieht ihre Töne länger, bis um **0:21**
der volle Rhythmus wieder einsetzt. Die Krähe an beiden Stellen
ausprobieren. Ihr Ruf muss auch im lauteren Teil sofort erkennbar sein.

Die Bassdrum soll mit einer schnell fallenden Tonhöhe einsetzen.
Für die Snare wechselt eine Stimme innerhalb eines Schlags von Rauschen
auf zwei kurze Pulsimpulse und zurück auf ausklingendes Rauschen.
Ein kurzes Arpeggio markiert das Ende einer Phrase. Für den Wiedereinstieg
lohnt sich ein einzelner Hard-Sync-Akzent. Dafür müssen zwei Oszillatoren
desselben SID verfügbar sein. Keine ständige hohe Hi-Hat neben dem
Klackern der Plattform.

### 4 · Gärten — Noch ein Zaun

Zum ersten Mal klingt das Ziel nah. Die Begleitung setzt zwischen den
Betonungen ein. Auf die aufsteigende Melodie folgt bei **0:09** eine
höhere Antwort. Ab **0:18** wird es ruhiger, bei **0:27** kehrt der
Anfang zurück. Die Schaukel soll dabei noch zu hören sein.

Auf dem SID würde ich die Melodie mit langsam veränderter Pulsbreite
spielen und der Antwort eine warme Dreieckswelle geben. Erst bei
gehaltenen Tönen kommt ein schmales Vibrato hinzu. Kurz vor dem
Levelausgang könnte die Klangfarbe der Sesselmusik anklingen. Die
eigentliche Heimkehrmelodie bliebe dem Schlussbild vorbehalten.

## Was die SID-Recherche für Catwalk65 ändert

**Zuerst die Stimmen einzeln hören.** In [SID Factory II, Teil 3](https://blog.chordian.net/2022/08/27/composing-in-sid-factory-ii-part-3-tracks/)
zeigt Jens-Christian Huus, wie sich durch eine zurückgenommene
Begleitstimme, unterschiedlich lange Töne und gebundene Übergänge Platz
für die Melodie schaffen lässt. Der [zweite Teil](https://blog.chordian.net/2022/08/27/composing-in-sid-factory-ii-part-2-sequences/)
erklärt den Swing durch wechselnde Zeilendauern. Für Ami sollte schon am
Bass erkennbar sein, ob sie durch einen Hof schleicht oder die Straße
entlangrennt.

**Die Klangfarbe gehört zum einzelnen Ton.** In
[Teil 4 über Instrumente](https://blog.chordian.net/2022/08/27/composing-in-sid-factory-ii-part-4-instruments/)
baut Huus eine Snare mit schnellen Wellenformwechseln. Lasse Öörni
erläutert in [Building a musicroutine](https://cadaver.github.io/rants/music.html)
Pulsbreiten, verzögertes Vibrato, Tonhöhengleiten und den gemeinsamen
Filter der drei Stimmen. Pro SID sollte nur eine Stelle den Filter
steuern. Bei einem Bass mit kurzem Filteranschlag bleibt die Melodie
außerhalb dieses Filters.

**Effekte brauchen Platz.** Das [6581-Datenblatt, Seite 4](https://speechchips.com/documents/sid-6581-2.pdf#page=4)
beschreibt die Kopplung der Oszillatoren für Hard Sync und Ringmodulation.
Ringmodulation kann einer Dreieckswelle einen glockenartigen Oberton
geben. Im Hinterhof würde ein solcher Akzent leicht mit der Metallbrücke
verwechselt. Dort würde ich ihn weglassen.

### Was Stage 5c heute macht

Der [Konverter](../../../tools/pack_audio.py) gewinnt aus Messwerten
vier auf Halbtöne gerundete Tonhöhen und zwei Schlagzeugimpulse.
Die Messfenster der vier Level liegen zwischen rund 104 und 250 ms.
Der [Player](../../../src/audio.asm) läuft mit dem PAL-Bildtakt,
liest aber nur jedes zweite Bild eine 24-Byte-Musikzeile. Die 25
Aktualisierungen pro Sekunde fügen keine fehlenden Zwischentöne hinzu.

Melodie und Bass sind links und rechts fast gleich. Die beiden
Begleitstimmen unterscheiden sich. Für die Pulswellen ändert sich
die Breite bereits gegenläufig, die Hüllkurven bleiben nach dem Start
fest. Ein langsames Öffnen des Filters oder eine an einen bestimmten
Ton gebundene Verzierung lässt sich so nur eingeschränkt abbilden.

### Erster Test auf dem MEGA65

1. **Mit den Hinterhöfen anfangen.** Kurze und lange Töne, Pausen
   und Übergänge als eigene Ereignisse vorsehen. Instrumente, Pulsbreite,
   Filter und Tonhöhenbewegung alle 20 ms aktualisieren. Zuerst Bass und
   Melodie allein beurteilen, dann eine Gegenstimme ergänzen.
2. **Den Platz der Spielgeräusche schützen.** Die
   [MEGA65-Registerübersicht](https://files.mega65.org/files/m/mega65-chipset-reference_cnFcKB.pdf#page=77)
   zeigt vier SIDs mit je drei Stimmen. Wie bisher bleibt die erste
   Stimme bei `$D400` und `$D440` für Spieleffekte frei. Die zehn
   übrigen Stimmen sind eine Obergrenze. Die vier DMA-Kanäle für
   Ami, Vögel, Umgebung und Bodentiere bleiben unabhängig.
3. **Zuerst den Speicher messen.** Die [Speicherkarte von 5c](../../memory_map.md)
   weist nur noch 122 Byte im PRG vor dem Bootbereich aus. Daher die
   bisherige Musikausgabe ersetzen oder Platz schaffen. Kompakte
   Änderungen der Register lassen sich im Voraus berechnen und im
   Attic-RAM ablegen. Dort sind noch 6.038.291 Byte frei.
4. **Eine ganze Runde hören.** Für eine längere Fassung nach der ersten
   Wiederholung die Begleitung variieren und erst danach zum vollständigen
   Thema zurückkehren. Die Schleife über mehrere Minuten, den Übergang in
   den Bonusraum und die Rückkehr nach einem verlorenen Leben prüfen.
   Bei laufender Musik müssen insbesondere Hund, Ratte und Elster verständlich
   bleiben. In Xemu und auf Hardware jeweils Mono und Stereo sowie beide
   [SID-Einstellungen](https://files.mega65.org/files/m/mega65-book_FHorb2.pdf#page=75)
   6581 und 8580 vergleichen, ohne die Einstellungen des Spielers zu verändern.

## Aufnahmen und Herkunft

Die Instrumentalaufnahmen stammen von OpenAI Sound. Für die Hinterhöfe,
die Straße und die Gärten entstanden neue Aufnahmen. Die neue Waldaufnahme
ließ sich nicht lokal sichern. **Blattlicht** nutzt deshalb den Mittelteil
der ursprünglichen Gartenaufnahme *In Bloom* aus der Entwicklung von 5b,
vor der Umwandlung in SID-Daten. Er ist tiefer gestimmt, im Tempo angepasst,
in den Höhen gedämpft und mit einem leisen, seitenversetzten Echo versehen.
Für die Hinterhöfe wurde die Basseinleitung gekürzt. Alle vier Ausschnitte
wurden klanglich bearbeitet und auf rund −20 LUFS gebracht.

Die Bilder, die vier Vergleichsausschnitte und die 16 einzeln abrufbaren
Geräusche stammen aus Xemu-Läufen mit der freigegebenen
[Stage-5c-Diskette](../../../releases/stage5c/CW65-5C.D81).
Die Szenen sind Seerose, Hofbühne, Straßenbühne und Gartenschaukel.
Der Player benötigt weder Netzwerk noch weitere Software außer einem
Browser. Die Vergleichsausschnitte enthalten bereits Geräusche der Szene.
