"""Exercise the assembled movement code in both halves of the street."""
from verify_route import Street, UP, DOWN, LEFT, RIGHT, JUMP, PAW, route_keys


def check(level):
    g = Street(level)
    get, word, tick = g.get, g.word, g.tick

    def start(x, y):
        g.reset()
        g.place(x, y)
        tick()
        assert get('grounded') and word('feet') == y, (x, y)

    def drop(x, y, landing, delay=1):
        tick(DOWN, delay)
        if delay >= 20:
            assert get('looking') and word('feet') == y
        moved = False
        for _ in range(48):
            tick(DOWN | PAW)
            assert not get('attack') and word('worldX') == x
            if get('looking'):
                assert not moved and word('feet') == y
            if not get('grounded'):
                moved = True
                assert y < word('feet') < landing and not get('climbing')
            if moved and get('grounded'):
                assert word('feet') == landing, (x, y, word('feet'))
                break
        assert moved and get('grounded') and not get('dropRequest')
        tick(DOWN | PAW, 8)
        assert word('feet') == landing and not get('attack')
        tick()

    # Down by itself must not reframe a stationary cat while a drop is
    # being prepared. Check high sills, the roof and the last storey.
    for x, y in ((112, 448), (842, 472), (1120, 448), (1120, 584), (224, 640)):
        start(x, y)
        tick(0, 20)
        normal = word('cameraY')
        for _ in range(19):
            tick(DOWN)
            assert get('ducked') and not get('looking') and word('cameraY') == normal
        tick()
        assert not get('lookDelay') and word('cameraY') == normal
        tick(DOWN, 19)
        assert not get('looking') and word('cameraY') == normal
        tick(DOWN | PAW)
        assert not get('looking') and not get('lookDelay') and not get('attack')
        assert word('feet') == y+1 and word('cameraY') <= normal+1
    # A full hold starts the scan. Verify the start with every initial
    # PAL phase, including a frame which samples but does not simulate.
    for phase in range(5):
        start(112, 448)
        tick(0, 3)
        g.set('phase', phase)
        normal = word('cameraY')
        steps = 0
        for frame in range(25):
            g.set('keys', DOWN)
            g.call('palFrame')
            steps += int(bool(get('phase')))
            if steps < 20:
                assert not get('looking') and word('cameraY') == normal
            else:
                assert get('looking') and word('cameraY') == normal+6
        assert steps == 20
        tick(0, 3)
        assert not get('looking') and word('cameraY') == normal

    # Each support must stop even a held chord. One more edge for the
    # next row, including a Y page crossing and a long look down.
    start(112, 448)
    drop(112, 448, 496, 68)
    drop(112, 496, 640)
    drop(112, 640, 696)
    drop(112, 696, 744)
    tick(DOWN | PAW)
    assert get('attack') and get('grounded') and word('feet') == 744
    start(1120, 448)
    drop(1120, 448, 584)
    for half, dx in enumerate((0, 2048)):
        start(dx+1256, 640)
        tick(PAW)
        tick(0, 10)
        assert get('escapeStep', half) == 10 and not get('escapeStep', 1-half)
        g.place(dx+1310, 584)
        tick()
        drop(dx+1310, 584, 744)

    for half, roof in enumerate((472, 336)):
        base = 2048*half
        start(base+814, roof)
        for t in range(110):
            tick(RIGHT)
            assert word('feet') == roof and get('grounded')
            assert word('worldX') == base+min(1000, 816+2*t)
        assert roof-word('cameraY') == 116
        tick(DOWN | PAW)
        assert get('attack') and word('feet') == roof
        tick(LEFT, 76)
        assert word('worldX') == base+848
        assert roof+112+8-word('cameraY') <= 200
        drop(base+848, roof, roof+112)
        start(base+852, roof)
        drop(base+852, roof, roof+56)
        # One paw on the stone lip must not allow clipping inside it.
        start(base+866, roof)
        tick(DOWN | PAW)
        assert word('feet') == roof and get('grounded')

    # A single PAL frame tap, even on the fifth (display only) frame.
    start(112, 448)
    g.set('phase', 4)
    for k in (DOWN | PAW, 0):
        g.set('keys', k)
        g.call('palFrame')
    assert word('feet') == 449 and not get('attack') and not get('grounded')
    tick(0, 12)
    assert word('feet') == 496 and get('grounded')
    start(112, 448)
    tick(DOWN, 320)
    assert get('looking') and get('lookDelay') == 20
    assert word('feet')-word('cameraY') == 64 and get('ducked')
    tick(DOWN | PAW)
    assert not get('dropRequest') and not get('looking')
    assert word('feet') == 449 and not get('attack') and not get('grounded')
    g.set('dropRequest', 1)
    g.call('spawn')
    assert not get('dropRequest') and not get('looking') and not get('vineLock')

    # Unassisted jump from the first table or cart to the first trellis. Keep the
    # diagonal held, pause, then climb and jump onto the pot sill.
    g.reset()
    for t in range(56):
        tick(route_keys(t, level))
    assert word('worldX') == 112 and word('feet') == 696
    tick(UP | RIGHT, 32)
    assert get('climbing') and word('worldX') == 152
    y = word('feet')
    assert 584 < y < 620
    tick(0, 12)
    assert word('feet') == y
    tick(UP, (y-500)//2)
    assert get('climbing') and word('feet') == 500
    tick(UP | LEFT, 15)
    assert not get('climbing') and word('worldX') == 122
    tick(0, 10)
    assert word('feet') == 448 and get('grounded')
    tick(RIGHT | PAW)
    tick(0, 13)
    assert not get('covered')
    drop(124, 448, 496)
    assert get('treats') == 1

    # Both directions on every lane. A fresh UP catches during ascent
    # or descent. Fire 2 launches directly, even with UP still held.
    for room in range(8):
        def coord(label):
            return get(label, room) + 256*get(label+'Hi', room)
        x, y = coord('vineX'), coord('vineTop')+38
        for direction, sign in ((RIGHT, 1), (LEFT, -1)):
            for velocity in (-10, 9):
                g.reset()
                g.place(x-10*sign, y)
                g.set('grounded', 0)
                g.set('vy', velocity & 255)
                tick(UP | direction, 6)
                assert word('worldX') == x and word('feet') == y-12
                assert get('climbing') and not get('vy')
                tick(UP | direction | JUMP)
                assert word('feet') == y-23 and not get('climbing')
                tick(UP | direction, 4)
                assert not get('climbing') and word('worldX') == x+10*sign, (room, x, sign, word('worldX'))
    print(f'Level {level} OK - delayed survey at five PAL phases, roof walks, blocked edges, one-row drops, scan, PAL tap, '
          'vine catches, jumps and biscuit')


if __name__ == '__main__':
    check(1)
