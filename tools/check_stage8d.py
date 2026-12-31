"""Verify the Stage 8d test disk and its animated scenery after build.py."""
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
RELEASE = ROOT/'releases/stage8d'
DISK = 'CATWALK65.D81'
NEW = ('MOTES', 'BREEZE', 'LIGHTS', 'POLLEN')


def check_package():
    image = Path(DISK).read_bytes()
    program = Path('CATWALK.PRG').read_bytes()
    files = [('CATWALK', program, d81.PRG)]
    files.extend((name, d81.read_file(image, name), d81.SEQ) for name in ('CORE', 'LEVEL1'))
    assert image == d81.build_disk(files, title='CATWALK65 8D', disk_id='8D')
    labels = symbols()
    assert 'auditionKey' not in labels
    manifest = []
    for name, data in (('CATWALK.PRG', program), (DISK, image), ('CW65-8D.D81', image)):
        assert data == (RELEASE/name).read_bytes(), name
        manifest.append(f'{sha256(data).hexdigest()}  {name}')
    assert (RELEASE/'SHA256SUMS').read_text(encoding='ascii').splitlines() == manifest

    # Compare the approved disk's own 37 CORE sizes and five LEVEL1 streams.
    old = (ROOT/'releases/stage8c'/DISK).read_bytes()
    assert sha256(old).hexdigest() == '97b12a1ab315996402564687b5270951b925ec1c0324252b603080da182eedef'
    assert d81.read_file(old, 'LEVEL1') == files[-1][1]
    prg = d81.read_file(old, 'CATWALK')[2:]
    core = d81.read_file(old, 'CORE')
    members = disk_members(image, labels)
    assert len(members) == 46 and all(k in CORE for k in NEW)
    table = 0x7283-0x2001 + (0x378f-0x3000)
    old_core = [k for k in CORE if k not in NEW]
    assert len(old_core) == 37
    pos = 0
    for i, key in enumerate(old_core):
        size, crc, packed = struct.unpack_from('<HHH', prg, table+6*i)
        block = core[pos:pos+packed]
        pos += packed
        if key == 'DENS':
            a, b = unpack(block), unpack(members[key])
            assert len(a) == size and sum(a) % 65536 == crc
            assert a[:0xf200] == b[:0xf200] and a[0xf610:] == b[0xf610:]
            check_tables(labels, a[0xf200:], b[0xf200:], prg)
        else:
            assert block == members[key], key
    assert pos == len(core)
    print('Stage 8d matches the manifest. Four new banks, only the DENS directory changed in 42 old members.', flush=True)


def check_tables(labels, old, new, prg):
    """Check repacked records even for the old, unreachable eastern pots."""
    visible = [i for i in range(118) if old[i+118] < 2]
    assert len(visible) == 58
    for column in range(7):
        assert bytes(old[column*118+i] for i in visible) == new[column*90:column*90+58]
    assert old[0x33a:0x404] == new[0x278:0x342]
    assert old[0x24e:0x24e+24] == new[0x3ec:0x3ec+24]
    for key, source, length in (('guideLift', 0x55cc, 29), ('guideLong', 0x55e9, 29),
                                ('guideSrcLo', 0x58b8, 24), ('guideSrcHi', 0x58d0, 24),
                                ('rowStartLo', 0x3ec3, 32), ('rowStartHi', 0x3ee3, 32)):
        offset = labels[key]-0x8000
        assert new[offset:offset+length] == prg[source-0x2001:][:length], key


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='also run score, regression and loader tests')
    args = parser.parse_args()
    os.chdir(ROOT/'build')
    check_package()
    for test in ('verify_living.py', 'verify_hello.py', 'verify_wash.py'):
        subprocess.run([sys.executable, str(ROOT/'tools'/test)], check=True)
    if args.full:
        check_awards()
        run_tests()
