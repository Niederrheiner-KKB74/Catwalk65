# Catwalk65 — Stage 4a test build

Mount [CATWALK65.D81](CATWALK65.D81) in drive 8 on a PAL MEGA65 with
Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the four files
together. The standalone PRG requires the three matching SEQ files.

1. Look for `LOADING CORE` and `LOADING LEVEL1`. The title shows
   **Lvl.1** over BACKSTUBE.
2. Press **2** on the number row. Only LEVEL2 loads. Look for **Lvl.2**,
   KUCHEN and a gold fish on the first turquoise awning.
3. Press **1** to go back or use **fire 1** on port 2 to play. Keep
   fire 2 released when starting. Fire 2 jumps and fire 1 swats.
4. **X** returns to BASIC. A new `RUN` loads CORE and LEVEL1 again.

[Hardware checklist, format and test results](../../docs/stage4a.md) · [SHA256SUMS](SHA256SUMS)

## Rebuild

Use Python 3.10 or later with Pillow, Java and KickAssembler 65CE02
5.25. Set `KICKASS_JAR` to the absolute path of the jar or place it
in `tools/bin`. Install py65 for CPU tests. From this revision's root run

```sh
python3 tools/build.py
cd build
sha256sum -c ../releases/stage4a/SHA256SUMS
python3 ../tools/verify_storage.py
python3 ../tools/verify_loader.py
```

The test build awaits confirmation on a physical MEGA65.
