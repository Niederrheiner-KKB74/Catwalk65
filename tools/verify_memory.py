"""Compare Stage 4d10 with the archived 4d9 disk. Run in build/."""
from pathlib import Path
import struct

from py65.devices.mpu6502 import MPU
import d81
from lzpack import unpack
from verify_loader import HEADER, LEVEL, assets, disk_members, expand_collision, symbols


def check_directory(files, labels):
    """Exercise carry on both sides of the directory page break."""
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    ram[0x6700:0x6dc0] = files['L1COL']
    for i in (0, 255, 256, 383):
        pos = labels['collisionIndex']+i
        original = ram[pos]
        for tag in (41, 42, 255):
            ram[pos] = tag
            cpu.pc = labels['checkCollisionStrips']
            cpu.stPushWord(0xffe)
            for _ in range(2500):
                cpu.step()
                if cpu.pc == 0xfff:
                    break
            assert cpu.pc == 0xfff and bool(cpu.p & cpu.CARRY) == (tag >= 42), (i, tag)
        ram[pos] = original


def verify():
    ref = Path(__file__).resolve().parents[1]/'releases/stage4d9/CATWALK65.D81'
    old, new = ref.read_bytes(), Path('CATWALK65.D81').read_bytes()
    files, labels = assets(), symbols()
    assert d81.read_file(old, 'CORE') == d81.read_file(new, 'CORE')
    a, b = d81.read_file(old, 'LEVEL1'), files['HEADER']
    # Only the version, collision entry and header checksum may change.
    assert (a[4], b[4]) == (3, 4)
    slot = 16+7*LEVEL.index('L1COL')
    assert a[:4]+a[5:slot]+a[slot+7:HEADER-2] == b[:4]+b[5:slot]+b[slot+7:HEADER-2]
    packed = disk_members(new, labels)
    pos = HEADER
    for i, name in enumerate(LEVEL):
        size, = struct.unpack_from('<H', a, 16+7*i+5)
        stream = a[pos:pos+size]
        pos += size
        if name == 'L1COL':
            legacy = unpack(stream)
            assert len(legacy) == 5424
            rows = [(page-0x85)*256 for page in legacy[-48:]]
            assert b''.join(legacy[j:j+256] for j in rows) == expand_collision(files[name])
        else:
            assert stream == packed[name], name
    assert pos == len(a)
    check_directory(files, labels)
    print('CORE, other seven level streams, records and expanded terrain match 4d9')
    print('Directory bounds OK at indices 0, 255, 256 and 383')
    before = 0x5a00 - (0x2001+len(d81.read_file(old, 'CATWALK'))-2)
    after = 0x6700 - (0x2001+len(files['CATWALK'])-2)
    assert after > before
    print(f'Contiguous program space {before} -> {after} bytes, gain {after-before}')


if __name__ == '__main__':
    verify()
