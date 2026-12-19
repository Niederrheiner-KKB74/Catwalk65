"""Stage 3i. Exercise pickups, score and route lengths from the D81. Run in build/."""
from itertools import product

from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols


LEFT, RIGHT, SWAT, FIRE2 = 4, 8, 16, 32
SECTION, GROUND, GOAL = 512, 744, 4048
COUNTERS = ('score', 'treats', 'yarn')
PITCHES = (48, 60, 72)
YARN_X = (320, 400, 112, 200, 112, 400, 112, 200)

# Independent joystick routes. Each number is the local launch position
# on the way to a ball of yarn. A minus sign means jump to the left.
LAUNCHES = (
    (250,),
    (250, 354),
    (-164, -84, 66),
    (250, -268, -172, 154),
    (250, -268, -180, -84, 66),
    (250, 354, -372, -276, 258, 354),
    (-164, -84, 66, 162, 258, -276, -180),
    (250, -268, -172, 154, 250, 346, -364, -268),
)


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    terrain = slice(0x8500, 0x8500+len(files['L1COL']))
    ram[terrain] = files['L1COL']

    def call(name):
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == 0xfff:
                return
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def get(name, i=0):
        return ram[s[name]+i]

    def word(name):
        return cpu.WordAt(s[name])

    def coord(name, i):
        return get(name, i) + 256*get(name+'Hi', i)

    def place(x, y):
        ram[s['room']] = x//SECTION
        for label, value in (('worldX', x), ('prevX', x), ('feet', y)):
            ram[s[label]:s[label]+2] = value.to_bytes(2, 'little')

    def check(taken):
        assert get('lives') == 9
        assert {i for i in range(24) if get('got', i)} == taken
        for kind, name in enumerate(COUNTERS):
            assert get(name) == sum(i//8 == kind for i in taken), (name, taken)

    def start():
        call('reset')
        for label in ('timer', 'keys', 'last', 'edge', 'surface'):
            ram[s[label]] = 0
        check(set())

    ticks = 0

    def tick(keys=0):
        nonlocal ticks
        ticks += 1
        ram[s['keys']] = keys
        call('sampleInput')
        call('tick')

    # Exercise the actual formatter with every possible set of totals.
    # Check all four templates including the pre-filled final zero. Use
    # a sentinel for high bytes and verify that no other cell is touched.
    ram[0x7d00:0x7d00+len(files['ACTORS'])] = files['ACTORS']
    digits = bytes(ram[s['msg4']:s['msg4']+10])
    hud = 0x9f02
    for template, col in (('msg1', 25), ('retryMsg', 25), ('msg2', 13), ('msg3', 13)):
        row = bytearray([0xa5]*80)
        row[::2] = bytes(ram[s[template]:s[template]+40])
        assert row[2*col-2] == 28 and row[2*col:2*col+8:2] == digits[:1]*4
        for fish, treats, yarn in product(range(9), repeat=3):
            totals = fish, treats, yarn
            for name, value in zip(COUNTERS, totals):
                ram[s[name]] = value
            ram[hud:hud+80] = row
            cpu.y = 2*col
            call('drawPoints')
            points = fish*100 + treats*50 + yarn*200
            expected = row.copy()
            expected[2*col:2*col+8:2] = bytes(digits[int(c)] for c in f'{points:04d}')
            assert bytes(ram[hud:hud+80]) == expected, (template, totals, points)
            assert tuple(get(k) for k in COUNTERS) == totals
    print('729 combinations in play, retry, win and loss, 0000 to 2800 points OK')

    positions = []
    for kind in range(3):
        for room in range(8):
            dx, y = ((192, 632), (112, 680), (YARN_X[room], 568-56*room))[kind]
            i = len(positions)
            target = room*SECTION+dx, y
            assert (coord('fishX', i), coord('fishY', i)) == target, i
            positions.append(target)

    # Call collect at exact boundaries, before any movement or gravity.
    # Isolate the pickup tone from damage, swat and jump sounds.
    for i, (x, y) in enumerate(positions):
        for dx in (-19, -18, 0, 11, 12, 256 if x % SECTION < 256 else -256):
            for dy in (-1, 0, 16, 29, 30, 256 if y < 256 else -256):
                start()
                ram[s['ratHi']:s['ratHi']+16] = [255]*16
                ram[s['hp']] = 2
                place(x+dx, y+dy)
                ram[0xd401] = 0
                call('collect')
                hit = -18 <= dx < 12 and 0 <= dy < 30
                check({i} if hit else set())
                assert get('hp') == 2 + (hit and i//8 == 1), (i, dx, dy)
                assert ram[0xd401] == (PITCHES[i//8] if hit else 0), (i, dx, dy)
    print('24 positions, pickup limits, 16-bit rejection and three SID pitches OK')

    # A biscuit can heal during protection. Picking one up with three
    # hearts still consumes it, even if Ami later returns with one heart.
    for i, (x, y) in enumerate(positions):
        for hp in (1, 2, 3):
            start()
            place(x, y)
            ram[s['hp']], ram[s['hurt']] = hp, 45
            call('collect')
            check({i})
            assert get('hp') == min(3, hp + (i//8 == 1)), (i, hp)
            assert get('hurt') == 45
            ram[s['hp']] = 1
            call('collect')
            check({i})
            assert get('hp') == 1, (i, hp)
    print('Only biscuits heal, one heart once, capped at three and preserving protection OK')

    # Visit every street in both directions. The three flags in each
    # street must be independent, even when a pickup occurs in mid-air.
    start()
    ram[s['ratHi']:s['ratHi']+16] = [255]*16
    taken = set()
    for kind in (1, 2, 0):
        for room in (reversed(range(8)) if kind == 2 else range(8)):
            i = 8*kind+room
            x, y = positions[i]
            place(x, y+(8 if kind == 0 else 16))
            ram[s['grounded']] = int(kind != 2)
            call('collect')
            taken.add(i)
            check(taken)
            assert ram[0xd401] == PITCHES[kind]
            ram[0xd401] = 0
            call('collect')
            check(taken)
            assert not ram[0xd401]
    place(GOAL-2, GROUND)
    tick(RIGHT)
    assert get('state') == 2 and get('hp') == 3
    check(set(range(24)))
    tick(SWAT)
    assert get('state') == 1 and word('worldX') == 0
    check(set())
    print('Independent counters, no repeats, full collection and restart OK')

    # Two continuous routes using only joystick input with enemies active.
    def walk_to(x):
        dx = x-word('worldX')
        for _ in range(abs(dx)//2):
            swat = SWAT if word('worldX') % SECTION == 40 else 0
            tick((RIGHT if dx > 0 else LEFT) | swat)
            assert get('grounded')
        assert word('worldX') == x

    def finish_street(room):
        base = room*SECTION
        for x in range(word('worldX'), min(base+SECTION, GOAL), 2):
            # Hold right while sliding down the wall in street 2
            # or falling at the final door, which only opens at ground level.
            if x in (960, GOAL-2):
                for t in range(160):
                    if word('feet') >= (672 if x == 960 else GROUND):
                        break
                    tick(RIGHT | (SWAT if x != 960 and t % 9 == 0 else 0))
            jump = x-base == 300 or (room in (2, 5) and x-base == 408)
            tick(RIGHT | (SWAT if x % 18 == 0 else 0) | (FIRE2 if jump else 0))
            assert word('worldX') == x+2, (room, x, word('feet'))
        assert word('feet') == GROUND and get('hp') == 3

    # Compare both routes in game ticks, independent of host CPU speed.
    # Neither route stops for a nap. Both start from the same spawn.
    start()
    collection = []
    for room, route in enumerate(LAUNCHES):
        begin = ticks
        base = room*SECTION
        for n, launch in enumerate((48, 146, *route)):
            walk_to(base+abs(launch))
            for t in range(24):
                tick((LEFT if launch < 0 else RIGHT) | (FIRE2 if t == 0 else 0))
                if get('grounded'):
                    break
            assert get('grounded') and word('feet') == 696-56*n, (room, n)
        walk_to(base+YARN_X[room])
        check({i for i in range(24) if i % 8 <= room})
        finish_street(room)
        collection.append(ticks-begin)
    assert get('state') == 2
    check(set(range(24)))
    print('Home with all 24 pickups and three hearts in a single run OK')

    # Stay on the pavement, jumping only the puddles and obstacles.
    start()
    pavement = []
    for room in range(8):
        begin = ticks
        finish_street(room)
        pavement.append(ticks-begin)
    assert get('state') == 2
    check(set())
    assert bytes(ram[terrain]) == files['L1COL']
    print('Home with no pickups, three hearts and unchanged collision map OK')
    for route, times in (('Pavement', pavement), ('All pickups', collection)):
        print(f'{route} ticks by street {times}, total {sum(times)} at 40 ticks/s')


if __name__ == '__main__':
    verify()
