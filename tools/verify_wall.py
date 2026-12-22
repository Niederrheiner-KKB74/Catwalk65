"""Replay street wall jumps on the assembled PRG and L1COL. Run in build/."""
from pathlib import Path
import sys
from py65.devices.mpu6502 import MPU

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
from street_layout import collision_map, compact_collision

from verify_loader import assets, install_level, symbols


UP, LEFT, RIGHT, FIRE2 = 1, 4, 8, 32


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    install_level(ram, files, s)
    terrain = slice(0x6a00, 0x6e00)
    assert len(files['L1COL']) == terrain.stop-terrain.start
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

    # Keep the original open-wall tests as a small synthetic fixture.
    # This wall and its landing no longer stand in front of the bakery.
    # Repack the two sections exercised by this fixture. New wall shapes
    # must not overwrite dictionary entries shared with the landing.
    original = collision_map()
    fixture = bytearray(len(original))
    for row in range(48):
        for section in (0, 2):
            pos = row*256 + section*32
            fixture[pos:pos+32] = original[pos:pos+32]

    def patch(x, y, kind):
        index = 256*(y//16)+x//16
        shift = 4*((y//8) % 2)+2*((x//8) % 2)
        fixture[index] = (fixture[index] & ~(3 << shift)) | (kind << shift)

    for x in range(8, 152, 8):
        patch(x, 640, 0)  # Original wall fixture has no shop canopy.
    for y in range(512, 648, 8):
        for x in range(32, 56, 8):
            patch(x, y, 2)
    for x in range(88, 160, 8):
        patch(x, 584, 1)
    ram[terrain] = compact_collision(fixture)
    for stop, step, into, away, jump, left, right in (
            (56, 2, LEFT, RIGHT, FIRE2, 88, 160), (56, 2, LEFT, RIGHT, UP, 88, 160)):
        height = 696
        setup(stop+10*step, height)
        tick(into | jump)
        tick(into, 11)
        assert word('worldX') == stop and word('feet') == height-66
        assert get('wallDir') == away and get('wallTime') and not get('lastWall')
        for t in range(1, 15):
            tick(into | jump)
            assert word('worldX') == stop+t*step and get('lastWall') == away
            if t == 11:
                assert word('feet') == height-132
        tick(into)
        assert word('worldX') == stop+13*step
        tick(away, 8)
        assert word('feet') == height-112 and get('grounded')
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
    print('Same-wall lock, non-wall surfaces and ordinary pavement jump OK')

    # Clear the new reward balcony for this synthetic mid-air test.
    for x in range(96, 192, 8):
        patch(x, 496, 0)
    # Add an opposing face at x=120 to test a second kick in the same
    # flight. The two right quadrants of each metatile become solid.
    for row in range(29, 35):
        fixture[256*row+7] = 0x88
    ram[terrain] = compact_collision(fixture)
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

    ram[terrain] = files['L1COL']
    from verify_route import HALF, route_keys
    for wait in (0, 10, 18):
        # Start on the short sill just beyond the second cradle.
        setup(2048+664, 640)
        launches = []
        for t in range(533,691+4*wait):
            if t < 601:
                tick(route_keys(HALF+t))
            else:
                jump = t in [601+wait+i*(17+wait) for i in range(4)]
                tick(RIGHT | FIRE2*jump)
                if jump:
                    assert get('kickTicks') == 13
                    launches.append(get('lastWall'))
        assert launches == [LEFT, RIGHT, LEFT, RIGHT]
        assert word('feet') == 336 and get('hp') == 9
        assert get('grounded') and get('room') == 5 and not get('grip')
    assert bytes(ram[terrain]) == files['L1COL']
    print('Tall alley from the bookshop sill, four alternating kicks to the terrace at three tempos OK')


if __name__ == '__main__':
    verify()
