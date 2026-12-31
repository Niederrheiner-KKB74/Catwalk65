"""One continuous joystick-only playthrough collecting every item. Run in build/."""
import struct
from verify_route import Street, UP, DOWN, LEFT, RIGHT, JUMP, PAW
from verify_trails import DETOURS, FINISH, trail_keys
from xemu_smoke import street_keys


def drop(wait):
    return [DOWN, DOWN | PAW] + [0]*wait


def street():
    """Both shopping streets, including all five covered biscuits and the café."""
    def walk(ticks):
        direction = RIGHT if ticks > 0 else LEFT
        return [direction | (PAW if t % 9 == 0 else 0) for t in range(abs(ticks))]

    def leap(ticks):
        direction = RIGHT if ticks > 0 else LEFT
        return [direction | JUMP] + [direction]*(abs(ticks)-1)

    start = walk(24) + leap(18) + walk(27) + leap(16)
    bakery = (start + walk(11) + walk(-20) + [UP]*130 + walk(-26) + walk(6)
              + [JUMP] + [0]*21 + walk(10) + walk(-19) + [0]*16
              + walk(26) + walk(103) + leap(23) + walk(33))
    ride = leap(20) + [0]*62 + leap(18) + drop(22) + drop(20)*2
    alley = walk(46) + leap(10) + leap(17)
    pots = leap(29) + walk(90) + walk(-66)
    climb = (leap(18) + walk(27) + leap(16) + walk(14) + walk(-17) + leap(-16)
             + walk(-10) + walk(12) + [UP]*72 + walk(-12) + walk(12) + [DOWN]*68
             + walk(50) + [0, PAW] + [0]*12 + walk(2) + leap(16) + walk(20)
             + leap(16) + walk(87))
    roof = start + walk(31) + leap(16) + walk(-24)
    last = (walk(-20) + [UP]*72 + walk(-8) + walk(8) + [DOWN]*68 + walk(-34)
            + [JUMP] + [0]*24 + [PAW] + [0]*18 + drop(18) + walk(62)
            + leap(16) + walk(-10) + leap(23) + walk(87))
    return (bakery + [0]*90 + ride + alley + pots + drop(0) + walk(91) + walk(24)
            + climb + roof + walk(14) + leap(23) + walk(111)
            + bakery + [0]*44 + ride + alley + leap(17)*2 + pots + drop(22)
            + walk(28) + walk(87) + climb + roof + last)


def perfect_frames(world):
    """Expand simulation ticks to PAL frames, restarting phase at both doors."""
    den = [street_keys(t, 'cellar-back') for t in range(596, 894)]
    if world == 3:
        keys = street()
        door = 1151
        keys[door:door] = den
    else:
        def detour(tick):
            return [k for k, count in DETOURS[world][tick][1] for _ in range(count)]

        # Insert the optional branches into a single run, then rejoin the
        # through route. Adjust waits before reboarding each moving platform.
        visit = drop(15) + den + [DOWN]*6 + [0, UP] + [0]*23
        if world == 1:
            edits = (
                (46, 10, detour(46) + drop(16) + drop(18)),
                (109, 0, [0]*44), (213, 16, detour(213)),
                (274, 23, detour(274) + drop(23)),
                (520, 0, [LEFT]*10 + [RIGHT]*10), (588, 0, visit), (853, 0, [0]*76),
                (999, 19, detour(999) + drop(16)), (1297, 2, detour(1297)),
                (1533, 0, detour(1533)))
        elif world == 2:
            edits = (
                (109, 0, detour(109) + [LEFT]*26 + [LEFT | UP] + [LEFT]*9
                 + [RIGHT]*12 + [RIGHT | UP] + [RIGHT]*31 + [0]*2),
                (694, 0, visit), (1082, 0, [RIGHT]*8 + [LEFT]*8),
                (1130, 0, detour(1130) + [UP] + [0]*24 + [LEFT]*2),
                (1397, 0, [0]*2), (2243, 0, [LEFT]*8 + [RIGHT]*8 + [0]*16))
        else:
            assert world == 4
            edits = (
                (158, 0, detour(158) + [LEFT | PAW]*4 + [LEFT]*7 + [UP]*68 + [RIGHT]*10),
                (413, 4, []), (665, 0, visit),
                (1218, 0, detour(1218) + [LEFT] + [UP]*58), (1370, 18, []))
        keys = [trail_keys(world, t) for t in range(FINISH[world])]
        offset = 0
        for start, skip, extra in edits:
            if extra is visit:
                door = start + offset + len(drop(15))
            keys[start+offset:start+offset+skip] = extra
            offset += len(extra)-skip

    frames = []
    for section in (keys[:door+1], keys[door+1:door+len(den)], keys[door+len(den):]):
        for t, key in enumerate(section):
            if t and t % 4 == 0:
                frames.append(key)
            frames.append(key)
    return bytes(frames)


def verify():
    game = Street(1, campaign=True)
    get, word = game.get, game.word

    def frame(key=0):
        game.set('keys', key)
        game.call('palFrame')

    game.call('loadBook')
    game.call('initRecords')
    game.call('beginRound')
    frame()
    frame(PAW)
    for _ in range(250):
        if not get('homeMode'):
            break
        frame()
    for world, total in enumerate((28, 56, 82, 110), 1):
        assert (get('worldId'), get('homeMode'), get('chapterFrames')) == (world, 0, 0)
        frames = perfect_frames(world)
        assert len(frames) == (3634, 3753, 5703, 3713)[world-1]
        for key in frames:
            assert get('state') == 1 and not get('chapterFrames')
            frame(key)
            assert get('hp') == 9 and get('lives') == 3
        assert get('chapterFrames') == 255 and get('worldId') == world
        assert word('points') == (4640, 9210, 14290, 18980)[world-1]
        items = get('score'), get('treats'), get('coils'), get('goldCount')
        assert items == ((10, 5, 8, 3) if world == 3 else (16, 2, 7, 3))
        assert not get('injuryCount') and get('denFound') == 1
        assert get('runItems') == total and get('runDens') == get('chaptersDone') == world
        assert get('chapterAwards') == (3 if world == 3 else 7)
        assert get('pawCount') == 5
        if world == 4:
            assert get('runAwards') == 63
        frame()
        frame(PAW)
        if world < 4:
            assert get('chapterFrames') == 100
            for _ in range(100):
                frame()
    assert get('state') == 2 and get('homeMode') == 3 and word('points') == 18980
    ram, s = game.ram, game.s
    def saved(field, n):
        p = s[field]
        return bytes(ram[p:p+n])

    assert saved('ranking', 25) == bytes((10,22,18))+struct.pack('<H',18980)+bytes(20)
    assert saved('bestTicks', 8) == struct.pack('<4H', 3634,3753,5703,3713)
    assert saved('bestScores', 8) == struct.pack('<4H', 4640,4570,5080,4690)
    assert saved('bestPaws', 7) == bytes((5,5,5,5,15,63,15))
    print('All 110 items, four hideouts, no injuries, six awards and 18,980 points OK')


if __name__ == '__main__':
    verify()
