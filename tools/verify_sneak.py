"""Replay Stage 3c on the assembled PRG and disk terrain. Run in build/."""
from py65.devices.mpu6502 import MPU

from verify_loader import assets, install_level, symbols
from verify_pace import view


UP, DOWN, LEFT, RIGHT, SWAT, FIRE2 = 1, 2, 4, 8, 16, 32
GROUND, GOAL = 744, 4048


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    install_level(ram, files, s)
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

    def setup(x, y=GROUND):
        call('reset')
        assert not get('ducked')
        for name in ('keys', 'last', 'edge', 'timer'):
            ram[s[name]] = 0
        ram[s['room']] = x//512
        for name, value in (('worldX', x), ('prevX', x), ('feet', y)):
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

    # Cross the X page in both directions. The first regular step off an
    # odd pixel restores alignment without an extra snap or a lost tick.
    for key, dx, still in ((RIGHT, 1, 132), (LEFT, -1, 141)):
        start = 3*512+256-16*dx
        setup(start)
        poses = set()
        for i in range(1, 34):
            tick(DOWN | key)
            assert word('worldX') == start+i*dx and get('grounded') and get('ducked')
            poses.add(call('choosePose'))
        assert poses == set(range(still+1, still+9)), poses
        tick(DOWN, 8)
        assert call('choosePose') == still and word('worldX') == start+33*dx
        tick(DOWN | SWAT)
        assert get('attack') and call('choosePose') == still+18
        tick(DOWN | key)
        assert still+19 <= call('choosePose') <= still+26
        tick(DOWN | key)
        tick(key)
        assert not get('ducked') and word('worldX') == start+36*dx
        tick(key)
        assert word('worldX') == start+38*dx
    print('Both eight-step sneak cycles, crouching, swats and odd X alignment OK')

    # Sample a one-frame press on the fifth (display-only) PAL frame.
    setup(254)
    tick(count=4, pal=True)
    tick(DOWN | RIGHT, pal=True)
    assert get('edge') & DOWN and word('worldX') == 254
    tick(pal=True)
    assert get('ducked') and word('worldX') == 255 and not get('edge')
    tick(RIGHT, pal=True)
    assert not get('ducked') and word('worldX') == 256
    for jump in (DOWN | FIRE2, UP):
        setup(248)
        tick(DOWN)
        tick(RIGHT | jump)
        assert not get('ducked') and not get('grounded')
        assert (word('worldX'), word('feet')) == (250, GROUND-11)
        tick(DOWN | RIGHT, 4)
        assert not get('ducked') and word('worldX') == 258
    setup(251, 640)  # Centre over the last pixel of the fish awning.
    tick(DOWN)
    tick(DOWN | RIGHT, 2)
    assert not get('grounded') and not get('ducked')
    assert (word('worldX'), word('feet')) == (254, 641)
    # A pure down starts climbing, a diagonal stays on the balcony.
    setup(208, 528)
    tick(DOWN)
    assert get('climbing') and not get('ducked') and word('feet') == 530
    setup(208, 528)
    tick(DOWN | RIGHT)
    assert not get('climbing') and get('ducked') and word('worldX') == 209
    for offset in (-9, -1, 1, 9):
        setup(208+offset)
        tick(DOWN)
        tick(UP, 7)
        assert get('climbing') and not get('ducked')
        assert (word('worldX'), word('feet')) == (208, GROUND-14)
    print('Latched PAL diagonal, jump priority, air speed and odd X trellis catches OK')

    # The stand spans [1472,1496). A single pixel under its top must
    # keep the entire 24px body down even after releasing the joystick.
    for key, dx, stop in ((RIGHT, 1, 1448), (LEFT, -1, 1496)):
        setup(stop)
        tick(key, 3)
        assert word('worldX') == stop and not get('ducked')
        for i in range(1, 48):
            tick(key | (DOWN if i == 1 else 0))
            assert word('worldX') == stop+i*dx and get('ducked'), (key, i)
            if i in (1, 24, 47):
                for press in (0, FIRE2, 0, UP, 0, SWAT):
                    tick(press)
                    assert word('worldX') == stop+i*dx and word('feet') == GROUND
                    assert get('ducked') and get('grounded') and not get('vy')
                    assert 132 <= call('choosePose') < 168
        # A blocked press on the last pixel must not launch Ami when
        # she emerges with fire still held. A fresh press works again.
        tick(key | FIRE2)
        assert word('worldX') == stop+48*dx
        tick(FIRE2)
        assert not get('ducked') and get('grounded') and word('feet') == GROUND
        tick()
        tick(FIRE2)
        assert word('feet') == GROUND-11

        # A simultaneous jump towards the stand cannot enter the gap
        # with a short box and then stand up inside the tabletop.
        setup(stop)
        tick(DOWN)
        tick(DOWN | key | FIRE2)
        assert word('worldX') == stop and word('feet') == GROUND-11

        # The bin in street 6 occupies all three tile rows.
        setup(stop+3*512)
        tick(DOWN | key, 5)
        assert get('ducked') and word('worldX') == stop+3*512
        assert call('choosePose') == (132 if dx > 0 else 141)
    print('Both passages under the stand, edge clearance, jump lock and solid bin OK')

    setup(1)
    tick(LEFT, 2)
    assert word('worldX') == 0
    setup(GOAL-1)
    tick(RIGHT)
    assert get('state') == 5 and word('worldX') == GOAL
    setup(511)
    tick(DOWN | RIGHT)
    assert get('room') == 1 and word('worldX') == 512
    tick(DOWN | LEFT)
    assert get('room') == 0 and word('worldX') == 511
    setup(3*512+307)
    tick(DOWN | RIGHT)
    assert get('hp') == 8 and get('hurt')
    for attack in (0, SWAT):
        setup(120)
        tick(DOWN | attack)
        assert get('hp') == (9 if attack else 8) and get('ducked')
        assert (get('ratHi') == 255) == bool(attack)
    call('reset')
    assert not get('ducked') and call('choosePose') == 0
    print('World clamps, section crossing, puddle, rat contact and reset OK')


if __name__ == '__main__':
    verify()
