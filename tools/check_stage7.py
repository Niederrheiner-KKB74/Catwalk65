"""Check Stage 7a against a clean build and the Stage 7 data files.

Run from the repository root after python3 tools/build.py.
Use --full to replay the 46 gameplay/rendering checks and the loader tests.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile

import d81
from lzpack import unpack
from verify_loader import disk_members

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT/'build'
RELEASE = ROOT/'releases/stage7a'
DISK = 'CATWALK65.D81'
PRG = 'CATWALK.PRG'
SHORT = 'CW65-7A.D81'
PACKAGE = 'CATWALK65-1.0-RC2.ZIP'


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_apples(image):
    """Allow only the upright warning and falling apple pages to change."""
    # The descriptor table is in the PRG. Use the actual linker addresses
    # for each build because the loader moved with the resident code.
    rc1 = (ROOT/'releases/stage7'/DISK).read_bytes()

    def members(disk, loader):
        return disk_members(disk, dict(loaderImage=loader, load_stage2=0x3000, ld_table=0x378f))

    old, new = members(rc1, 0x7192), members(image, 0x71b4)
    require(d81.read_file(rc1, 'LEVEL1') == d81.read_file(image, 'LEVEL1'), 'LEVEL1 changed')
    ranges = {
        'EXTRAS': [(0xb6, 0xb8), (0xe0, 0xe7), (0xea, 0xf1), (0xf4, 0xfb)],
        'TRICKS': [(0xb3, 0xbb), (0xbe, 0xc6), (0xc9, 0xd1)],
    }
    for name in old:
        if name not in ranges:
            require(old[name] == new[name], f'{name} changed outside the garden')
            continue
        before, after = unpack(old[name]), bytearray(unpack(new[name]))
        for start, end in ranges[name]:
            region = slice(256*start, 256*end)
            require(after[region] != before[region], f'{name} missing new apple art at {start:02X}')
            after[region] = before[region]
        require(before == after, f'Non-apple graphics changed in {name}')


def check_package():
    image = (BUILD/DISK).read_bytes()
    program = (BUILD/PRG).read_bytes()
    require(len(image) == 819200, 'Invalid D81 length')
    require('auditionKey' not in (BUILD/'main.sym').read_text(), 'Audio test build')
    check_apples(image)
    entries = [('CATWALK', program, d81.PRG)]
    for name in ('CORE', 'LEVEL1'):
        data = d81.read_file(image, name)
        require(data, f'Missing {name}')
        entries.append((name, data, d81.SEQ))
    require(image == d81.build_disk(entries, title='CATWALK65 1.0RC2', disk_id='R2'),
            'Disk contents, label or layout do not match the release profile')
    manifest = []
    for name, data in ((PRG, program), (DISK, image), (SHORT, image)):
        require(data == (RELEASE/name).read_bytes(), f'{name} differs from the build')
        manifest.append(f'{hashlib.sha256(data).hexdigest()}  {name}')
    with zipfile.ZipFile(RELEASE/PACKAGE) as bundle:
        names = [SHORT, 'Catwalk65-Spielanleitung.pdf', 'LIESMICH.TXT']
        require(sorted(bundle.namelist()) == sorted(names + ['SHA256SUMS']), 'Unexpected ZIP contents')
        require(bundle.read(SHORT) == image, 'Player ZIP has a different disk')
        require(bundle.read(names[1]).startswith(b'%PDF-'), 'Invalid player manual')
        require(SHORT in bundle.read(names[2]).decode('utf-8'), 'Missing launch instructions')
        sums = [f'{hashlib.sha256(bundle.read(name)).hexdigest()}  {name}' for name in names]
        require(bundle.read('SHA256SUMS').decode('ascii').splitlines() == sums, 'ZIP manifest mismatch')
    manifest.append(f'{hashlib.sha256((RELEASE/PACKAGE).read_bytes()).hexdigest()}  {PACKAGE}')
    require((RELEASE/'SHA256SUMS').read_text(encoding='ascii').splitlines() == manifest,
            'Invalid Stage 7a SHA256SUMS')
    print('Stage 7a PAL 1.0 RC2 matches the build and manifest. Only the apple graphics changed in the data files.', flush=True)


def run_tests():
    checks = """chapters camera climb collision dodge exit facades enemies floats
        hideouts trails hunters memory mobility fruit mousehole lives parallax pots
        pickups progression sneak naps storage sound_events street_play route
        trail_actions wall audio swing""".split()
    renders = """foe-clip cradle pots cellar home cards perches dodge loot props
        residents preview toffi guide ambience""".split()
    tests = [(f'verify_{case}.py',) for case in checks]
    tests.extend(('verify.py', '--quick', '--'+case) for case in renders)
    tests.append(('verify_loader.py',))
    for index, (script, *args) in enumerate(tests, 1):
        print(f'[{index}/{len(tests)}]', script, *args, flush=True)
        subprocess.run([sys.executable, str(ROOT/'tools'/script), *args],
                       cwd=BUILD, check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='also run all PAL regression tests')
    args = parser.parse_args()
    check_package()
    if args.full:
        run_tests()
