"""Exercise all 46 CWLV slots and the 23 playable street pickups from the D81."""

from verify_loader import TERRAIN
from verify_route import Street


LEFT, RIGHT, SWAT, FIRE2 = 4, 8, 16, 32
SECTION, GROUND, GOAL = 512, 744, 4048
COUNTERS = ('score', 'treats', 'coils')
PITCHES = (48, 60, 72)
VALUES = (100, 300, 200)
KINDS = (0,)*20 + (1,)*10 + (2,)*16

# Expected floor offsets, independent of the art generator. X is local
# to a search sector. Y is absolute at the top of the visible item.
LEVEL1 = [(n, 160, 480) if n in (1,5) else (n, 192, 632) for n in range(8)] + [
    (0, 112, 688), (4, 112, 688),
    (0, 136, 480), (1, 352, 512), (4, 136, 480), (5, 376, 432), (7, 112, 624),
    (0, 104, 480), (1, 304, 456), (2, 112, 568), (3, 216, 568),
    (4, 104, 480), (5, 304, 320), (6, 112, 568), (7, 216, 568),
]
LEVEL2 = [(n, 160, 480) if n==1 else (n, 88, 688) for n in range(8)] + [
    (1, 200, 632), (5, 200, 632),
    (0, 136, 480), (1, 424, 568), (4, 136, 480), (5, 328, 432), (2, 216, 624),
    (0, 104, 480), (1, 304, 456), (2, 120, 568), (3, 224, 568),
    (4, 104, 480), (5, 304, 320), (6, 120, 568), (7, 224, 568),
]


def pickup_seams(game):
    """Check all playable X intervals and both lists at a 512px seam."""
    get, word = game.get, game.word
    checked = 0
    for world in range(1, 5):
        game.reset()
        game.cpu.a = world
        game.call('startWorld')
        if world == 2:
            # Stay west of X=1024 for the entire pickup, then cross back.
            game.place(996, 656)
            game.put('camera', 864)
            game.tick(RIGHT, 4)
            assert not get('got', 10)
            game.tick(RIGHT)
            assert word('worldX') == 1006 and get('room') == 1
            assert get('got', 10) and word('points') == 100
            game.tick(RIGHT, 10)
            game.tick(LEFT, 10)
            assert get('got', 10) == 1 and word('points') == 100

        # Isolate each horizontal interval from enemies and covered food.
        for key, size, value in (('covered', 24, 0), ('fruitState', 13, 10),
                                 ('ratHi', 32, 255), ('got', 48, 1)):
            game.ram[game.s[key]:game.s[key]+size] = [value]*size
        game.set('surface', 0)
        for room in range(8):
            slot = get('pickupFirst', room)
            while slot != 255:
                x = get('fishX', slot) + 256*get('fishXHi', slot)
                y = get('fishY', slot) + 256*get('fishYHi', slot)
                assert x//SECTION == room
                for dx in range(-19, 13):
                    game.ram[game.s['got']+slot] = 0
                    game.place(x+dx, y+8)
                    game.call('collect')
                    assert get('room') == (x+dx)//SECTION
                    assert get('got', slot) == int(-18 <= dx < 12), (world, slot, x, dx)
                game.ram[game.s['got']+slot] = 1
                checked += 1
                slot = get('pickupNext', slot)

    # Move one fish to the final tile of a section in test RAM only.
    # Check that a miss in the new section (even if empty) falls back
    # to the old list, including the final pixel of the reach window.
    game.reset()
    game.cpu.a = 2
    game.call('startWorld')
    game.set('fishX', 248)
    game.set('fishXHi', 1)
    for first in (get('pickupFirst', 1), 255):
        game.ram[game.s['pickupFirst']+1] = first
        for x in (514, 515, 516):
            game.set('got', 0)
            game.place(x, 696)
            game.call('collect')
            assert get('got') == int(x <= 515), (x, first)
    print(f'{checked} playable pickups, all 30 X positions, both edges and seam fallback OK')


def verify(level, slots):
    print('World 3 (street)')
    game = Street(level, campaign=True)
    s, files, cpu, ram = game.s, game.files, game.cpu, game.ram

    street = files['L1COL']
    assert len(street) == 0x400

    stuns = pushes = 0

    def call(name):
        nonlocal stuns, pushes
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            if cpu.pc == s['awardPot']:
                pushes += 1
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
        actual = {i for i in range(48) if get('got', i)}
        assert actual == taken, (taken, word('worldX'), word('feet'), actual)
        for kind, name in enumerate(COUNTERS):
            assert get(name) == sum(KINDS[i] == kind for i in taken), (name, taken)
        assert word('points') == sum(VALUES[KINDS[i]] for i in taken)+50*stuns+10*pushes

    def start():
        nonlocal stuns, pushes
        stuns = pushes = 0
        call('reset')
        for label in ('timer', 'keys', 'last', 'edge', 'surface'):
            ram[s[label]] = 0
        check(set())
        # Isolate the original collection bounds from the covering pots.
        ram[s['covered']:s['covered']+24] = [0]*24

    ticks = 0

    def tick(keys=0):
        nonlocal ticks
        ticks += 1
        ram[s['keys']] = keys
        call('sampleInput')
        call('tick')

    def enter_gardens():
        # Inspect the old counters before the last step. The new map owns
        # fresh pickup flags but keeps Ami's health, lives and score.
        assert get('worldId') == 3 and word('worldX') == GOAL-2
        assert bytes(ram[TERRAIN]) == street
        run = get('lives'), get('hp'), word('points')
        tick(RIGHT)
        game.read_results()
        assert get('state') == 1 and get('worldId') == 4 and word('worldX') == 0
        assert (get('lives'), get('hp'), word('points')) == run
        assert bytes(ram[TERRAIN]) == files['GROVE'][0xc300:0xc300+len(files['L1COL'])]
        assert not any(get('got', i) for i in range(46))
        assert not any(get(name) for name in COUNTERS)

    # Addition preserves caller registers, carries through the low byte and
    # saturates at the largest five-digit score that fits in a word.
    points = s['points']
    for award, extra in (('awardPot', 10), ('awardFish', 100), ('awardBiscuit', 300),
                         ('awardCoil', 200), ('awardFoe', 50)):
        for total in (0, 255, 9999, 65534-extra, 65535-extra, 65536-extra, 65535):
            ram[points:points+2] = total.to_bytes(2, 'little')
            cpu.a, cpu.x, cpu.y = 63, 12, 57
            call(award)
            assert word('points') == min(total+extra, 65535)
            assert (cpu.a, cpu.x, cpu.y) == (63, 12, 57)

    # Check every score up to the pickup total in 10-point increments and
    # every decimal carry. High-byte sentinels detect stray glyph writes.
    # After loading, the scenery tables and moving paths occupy the
    # two legacy rat poses. Only install the original HUD and strips.
    ram[0x7d00:0x8000] = files['ACTORS'][:768]
    digits = bytes(ram[s['msg4']:s['msg4']+10])
    hud = 0x9f02
    totals = [*range(0, 8601, 10), 9, 10, 99, 100, 255, 256, 999, 1000,
              9999, 10000, 32767, 32768, 65534, 65535]
    for template, offset in (('msg1', 46), ('retryMsg', 50), ('msg2', 26), ('msg3', 26)):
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
    for room in range(16):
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
                ram[s['ratHi']:s['ratHi']+32] = [255]*32
                ram[s['hp']] = 2
                place(x+dx, y+dy)
                ram[0xd401] = 0
                call('collect')
                hit = -18 <= dx < 12 and 0 <= dy < 30
                # An exact page alias can now coincide with another item.
                hits = {j for j, (u, v) in enumerate(positions)
                        if -18 <= x+dx-u < 12 and 0 <= y+dy-v < 30}
                assert (i in hits) == hit and len(hits) <= 1
                check(hits)
                kind = KINDS[next(iter(hits))] if hits else None
                assert get('hp') == 2 + (kind == 1), (i, dx, dy)
                assert ram[0xd401] == (PITCHES[kind] if hits else 0), (i, dx, dy)
    print('46 positions, pickup limits, 16-bit rejection and three SID pitches OK')

    # A biscuit can heal during protection. Picking one up with nine
    # hearts still consumes it, even if Ami later returns with one heart.
    for i, (x, y) in enumerate(positions):
        for hp in (1, 5, 8, 9):
            start()
            ram[s['ratHi']:s['ratHi']+32] = [255]*32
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
    ram[s['ratHi']:s['ratHi']+32] = [255]*32
    taken = set()
    for i in (*range(20, 30), *range(45, 29, -1), *range(20)):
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
    assert get('hp') == 9 and word('points') == 8200
    check(set(range(46)))
    ram[s['hp']], ram[s['lives']] = 6, 2
    enter_gardens()
    call('returnTitle')
    assert get('state') == 0 and get('homeMode') == 1
    ram[s['selectWorld']] = 3
    tick()
    assert get('state') == 1 and get('worldId') == 3 and word('worldX') == 0
    assert bytes(ram[TERRAIN]) == files['L1COL']
    check(set())
    print('Independent counters, no repeats, 8200 pickup points and restart OK')

    # All playable items on a single life. The five hidden biscuits need actual
    # swats here. No position, item, health or enemy edits after reset.
    start()
    call('reset')

    def walk(x):
        goal = base+x
        for t in range(360):
            if word('worldX') == goal:
                return
            tick((RIGHT if goal > word('worldX') else LEFT) | SWAT*(t % 9 == 0))
        raise AssertionError((room, goal, word('worldX'), word('feet')))

    def leap(x, y):
        walk(abs(x))
        for t in range(36):
            tick((RIGHT if x >= 0 else LEFT) | FIRE2*(t == 0))
            if get('grounded'):
                break
        assert get('grounded') and word('feet') == y, (room, x, y, word('worldX'), word('feet'))

    def garden(vine, treat):
        walk(vine)
        for _ in range(72):
            tick(1)
        assert word('feet') == 448 and get('grounded')
        walk(treat)
        walk(vine)
        assert 32 <= word('feet')-word('cameraY') and 584+8-word('cameraY') <= 200
        for _ in range(68):
            tick(2)
        assert word('feet') == 584

    def cradle():
        # Enter the bookshop from the high sill on the left. Both jumps
        # and the full 128px crossing use ordinary joystick input.
        assert (word('worldX'), word('feet')) == (base-48, 584)
        for _ in range((108-get('swingClock')) % 128):
            tick()
        for t in range(20):
            tick(RIGHT | FIRE2*(t == 0))
        assert get('grounded') and word('feet') == 544
        on_board = word('worldX')
        for _ in range(62):
            tick()
            assert get('grounded') and word('feet') == 544
        assert word('worldX') == on_board+128 and not get('got', room)
        for t in range(18):
            tick(RIGHT | FIRE2*(t == 0))
        assert get('grounded') and word('feet') == 488 and get('got', room)
        # Drop to the shop awning and proceed to the alley.
        tick(2)
        tick(2 | SWAT)
        for _ in range(22):
            tick()
        assert get('grounded') and word('feet') == 552
        for y in (584,640):
            tick(2)
            tick(2 | SWAT)
            for _ in range(20):
                tick()
            assert get('grounded') and word('feet') == y

    for room in range(GOAL//SECTION+1):
        base = room*SECTION
        if room % 4 == 1:
            cradle()
        else:
            leap(48, 696)
            leap(138, 640)
        kind = room % 4
        if kind == 0:
            walk(192)
            walk(152)
            for _ in range(130):
                tick(1)
            assert word('feet') == 496, (room, word('feet'))
            walk(100)
            walk(112)
            tick(FIRE2)
            for _ in range(21):
                tick()
            assert word('feet') == 448
            walk(132)
            walk(94)
            for _ in range(16):
                tick()
            assert word('feet') == 496
            walk(146)
        elif kind == 1:
            walk(248)
            for i in range(56 if room%8 == 1 else 90):
                tick(RIGHT | FIRE2*(i in ((0, 10, 27) if room%8 == 1 else (0, 10, 27, 44, 61))))
            assert word('feet') == (472 if room%8 == 1 else 336)
            # Clear the line of pots before returning to the grating.
            walk(462)
            walk(330)
            tick(2)
            tick(2 | SWAT)
            assert not get('grounded') and not get('attack')
            if room%8 == 5:
                for _ in range(22):
                    tick()
                walk(386)
        elif kind == 2:
            walk(198)
            leap(-164, 584)
            walk(112)
            garden(136, 112)
            walk(236)
            tick()
            tick(SWAT)
            for _ in range(12):
                tick()
            leap(240, 584)
            leap(312, 528)
        else:
            leap(232, 584)
            walk(216)
            if room%8 == 7:
                garden(176, 160)
                # Backtrack to the sill and its supporting awning.
                walk(108)
                tick(FIRE2)
                for _ in range(24):
                    tick()
                assert word('feet') == 584, word('feet')
                tick(SWAT)
                for _ in range(18):
                    tick()
                tick(2)
                tick(2 | SWAT)
                for _ in range(18):
                    tick()
                leap(232, 584)
            leap(244, 584)
        if kind == 0:
            leap(352, 584)
            walk(464)
        else:
            walk(min(512, GOAL-2-base))
        assert get('district') == 0 and bytes(ram[TERRAIN]) == street
        assert get('hp') and get('lives') == 3
        check({i for i, (n, _, _) in enumerate(slots) if n <= room})
    assert sum(get('got', i) for i in range(46)) == 23
    enter_gardens()
    print('Gardens after all 23 playable street pickups,', get('hp'), 'hearts and', word('points'), 'points OK')


if __name__ == '__main__':
    pickup_seams(Street(1, campaign=True))
    verify(1, [(n+side*8,x,y) for a,b in ((0,10),(10,15),(15,23))
               for side,items in enumerate((LEVEL1,LEVEL2)) for n,x,y in items[a:b]])
