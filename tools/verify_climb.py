"""Replay Stage 3b trellises on the assembled PRG and L1COL. Run in build/."""
from pathlib import Path
import sys

from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols
from verify_pace import view

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
from street_layout import GROUND, LEDGE, SECTION, SOLID, TRELLISES


UP, DOWN, LEFT, RIGHT, SWAT, FIRE2 = 1, 2, 4, 8, 16, 32


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    ram[0x5800:0x5800+len(files['META'])] = files['META']
    terrain = slice(0x8500, 0x8500+len(files['L1COL']))
    ram[terrain] = files['L1COL']

    def get(name):
        return ram[s[name]]

    def word(name):
        return cpu.WordAt(s[name])

    def call(name):
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == 0xfff:
                return cpu.a
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def setup(x, y, airborne=False):
        call('reset')
        for name in ('keys', 'last', 'edge', 'timer'):
            ram[s[name]] = 0
        ram[s['room']] = x//SECTION
        ram[s['grounded']] = int(not airborne)
        for name, value in (('worldX', x), ('feet', y)):
            ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def tick(keys=0, count=1, pal=False):
        for _ in range(count):
            ram[s['keys']] = keys
            if pal:
                call('palFrame')
                call('projectFrame')
                view(get, word)
            else:
                call('sampleInput')
                call('tick')

    # Traverse every intermediate ledge in both directions. Check both
    # halves of the coordinate even when the feet cross a page boundary.
    for x, top, bottom in TRELLISES:
        setup(x, bottom)
        for key, start, end, dy in ((UP, bottom, top, -2), (DOWN, top, bottom, 2)):
            for y in range(start+dy, end, dy):
                tick(key)
                assert (word('worldX'), word('feet')) == (x, y)
                assert get('climbing') and not (get('grounded') or get('vy'))
            tick(key, 3)  # holding past the end must not launch another jump
            assert word('feet') == end and get('grounded') and not get('climbing')
            assert get('surface') == (SOLID if end == GROUND else LEDGE)
        for key, end, offset in ((UP, top, 1), (DOWN, bottom, -1)):
            setup(x, end+offset, airborne=True)
            tick(key)
            assert word('feet') == end and get('grounded') and not get('climbing')
    print(f'{len(TRELLISES)} trellises up and down, intermediate ledges and odd endpoints OK')

    x, top, bottom = TRELLISES[0]
    for sign in (-1, 1):
        setup(x+10*sign, bottom)
        for distance in (8, 6, 4, 2, 0):
            tick(UP)
            assert get('climbing') and word('worldX') == x+distance*sign
        setup(x+12*sign, bottom)
        tick(UP)
        assert not get('climbing') and word('feet') == bottom-11

    # Neither the matching low byte in the other half of the same
    # street nor a grip one storey above the trellis is a valid target.
    for left, y in ((x+256, bottom-16), (x, bottom-16-256)):
        setup(left, y, airborne=True)
        tick(UP)
        assert not get('climbing')
    for key in (UP | LEFT, UP | RIGHT, FIRE2, FIRE2 | UP):
        setup(x, bottom)
        tick(key)
        assert not get('climbing') and word('feet') == bottom-11
        tick(key & UP, 5)
        assert not get('climbing')  # a held direction is not a new grip
    for key, y in ((UP, top), (DOWN, bottom)):
        setup(x, y)
        tick(key)
        assert not get('climbing') and word('feet') == (y-11 if key == UP else y)
    print('Grip width, gradual centring, ordinary jumps and held controls OK')

    # A one-frame tap on the presentation-only PAL frame must survive
    # until simulation resumes, then hold the new height without drifting.
    for key, y, dy in ((UP, bottom, -2), (DOWN, top, 2)):
        setup(x, y)
        tick(pal=True, count=4)
        tick(key, pal=True)
        assert get('edge') & key and word('feet') == y and not get('climbing')
        tick(pal=True)
        assert not get('edge') and get('climbing') and word('feet') == y+dy
        pose = call('choosePose')
        rat = get('rats')
        tick(count=40)
        assert word('feet') == y+dy and get('climbing') and call('choosePose') == pose
        assert get('rats') != rat
        call('reset')
        assert not get('climbing')
    # Catch the left side in mid-air at the fish awning. The pickup
    # still fires while centring and cannot be collected twice.
    setup(x-10, 642, airborne=True)
    ram[s['vy']] = 8
    tick(UP)
    assert get('climbing') and word('feet') == 640 and get('score') == 1
    tick(LEFT)
    assert get('score') == 1 and not get('climbing')
    assert word('feet') == 640 and get('grounded') and get('surface') == LEDGE
    print('PAL tap, stationary grip, active patrols, reset and fish pickup OK')

    setup(x, bottom)
    poses = set()
    for _ in range(16):
        tick(UP)
        poses.add(call('choosePose'))
    assert poses == set(range(116, 124))
    y = word('feet')
    pose = call('choosePose')
    tick(SWAT)
    assert get('attack') and word('feet') == y and call('choosePose') == pose+8
    tick(DOWN, 4)
    assert word('feet') == y+8 and get('climbing')
    print('Eight poses, swat and reversal OK')

    # Fire 2 on the fifth PAL frame must also work from a stationary grip.
    tick(pal=True, count=4)
    y = word('feet')
    tick(FIRE2, pal=True)
    assert get('climbing') and get('edge') & FIRE2
    tick(pal=True)
    assert not get('climbing') and word('feet') == y-11

    for key, dx, dy in ((LEFT, -2, 0), (RIGHT, 2, 0), (FIRE2, 0, -11),
                        (RIGHT | FIRE2, 2, -11), (LEFT | UP, -2, -11)):
        setup(x, bottom)
        tick(UP, 14)
        tick()
        y = word('feet')
        tick(key)
        assert not get('climbing') and not get('grounded')
        assert (word('worldX'), word('feet')) == (x+dx, y+dy)
        tick()
        assert word('feet') == y+2*dy+1
    print('Side release, gravity, button and diagonal jump-offs OK')


if __name__ == '__main__':
    verify()
