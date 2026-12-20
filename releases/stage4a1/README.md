# Catwalk65 – Stage 4a1 test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the disk mounted.
The PRG needs CORE, LEVEL1 and LEVEL2 from this disk.

* **1** or left selects BACKSTUBE. **2** or right selects BLUMEN.
  Wait for the gold star to move before starting.
* **Fire 1** on port 2 starts the selected level. Release fire 2 first.
* **M** abandons the current round, including its score and checkpoint.
* After the last life or reaching home, **fire 1** returns to the title.
  Release and press again to start. **X** exits to BASIC.

## Rebuild

Use Python 3.10+ with Pillow and py65, Java and the pinned KickAssembler
65CE02 5.25 jar. Set KICKASS_JAR to its absolute path. From the project root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4a1/SHA256SUMS
python3 ../tools/verify_storage.py
python3 ../tools/verify_exit.py
python3 ../tools/verify_lives.py
```

[Full test instructions and hardware checklist](../../docs/stage4a1.md)
