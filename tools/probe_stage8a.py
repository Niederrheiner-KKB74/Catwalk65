"""Exercise the actual Ami and Toffi poses in the normal build.

Run from the root after build.py. Stage 8c uses both banks in play,
so the original capacity probe can check the player disk directly.
"""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def check_frames(startup, labels, files):
    from verify_cw6 import MPU
    from verify_perf import Meter

    jobs = []

    class Trace(Meter):
        def __setitem__(self, address, value):
            super().__setitem__(address, value)
            if address == 0xd705:
                jobs.append((self[0xd701] << 8) | value)

    ram = Trace(startup, labels)
    cpu = MPU(memory=ram)
    ami = Path('gen/ami_frames.bin').read_bytes()
    guide = files['AMISNEAK'][44*1024+64:44*1024+64+21*884]+files['AMIWALL'][61*1024+64:]

    def put(key, value, width=1):
        p = labels[key]
        ram[p:p+width] = value.to_bytes(width, 'little')

    def call(label):
        cpu.pc = labels[label]
        cpu.stPushWord(0xffe)
        jobs.clear()
        for _ in range(60000):
            cpu.step()
            if cpu.pc == 0xfff:
                return
        raise AssertionError((label, hex(cpu.pc)))

    def check_dma(name, source, target, size):
        p = labels[name]
        assert ram[p:p+7] == [10, 128, 131, 129, 0, 0, 0]
        assert ram.word(p+7) == size
        assert int.from_bytes(ram[p+9:p+12], 'little') == source & 0xfffff
        assert int.from_bytes(ram[p+12:p+15], 'little') == target

    # Initialise the lookup tables just as the real boot sequence does.
    call('saveStreet')
    # Start with a visible, unhurt cat. Phase 3 uses the injected fromPose.
    for name in ('hurt', 'homeMode', 'wallCache'):
        put(name, 0)
    for name in ('coarseX', 'viewY', 'viewDX'):
        put(name, 0, 1 if name == 'viewDX' else 2)
    put('phase', 3)
    put('worldX', 96, 2)
    for y in range(8):
        put('viewFeet', 104+y, 2)
        for i in (*range(84, 189), 132, 176, 175, 188):
            put('fromPose', i)
            source = 0x8310000+(i-84)*1024
            if 132 <= i < 176:
                source = 0x8320000+(i-132)*1024
            elif i >= 176:
                source = 0x831c000+(i-176)*1024
            call('drawAmi')
            assert jobs == [labels['wallJob']] and ram[labels['wallCache']] == i
            check_dma('wallJob', source, 0x59c00, 1088)
            out = bytes(ram[0x59c00:0x5a040])
            assert all(out[n*256:n*256+64] == bytes(64) for n in range(5))
            pixels = b''.join(out[c*256+64+r*8:c*256+72+r*8]
                              for r in range(24) for c in range(4))
            assert pixels == ami[i*768:(i+1)*768]
            for row in range(4):
                addr = 0x8500+192*(10+row)+2*89
                assert ram[addr+1] == (y << 5) | 0x10
                for c in range(4):
                    assert ram.word(addr+2+2*c) == (0x59c00 >> 6)+1+4*c+row
            call('drawAmi')
            assert not jobs, 'Redundant transfer for a repeated pose'
    print('Ami: 872 transfers, guards, FCM rows and 872 cache hits OK')

    # Use a blank tile as background so every nonzero pixel must be Toffi.
    put('coarseY', 0, 2)
    put('paddedX', 0, 2)
    ram[0x40000:0x40040] = bytes(64)
    for dy in range(0, 8, 2):
        put('guideFeet', 90+dy, 2)
        for dx in range(0, 8, 2):
            for i in (*range(24), 1, 23):
                ram[0x8500:0x9ac0] = [0, 16]*(29*96)
                put('guidePose', i)
                cpu.a, cpu.y = 96+dx, 0
                call('guideProject')
                src = 0x832b040+884*i if i < 21 else 0x831f440+884*(i-21)
                assert jobs == [labels['tileJob']]*20 + [
                    labels[k] for k in ('guideJob', 'guideHead', 'guideTail')]
                check_dma('guideJob', src, 0x7900, 884)
                pose = guide[i*884:(i+1)*884]
                assert bytes(ram[0x7900:0x7c74]) == pose
                data = bytes(ram[0x5a480:0x5a800]+ram[0x1f640:0x1f7c0])
                canvas = bytearray(40*32)
                for y in range(26):
                    pos = (y+dy)*40+dx
                    canvas[pos:pos+34] = pose[y*34:y*34+34]
                actual = bytes(data[(y//8*5+x//8)*64+(y%8)*8+x%8]
                               for y in range(32) for x in range(40))
                assert actual == canvas, (i, dx, dy)
    print('Toffi: 416 transfers, all 20 glyphs at each alignment OK')


def probe():
    from verify_loader import assets, boot, symbols

    os.chdir(ROOT/'build')
    files = assets()
    labels = symbols()
    startup = boot(files, labels)
    print(f'Cold loader OK. {startup.chrin} bytes read')
    check_frames(startup, labels, files)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    probe()
