# Catwalk65 – Stage 6h PAL hardware test

[CW65-6H.D81](CW65-6H.D81) · [Four-level test and screenshots](../../docs/stage6h.md) · [SHA256SUMS](SHA256SUMS)

Mount either identical D81 in drive 8 on a PAL MEGA65 with Attic RAM.
Enter `LOAD "CATWALK",8` and then `RUN`. Use a joystick in port 2.

Press **4** at the armchair for the garden swing and apple warning.
Press **M** to return to the title, **1–4** to start a chapter or **X**
to exit to BASIC. The hardware-confirmed release remains [6g](../stage6g/).

## Reproduce the build

Use Python 3.10 or later, Pillow, py65 and Java. Set `KICKASS_JAR` to
the absolute path of KickAss65CE02-5.25.jar. From the repository root,
run the following commands.

```sh
python3 tools/build.py
cmp build/CATWALK.PRG releases/stage6h/CATWALK.PRG
cmp build/CATWALK65.D81 releases/stage6h/CATWALK65.D81
(cd releases/stage6h && sha256sum -c SHA256SUMS)
```

The PRG requires CORE and LEVEL1 from this disk. Both data files
are identical to their Stage 6g versions.
