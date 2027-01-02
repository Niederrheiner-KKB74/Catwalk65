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
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import d81            # noqa: E402
import lzpack         # noqa: E402
import level_format as lv  # noqa: E402

KICKASS_NAME = 'KickAss65CE02-5.25.jar'
KICKASS_SHA256 = '5d8544280dae2d018c79151d8c7b877eca1fb994096e54ca380b26d0cd79f847'
PRG_NAME = 'CATWALK'
DISK_NAME = 'CATWALK65.D81'
DISK_TITLE = 'CATWALK65 1.1RC1'
RESULT_BYTES = 0x700
# Only the CORE member descriptors and fixed CWLV v7 layout belong in
# the executable. Every variable level length and checksum is on disk.
CORE_FILES = (
    ('ACTORS', 'actors.bin', 'ACTORS', 768 + 2 * 576),
    ('AMIRRB', 'ami_rrb.bin', 'RRB', None),
    ('AMIWALL', 'ami_wall.bin', 'WALL', 61*1024+64+3*884),
    ('AMISNEAK', 'ami_sneak.bin', 'SNEAK', 44*1024+64+21*34*26+(96+128)*5+4+108*5),
    ('FOES', 'foes.bin', 'FOES', None),
    *((name, source, name, None) for name, source in lv.SHARED_ART.items()),
    ('L1BACK', 'backdrop.bin', 'BACK', None),
    *((name, name.lower()+'.bin', name, None) for name in lv.JOURNEY),
)


def blocks(size):
    """Each D81 file uses whole sectors with two chain bytes per sector."""
    return (size + 253) // 254


def stage2_files(gen, assemble):
    sys.path.insert(0, str(ROOT / 'assets/source'))
    import album
    import records

    lv.join_street(gen)
    album.build(gen)
    records.build(gen)
    # Share the unused ends of the four living scenery banks. The
    # directory, list offsets and every existing frame stay in place.
    pages = (gen/'records8f.bin').read_bytes()
    atlas = pages[3840:]
    if not 0x6c00 < len(atlas) <= 0xa400 or len(atlas) % 64:
        sys.exit('Records atlas does not fit the three reserved tails')
    # BREEZE ends with main book maps at C100, title code at D000,
    # race map at D300, then 128 padding bytes and time display at DB00.
    parts = {'MOTES': (0xc600, atlas[:0x3800]),
             'BREEZE': (0xb200, bytes(0xf00)+pages[:3840]+bytes(0x300)
                        +(gen/'race_map.bin').read_bytes()+bytes(0x480)),
             'LIGHTS': (0xca00, atlas[0x3800:0x6c00]),
             'POLLEN': (0xc600, atlas[0x6c00:])}
    for key, (offset, extra) in parts.items():
        path = gen/(key.lower()+'.bin')
        prefix = path.read_bytes()
        if len(prefix) != offset:
            sys.exit(f'{key}: scenery crossed the records boundary')
        path.write_bytes(prefix+extra)
    artwork = (gen / 'album.bin').read_bytes()
    atlas_bytes = len(artwork) - RESULT_BYTES - 4*1920
    if artwork[:RESULT_BYTES] != bytes(RESULT_BYTES) or atlas_bytes <= 0 or atlas_bytes % 64:
        sys.exit('ALBUM must reserve the first 1792 bytes before the maps and glyphs')
    raw_sizes = []
    constants = [f'.const CW_ROOMS = {lv.ROOMS}', f'.const CW_ROWS = {lv.MAP_ROWS}',
                 f'.const CW_COLS = {lv.MAP_COLS}', f'.const CW_LEN_MAP = {lv.BAND_BYTES}',
                 f'.const CW_LEN_LOW = {lv.BAND_BYTES}', f'.const CW_LEN_COL = {lv.COLLISION_BYTES}',
                 f'.const CW_LEN_LOOT = {lv.LOOT_BYTES}']
    # The greeting uses the last WALL slot and three additional guide poses.
    ami_count, guide_count = 13, 3
    core = {}
    descriptors = {}

    def pack_member(name, suffix, data):
        try:
            packed = lzpack.pack_checked(data)
        except ValueError as exc:
            sys.exit(f'{name}: {exc}')
        core[name] = packed
        descriptors[name] = (f'.const CW_SUM_{suffix} = ${sum(data) & 0xffff:04x}\n'
                             f'.const CW_LEN_{suffix} = {len(data)}\n'
                             f'.const CW_PACK_{suffix} = {len(packed)}')

    for name, source, suffix, size in CORE_FILES:
        data = (gen / source).read_bytes()
        if name == 'AMIRRB':
            columns = (gen / 'ami_columns.bin').read_bytes()
            strips, tail = divmod(len(data), 256)
            if (len(columns) != 4*84 or set(columns) != set(range(strips))
                    or len(data) > 0xd800 or tail != 64):
                sys.exit('Invalid Ami column directory or bank overflow')
            size = strips*256 + 64
        if size is not None and len(data) != size:
            sys.exit(f'{source}: expected {size} bytes, got {len(data)}')
        if name == 'ACTORS':
            # All enemy poses use the last 16 rows of the 24x24 canvas.
            rats = data[768:]
            rows = [i % 24 for i in range(48) if any(rats[i*24:i*24+24])]
            if not rows or min(rows) < 8:
                sys.exit('Rat compositor needs a transparent first tile row')
            constants.append('.const CW_RAT_TOP = 8')
            constants.append('.const CW_RAT_ROWS = 16')
        pack_member(name, suffix, data)
        raw_sizes.append(len(data))
    constants.extend((f'.const CW_EXTRA_AMI = {ami_count}',
                      f'.const CW_EXTRA_GUIDE = {guide_count}'))
    if tuple(core) != lv.CORE_MEMBERS:
        sys.exit('Invalid CORE member order')
    library = lv.Library(gen)
    (gen/'library.asm').write_text(library.assembly(), encoding='ascii')
    print(f'{len(library.profiles)} shared patrol profiles, library ID {library.signature.hex()}')

    # Resolve resident addresses before compressing the overlays.
    def assemble_game():
        (gen / 'stage2.inc').write_text('\n'.join([*constants, *descriptors.values()]) + '\n', encoding='ascii')
        return assemble()

    code = assemble_game()
    breeze = gen/'breeze.bin'
    original = breeze.read_bytes()
    payload = b''.join(blob.ljust(size, b'\0') for blob, size in zip(code[1:4], (0x500, 0x300, 0x700)))
    assert len(payload) == 0xf00
    breeze.write_bytes(original[:0xb200]+payload+original[0xc100:0xd000]
                       +code[4].ljust(0x300, b'\0')+original[0xd300:0xdb00]
                       +code[5].ljust(0x400, b'\0'))
    pack_member('BREEZE', 'BREEZE', breeze.read_bytes())
    data = code[0].ljust(RESULT_BYTES, b'\0') + artwork[RESULT_BYTES:]
    (gen / 'album.bin').write_bytes(data)
    pack_member('ALBUM', 'ALBUM', data)
    if assemble_game() != code:
        sys.exit('Unstable overlay across assembly passes')
    entries = [('CORE', b''.join(core.values()), d81.SEQ)]
    for level_id in lv.LEVEL_IDS:
        folder = gen if level_id == 1 else gen / f'level{level_id}'
        raw = {name: (folder / source).read_bytes() for name, source in lv.LEVEL_SOURCES.items()}
        records = (folder / 'street_records.bin').read_bytes()
        try:
            payload = lv.encode_level(level_id, raw, records, library)
        except ValueError as exc:
            sys.exit(f'LEVEL{level_id}: {exc}')
        entries.append((f'LEVEL{level_id}', payload, d81.SEQ))
        raw_sizes.extend(map(len, raw.values()))
    packed_sizes = [len(payload) for _, payload, _ in entries]
    print(f'Raw WZ inputs {sum(raw_sizes):,} bytes, SEQs including headers '
          f'{sum(packed_sizes):,} bytes ({sum(map(blocks, packed_sizes))} blocks)')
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
    pose_probe = 'POSE_PROBE' in a.define
    if pose_probe and set(a.define) != {'POSE_PROBE'}:
        sys.exit('Build the pose probe separately')
    defines = [x for d in a.define for x in ('-define', d)]
    overlays = {'results.bin': RESULT_BYTES, 'recordio.bin': 0x400,
                'progress.bin': 0x300, 'book.bin': 0x700,
                'title.bin': 0x2a0, 'times.bin': 0x400}
    log = out / 'assembly.txt'
    candidate = out / f'{PRG_NAME}.pass.prg'

    def assemble():
        candidate.unlink(missing_ok=True)
        for name in overlays:
            (out/name).unlink(missing_ok=True)
        run = subprocess.run(['java', '-jar', str(jar), str(ROOT / 'src/main.asm'), '-o', str(candidate),
                              '-symbolfile', '-odir', str(out), '-showmem'] + defines,
                             cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log.write_text(run.stdout)
        if run.returncode or 'Error' in run.stdout or not candidate.is_file() or not all((out/name).is_file() for name in overlays):
            print(run.stdout)
            sys.exit('assembly failed')
        blobs = [(out/name).read_bytes() for name in overlays]
        for blob, (name, size) in zip(blobs, overlays.items()):
            if not 1 <= len(blob) <= size:
                sys.exit(f'{name} must occupy 1..{size} bytes, got {len(blob)}')
        return blobs

    # Never leave a first-pass PRG that describes an all-zero overlay.
    try:
        payloads = stage2_files(ROOT / 'build/gen', assemble)
        data = candidate.read_bytes()
    finally:
        candidate.unlink(missing_ok=True)
    for line in log.read_text().splitlines():
        if line.startswith('  $') or 'Memory' in line:
            print(line)
    if data[:2] != b'\x01\x20':
        sys.exit('PRG must load at $2001')
    symbols = dict((k, int(v, 16)) for k, v in re.findall(
        r'\.label (\w+)=\$([0-9a-fA-F]+)', (out/'main.sym').read_text()))
    end = 0x2001 + len(data) - 2
    resident = symbols['loaderImage']
    if not (resident <= 0x7300 and resident < end == symbols['prgEnd'] <= 0x7d00
            and end-resident == symbols['loaderEnd']-0x3000 <= 0xa00):
        sys.exit('Invalid packed loader or resident program size')
    print(f'Program headroom before collision data: {0x7300-resident:,} bytes')
    print(f'Cold loader in gameplay code: {end-resident:,} bytes, {0xa00-(end-resident):,} free')
    print(f'Effective program headroom with loader: {min(0x7300-resident, 0x7d00-end):,} bytes')
    files = [(PRG_NAME, data, d81.PRG), *payloads]
    auditions = 'AUDIO_TEST_KEYS' in a.define
    if ('auditionKey' in symbols) != auditions:
        sys.exit('Assembly did not match the selected keyboard profile')
    title, disk_id = DISK_TITLE, '8H'
    if auditions:
        title, disk_id = 'CW65 AUDIO TEST', 'AT'
    elif pose_probe:
        title, disk_id = 'CW65 POSE PROBE', 'P8'
    image = d81.build_disk(files, title=title, disk_id=disk_id)
    for fname, payload, _ in files:
        if d81.read_file(image, fname) != payload:
            sys.exit(f'D81 verification failed: {fname}')
    prg.write_bytes(data)
    disk.write_bytes(image)
    print(f'{prg.name}: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()[:16]}')
    # d81.build_disk reserves all of track 40 for the BAM and directory.
    used = sum(blocks(len(payload)) for _, payload, _ in files)
    print(f'{disk.name}: {used} data blocks used, {79*40 - used} free')
    print(f'{disk.name}: verified (' + ', '.join(f'{n} {len(p)}' for n, p, _ in files) + ' bytes)')


if __name__ == '__main__':
    main()
