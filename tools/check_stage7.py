"""Check the Stage 7 PAL release candidate against a clean build and Stage 6h.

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

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT/'build'
RELEASE = ROOT/'releases/stage7'
DISK = 'CATWALK65.D81'
PRG = 'CATWALK.PRG'
SHORT = 'CW65-7.D81'
PACKAGE = 'CATWALK65-1.0-RC1.ZIP'


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_package():
    image = (BUILD/DISK).read_bytes()
    program = (BUILD/PRG).read_bytes()
    require(len(image) == 819200, 'Invalid D81 length')
    require('auditionKey' not in (BUILD/'main.sym').read_text(), 'Audio test build')
    baseline = (ROOT/'releases/stage6h'/DISK).read_bytes()
    entries = [('CATWALK', program, d81.PRG)]
    for name in ('CORE', 'LEVEL1'):
        data = d81.read_file(baseline, name)
        require(data and data == d81.read_file(image, name), f'{name} differs from Stage 6h')
        entries.append((name, data, d81.SEQ))
    require(image == d81.build_disk(entries, title='CATWALK65 1.0RC1', disk_id='R1'),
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
            'Invalid Stage 7 SHA256SUMS')
    print('Stage 7 PAL 1.0 RC1 matches the build, manifest and approved 6h data.', flush=True)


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
