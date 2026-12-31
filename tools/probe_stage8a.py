"""Pack and exercise 12 additional Ami poses and 4 Toffi poses in a temporary build.

Run from the root after the regular build. This test borrows existing art.
The game does not select the new IDs during normal play.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
AMI = (*range(6), *range(23, 29))
GUIDE = 4


def extend_wall(gen, wall):
    """Called only by the POSE_PROBE build, after normal asset generation."""
    sys.path.insert(0, str(ROOT/'assets/source'))
    from ami_wall import encode

    raw = (gen/'ami_frames.bin').read_bytes()
    extra = encode([raw[768*i:768*(i+1)] for i in AMI])
    start = 44*1024+64
    guide = (gen/'ami_sneak.bin').read_bytes()[start:start+GUIDE*884]
    if wall[-64:] != bytes(64) or extra[:64] != bytes(64) or len(guide) != 4*884:
        raise ValueError('Missing shared guard or guide data')
    return wall[:-64]+extra+guide, len(AMI), GUIDE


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
    guide = files['AMISNEAK'][44*1024+64:]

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

    # Start with a visible, unhurt cat. Phase 3 uses the injected fromPose.
    for name in ('hurt', 'homeMode', 'wallCache'):
        put(name, 0)
    for name in ('coarseX', 'viewY', 'viewDX'):
        put(name, 0, 1 if name == 'viewDX' else 2)
    put('phase', 3)
    put('worldX', 96, 2)
    for y in range(8):
        put('viewFeet', 104+y, 2)
        for i in (*range(84, 188), 132, 176, 175, 187):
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
            ref = i if i < 176 else AMI[i-176]
            pixels = b''.join(out[c*256+64+r*8:c*256+72+r*8]
                              for r in range(24) for c in range(4))
            assert pixels == ami[ref*768:(ref+1)*768]
            for row in range(4):
                addr = 0x8500+192*(10+row)+2*89
                assert ram[addr+1] == (y << 5) | 0x10
                for c in range(4):
                    assert ram.word(addr+2+2*c) == (0x59c00 >> 6)+1+4*c+row
            call('drawAmi')
            assert not jobs, 'Redundant transfer for a repeated pose'
    print('Ami: 864 transfers, guards, FCM rows and 864 cache hits OK')

    # Use a blank tile as background so every nonzero pixel must be Toffi.
    put('coarseY', 0, 2)
    put('paddedX', 0, 2)
    ram[0x40000:0x40040] = bytes(64)
    for dy in range(0, 8, 2):
        put('guideFeet', 90+dy, 2)
        for dx in range(0, 8, 2):
            for i in (*range(25), 1, 24):
                ram[0x8500:0x9ac0] = [0, 16]*(29*96)
                put('guidePose', i)
                cpu.a, cpu.y = 96+dx, 0
                call('guideProject')
                ref = i if i < 21 else i-21
                src = 0x832b040+884*i if i < 21 else 0x831f040+884*ref
                assert jobs == [labels['tileJob']]*20 + [
                    labels[k] for k in ('guideJob', 'guideHead', 'guideTail')]
                check_dma('guideJob', src, 0x7900, 884)
                pose = guide[ref*884:(ref+1)*884]
                assert bytes(ram[0x7900:0x7c74]) == pose
                data = bytes(ram[0x5a480:0x5a800]+ram[0x1f640:0x1f7c0])
                canvas = bytearray(40*32)
                for y in range(26):
                    pos = (y+dy)*40+dx
                    canvas[pos:pos+34] = pose[y*34:y*34+34]
                actual = bytes(data[(y//8*5+x//8)*64+(y%8)*8+x%8]
                               for y in range(32) for x in range(40))
                assert actual == canvas, (i, dx, dy)
    print('Toffi: 432 transfers, all 20 glyphs at each alignment OK')


def probe():
    from build import find_kickass
    from verify_loader import assets, boot, disk_members, symbols, unpack, d81

    jar = find_kickass(None).resolve()
    os.chdir(ROOT/'build')
    baseline = (ROOT/'releases/v1.0/CATWALK65.D81').read_bytes()
    assert Path('CATWALK65.D81').read_bytes() == baseline
    old = disk_members(baseline, symbols())
    files = assets()
    with tempfile.TemporaryDirectory(prefix='catwalk-probe-') as tmp:
        for folder in ('src', 'tools', 'assets'):
            shutil.copytree(ROOT/folder, Path(tmp)/folder,
                            ignore=shutil.ignore_patterns('__pycache__', '*.jar', '*.rom', '*.ROM'))
        subprocess.run([sys.executable, 'tools/build.py', '--kickass', str(jar),
                        '--define', 'POSE_PROBE'], cwd=tmp, check=True)
        try:
            os.chdir(Path(tmp)/'build')
            labels = symbols()
            disk = Path('CATWALK65.D81').read_bytes()
            new = disk_members(disk, labels)
            assert new.keys() == old.keys()
            assert [n for n in old if new[n] != old[n]] == ['AMIWALL']
            assert d81.read_file(disk, 'LEVEL1') == d81.read_file(baseline, 'LEVEL1')
            wall = unpack(new['AMIWALL'])
            assert wall.startswith(files['AMIWALL']) and len(wall) == 65040
            assert wall[60*1024:60*1024+64] == bytes(64)
            print('AMIWALL packed bytes', len(old['AMIWALL']), '->', len(new['AMIWALL']))
            files.update(AMIWALL=wall, CATWALK=d81.read_file(disk, 'CATWALK'))
            startup = boot(files, labels)
            print(f'Cold loader OK. {startup.chrin} bytes read, {len(new)} members')
            check_frames(startup, labels, files)
        finally:
            os.chdir(ROOT)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    probe()
