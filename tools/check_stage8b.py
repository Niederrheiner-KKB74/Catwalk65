"""Verify the Stage 8b disk and play through the grooming cycle after build.py."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys

from check_stage7 import run_tests
import d81
from lzpack import unpack
from verify_loader import disk_members, symbols

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT/'releases/stage8b'
DISK = 'CATWALK65.D81'


def check_package():
    image = Path(DISK).read_bytes()
    program = Path('CATWALK.PRG').read_bytes()
    entries = [('CATWALK', program, d81.PRG)]
    entries.extend((name, d81.read_file(image, name), d81.SEQ) for name in ('CORE', 'LEVEL1'))
    assert image == d81.build_disk(entries, title='CATWALK65 8B', disk_id='8B')
    labels = symbols()
    assert 'auditionKey' not in labels
    manifest = []
    for name, data in (('CATWALK.PRG', program), (DISK, image), ('CW65-8B.D81', image)):
        assert data == (RELEASE/name).read_bytes(), name
        manifest.append(f'{sha256(data).hexdigest()}  {name}')
    assert (RELEASE/'SHA256SUMS').read_text(encoding='ascii').splitlines() == manifest

    # Use the approved disk's own loader location to read its original table.
    reference = (ROOT/'releases/stage8a'/DISK).read_bytes()
    assert d81.read_file(image, 'LEVEL1') == d81.read_file(reference, 'LEVEL1')
    old = disk_members(reference, dict(loaderImage=0x71b4, load_stage2=0x3000, ld_table=0x378f))
    new = disk_members(image, labels)
    assert len(new) == 42 and old.keys() == new.keys()
    assert [name for name in old if old[name] != new[name]] == ['AMIWALL']
    before, after = unpack(old['AMIWALL']), unpack(new['AMIWALL'])
    assert len(after) == len(before)+12*1024 == 60*1024+64
    assert after.startswith(before) and after[-64:] == bytes(64)
    assert after == Path('gen/ami_wall.bin').read_bytes()
    print('Stage 8b disk, PRG and manifest OK. Only AMIWALL grew. All 42 members checked.', flush=True)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='also run all PAL regression and loader tests')
    args = parser.parse_args()
    os.chdir(ROOT/'build')
    check_package()
    subprocess.run([sys.executable, str(ROOT/'tools/verify_wash.py')], check=True)
    if args.full:
        run_tests()
