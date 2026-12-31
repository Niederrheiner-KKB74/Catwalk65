"""Verify the Stage 8e disk, chapter results and complete homecoming."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct
import subprocess
import sys

import d81
from check_stage7 import run_tests
from check_stage8c import check_awards
from lzpack import unpack
from verify_loader import CORE, disk_members, symbols

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT/'releases/stage8e'
DISK = 'CATWALK65.D81'


def check_package():
    image = Path(DISK).read_bytes()
    program = Path('CATWALK.PRG').read_bytes()
    files = [('CATWALK', program, d81.PRG)]
    files.extend((name, d81.read_file(image, name), d81.SEQ) for name in ('CORE', 'LEVEL1'))
    assert image == d81.build_disk(files, title='CATWALK65 8E', disk_id='8E')
    labels = symbols()
    assert 'auditionKey' not in labels
    manifest = []
    for name, data in (('CATWALK.PRG', program), (DISK, image), ('CW65-8E.D81', image)):
        assert data == (RELEASE/name).read_bytes(), name
        manifest.append(f'{sha256(data).hexdigest()}  {name}')
    assert (RELEASE/'SHA256SUMS').read_text(encoding='ascii').splitlines() == manifest

    # Check every compressed stream against the actual 8d disk. Only
    # ALBUM is new. The v7 header, street geometry and music stay identical.
    old = (ROOT/'releases/stage8d'/DISK).read_bytes()
    assert sha256(old).hexdigest() == 'ba011839ae8eb32cae881546bc82a53df6a8f57e7154023209ebe62e6e8a025e'
    assert d81.read_file(old, 'LEVEL1') == files[-1][1]
    chunks = disk_members(image, labels)
    assert len(chunks) == 47 and len(CORE) == 42
    assert b''.join(chunks[name] for name in CORE if name != 'ALBUM') == d81.read_file(old, 'CORE')
    data = unpack(chunks['ALBUM'])
    code = Path('results.bin').read_bytes()
    assert labels['albumScore'] == 0xb700 and labels['albumEnd'] == 0xb700+len(code)
    assert 0 < len(code) <= 0x700 and data[:0x700] == code.ljust(0x700,b'\0')
    assert data == Path('gen/album.bin').read_bytes()
    tiles = data[0x2500:]
    assert len(tiles)%64 == 0 and 0 < min(tiles) <= max(tiles) < 48
    own = set(range(0x1000,0x1000+len(tiles)//64))
    maps = struct.unpack_from('<3840H', data, 0x700)
    words = struct.unpack_from('<336H', code, labels['albumText']-0xb700)
    assert set(maps) | set(words) | set(range(0x1000,0x1030)) == own
    print('Stage 8e manifest, overlay, maps, text and all 46 earlier streams OK', flush=True)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='also run score, regression and loader tests')
    args = parser.parse_args()
    os.chdir(ROOT/'build')
    check_package()
    for test in ('verify_results.py','verify_perfect.py','verify_living.py','verify_hello.py','verify_wash.py'):
        subprocess.run([sys.executable, str(ROOT/'tools'/test)], check=True)
    if args.full:
        check_awards()
        run_tests()
