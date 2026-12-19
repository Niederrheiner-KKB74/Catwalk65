"""Replay Stage 3d1 encounters on the assembled PRG and L1COL. Run in build/."""
from math import pi, sin

from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols


DOWN, LEFT, RIGHT, SWAT, FIRE2 = 2, 4, 8, 16, 32
GROUND, PERCH = 744, 696
DOGS, CROWS = (2, 6, 10, 14), (1, 9)


def check_flight(path):
    """Positions relative to the perch, reflected to face right on departure."""
    assert len(path) == 73
    # Evaluate the parabola independently of any generated movement tables.
    # The bird keeps travelling at 2 px/tick even at the bottom of the dive.
    for t, (dx, dy) in enumerate(path[:31]):
        assert dx == 2*t and dy == round(30-(2*t-30)**2/30), (t, dx, dy)
    # A single bank beyond the end of the dive. As horizontal speed
    # drops to zero, the crow must still be climbing, with no hover.
    for t in range(31, 43):
        dx, dy = path[t]
        assert dx == 60+2*round(4*sin(pi*(t-30)/12)), (t, dx)
        assert 1 <= path[t-1][1]-dy <= 4, (t, dy)
    assert path[42] == (60, -35)
    # On the way home, pass over the outbound trajectory, crest once,
    # then descend gently onto the perch without snapping into place.
    heights = [dy for dx, dy in path[42:]]
    crest = heights.index(min(heights))
    assert -38 <= heights[crest] <= -36
    for t in range(43, 73):
        dx, dy = path[t]
        assert dx == 2*(72-t) and (dy < 0 if t < 71 else dy <= 0), (t, dx, dy)
        step = dy-path[t-1][1]
        assert (-2 <= step <= 0 if t <= 42+crest else 0 <= step <= 3), (t, step)
    assert path[-1] == (0, 0)


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    terrain = slice(0x8500, 0x8500+len(files['L1COL']))
    ram[terrain] = files['L1COL']

    def get(name, i=0):
        return ram[s[name]+i]

    def put(name, value):
        ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def pos(i):
        return (get('rats', i)+256*get('ratHi', i),
                get('ratY', i)+256*get('ratYHi', i))

    def call(name, stop=None):
        sp = cpu.sp
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == stop or cpu.pc == 0xfff:
                cpu.sp = sp
                return cpu.pc == stop
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def place(x, y=GROUND):
        ram[s['room']] = x//512
        put('worldX', x)
        put('feet', y)

    def setup(x, y=GROUND):
        call('reset')
        for name in ('keys', 'last', 'edge', 'timer'):
            ram[s[name]] = 0
        place(x, y)

    def tick(keys=0, count=1):
        for _ in range(count):
            ram[s['keys']] = keys
            call('sampleInput')
            call('tick')

    setup(0)
    home = [pos(i) for i in range(16)]
    tick(count=2)
    for i, (x, y) in enumerate(home):
        kind = 1 if i in DOGS else 2 if i in CROWS else 0
        assert get('foeKind', i) == kind and not get('foePhase', i)
        if kind:
            assert pos(i) == (x, y) == (512*(i//2)+(120 if i in DOGS else 416),
                                        GROUND if i in DOGS else PERCH)
        else:
            assert pos(i) == (x+(2 if i % 2 else -2), y)
    print('Ten patrolling rats, four sleeping dogs and two perched crows OK')

    # Stop at pose selection, before any sprite DMA. Isolate the chosen
    # slot so a neighbouring patrol cannot hide a clipping error.
    for i in DOGS+CROWS:
        x, y = home[i]
        setup(x)
        ram[s['section']] = i//2
        ram[s['got']+i//2] = 1
        ram[s['rats']+(i ^ 1)] = ram[s['ratHi']+(i ^ 1)] = 255
        for left, top, visible in ((x-160, 568, True), (x-352, 568, False),
                                   (x+8, 568, False), (x-160, 312, False)):
            put('paddedX', left)
            put('coarseY', top)
            assert call('drawSection', s['actorPose']) == visible, (i, left, top)
        ram[s['rats']+i] = ram[s['ratHi']+i] = 255
        put('paddedX', 0xffe8)  # left camera limit, where $ffff could wrap on-screen
        put('coarseY', 568)
        assert not call('drawSection', s['actorPose'])
    print('Horizontal and vertical clipping and removal before pose DMA OK')

    for i in DOGS+CROWS:
        x, y = home[i]
        dog = i in DOGS
        reach, cooldown = (56, 61) if dog else (64, 84)
        for side, key in ((-1, RIGHT), (1, LEFT)):
            # Walk into range, then leave the street. Every phase must
            # advance off-screen, including the return and cooldown.
            setup(x+side*(reach+4))
            tick(key)
            assert get('foePhase', i) == 0
            tick(key)
            place(512 if i == 1 else 0)
            path = []
            for phase in range(1, cooldown+32):
                assert get('foePhase', i) == phase, (i, phase)
                if dog:
                    distance = max(0, min(phase-12, 24, 60-phase))
                    assert pos(i) == (x+side*2*distance, y), (i, phase)
                else:
                    if phase <= 12 or phase >= cooldown:
                        assert pos(i) == home[i], (i, phase)
                    if 12 <= phase <= cooldown:
                        px, py = pos(i)
                        path.append(((px-x)*side, py-y))
                        facing = side if phase < 49 else -side
                        assert get('dir', i) == (facing & 255), (i, phase)
                tick()
            assert get('foePhase', i) == 0 and pos(i) == home[i]
            if not dog:
                check_flight(path)
                place(x+side*reach)
                tick()
                assert get('foePhase', i) == 1 and get('dir', i) == (side & 255)

            # Walking straight into the attack costs one heart. A swat
            # during the approach has to connect before taking damage.
            for fight in (False, True):
                setup(x+side*(reach+2))
                tick(key, 12)
                assert get('foePhase', i) == 12 and get('hp') == 3
                tick(key | (SWAT if fight else 0))
                tick(key, 20)
                assert get('hp') == (3 if fight else 2), (i, side, fight)
                assert (pos(i)[0] == 65535) == fight
                if not dog and not fight:
                    # Run past the perch and reverse. A hit must not
                    # cause another dive or change the bank direction.
                    tick(key, 8)
                    for dx, dy in path[30:]:
                        tick(LEFT if side < 0 else RIGHT)
                        assert pos(i) == (x+side*dx, y+dy)
                    assert get('hp') == 2
                if fight:
                    place(512 if i == 1 else 0)
                    tick(count=100)
                    assert pos(i)[0] == 65535
                    call('reset')
                    assert pos(i) == home[i] and not get('foePhase', i)

        # Matching low bytes alone must never trigger, remove or hit.
        for px, py in ((x+(256 if dog else -256), GROUND), (x, y-256)):
            setup(px, py)
            tick(SWAT)
            assert get('hp') == 3 and not get('foePhase', i) and pos(i) == home[i]
    print('Both approaches, parabolic dives, banked returns, cooldown and swat removal OK')

    for i in DOGS:
        x, _ = home[i]
        setup(x)
        tick(count=20)
        assert not get('foePhase', i) and get('hp') == 3
        tick(RIGHT)
        tick(count=11)
        assert get('foePhase', i) == 12 and get('hp') == 3
        tick()
        assert get('foePhase', i) == 13 and get('hp') == 2
        for side, key in ((-1, RIGHT), (1, LEFT)):
            setup(x+60*side)
            tick(DOWN | key, 120)
            assert cpu.WordAt(s['worldX']) == x-60*side and get('ducked')
            assert not get('foePhase', i) and pos(i) == home[i] and get('hp') == 3
            setup(x+60*side)
            tick(key, 10)
            tick(FIRE2 | key)
            tick(key, 40)
            assert get('hp') == 3 and (cpu.WordAt(s['worldX'])-x)*side < 0
        setup(x+40)
        tick(FIRE2)
        tick(count=21)
        assert not get('grounded') and not get('foePhase', i)
        tick()
        assert get('grounded') and get('foePhase', i) == 1
        setup(x-40)
        tick(DOWN | SWAT)
        assert get('ducked') and get('foePhase', i) == 1
        tick(DOWN, 32)
        assert get('hp') == 2  # ducking cannot protect against a ground attack
    print('Quiet stops, sneak past, jump over, landing and noisy swats OK')

    for i in CROWS:
        x, y = home[i]
        for feet in (719, 720):
            setup(x, feet)
            tick()
            assert get('foePhase', i) == int(feet >= 720)
        for dy in (-13, -12, 0, 12, 13):
            setup(x, y+dy)
            tick(DOWN)
            assert get('hp') == 3-int(abs(dy) <= 12)
        for side, key in ((-1, RIGHT), (1, LEFT)):
            # Meet at the very bottom, then keep sneaking as Ami and the
            # crow cross one another. A miss must also finish the flight.
            setup(x+57*side)
            tick(DOWN | key, 27)
            assert get('ducked') and pos(i) == (x+30*side, y+30)
            assert cpu.WordAt(s['worldX']) == pos(i)[0] and get('hp') == 3
            tick(DOWN | key, 57)
            assert get('foePhase', i) == 84 and pos(i) == home[i] and get('hp') == 3

            # A stationary target under the low point is in horizontal
            # range throughout the danger window, including both edges.
            setup(x+30*side)
            tick(count=20)
            assert get('hp') == 3 and pos(i)[1] == GROUND-25
            tick()
            assert get('hp') == 2 and pos(i)[1] == GROUND-23
            for stand in range(21, 35):
                setup(x+30*side)
                tick(DOWN, stand-1)
                assert get('hp') == 3
                tick()
                assert get('hp') == 3-int(stand <= 33), (i, side, stand)
        tick(count=15)
        assert get('foePhase', i) == 49 and pos(i) != home[i]
        call('reset')
        assert pos(i) == home[i] and not get('foePhase', i)
    print('Crow height thresholds, same-level contact, ticks 21-33 and mid-bank reset OK')


if __name__ == '__main__':
    verify()
