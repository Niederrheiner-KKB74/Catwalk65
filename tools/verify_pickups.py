"""Exercise all 23 pickups and both routes in each level from the D81."""

from py65.devices.mpu6502 import MPU

from verify_loader import assets, install_level, symbols


LEFT, RIGHT, SWAT, FIRE2 = 4, 8, 16, 32
SECTION, GROUND, GOAL = 512, 744, 4048
COUNTERS = ('score', 'treats', 'yarn')
PITCHES = (48, 60, 72)
VALUES = (100, 300, 200)
KINDS = (0,)*10 + (1,)*5 + (2,)*8

# Expected floor offsets, independent of the art generator. X is local
# to a search sector. Y is absolute at the top of the visible item.
LEVEL1 = [(n, 192, 632) for n in range(8)] + [
    (0, 112, 688), (4, 112, 688),
    (0, 112, 456), (2, 112, 456), (4, 112, 344), (6, 112, 232), (7, 200, 176),
    (0, 320, 568), (1, 400, 512), (2, 112, 568), (3, 200, 512),
    (4, 296, 568), (5, 400, 512), (6, 112, 568), (7, 200, 512),
]
LEVEL2 = [(n, 88, 688) for n in range(8)] + [
    (1, 200, 632), (5, 200, 632),
    (0, 120, 456), (2, 120, 456), (4, 120, 344), (6, 120, 232), (7, 208, 176),
    (0, 328, 568), (1, 424, 512), (2, 120, 568), (3, 208, 512),
    (4, 304, 568), (5, 424, 512), (6, 120, 568), (7, 208, 512),
]

# Launch points from ledge two upwards. Negative numbers mean jump
# left. The first, third and fifth climbs lead to biscuits. The last
# two biscuits are on ledges nine and ten.
LAUNCHES = (
    (250, -268, -180),
    (250, 354),
    (-164, -84, 66),
    (250, -268),
    (250, -268, -180, -84, 66),
    (250, 354),
    (-164, -84, 66, 162, 258, -276, -180),
    (250, -268, -172, 154, 250, 346, -364, -268),
)


def verify(level, slots):
    print(f'LEVEL{level}')
    ending = 5 if level == 1 else 2
    files, s = assets(level), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    install_level(ram, files, s, level)
    terrain = slice(0x8500, 0x8500+len(files['L1COL']))
    ram[terrain] = files['L1COL']

    stuns = 0

    def call(name):
        nonlocal stuns
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            if cpu.pc == s['awardFoe']:
                stuns += 1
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
        assert get('lives') == 3
        assert {i for i in range(24) if get('got', i)} == taken
        for kind, name in enumerate(COUNTERS):
            assert get(name) == sum(KINDS[i] == kind for i in taken), (name, taken)
        assert word('points') == sum(VALUES[KINDS[i]] for i in taken)+50*stuns

    def start():
        nonlocal stuns
        stuns = 0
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

    # Addition preserves caller registers, carries through the low byte and
    # saturates at the largest five-digit score that fits in a word.
    points = s['points']
    for award, extra in (('awardFish', 100), ('awardBiscuit', 300),
                         ('awardYarn', 200), ('awardFoe', 50)):
        for total in (0, 255, 9999, 65534-extra, 65535-extra, 65536-extra, 65535):
            ram[points:points+2] = total.to_bytes(2, 'little')
            cpu.a, cpu.x, cpu.y = 63, 12, 57
            call(award)
            assert word('points') == min(total+extra, 65535)
            assert (cpu.a, cpu.x, cpu.y) == (63, 12, 57)

    # Check every score up to the pickup total in 50-point increments and
    # every decimal carry. High-byte sentinels detect stray glyph writes.
    ram[0x7d00:0x7d00+len(files['ACTORS'])] = files['ACTORS']
    digits = bytes(ram[s['msg4']:s['msg4']+10])
    hud = 0x9f02
    totals = [*range(0, 4101, 50), 9, 10, 99, 100, 255, 256, 999, 1000,
              9999, 10000, 32767, 32768, 65534, 65535]
    for template, offset in (('msg1', 46), ('retryMsg', 50), ('msg2', 26), ('msg3', 26), ('nextMsg', 26)):
        row = bytearray([0xa5]*80)
        row[::2] = bytes(ram[s[template]:s[template]+40])
        assert row[offset-2] == 28 and row[offset:offset+10:2] == digits[:1]*5
        for total in totals:
            ram[points:points+2] = total.to_bytes(2, 'little')
            ram[hud:hud+80] = row
            cpu.y = offset
            call('drawPoints')
            expected = row.copy()
            expected[offset:offset+10:2] = bytes(digits[int(c)] for c in f'{total:05d}')
            assert bytes(ram[hud:hud+80]) == expected, (template, total)
            assert word('points') == total
    print('Four score templates, 00000 through 65535, carry, saturation and registers OK')

    positions = [(room*SECTION+x, y) for room, x, y in slots]
    for i, (x, y) in enumerate(positions):
        assert (coord('fishX', i), coord('fishY', i)) == (x, y), i
    for room in range(8):
        i = get('pickupFirst', room)
        for slot, (sector, _, _) in enumerate(slots):
            if sector == room:
                assert i == slot
                i = get('pickupNext', i)
        assert i == 255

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
                assert get('hp') == 2 + (hit and KINDS[i] == 1), (i, dx, dy)
                assert ram[0xd401] == (PITCHES[KINDS[i]] if hit else 0), (i, dx, dy)
    print('23 positions, pickup limits, 16-bit rejection and three SID pitches OK')

    # A biscuit can heal during protection. Picking one up with nine
    # hearts still consumes it, even if Ami later returns with one heart.
    for i, (x, y) in enumerate(positions):
        for hp in (1, 5, 8, 9):
            start()
            ram[s['ratHi']:s['ratHi']+16] = [255]*16
            place(x, y)
            ram[s['hp']], ram[s['hurt']] = hp, 45
            call('collect')
            check({i})
            assert get('hp') == min(9, hp + (KINDS[i] == 1)), (i, hp)
            assert get('hurt') == 45
            ram[s['hp']] = 1
            call('collect')
            check({i})
            assert get('hp') == 1, (i, hp)
    print('Only biscuits heal, one heart once, capped at nine and preserving protection OK')

    # Visit each type out of order, including mid-air collections.
    start()
    ram[s['ratHi']:s['ratHi']+16] = [255]*16
    taken = set()
    for i in (*range(10, 15), *range(22, 14, -1), *range(10)):
        x, y = positions[i]
        kind = KINDS[i]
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
    assert get('state') == ending and get('hp') == 9 and word('points') == 4100
    check(set(range(23)))
    tick(SWAT)
    if level == 1:
        assert get('state') == 5
        call('returnTitle')
    assert get('state') == 0 and word('worldX') == 0
    tick()
    tick(SWAT)
    assert get('state') == 1 and word('worldX') == 0
    check(set())
    print('Independent counters, no repeats, 4100 pickup points and restart OK')

    # Two continuous routes using only joystick input with enemies active.
    def walk_to(x):
        dx = x-word('worldX')
        for _ in range(abs(dx)//2):
            swat = SWAT if word('worldX') % SECTION == 40 else 0
            tick((RIGHT if dx > 0 else LEFT) | swat)
            assert get('grounded')
        assert word('worldX') == x

    def finish_sector(room):
        base = room*SECTION
        for x in range(word('worldX'), min(base+SECTION, GOAL), 2):
            # Hold right while sliding down the wall in sector 2
            # or falling at the final door, which only opens at ground level.
            if x in (960, GOAL-2):
                for t in range(160):
                    if word('feet') >= (672 if x == 960 else GROUND):
                        break
                    tick(RIGHT | (SWAT if x != 960 and t % 9 == 0 else 0))
            jump = x-base == 300 or (room in (2, 5) and x-base == 408)
            tick(RIGHT | (SWAT if x % 18 == 0 else 0) | (FIRE2 if jump else 0))
            assert word('worldX') == x+2, (room, x, word('feet'))
        assert word('feet') == GROUND and 0 < get('hp') <= 9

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
            # The opening jumps already collect the fish in both layouts.
            for sector, x, y in slots[10:]:
                if sector == room and y+16 == word('feet'):
                    walk_to(base+x)
        check({i for i, (sector, _, _) in enumerate(slots) if sector <= room})
        finish_sector(room)
        collection.append(ticks-begin)
    assert get('state') == ending and get('hp') == 9 and word('points') == 4200
    check(set(range(23)))
    print('Home with all 23 pickups,', get('hp'), 'hearts and', word('points'), 'points OK')

    # Stay on the pavement, jumping only the puddles and obstacles.
    start()
    pavement = []
    for room in range(8):
        begin = ticks
        finish_sector(room)
        pavement.append(ticks-begin)
    assert get('state') == ending
    check(set())
    assert bytes(ram[terrain]) == files['L1COL']
    print('Home with no pickups and unchanged collision map OK')
    for route, times in (('Pavement', pavement), ('All pickups', collection)):
        print(f'{route} ticks by sector {times}, total {sum(times)} at 40 ticks/s')


if __name__ == '__main__':
    verify(1, LEVEL1)
    verify(2, LEVEL2)
