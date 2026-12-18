#!/usr/bin/env python3
"""Build Catwalk65: generate assets, assemble with KickAssembler, write PRG + D81.

Usage:
  python3 tools/build.py [--kickass PATH] [--out DIR] [--define SYMBOL ...]

The KickAssembler jar (KickAss65CE02-5.25.jar) is not part of the repository.
It is looked up via --kickass, the KICKASS_JAR environment variable,
tools/bin/KickAss65CE02-5.25.jar or KickAss65CE02-5.25.jar in the repository
root (all git-ignored), and its SHA-256 is checked.

Structure taken from WorldFight65 Stage 10 (tools/build.py), which came from
ShooterMega65 Stage 19.
"""
import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import d81            # noqa: E402

KICKASS_NAME = 'KickAss65CE02-5.25.jar'
KICKASS_SHA256 = '5d8544280dae2d018c79151d8c7b877eca1fb994096e54ca380b26d0cd79f847'
PRG_NAME = 'CATWALK'
DISK_NAME = 'CATWALK65.D81'
DISK_TITLE = 'CATWALK65'
# Each original file fits a single Attic bank. The map stores logical words.
ROOMS = 8
MAP_ROWS = 33
FCM_BASE = 0x40000 // 64
DATA_FILES = (
    ('L1GFX', 'tiles.bin', 'GFX', None),
    ('L1MAP', 'maps.bin', 'MAP', ROOMS * 80 * MAP_ROWS),
    ('ACTORS', 'actors.bin', 'ACTORS', 2 * 576),
    ('AMIRRB', 'ami_rrb.bin', 'RRB', None),
    # One byte per 16x16 metatile. Include the last half-height row.
    ('L1COL', 'collision.bin', 'COL', ROOMS * 20 * ((MAP_ROWS + 1) // 2)),
    ('L1BACK', 'backdrop.bin', 'BACK', None),
)


def check_cache_geometry():
    # The full set of possible viewports for this map. Include both
    # partial edges and every row that can appear under the fixed HUD.
    width = ROOMS * 40
    if MAP_ROWS != 33 or not 48 <= width <= 360 or 48 * (MAP_ROWS-1) * 64 != 96 * 1024:
        sys.exit('Map does not fit the 48 by 32 tile ring')
    for left in range(width-40+1):
        first = max(0, min(left-3, width-48))
        owners = {i % 48: i for i in range(first, first+48)}
        if any(owners[x % 48] != x for x in range(left, min(left+41, width))):
            sys.exit(f'Cache collision at column {left}')


def stage2_files(gen):
    check_cache_geometry()
    entries = []
    count, remainder = divmod((gen / 'tiles.bin').stat().st_size, 64)
    if remainder or not 256 < count < 1024:
        sys.exit('Expected 257..1023 complete FCM glyphs')
    constants = [f'.const CW_ROOMS = {ROOMS}', f'.const CW_ROWS = {MAP_ROWS}']
    for name, source, suffix, size in DATA_FILES:
        data = (gen / source).read_bytes()
        if name == 'L1GFX':
            size = count * 64
        if name == 'AMIRRB':
            columns = (gen / 'ami_columns.bin').read_bytes()
            strips, tail = divmod(len(data), 256)
            if (len(columns) != 4*84 or set(columns) != set(range(strips))
                    or len(data) > 0xd800 or tail != 64):
                sys.exit('Invalid Ami column directory or bank overflow')
            size = strips*256 + 64
        if name == 'L1BACK':
            # The 27 row-directory pages precede the FCM glyphs in bank 5.
            size = len(data)
            if not 0x1b00+128 <= size <= 0x5800 or size % 64:
                sys.exit('Invalid backdrop length or bank 5 overflow')
        if len(data) != size:
            sys.exit(f'{source}: expected {size} bytes, got {len(data)}')
        constants.append(f'.const CW_SUM_{suffix} = ${sum(data) & 0xffff:04x}')
        constants.append(f'.const CW_LEN_{suffix} = {size}')
        if name == 'L1MAP':
            ids = [int.from_bytes(data[i:i+2], 'little') for i in range(0, size, 2)]
            if min(ids) < FCM_BASE or max(ids) >= FCM_BASE + count or max(ids) < FCM_BASE + 256:
                sys.exit('Out-of-range FCM word or no high tile in street')
        entries.append((name, data, d81.SEQ))
    (gen / 'stage2.inc').write_text('\n'.join(constants) + '\n', encoding='ascii')
    return entries


def find_kickass(arg):
    for cand in (arg, os.environ.get('KICKASS_JAR'), ROOT / 'tools/bin' / KICKASS_NAME, ROOT / KICKASS_NAME):
        if cand and Path(cand).is_file():
            return Path(cand)
    sys.exit(f'KickAssembler not found: use --kickass or KICKASS_JAR ({KICKASS_NAME})')


def run_step(args, what):
    r = subprocess.run(args, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.returncode:
        sys.exit(f'{what} failed')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--kickass')
    ap.add_argument('--out', default=str(ROOT / 'build'))
    ap.add_argument('--allow-other-kickass', action='store_true')
    ap.add_argument('--define', action='append', default=[], help='test build: extra KickAssembler symbol')
    a = ap.parse_args()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    (ROOT / 'build/gen').mkdir(parents=True, exist_ok=True)
    jar = find_kickass(a.kickass)
    digest = hashlib.sha256(jar.read_bytes()).hexdigest()
    if digest != KICKASS_SHA256 and not a.allow_other_kickass:
        sys.exit(f'unexpected KickAssembler build {digest}; pass --allow-other-kickass to continue')

    run_step([sys.executable, str(ROOT / 'tools/make_assets.py')], 'asset generation')

    prg = out / f'{PRG_NAME}.PRG'
    disk = out / DISK_NAME
    # A failed assembly must not leave a previous build looking current.
    prg.unlink(missing_ok=True)
    disk.unlink(missing_ok=True)
    payloads = stage2_files(ROOT / 'build/gen')
    defines = [x for d in a.define for x in ('-define', d)]
    run = subprocess.run(['java', '-jar', str(jar), str(ROOT / 'src/main.asm'), '-o', str(prg),
                          '-symbolfile', '-odir', str(out), '-showmem'] + defines,
                         cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = run.stdout
    (out / 'assembly.txt').write_text(log)
    if run.returncode or 'Error' in log or not prg.is_file():
        print(log)
        sys.exit('assembly failed')
    for line in log.splitlines():
        if line.startswith('  $') or 'Memory' in line:
            print(line)
    data = prg.read_bytes()
    if data[:2] != b'\x01\x20':
        sys.exit('PRG must load at $2001')
    if 0x2001 + len(data) - 2 > 0x4000:
        sys.exit('PRG must end before the display at $4000')

    files = [(PRG_NAME, data, d81.PRG), *payloads]
    image = d81.build_disk(files, title=DISK_TITLE, disk_id='C1')
    for fname, payload, _ in files:
        if d81.read_file(image, fname) != payload:
            sys.exit(f'D81 verification failed: {fname}')
    disk.write_bytes(image)
    print(f'{prg.name}: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()[:16]}')
    print(f'{disk.name}: verified (' + ', '.join(f'{n} {len(p)}' for n, p, _ in files) + ' bytes)')


if __name__ == '__main__':
    main()
