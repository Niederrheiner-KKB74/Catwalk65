"""Stage 4d8. Check both directions and every pot from the assembled disk."""
from verify_route import Street, LEFT, RIGHT, PAW

# Independent world positions, first supporting surfaces and disk slot order.
SITES = [(144, 448, 496), (2192, 448, 496),
         (840, 472, 584), (872, 472, 528), (944, 472, 584),
         (2896, 336, 448), (2944, 336, 448), (3000, 336, 584),
         (1248, 584, 640), (1656, 584, 640),
         (3296, 584, 640), (3704, 584, 640)]
BONUS = {1: [0, 3, 1, 6, 11], 2: [0, 4, 1, 5, 8]}
DANGER = [x+o for x in (240, 680, 1448, 1912) for o in (0, 2048)]


def check(level):
    g = Street(level)
    get, call = g.get, g.call

    def approach(cx, y, direction):
        g.place(cx-16 if direction == RIGHT else cx-8, y)
        g.set('face', 0 if direction == RIGHT else 5)
        g.set('attack', 1)

    for i, (cx, top, floor) in enumerate(SITES):
        real = i in BONUS[level]
        if real:
            item = 10+BONUS[level].index(i)
            for name, pos in (('fishX', cx-8), ('fishY', floor-16)):
                assert get(name, item)+256*get(name+'Hi', item) == pos
        for direction in (LEFT, RIGHT):
            g.reset()
            g.set('hp', 6)
            # Standing on the future prize cannot collect it in advance.
            g.place(cx-12, floor)
            call('collect')
            assert not get('treats') and not g.word('points')
            approach(cx, top, direction)
            g.set('face', 5-get('face'))
            call('streetActions')
            assert not get('rewardPhase')
            approach(cx, top, direction)
            call('streetActions')
            assert get('rewardIndex') == i and get('rewardPhase') == 1
            g.set('attack', 0)
            for frame in range(2, 24):
                if real:
                    g.cpu.x = item
                    assert call('pickupHidden')
                call('streetActions')
                if not get('covered', i):
                    break
            assert not get('covered', i)
            assert get('clayFall', frame-1)*4 < floor-top <= get('clayFall', frame)*4
            assert sum(get('covered', j) for j in range(len(SITES))) == 11
            call('spawn')
            assert not get('covered', i) and not get('rewardPhase')
            g.set('hp', 6)
            g.place(cx-12, floor)
            for _ in range(2):
                call('collect')
            assert g.word('points') == 300*real and get('treats') == real
            assert get('hp') == 6+real
            call('spawn')
            approach(cx, top, direction)
            call('streetActions')
            assert not get('rewardPhase') and not get('covered', i)
            if real:
                assert get('got', item)
            # Death during a fall settles it without granting points.
            g.reset()
            approach(cx, top, direction)
            call('streetActions')
            call('spawn')
            assert not get('covered', i) and not g.word('points')
    print(f'Level {level} both directions, five hidden rewards, seven blanks, impact and retry OK')

    for i, cx in enumerate(DANGER):
        g.reset()
        g.place(cx-12, 584)
        call('streetActions')
        assert not get('potPhase')
        g.place(cx-12, 640)
        g.put('cameraY', 568)
        call('streetActions')
        assert not get('potPhase')
        g.put('cameraY', 550)
        for t in range(1, 49):
            call('streetActions')
            assert get('dangerIndex') == i and get('potPhase') == t
            assert get('spent', i) == int(t >= 37)
        assert get('hp') == 8 and get('scatter')
        assert sum(get('spent', j) for j in range(8)) == 1
        call('spawn')
        g.place(cx-12, 640)
        for _ in range(60):
            call('streetActions')
        assert get('spent', i) and not get('potPhase') and get('hp') == 9
    g.reset()
    assert not any(get('spent', j) for j in range(8))
    assert all(get('covered', j) for j in range(12))
    print(f'Level {level} all eight warnings, damage, persistence and reset OK')


if __name__ == '__main__':
    check(1)
    check(2)
