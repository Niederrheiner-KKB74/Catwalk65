"""Exercise Stage 4d11 street interactions in the assembled game from build/."""
from verify_route import Street, UP, DOWN, LEFT, RIGHT, JUMP


def verify():
    game = Street(1, campaign=True)
    get, word, tick = game.get, game.word, game.tick

    def start(x, y):
        game.reset()
        game.place(base+x, y)
        # Keep moving enemies away from held positions in these physics tests.
        for name in ('rats', 'ratHi'):
            game.ram[game.s[name]:game.s[name]+32] = [255]*32

    def fall(y):
        game.put('feet', y-6)
        game.set('grounded', 0)
        game.set('vy', 9)
        tick()
        assert word('feet') == y and get('grounded'), (q, y, word('feet'))

    def walk_line(direction, count):
        step = 1 if direction == RIGHT else -1
        for _ in range(count):
            x = word('worldX')
            tick(direction)
            assert word('worldX') == x+step and word('feet') == 464 and get('grounded')

    for q in range(3):
        base = 2048*q
        # The carton only compresses under Ami's weight. The first
        # contact must catch a downward sweep even between two frames.
        start(620, 744)
        tick(repeat=32)
        assert not get('cartonFrame', q)
        fall(672)
        frames = [get('cartonFrame', q)]
        for _ in range(36):
            tick()
            frames.append(get('cartonFrame', q))
        assert frames == sorted(frames) and {1, 2, 3} <= set(frames), frames
        assert frames.index(3) in (23, 24), frames
        assert word('feet') == 696 and get('grounded')
        assert not any(get('cartonFrame', j) for j in range(4) if j != q)
        # A spent carton no longer catches a return jump. At the
        # bookshop the short recovery awning catches it above the bin.
        tick(JUMP)
        tick(repeat=26)
        assert word('feet') == (640 if q == 2 else 696) and get('grounded') and get('cartonFrame', q) == 3
        game.call('spawn')
        assert not get('cartonFrame', q)

        # Both endpoints of each lid give the same jump with either
        # control. Only the lid that was pressed should move.
        for slot, (left, right) in enumerate(((984, 1024), (1880, 1952))):
            for centre, key in ((left, UP), (right-1, JUMP)):
                start(centre-12, 696)
                tick(key)
                assert word('feet') == 680 and get('vy') == 241 and not get('grounded')
                assert [i for i in range(8) if get('lidTicks', i)] == [2*q+slot]
                tick(repeat=40)
                assert not get('lidTicks', 2*q+slot)
        for centre in (1600, 1648, 1695):
            start(centre-12, 696)
            tick()
            assert get('grounded') and word('feet') == 696
            tick(JUMP)
            assert word('feet') == 685 and get('vy') == 246
            assert not any(get('lidTicks', i) for i in range(8))

        # Climb from the pavement, pause and reverse on the pipe,
        # then reach the line with no jump and cross to the new sill.
        start(1280, 744)
        tick(UP, 60)
        assert get('climbing') and word('feet') == 624
        tick(repeat=5)
        assert get('climbing') and word('feet') == 624
        tick(DOWN, 12)
        assert get('climbing') and word('feet') == 648
        tick(UP, 92)
        assert not get('climbing') and get('grounded') and word('feet') == 464
        assert word('worldX') == base+1280
        walk_line(RIGHT, 67)
        assert word('points') == 0
        walk_line(RIGHT, 7)
        assert word('points') == 50
        walk_line(LEFT, 74)
        walk_line(RIGHT, 74)
        assert word('points') == 50
        tick(RIGHT | JUMP)
        assert word('feet') == 451 and not get('grounded')
        for _ in range(30):
            tick(RIGHT)
            if get('grounded'):
                break
        assert get('grounded') and word('feet') == 448
        assert base+1416 <= word('worldX')+12 < base+1480

        # A reverse crossing also counts once. A retry preserves the
        # bonus state. Starting a new game cleared it above.
        start(1354, 464)
        tick()
        walk_line(LEFT, 74)
        assert word('points') == 50
        game.call('spawn')
        game.place(base+1280, 464)
        tick()
        walk_line(RIGHT, 74)
        assert word('points') == 50

        # Release from the pipe with fire 2 or a fresh diagonal.
        for key in (JUMP, UP | RIGHT):
            start(1280, 744)
            tick(UP, 20)
            tick(key)
            assert not get('climbing') and not get('grounded')
            assert word('feet') == 693 and get('vy') == 246
        print(f'Block {q+1} cartons, spring lids, tea stall, pipe, line and upper sill OK')


if __name__ == '__main__':
    verify()
