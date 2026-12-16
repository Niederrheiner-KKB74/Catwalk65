# Stage 2a · SEQ loader and Attic RAM

**Stable** · Xemu passed. The owner confirmed Stage 2a on a physical
MEGA65 on 2026-12-16. Graphics, controls, movement and the
four fixed street screens remain the same for comparison.

![Stage 2a running in Xemu](img/stage2a_xemu.png)

## Start and hardware checklist

Mount [CATWALK65.D81](../releases/stage2a/CATWALK65.D81) in drive 8 on a
PAL MEGA65 with Attic RAM. Enter `LOAD "CATWALK",8` and `RUN`. Keep the
disk mounted until the title appears. The PRG alone cannot start the game.

1. Check for the Attic test, then L1GFX, L1MAP, ACTORS and AMIAIR. The
   successful checksum message may be replaced by the title immediately.
2. Check the title, windows, stars, fish and palette against Stage 1b.
3. On port 2 start with fire 1, move both ways, swat, jump with fire 2 and
   up. Check vertical and diagonal poses, turning and landing.
4. Cross the street boundaries, collect fish, reach the door and restart.
   There should be no further disk access. Reset to exit.

## Storage

The PRG contains the code, a 32-entry palette, HUD tables, two tucked poses
and a loader overlay. The disk also holds four raw SEQ files without PRG
headers. Their 28,768 bytes are identical to the corresponding blocks in
the original Stage 1b PRG. See [addresses and sizes](memory_map.md).

The loader uses the last device in $BA (fallback 8), SETBNK before SETNAM
and a 256-byte staging buffer. It writes two test values at the first Attic
slot and verifies read-back via DMA. This is a presence check, not a full
8 MiB RAM test. All four files are staged before any is copied back into
chip RAM. Final chip data is read through DMA in pages and checked against
the build-time sum of unsigned bytes modulo 65536. This detects many disk
or transfer errors but can miss compensating changes. The release includes
separate SHA-256 hashes for the complete PRG and disk.

On error, expect a message and a return to BASIC. REQUIRES ATTIC RAM means
the DMA probe failed. DISK ERROR indicates an open/channel/read failure.
WRONG SIZE means the end-of-file bit occurred at the wrong offset or did
not arrive on the final byte. CHECKSUM ERROR means the read-back sum
differs. Check the named file and remount a matched set before reloading.

## Reproduce

Use Python 3, Pillow, py65, Java and the pinned KickAssembler 65CE02 5.25
jar described in the README. From the repository root run

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify.py
sha256sum -c ../releases/stage2a/SHA256SUMS
```

The loader test runs the assembled entry point and models the KERNAL
vectors and enhanced DMA copy descriptors. It checks the directory,
lengths, file data, chip and Attic copies, device 8, device 9, fallback,
missing Attic RAM, OPEN/CHKIN/read errors, short files, page boundary
truncation, excess data and a one-byte change. The gameplay simulation
exercises victory, restart, loss, all four fish and animation transitions.

### Windows Xemu

Run from build with an already configured PAL Xemu SD image and its
adjacent i2c.bin. Use the local ROM and Xemu executable. Close other Xemu
instances writing the same source SD first. The helper uses a temporary
copy of the card, SDL2.dll, executable, EEPROM and D81, with a private
preferences directory. It needs space for the copy (up to the size of the
card). No network monitor is enabled. Xemu logs and screenshots stay in
the ignored build directory. Never commit ROMs, card images or dumps.

```powershell
python ../tools/xemu_smoke.py --xemu "D:\path\xmega65.exe" --rom "D:\path\MEGA65.ROM" --sd "$env:APPDATA\xemu-lgb\mega65\mega65.img"
```

Append `--play` to start the game, move right and jump with keypad up.
The script checks live state from the exit dump and the four asset ranges.
It uses a fixed boot wait, adjustable with `--wait 20`. Input timing on
a busy host can vary. This does not test a physical joystick or POTX.

### Recorded results

- Build, D81 read-back, CPU and loader checks passed.
- Xemu win64 20260129235930, PAL, local 128 KiB ROM. The unmodified D81
  reached the title. All four chip ranges matched. Title pixels matched
  the Stage 1b reference. Port 2 keypad fire, right and up reached a jump.
- Four separate test images with L1MAP missing, truncated by one byte,
  extended by one byte or with one byte changed returned to BASIC with
  the expected file, length or checksum error. These images are not shipped.
- The owner confirmed the physical MEGA65 run on 2026-12-16. The fault
  injection tests above were performed in Xemu.
