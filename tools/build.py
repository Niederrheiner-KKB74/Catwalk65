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
import binascii
import hashlib
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import d81            # noqa: E402
import lzpack         # noqa: E402

KICKASS_NAME = 'KickAss65CE02-5.25.jar'
KICKASS_SHA256 = '5d8544280dae2d018c79151d8c7b877eca1fb994096e54ca380b26d0cd79f847'
PRG_NAME = 'CATWALK'
DISK_NAME = 'CATWALK65.D81'
DISK_TITLE = 'CATWALK65'
# The 512 x 96 map is two consecutive 48 KiB halves in Attic RAM.
# Logical IDs reserve 1024 positions per bank, but each WZ member
# has 16-bit length fields. No bank uses the final position.
ROOMS = 8
MAP_COLS = 512
MAP_ROWS = 96
HALF_MAP_BYTES = MAP_COLS * (MAP_ROWS // 2) * 2
FCM_BASE = 0x40000 // 64
DATA_FILES = (
    ('L1GFX', 'tiles.bin', 'GFX', None),
    ('L1GFX2', 'tiles2.bin', 'GFX2', None),
    ('L1GFX3', 'tiles3.bin', 'GFX3', None),
    ('L1MAP', 'maps.bin', 'MAP', HALF_MAP_BYTES),
    ('L1LOW', 'lower.bin', 'LOW', HALF_MAP_BYTES),
    ('ACTORS', 'actors.bin', 'ACTORS', 768 + 2 * 576),
    ('AMIRRB', 'ami_rrb.bin', 'RRB', None),
    ('L1COL', 'collision.bin', 'COL', None),
    ('L1BACK', 'backdrop.bin', 'BACK', None),
    ('AMIWALL', 'ami_wall.bin', 'WALL', 48*1024+64),
    ('AMISNEAK', 'ami_sneak.bin', 'SNEAK', 44*1024+64),
    ('FOES', 'foes.bin', 'FOES', 47*512),
    ('META', 'level.bin', 'META', 331),
    ('LOOT', 'loot.bin', 'LOOT', 92*64),
)

# Keep WZ members independent. The PRG stores each member's byte limits
# and checksum. The order here matches the assembly loader descriptors.
BUNDLES = {
    'CORE': ('ACTORS', 'AMIRRB', 'AMIWALL', 'AMISNEAK', 'FOES'),
    'LEVEL1': ('L1GFX', 'L1GFX2', 'L1GFX3', 'L1MAP', 'L1LOW', 'L1COL', 'L1BACK', 'META', 'LOOT'),
}


def blocks(size):
    """Each D81 file uses whole sectors with two chain bytes per sector."""
    return (size + 253) // 254


def level_files(gen, level):
    members = {}
    banks = []
    raw_sizes = []
    constants = [f'.const CW_ROOMS = {ROOMS}', f'.const CW_ROWS = {MAP_ROWS}',
                 f'.const CW_COLS = {MAP_COLS}']
    for name, source, suffix, size in DATA_FILES:
        if level == 2 and name in BUNDLES['CORE']:
            continue
        data = (gen / source).read_bytes()
        if name == 'META':
            if data[:16] != struct.pack('<4s6B3H', b'CWLV', 1, level, ROOMS, 16, 23,
                                       ROOMS, MAP_COLS*8, MAP_ROWS*8, 2048):
                sys.exit('Invalid CWLV v1 header')
            constants.append(f'.const CW_CRC_META = ${binascii.crc_hqx(data, 0xffff):04x}')
        if name.startswith('L1GFX'):
            size = len(data)
            if not 64 <= size < 0x10000 or size % 64:
                sys.exit(f'{source}: expected 1..1023 complete FCM glyphs')
            banks.append(size // 64)
        if name == 'AMIRRB':
            columns = (gen / 'ami_columns.bin').read_bytes()
            strips, tail = divmod(len(data), 256)
            if (len(columns) != 4*84 or set(columns) != set(range(strips))
                    or len(data) > 0xd800 or tail != 64):
                sys.exit('Invalid Ami column directory or bank overflow')
            size = strips*256 + 64
        if name == 'L1COL':
            size = len(data)
            rows = MAP_ROWS // 2
            pages, remainder = divmod(size-rows, 256)
            if (not 1 <= pages <= 25 or remainder or
                    set(data[-rows:]) != set(range(0x85, 0x85+pages))):
                sys.exit('Invalid L1COL page directory or collision buffer overflow')
        if name == 'L1BACK':
            # The 27 row-directory pages precede the FCM glyphs in bank 5.
            size = len(data)
            if not 0x1b00+128 <= size <= 0x5800 or size % 64:
                sys.exit('Invalid backdrop length or bank 5 overflow')
        if len(data) != size:
            sys.exit(f'{source}: expected {size} bytes, got {len(data)}')
        if name == 'ACTORS':
            # All enemy poses use the last 16 rows of the 24x24 canvas.
            rats = data[768:]
            rows = [i % 24 for i in range(48) if any(rats[i*24:i*24+24])]
            if not rows or min(rows) < 8:
                sys.exit('Rat compositor needs a transparent first tile row')
            constants.append('.const CW_RAT_TOP = 8')
            constants.append('.const CW_RAT_ROWS = 16')
        constants.append(f'.const CW_SUM_{suffix} = ${sum(data) & 0xffff:04x}')
        constants.append(f'.const CW_LEN_{suffix} = {size}')
        if name in ('L1MAP', 'L1LOW'):
            for i, (word,) in enumerate(struct.iter_unpack('<H', data)):
                bank, glyph = divmod(word - FCM_BASE, 1024)
                if not 0 <= bank < len(banks) or glyph >= banks[bank]:
                    row, col = divmod(i, MAP_COLS)
                    sys.exit(f'{source}: invalid FCM word ${word:04x} at ({col}, {row})')
        # Stage 2j. Preserve the decoded size and checksum for the DMA pass.
        # The KERNAL input loop uses a separate packed length per member.
        try:
            packed = lzpack.pack_checked(data)
        except ValueError as exc:
            sys.exit(f'{source}: {exc}')
        constants.append(f'.const CW_PACK_{suffix} = {len(packed)}')
        raw_sizes.append(size)
        members[name] = packed
    groups = BUNDLES if level == 1 else {'LEVEL2': BUNDLES['LEVEL1']}
    order = [member for group in groups.values() for member in group]
    if len(order) != len(members) or set(order) != set(members):
        sys.exit('Every WZ member must occur exactly once')
    entries = [(name, b''.join(members[key] for key in group), d81.SEQ)
               for name, group in groups.items()]
    packed_sizes = [len(payload) for _, payload, _ in entries]
    print(f'WZ SEQs: {sum(raw_sizes):,} -> {sum(packed_sizes):,} bytes, '
          f'{sum(map(blocks, raw_sizes))} -> {sum(map(blocks, packed_sizes))} blocks')
    return entries, constants


def stage2_files(gen):
    first, constants = level_files(gen, 1)
    second, extra = level_files(gen/'level2', 2)
    constants.extend(line.replace('CW_', 'L2_') for line in extra)
    (gen/'stage2.inc').write_text('\n'.join(constants)+'\n', encoding='ascii')
    return first+second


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
    if 0x2001 + len(data) - 2 > 0x5800:
        sys.exit('PRG must end before the level record at $5800')

    print(f'Program headroom before level data: {0x5800-(0x2001+len(data)-2):,} bytes')
    files = [(PRG_NAME, data, d81.PRG), *payloads]
    image = d81.build_disk(files, title=DISK_TITLE, disk_id='C1')
    for fname, payload, _ in files:
        if d81.read_file(image, fname) != payload:
            sys.exit(f'D81 verification failed: {fname}')
    disk.write_bytes(image)
    print(f'{prg.name}: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()[:16]}')
    # d81.build_disk reserves all of track 40 for the BAM and directory.
    used = sum(blocks(len(payload)) for _, payload, _ in files)
    print(f'{disk.name}: {used} data blocks used, {79*40 - used} free')
    print(f'{disk.name}: verified (' + ', '.join(f'{n} {len(p)}' for n, p, _ in files) + ' bytes)')


if __name__ == '__main__':
    main()
