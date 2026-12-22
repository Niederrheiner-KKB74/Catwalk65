"""Run from build/ after tools/build.py. Check the street camera and PAL blend."""
from pathlib import Path
from struct import pack

from py65.devices.mpu6502 import MPU

from verify_loader import symbols
from verify_pace import trellis_keys
from verify_route import Street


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
    right, bottom = 4096-320, 768-200
    assert bytes(ram[bounds]) == pack('<HH', right, bottom)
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

    # The airborne band extends six pixels above and below the centre.
    for paws, speed, expected in ((110, -3, 0), (109, -3, -1), (64, -11, -6),
                                  (122, 7, 0), (123, 7, 1), (122, 8, 5),
                                  (176, 13, 6), (175, 14, 6), (176, 14, 10),
                                  (220, 32, 32), (220, 0, 32)):
        put('cameraY', 32)
        assert vertical(paws, speed) == expected, (paws, speed)

    # All heights refer to the paws. Use actual surfaces and actor data.
    # Row 116 puts the centre of the 24px body on playfield row 104.
    game = Street(1)
    for x, y, target in (
            (124, 640, 116), (224, 584, 116), (136, 448, 116), (152, 496, 116),
            (910, 472, 116), (1000, 472, 116), (1124, 584, 116), (1768, 584, 116),
            (512, 744, 176), (1160, 448, 56), (840, 472, 80), (2902, 336, 80),
            (1734, 640, 86), (1266, 640, 86)):
        game.reset()
        game.place(x, y)
        game.tick(0, 65)
        assert game.get('grounded') and game.word('feet') == y, (x, y)
        assert y-game.word('cameraY') == target, (x, y, game.word('cameraY'))

    # Follow the full first trellis with normal joystick input, including
    # the transition out of the bottom clamp and onto the upper sill.
    game.reset()
    for t in range(240):
        game.tick(trellis_keys(t, hold=False))
        if 120 <= t <= 195:
            assert game.get('climbing')
        if t >= 120:
            assert game.word('feet')-game.word('cameraY') == 116, t
    assert game.get('grounded') and game.word('feet') == 496

    # Test the limits in the shipping PRG without patching them in RAM.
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
            put('prevX', 3583-direction)
            ram[s['fromAmi']] = (3583-direction) & 255
            put('worldX', 3583+direction)
            expected = {}
            for start, end, view, edge, step in (
                    ('fromX', 'camera', 'viewX', 3328, 4),
                    ('fromY', 'cameraY', 'viewY', 256, 32),
                    ('fromFeet', 'feet', 'viewFeet', 512, 31)):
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
