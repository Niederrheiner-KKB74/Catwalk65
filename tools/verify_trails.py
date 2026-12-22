"""Cross the forest, yards and garden on joystick input at PAL pace.

Run from build/. The replay uses the same 40 Hz input as Xemu. The DMA
model handles level and room copies. Physics and transitions use real code.
"""
from verify_pace import view
from verify_route import Street, UP, DOWN, RIGHT, PAW, HALF, SECOND, route_keys


JUMPS = {
    1: (46, 87, 146, 317, 367, 390, 407, 569, 609, 669),
    2: (36, 79, 109, 151, 307, 367, 390, 407, 424, 441, 643, 758, 973, 1016),
    4: (28, 172, 216, 493, 564, 642, 688, 723, 752, 804, 1018),
}
CLIMBS = {1: (835, 919), 2: (677, 733), 4: (88, 148)}
FINISH = {1: 1123, 2: 1129, 4: 1118}


def trail_keys(level, t):
    """Advance, swat or jump, then climb one lane without diagonal input."""
    start, stop = CLIMBS[level]
    if start <= t < stop:
        return UP
    if level == 4 and (413 <= t < 493 or 510 <= t < 564):
        return 0  # wait on the bank, then ride without walking
    if t >= FINISH[level]:
        return 0
    return RIGHT | PAW*(t % 10 < 4) | UP*any(0 <= t-j < 4 for j in JUMPS[level])


def visit(a, n):
    get, word = a.get, a.word
    assert get('worldId') == n and get('state') == 1
    assert word('worldX') == 0 and word('feet') == 744
    assert word('timeLeft') == 390 and get('lives') == 3 and not get('rested')
    assert get('trailBank') == (0 if n == 3 else n+5)
    crossed = False
    kicks = climb = t = 0
    section = HALF + SECOND
    drops = []
    left, top = 0, 568
    for _ in range(6000):
        before, y = get('grounded'), word('feet')
        keys = route_keys(t % section, 1+t//section) if n == 3 else trail_keys(n, t)
        a.set('keys', keys)
        if n in CLIMBS and 1304 <= word('worldX') <= 1352 and get('grounded'):
            assert get('escapeStep') == 10 and y == {1:584, 2:472, 4:528}[n]
            crossed = True
        a.call('palFrame')
        if get('worldId') != n or get('homeMode'):
            t += 1
            break
        if before and not get('grounded'):
            takeoff = (left, top, y)
        if not before and get('grounded') and word('feet') > takeoff[2]:
            drops.append(word('feet')-takeoff[1])
            assert 0 <= word('worldX')-takeoff[0] <= 296
        a.call('projectFrame')
        left, top, feet, dx = view(get, word)
        assert 32 <= feet-top <= 189, (n, t, feet, top)
        assert 0 <= word('worldX')+dx-left <= 296
        assert get('state') == 1 and get('lives') == 3
        assert get('hp') == 9 and get('surface') != 3, (n, t, word('worldX'), feet)
        if get('phase'):
            kicks += get('kickTicks') == 13
            climb += bool(get('climbing'))
            t += 1
    else:
        raise AssertionError((n, t, word('worldX'), word('feet')))
    if n in CLIMBS:
        assert crossed, (n, 'bridge skipped')
    # Each landing needs the full eight-pixel strip on the last grounded frame.
    assert drops and min(drops) >= 8 and max(drops) <= 192, (n, drops)
    assert t == FINISH.get(n, 4360), (n, t)
    assert kicks == (2, 4, 12, 0)[n-1], (n, kicks)
    if n in CLIMBS:
        start, stop = CLIMBS[n]
        assert climb == stop-start-1, (n, climb)
    print(f'World {n}: {t} ticks, {kicks} kicks, {climb} climbing ticks, '
          f'{len(drops)} visible descents, {word("points")} points, {get("hp")} hearts')


def retry_baskets(a):
    for n in CLIMBS:
        a.reset()
        a.cpu.a = n
        a.call('startWorld')
        a.place(1012, 744)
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
        assert (a.word('worldX'), a.word('feet')) == (1012, 744)
        assert a.word('camera') == 884 and a.get('room') == 1
        assert a.get('hp') == 9 and a.word('timeLeft') == 390
    print('All three short-world nap and retry points OK')


def trail_items(a):
    # Exercise the compact source -> sparse chip slot mapping even for
    # alternate paths missed by the through route. Take each reward twice.
    for n, bank in ((1, 'WOOD'), (2, 'COURT'), (4, 'GROVE')):
        a.reset()
        a.cpu.a = n
        a.call('startWorld')
        a.set('hp', 7)
        a.set('hurt', 64)
        offset = 0
        for slot in (*range(10), 20, 21, *range(30, 35)):
            size = 128 if slot < 20 else 256
            dst = 0x55a00 + (128*slot if slot < 20 else 256*(slot-10))
            for phase in range(4):
                a.set('timer', phase*8)
                a.cpu.x = slot
                a.call('animateLoot')
                src = 0xcc00 + 3072*phase + offset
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
        assert offset == 3072 and a.word('points') == 2600 and a.get('hp') == 9
    print('51 trail pickups, 204 animated poses, two hearts per world and no repeat awards OK')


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
    trail_items(a)


if __name__ == '__main__':
    verify()
