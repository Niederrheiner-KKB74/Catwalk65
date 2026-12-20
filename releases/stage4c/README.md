# Catwalk65 - Stage 4c test build

Use this complete [CATWALK65.D81](CATWALK65.D81). The new CORE and
two CWLV v2 levels belong together. Older files are incompatible.
Mount in drive 8 on a PAL MEGA65 with Attic RAM. Enter
`LOAD "CATWALK",8` and `RUN`. Keep the disk mounted.

Switch between 2 (BLUMEN) and 1 (BACKSTUBE) several times. Use fire 1
on port 2 to play. Check both storefronts, enemies, hearts and pickups.
At the first heart door, wait for the score and the loading screen.
Check the carried score, lives and energy. M returns to the title,
X to BASIC. The routes and gameplay match Stage 4b1.

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4c/SHA256SUMS
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
python3 ../tools/verify_progression.py
```

[Format, verification and hardware checklist](../../docs/stage4c.md)
