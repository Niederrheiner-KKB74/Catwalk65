# Catwalk65 - Stage 4b1 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 of a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the disk mounted.
The program needs CORE, LEVEL1 and LEVEL2 from the same disk.

On the title, press 2 for a quick look at the new loading screen.
Press 1 to return. For the automatic transition, use fire 1 on port 2
to start at BACKSTUBE and reach the first heart door. BLUMEN starts
after the score message and the loading screen. Release any controls
held across the load. Press M for the title or X for BASIC during play.

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and KickAssembler 65CE02
5.25. Set KICKASS_JAR to the absolute path of the jar. From the project
root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4b1/SHA256SUMS
python3 ../tools/verify_exit.py
python3 ../tools/verify_progression.py
python3 ../tools/verify_loader.py
```

[Verification and hardware checklist](../../docs/stage4b1.md)
