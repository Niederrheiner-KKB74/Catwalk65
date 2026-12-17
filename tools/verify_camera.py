"""Run from build/ after tools/build.py. Check the assembled Stage 2g camera.

The larger 4096 x 768 world is an arithmetic-only test. These calls never
enter the renderer, loader or tile cache and do not require a second map.
"""
from pathlib import Path
from struct import pack

from py65.devices.mpu6502 import MPU

from verify_loader import symbols


def verify():
    s = symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = Path('CATWALK.PRG').read_bytes()
    assert prg[:2] == b'\x01\x20'
    ram[0x2001:0x2001+len(prg)-2] = prg[2:]

    def put(name, value):
        ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def word(name):
        return cpu.WordAt(s[name])

    def call(name):
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(500):
            cpu.step()
            if cpu.pc == 0xfff:
                return
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def move(centre, direction):
        put('prevX', centre - 12 - direction*2)
        put('worldX', centre - 12)
        before = word('camera')
        call('followX')
        return word('camera') - before

    def vertical(paws, speed):
        before = word('cameraY')
        put('feet', before + paws)
        ram[s['vy']] = speed & 255
        call('followY')
        return word('cameraY') - before

    bounds = slice(s['limits'], s['limits']+4)
    assert bytes(ram[bounds]) == pack('<HH', 2560-320, 264-200)
    for direction, threshold, anchor in ((1, 192, 144), (-1, 112, 176)):
        put('camera', 768)
        centre = 768 + threshold
        assert move(centre, direction) == 0
        put('camera', 768-direction)  # Just one pixel past the threshold.
        assert move(centre, direction) == 4*direction
        for _ in range(80):
            centre += direction*2
            assert 2 <= move(centre, direction)*direction <= 4
        assert centre - word('camera') == anchor
        assert move(centre, 0) == 0 and not ram[s['pan']]
        for turn in (-direction, direction):
            for _ in range(8):
                centre += turn*2
                assert move(centre, turn) == 0

    # Ear line at 64 corresponds to feet at 88. The lower line uses feet.
    for paws, speed, expected in ((88, -3, 0), (87, -3, -1), (64, -11, -6),
                                  (152, 7, 0), (153, 7, 1), (152, 8, 5),
                                  (176, 13, 6), (175, 14, 6), (176, 14, 10)):
        put('cameraY', 32)
        assert vertical(paws, speed) == expected, (paws, speed)

    for right, bottom in ((2560-320, 264-200), (4096-320, 768-200)):
        ram[bounds] = pack('<HH', right, bottom)
        put('camera', right-1)
        put('cameraY', bottom-1)
        assert move(right+210, 1) == 1 and vertical(176, 16) == 1
        assert move(right+212, 1) == vertical(176, 16) == 0
        put('camera', 1)
        put('cameraY', 1)
        assert move(90, -1) == -1 and vertical(72, -10) == -1
        assert move(88, -1) == vertical(72, -10) == 0

    # Exercise carries and borrows with only the previous low bytes saved.
    for direction in (1, -1):
        for phase in range(5):
            ram[s['phase']] = phase
            put('prevX', 1023-direction)
            put('worldX', 1023+direction)
            expected = {}
            for start, end, view, edge, step in (
                    ('fromX', 'camera', 'viewX', 1024, 4),
                    ('fromY', 'cameraY', 'viewY', 256, 10),
                    ('fromFeet', 'feet', 'viewFeet', 512, 21)):
                old = edge - direction*(step//2)
                new = old + direction*step
                ram[s[start]] = old & 255
                put(end, new)
                expected[view] = round((old*phase + new*(5-phase))/5)
            call('projectFrame')
            assert all(word(name) == value for name, value in expected.items())
            assert ram[s['viewDX']] == round(-2*direction*phase/5) & 255
    print('Camera thresholds, tracking, falls, 16-bit limits and PAL interpolation OK')


if __name__ == '__main__':
    verify()
