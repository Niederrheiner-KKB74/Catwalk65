"""Check current buffers and preserve the 4d9 to 4d10 archive comparison. Run in build/."""
from pathlib import Path
import struct

from py65.devices.mpu6502 import MPU
import d81
from lzpack import unpack
from verify_loader import HEADER, LEVEL, assets, symbols


def check_directory(files, labels):
    """Exercise carry on both sides of the directory page break."""
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    ram[0x7000:labels['loaderEnd']] = prg[labels['loaderImage']-0x2001:]
    ram[0x6700:0x6e00] = files['L1COL']
    for i in (0, 255, 256, 383):
        pos = labels['collisionIndex']+i
        original = ram[pos]
        for tag in (43, 44, 255):
            ram[pos] = tag
            cpu.pc = labels['checkCollisionStrips']
            cpu.stPushWord(0xffe)
            for _ in range(2500):
                cpu.step()
                if cpu.pc == 0xfff:
                    break
            assert cpu.pc == 0xfff and bool(cpu.p & cpu.CARRY) == (tag >= 44), (i, tag)
        ram[pos] = original


def verify():
    ref = Path(__file__).resolve().parents[1]/'releases/stage4d9/CATWALK65.D81'
    old = ref.read_bytes()
    archived = (ref.parents[1]/'stage4d10/CATWALK65.D81').read_bytes()
    files, labels = assets(), symbols()
    assert d81.read_file(old, 'CORE') == d81.read_file(archived, 'CORE')
    a, b = [d81.read_file(disk, 'LEVEL1') for disk in (old, archived)]
    # Only the version, collision entry and header checksum changed in 4d10.
    assert (a[4], b[4]) == (3, 4)
    slot = 16+7*LEVEL.index('L1COL')
    assert a[:4]+a[5:slot]+a[slot+7:HEADER-2] == b[:4]+b[5:slot]+b[slot+7:HEADER-2]
    packed = {}
    pos = HEADER
    for i, name in enumerate(LEVEL):
        size, = struct.unpack_from('<H', b, 16+7*i+5)
        packed[name] = b[pos:pos+size]
        pos += size
    assert pos == len(b)
    pos = HEADER
    for i, name in enumerate(LEVEL):
        size, = struct.unpack_from('<H', a, 16+7*i+5)
        stream = a[pos:pos+size]
        pos += size
        if name == 'L1COL':
            legacy = unpack(stream)
            assert len(legacy) == 5424
            rows = [(page-0x85)*256 for page in legacy[-48:]]
            compact = unpack(packed[name])
            assert len(compact) == 42*32+384
            assert b''.join(legacy[j:j+256] for j in rows) == b''.join(
                compact[32*i:32*i+32] for i in compact[-384:])
        else:
            assert stream == packed[name], name
    assert pos == len(a)
    print('Archived 4d10 art, gameplay records and terrain match 4d9')
    check_directory(files, labels)
    assert files['HEADER'][4] == 6
    assert labels['collisionIndex'] == 0x6700+44*32
    assert labels['levelHeader'] == 0x6700+len(files['L1COL']) == 0x6e00
    assert labels['levelHeader']+HEADER <= 0x7000
    assert labels['patrolData'] == 0x8500+29*192 == 0x9ac0
    assert labels['patrolData']+320 == 0x9c00
    assert 0x40000+288*64 < 0x54800
    assert len(files['LOOT']) == 164*64 + 288*64 + 24*80 + 3*144*64 < 65536
    print('4d15 directory bounds, header, patrols and cellar layout OK')
    assert labels['prgEnd'] == 0x2001 + len(files['CATWALK']) - 2
    length = labels['prgEnd'] - labels['loaderImage']
    assert 0 < length == labels['loaderEnd'] - 0x7000 <= 0x900
    assert labels['prgEnd'] <= 0x7000 and 0x8300800+length <= 0x8302000
    free = 0x6700 - labels['loaderImage']
    assert free >= 0
    print(f'Contiguous program space {free} bytes')


if __name__ == '__main__':
    verify()
