"""Verify the Stage 8c disk and both cats’ interactions after build.py."""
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
RELEASE = ROOT/'releases/stage8c'
DISK = 'CATWALK65.D81'


def check_package():
    image = Path(DISK).read_bytes()
    program = Path('CATWALK.PRG').read_bytes()
    entries = [('CATWALK', program, d81.PRG)]
    entries.extend((name, d81.read_file(image, name), d81.SEQ) for name in ('CORE', 'LEVEL1'))
    assert image == d81.build_disk(entries, title='CATWALK65 8C', disk_id='8C')
    labels = symbols()
    assert 'auditionKey' not in labels
    manifest = []
    for name, data in (('CATWALK.PRG', program), (DISK, image), ('CW65-8C.D81', image)):
        assert data == (RELEASE/name).read_bytes(), name
        manifest.append(f'{sha256(data).hexdigest()}  {name}')
    assert (RELEASE/'SHA256SUMS').read_text(encoding='ascii').splitlines() == manifest

    # Use the approved disk's own loader location to read its original table.
    reference = (ROOT/'releases/stage8b'/DISK).read_bytes()
    assert d81.read_file(image, 'LEVEL1') == d81.read_file(reference, 'LEVEL1')
    old = disk_members(reference, dict(loaderImage=0x7253, load_stage2=0x3000, ld_table=0x378f))
    new = disk_members(image, labels)
    assert len(new) == 42 and old.keys() == new.keys()
    assert [name for name in old if old[name] != new[name]] == ['AMIWALL', 'AMISNEAK']
    for name, file, growth in (('AMIWALL', 'ami_wall.bin', 1024+3*884),
                               ('AMISNEAK', 'ami_sneak.bin', 4+108*5)):
        before, after = unpack(old[name]), unpack(new[name])
        assert len(after) == len(before)+growth <= 65535
        assert after.startswith(before) and after == (Path('gen')/file).read_bytes()
    print('Stage 8c matches the build. All 42 members checked, two extended.', flush=True)


def check_awards():
    """Exhaustively check the shared addition, carry and score saturation."""
    from py65.devices.mpu6502 import MPU
    labels = symbols()
    cpu = MPU()
    code = Path('CATWALK.PRG').read_bytes()[2:]
    cpu.memory[0x2001:0x2001+len(code)] = code
    points = labels['points']
    for name, value in (('Pot', 10), ('Foe', 50), ('Fish', 100),
                        ('Coil', 200), ('Gold', 250), ('Biscuit', 300)):
        for score in range(65536):
            cpu.memory[points:points+2] = score & 255, score >> 8
            cpu.a, cpu.x, cpu.y = score & 255, 17, 29
            cpu.pc = labels['award'+name]
            cpu.stPushWord(0xffe)
            for _ in range(24):
                cpu.step()
                if cpu.pc == 0xfff:
                    break
            assert cpu.pc == 0xfff and cpu.sp == 255
            assert (cpu.a, cpu.x, cpu.y) == (score & 255, 17, 29)
            assert bool(cpu.p & cpu.CARRY) == (score+value > 65535)
            assert cpu.WordAt(points) == min(65535, score+value)
    print('All 393,216 award combinations OK', flush=True)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='also run all PAL regression and loader tests')
    args = parser.parse_args()
    os.chdir(ROOT/'build')
    check_package()
    for test in ('verify_hello.py', 'verify_wash.py'):
        subprocess.run([sys.executable, str(ROOT/'tools'/test)], check=True)
    if args.full:
        check_awards()
        run_tests()
