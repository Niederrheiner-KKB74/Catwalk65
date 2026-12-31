"""Cross the forest, yards and garden on joystick input at PAL pace.

Run from build/. The replay uses the same 40 Hz input as Xemu. The DMA
model handles level and room copies. Physics and transitions use real code.
"""
from copy import copy

from verify_chapters import wait_chapter
from verify_pace import view
from verify_route import Street, UP, DOWN, LEFT, RIGHT, PAW, STREET_TICKS, route_keys


JUMPS = {
    1: (110, 192, 317, 367, 390, 407, 569, 609, 669, 874, 960, 1143, 1233,
        1398, 1420, 1450, 1480, 1680, 1720, 1786, 1957, 2009, 2042),
    2: (36, 79, 234, 320, 369, 447, 464, 481, 498, 515, 716, 829, 1044,
        1082, 1222, 1248, 1275, 1303, 1514, 1600, 1638, 1663, 1881,
        1915, 2044, 2275, 2310),
    4: (28, 172, 216, 493, 564, 642, 688, 723, 752, 804, 1018, 1136, 1237,
        1514, 1600, 1940, 1978, 2010, 2048, 2104, 2277),
}
CLIMBS = {1: ((1041,1121),), 2: ((751,807),(1966,2022)),
          4: ((88,148),(1162,1219),(1657,1714))}
WAITS = {1: ((131,192),(853,874),(895,960)),
         2: ((174,234),(255,320),(1397,1514),(1535,1600)),
         4: ((413,493),(510,564),(1370,1514),(1535,1600))}
FINISH = {1: 2157, 2: 2418, 4: 2418}


# Explore alternate lines from the actual route, before resuming the
# unmodified through run. Each recipe specifies the start tick, pickup
# slot and joystick inputs with their durations in simulation ticks.
LEAP, DROP = UP | RIGHT, DOWN | PAW
DETOURS = {
    1: {
        46: (0, ((LEAP,1),(RIGHT,27),(UP | LEFT,1),(LEFT,17),(0,10))),
        213: (20, ((LEAP,1),(RIGHT,15),(PAW,1),(0,16),(DROP,1),(0,15))),
        274: (30, ((UP,52),(0,2),(LEAP,1),(RIGHT,22))),
        520: (3, ((LEFT,10),)),
        999: (32, ((LEAP,1),(RIGHT,18))),
        1297: (21, ((RIGHT,2),(PAW,1),(0,16),(DROP,1),(0,15))),
        1533: (9, ((DOWN,2),(DROP,1),(0,15))),
    },
    2: {
        109: (20, ((LEFT,8),(PAW,1),(0,16),(DROP,1),(0,20))),
        1082: (6, ((RIGHT,8),)),
        1130: (21, ((RIGHT,2),(PAW,1),(0,16),(DROP,1),(0,15))),
        2243: (14, ((LEFT,8),)),
    },
    4: {
        158: (20, ((RIGHT,1),(PAW,1),(0,16),(DROP,1),(0,24))),
        1218: (21, ((RIGHT,1),(PAW,1),(0,16),(DROP,1),(0,20))),
    },
}


def detour(game, level, t):
    slot, inputs = DETOURS[level][t]
    alt = copy(game)
    alt.cpu = copy(game.cpu)
    # These branches only read Attic RAM. All mutable CPU state and
    # chip memory, including the DMA descriptors, belong to the copy.
    alt.cpu.memory = alt.ram = copy(game.ram)
    for keys, duration in inputs:
        alt.tick(keys, duration)
    assert alt.get('got', slot) and alt.get('hp') == 9, (level, slot)
    if level == 1 and slot == 0:
        # The first branch is optional. Its chestnut falls while Ami
        # springs to the fish, leaving the low path clear.
        assert alt.get('fruitState', 6) == 9 and alt.get('fruitDanger', 6)
    return slot


def trail_keys(level, t):
    """Advance, swat or jump, climb the vines, and release to ride."""
    if any(start <= t < stop for start, stop in CLIMBS[level]):
        return UP
    if t >= FINISH[level] or any(start <= t < stop for start, stop in WAITS[level]):
        return 0
    return RIGHT | PAW*(t % 10 < 4) | UP*any(0 <= t-j < 4 for j in JUMPS[level])


def visit(a, n):
    get, word = a.get, a.word
    assert get('worldId') == n and get('state') == 1
    assert word('worldX') == 0 and word('feet') == 744
    assert word('timeLeft') == 390 and get('lives') == 3 and not get('rested')
    assert get('trailBank') == (0 if n == 3 else n+5)
    crossed = set()
    rides, reached = set(), set()
    warnings = [0]*7
    pickups = {*range(16), 20, 21, *range(30,37)}
    kicks = climb = t = 0
    drops = []
    left, top = 0, 568
    for _ in range(6000):
        before, y, x = get('grounded'), word('feet'), word('worldX')
        if n in DETOURS and get('phase') != 4:
            if t in DETOURS[n]:
                reached.add(detour(a, n, t))
            if t == FINISH[n]-1:
                reached.update(i for i in pickups if get('got', i))
        keys = route_keys(t) if n == 3 else trail_keys(n, t)
        a.set('keys', keys)
        half, local_x = divmod(x,2048)
        if n in CLIMBS and 1304 <= local_x <= 1352 and get('grounded'):
            assert get('escapeStep',half) == 10 and y == {1:584, 2:472, 4:528}[n]
            crossed.add(half)
        a.call('palFrame')
        if get('chapterFrames') == 255:
            a.read_results()
        if get('worldId') != n or get('homeMode'):
            t += 1
            break
        if before and not get('grounded'):
            takeoff = (left, top, y)
        if not before and get('grounded') and word('feet') > takeoff[2]:
            drops.append(word('feet')-takeoff[1])
            assert 8 <= drops[-1] <= 192, (n, t, word('worldX'), drops[-1])
            assert 0 <= word('worldX')-takeoff[0] <= 296
        a.call('projectFrame')
        left, top, feet, dx = view(get, word)
        assert 32 <= feet-top <= 189, (n, t, feet, top)
        assert 0 <= word('worldX')+dx-left <= 296
        assert get('state') == 1 and get('lives') == 3
        assert get('hp') == 9 and get('surface') != 3, (n, t, word('worldX'), feet)
        if get('phase'):
            if n == 1:
                # Count simulation ticks with a fully visible warning,
                # including camera interpolation during the approach.
                for i in range(6,13):
                    if get('fruitState',i) >= 226:
                        u = get('fruitX',i) + 256*get('fruitPage',i) - left
                        v = 512 + get('fruitFeet',i) - 16 - top
                        if 0 <= u <= 304 and 8 <= v <= 184:
                            warnings[i-6] += 1
            if not keys and before and get('grounded') and word('worldX') != x:
                rides.add(get('rideId'))
            kicks += get('kickTicks') == 13
            climb += bool(get('climbing'))
            t += 1
    else:
        raise AssertionError((n, t, word('worldX'), word('feet')))
    if n in CLIMBS:
        assert crossed == {0,1}, (n, 'bridge skipped', crossed)
        assert reached == pickups, (n, 'unreachable', pickups-reached)
    if n == 1:
        # The six through-route warnings must leave at least the 0.6 s
        # reaction window tested with left/right input in verify_fruit.
        assert warnings[0] == 0 and min(warnings[1:]) >= 24, warnings
    # Each landing needs the full eight-pixel strip on the last grounded frame.
    assert drops and min(drops) >= 8 and max(drops) <= 192, (n, drops)
    assert t == FINISH.get(n, STREET_TICKS), (n, t)
    assert kicks == (2, 4, 6, 0)[n-1], (n, kicks)
    assert rides == {1:{0,1}, 2:{2,5}, 3:{3,6}, 4:{4,7}}[n], (n, rides)
    if n in CLIMBS:
        assert climb == {1:79, 2:110, 4:169}[n], (n, climb)
    print(f'World {n}: {t} ticks, {kicks} kicks, {climb} climbing ticks, '
          f'{len(drops)} visible descents, {word("points")} points, {get("hp")} hearts')


def retry_baskets(a):
    for n in CLIMBS:
        a.reset()
        a.cpu.a = n
        a.call('startWorld')
        a.place(2036, 744)
        a.tick(DOWN, 31)
        assert not a.get('rested')
        a.tick(DOWN)
        assert a.get('rested')
        a.put('timeLeft', 1)
        a.set('subSecond', 39)
        a.tick()
        assert a.get('state') == 4 and a.get('lives') == 2
        a.tick(PAW)
        assert a.get('state') == 1 and a.get('worldId') == n
        assert (a.word('worldX'), a.word('feet')) == (2036, 744)
        assert a.word('camera') == 1908 and a.get('room') == 3
        assert a.get('hp') == 9 and a.word('timeLeft') == 390
        # On a retry Ami starts at ground level. Reach the next dry bank
        # on foot or on the rail, regardless of its phase after the nap.
        approach = {
            1: ((12,167), (42,126), 287),
            2: ((4,30,57,85), (0,0), 180),
            4: ((1,101), (26,83), 237),
        }
        jumps, (start,stop), duration = approach[n]
        for t in range(duration):
            key = UP if start<=t<stop else RIGHT | PAW*(t%10<4) | UP*(t in jumps)
            a.tick(key)
            assert a.get('hp') == 9 and a.get('surface') != 3, (n,t,a.word('worldX'),a.word('feet'))
        if n == 1:
            assert a.word('worldX') >= 2410 and a.get('grounded'), (a.word('worldX'),a.word('feet'))
        else:
            a.tick(0,20)
            assert 2390 <= a.word('worldX') <= 2400 and a.get('grounded'), (n,a.word('worldX'),a.word('feet'))
            a.tick(0, (106-a.get('swingClock')) % 128)
            a.tick(UP | RIGHT)
            a.tick(RIGHT,20)
            a.tick(0,65)
            assert a.word('feet') == 696 and a.get('grounded')
            a.tick(UP | RIGHT)
            a.tick(RIGHT,27)
            assert 2576 <= a.word('worldX') < 2672 and a.get('grounded')
        assert a.get('hp') == 9
    print('Three trail naps, retries and dry routes from the basket to the next bank OK')


def courtyard_wall(a):
    # A late approach drops to the bottom of the shaft. Check that the
    # player can stop, then climb at a range of tempos without a run-up.
    for gap in range(14,32):
        a.reset()
        a.cpu.a = 2
        a.call('startWorld')
        a.place(760,744)
        a.put('camera',616)
        a.tick(RIGHT,25)
        assert a.get('grounded') and a.word('feet') == 744
        for _ in range(5):
            a.tick(RIGHT | UP,4)
            a.tick(RIGHT,gap-4)
        a.tick(RIGHT,20)
        assert 808 <= a.word('worldX')+12 < 920 and a.word('feet') == 472, gap
        assert a.get('grounded') and a.get('hp') == 9, gap
    print('Courtyard shaft from rest, 18 jump intervals from 14 to 31 ticks OK')


def trail_items(a):
    # Exercise the compact source -> sparse chip slot mapping even for
    # alternate paths missed by the through route. Take each reward twice.
    for n, bank in ((1, 'TREE'), (2, 'LOFT'), (4, 'ROSE')):
        a.reset()
        a.cpu.a = n
        a.call('startWorld')
        a.set('hp', 7)
        a.set('hurt', 64)
        offset = 0
        for slot in (*range(16), 20, 21, *range(30, 37)):
            size = 128 if slot < 20 else 256
            dst = 0x55a00 + (128*slot if slot < 20 else 256*(slot-10))
            for phase in range(4):
                a.set('timer', phase*8)
                a.cpu.x = slot
                a.call('animateLoot')
                src = 0x4000 + 0x1100*phase + offset
                actual = bytes(a.ram[dst:dst+size])
                assert actual == a.files[bank][src:src+size], (n, slot, phase)
            offset += size
            x = a.get('fishX', slot) + 256*a.get('fishXHi', slot)
            y = a.get('fishY', slot) + 256*a.get('fishYHi', slot)
            a.place(x, y+size//16)
            before = a.word('points')
            if slot in (20,21):
                a.call('collect')
                assert not a.get('got',slot) and a.word('points') == before
                a.ram[a.s['fruitState']+slot-20] = 10
            a.call('collect')
            a.call('collect')
            value = 100 if slot < 20 else 300 if slot < 30 else 200
            assert a.word('points') == before+value and a.get('got', slot) == 1, (n, slot)
        assert offset == 0x1100 and a.word('points') == 3600 and a.get('hp') == 9
    print('75 trail pickups, 300 animated poses, two hearts per world and no repeat awards OK')


def verify():
    a = Street(1, campaign=True)
    a.call('beginRound')
    assert a.get('homeMode') == 1 and a.get('homeLight') == 0
    assert a.word('worldX') == 68 and a.word('feet') == 707 and 168 <= a.get('homePose') <= 171
    watched = []
    lights, waking, walking, gone = set(), False, False, False
    for i in range(300):
        a.set('keys', PAW if i == 2 else 0)
        a.call('palFrame')
        if a.get('homeMode') == 0:
            break
        lights.add(a.get('homeLight'))
        assert a.word('timeLeft') == 390
        x, pose = a.word('worldX'), a.get('homePose')
        phase = a.get('homeLight')
        if phase in (6,7,4):
            assert x == 236 and a.get('homeClock') >= 206
            if phase not in watched:
                watched.append(phase)
        if x == 68 and pose == 0:
            assert len(lights) > 1
            waking = True
        if x > 68 and 1 <= pose <= 8:
            assert waking
            walking = True
        if pose == 255:
            assert walking and x == 236 and 4 in lights
            gone = True
    assert lights == set(range(5)) | {6,7} and watched == [6,7,4] and gone, lights
    for n in range(1, 5):
        wait_chapter(a, n)
        score = a.word('points')
        visit(a, n)
        assert a.word('points') > score
    assert a.get('state') == 2 and a.get('homeMode') == 3
    a.set('keys', 0)
    a.call('palFrame')
    assert a.get('worldId') == 4 and a.get('homeLight') == 5 and a.word('worldX') == 58
    a.set('keys', PAW)
    a.call('palFrame')
    assert a.get('state') == 0 and a.get('homeMode') == 1
    assert a.word('points') == 0
    print('Home, departure, four worlds, homecoming and fresh title OK')
    retry_baskets(a)
    courtyard_wall(a)
    trail_items(a)


if __name__ == '__main__':
    verify()
