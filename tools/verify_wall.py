"""Replay Stage 3a wall jumps on the assembled PRG and L1COL. Run in build/."""
from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols


UP, LEFT, RIGHT, FIRE2 = 1, 4, 8, 32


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
                return
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def setup(x=76, feet=696, airborne=False):
        call('reset')
        for name in ('keys', 'last', 'edge'):
            ram[s[name]] = 0
        for name, value in (('worldX', x), ('feet', feet)):
            ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')
        ram[s['grounded']] = int(not airborne)

    def tick(keys=0, count=1, pal=False):
        for _ in range(count):
            ram[s['keys']] = keys
            if pal:
                call('palFrame')
            else:
                call('sampleInput')
                call('tick')

    def approach():
        setup()
        tick(LEFT | UP)
        tick(LEFT, 11)
        assert word('worldX') == 56 and word('feet') == 630 and get('wallTime')

    # Reach both new canopies with the stick still pointing into the
    # wall during the kick. At tick 15 the stick regains control.
    for stop, step, into, away, jump, left, right in (
            (56, 2, LEFT, RIGHT, FIRE2, 88, 160), (960, -2, RIGHT, LEFT, UP, 896, 952)):
        setup(stop+10*step)
        tick(into | jump)
        tick(into, 11)
        assert word('worldX') == stop and word('feet') == 630
        assert get('wallDir') == away and get('wallTime') and not get('lastWall')
        for t in range(1, 15):
            tick(into | jump)
            assert word('worldX') == stop+t*step and get('lastWall') == away
            if t == 11:
                assert word('feet') == 564
        tick(into)
        assert word('worldX') == stop+13*step
        tick(away, 8)
        assert word('feet') == 584 and get('grounded')
        assert left <= word('worldX')+12 < right
        assert not any(map(get, ('wallTime', 'wallDir', 'lastWall', 'kickTicks')))
    print('Both wall jumps, 14 outward steps, air steering and canopy landings OK')

    setup()
    tick(LEFT | FIRE2, 21)
    assert word('worldX') == 56 and word('feet') == 639 and not get('lastWall')
    tick(LEFT)
    assert word('feet') == 640 and not get('lastWall')
    tick(LEFT | FIRE2)
    assert word('feet') == 629 and get('lastWall') == RIGHT
    call('reset')
    assert not any(map(get, ('wallTime', 'wallDir', 'lastWall', 'kickTicks')))

    # First blocked step, then a short tap on the fifth (display-only)
    # PAL frame. Neither edge may be lost.
    setup()
    tick(LEFT | UP)
    tick(LEFT, 9)
    assert word('worldX') == 56 and not get('wallTime')
    tick(LEFT | UP)
    assert get('lastWall') == RIGHT and word('feet') == 620
    approach()
    ram[s['phase']] = 4
    tick(FIRE2, pal=True)
    assert word('feet') == 630 and get('edge') & FIRE2
    tick(pal=True)
    assert word('worldX') == 58 and word('feet') == 619 and not get('edge')

    for wait in (3, 4):
        approach()
        tick(RIGHT, wait)
        tick(FIRE2)
        assert bool(get('lastWall')) == (wait == 3)
        assert (get('vy') >= 128) == (wait == 3)
    print('Slide, hold, release, reset, contact edge, PAL tap and grace period OK')

    # Revisit the same side before landing. The kick may not be renewed
    # by steering back, even with a fresh button press.
    setup(56, 548, airborne=True)
    tick(LEFT)
    tick(FIRE2)
    tick(LEFT, 27)
    assert word('worldX') == 56 and get('lastWall') == RIGHT
    tick(LEFT | FIRE2)
    assert get('vy') < 128 and not get('kickTicks')

    # No wall jump off a world clamp, a one-way edge, a short solid
    # bin or a pavement jump directly below a wall.
    for x, feet, side in ((0, 630, LEFT), (152, 650, RIGHT),
                          (1448, 736, RIGHT), (1496, 736, LEFT)):
        setup(x, feet, airborne=True)
        tick(side)
        tick(side | UP)
        assert get('vy') < 128 and not get('wallTime') and not get('lastWall')
    setup(32, 744)
    tick(UP)
    tick(count=10)
    assert word('feet') == 678 and not get('wallTime')
    assert bytes(ram[terrain]) == files['L1COL']
    print('Same-wall lock, non-wall surfaces and ordinary pavement jump OK')

    # Reach the second wall from the real spawn. Clear both puddles,
    # take the last awning, jump right and centre the stick during the kick.
    setup(0, 744)
    for t in range(520):
        right = t < 470 or 482 <= t < 503
        jump = t in (150, 406, 450, 482, 499)
        swat = t < 450 and t % 9 == 0
        tick(RIGHT*right | FIRE2*jump | 16*swat)
        if t == 498:
            assert word('worldX') == 960 and get('wallTime')
        if t == 499:
            assert get('lastWall') == LEFT
    assert (word('worldX'), word('feet'), get('hp')) == (932, 584, 9)
    assert get('grounded') and get('room') == 1
    print('Second wall from spawn, both puddles and all hearts OK')

    # Add an opposing face at x=120 to test a second kick in the same
    # flight. The two right quadrants of each metatile become solid.
    for row in range(29, 35):
        page = files['L1COL'][-48+row]
        ram[256*page+7] = 0x88
    setup(56, 548, airborne=True)
    tick(LEFT)
    tick(FIRE2)
    tick(RIGHT, 19)
    assert word('worldX') == 96 and get('lastWall') == RIGHT
    tick(RIGHT | FIRE2)
    assert get('lastWall') == LEFT and get('vy') >= 128
    tick()
    assert word('worldX') == 94 and not get('grounded')
    print('Alternating between opposing walls without landing OK')


if __name__ == '__main__':
    verify()
