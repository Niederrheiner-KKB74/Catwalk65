# Catwalk65 - Stage 4b test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the disk mounted
so the game can read CORE, LEVEL1 and LEVEL2.

* Start at BACKSTUBE with fire 1 on port 2. Release fire 2 before starting.
* Reach the heart door. After 2.5 seconds the game loads BLUMEN.
  Lives, hearts and points carry over. Release any held controls once.
* At the second door or after the last life, press fire 1 for the title.
* On the title choose 1 or left for BACKSTUBE, 2 or right for BLUMEN.
  A direct start always gives three lives, nine hearts and zero points.
* M abandons a run. X returns to BASIC.

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4b/SHA256SUMS
python3 ../tools/verify_storage.py
python3 ../tools/verify_progression.py
```

[Verification and hardware checklist](../../docs/stage4b.md)
