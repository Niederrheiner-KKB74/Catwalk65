# Stage 0 – Toolchain and disk test

Release files are in `releases/stage0/`.

## What it does
- The repository, working rules (`CLAUDE.md`), design (`docs/design.md`) and memory map are in place.
- `tools/build.py` runs the asset scripts (`tools/make_assets.py`), assembles `src/main.asm` with
  KickAssembler 65CE02 5.25 (SHA-256 checked), writes `CATWALK.PRG` and the disk image `CATWALK65.D81`
  and reads the file back from the image.
- `assets/source/ami.py` draws Ami's sprites (6 poses, facing right and left) and checks that the bytes
  decode to the drawn pixels. They are generated but not used by the program yet.
- The program only prints a short message through the KERNAL, waits for a key and returns to BASIC.
  It does not touch the VIC-IV yet.

## Build
```
python3 tools/build.py
```

## Start
Mount `CATWALK65.D81`, then `LOAD "CATWALK",8` and `RUN` (or `DLOAD "CATWALK"` / `RUN`).

## Verification so far
| Check | Result |
|---|---|
| Assembly (KickAss65CE02 5.25), PRG < `$C000`, D81 read-back | ✔ |
| Ami sprite bytes decode to the drawn frames | ✔ |
| XEMU smoke test | not done (XEMU could not be built in Claude's session) |
| **Real MEGA65** | **open – please test** |

Owner's ROM: `mega65.rom`, BASIC 65 V920413 (SHA-256 `af3c447f…6fa0`), the version with which Vyper's
hardware rules were confirmed. (Until 2026-11-29 the repository folder held V920395.)

## Hardware test checklist
1. The disk mounts, and the directory shows the disk name `CATWALK65` and the file `CATWALK`.
2. `LOAD "CATWALK",8` and `RUN` show the message in upper and lower case on a cleared screen.
3. Any key prints "Bye from Ami!" and returns to `READY.`; `RUN` works again.
