"""Exercise sleep and the single midpoint checkpoint from the D81. Run in build/."""
from verify_chapters import wait_chapter
from verify_loader import TERRAIN, OBJECTS
from verify_route import Street, JourneyRam, route_keys, HALF, BASKET_TICK, STREET_TICKS


UP, DOWN, LEFT, RIGHT, FIRE1, FIRE2 = 1, 2, 4, 8, 16, 32
PLAY, HOME, LOST, RETRY = 1, 2, 3, 4
SECTION, GROUND, BASKET, GOAL = 512, 744, 2060, 4048


def verify():
    game = Street(1)
    ram, s = game.ram, game.s
    get, word, call = game.get, game.word, game.call
    start, tick = game.reset, game.tick

    def place(x, y=GROUND):
        game.place(x, y)

    def frame(keys=0):
        ram[s['keys']] = keys
        call('palFrame')

    def check_spawn(x, lives):
        assert get('room') == x//SECTION and get('state') == PLAY
        assert word('worldX') == word('prevX') == x and word('feet') == GROUND
        assert word('camera') == max(0, x-128) and word('cameraY') == 568
        assert get('hp') == 9 and get('lives') == lives
        assert get('grounded') and get('hurt') == (0 if lives == 3 else 64)
        assert not any(get(k) for k in ('napTicks', 'ducked', 'attack', 'phase'))
        assert call('choosePose') == 0
        assert get('rested') == int(x == BASKET)

    ram[s['rested']] = 1
    start()
    check_spawn(0, 3)

    # The cushion begins at the boundary between the two middle sections.
    # Check every position, including both one-pixel misses and Y aliases.
    for x in range(BASKET-13, BASKET+14):
        start()
        place(x)
        active = abs(x-BASKET) <= 12
        tick(DOWN, 31)
        assert get('napTicks') == 31*active and not get('rested')
        assert call('choosePose') == 132
        ram[0xd401] = 0
        tick(DOWN)
        assert get('napTicks') == 32*active and get('rested') == active, x
        assert word('worldX') == x and ram[0xd401] == 80*active
    for height in (GROUND-1, GROUND-256, GROUND-512):
        start()
        place(BASKET, height)
        ram[s['keys']], ram[s['ducked']] = DOWN, 1
        for _ in range(40):
            call('updateNap')
        assert not get('napTicks') and not get('rested')
    print('Basket edges, elevated crouch and exact 32-tick hold OK')

    # Reject positions with the right low byte in any other map page.
    for base in range(0, 4096, 256):
        if base == BASKET-12:
            continue
        for x in (base-12, base, base+12):
            if x < 0:
                continue
            start()
            place(x)
            ram[0xd401] = 0
            for _ in range(40):
                tick(DOWN)
                assert not get('napTicks') and not get('rested')
                if 1048 <= x+12 < 1076:
                    # DOWN on the cellar entrance is a deliberate detour.
                    assert get('inCellar') and word('worldX') == 268 and word('feet') == 608
                    continue
                assert not get('inCellar') and get('ducked')
                assert ram[0xd401] == 0 and call('choosePose') == 132, x
    print('Former basket positions and page aliases have no hidden nap or checkpoint OK')

    # A tap confined to the fifth PAL frame is buffered as a crouch.
    # It must never count as a held direction on the next active tick.
    start()
    place(BASKET)
    for _ in range(4):
        frame()
    frame(DOWN)
    assert get('edge') & DOWN and not get('napTicks')
    frame()
    assert get('ducked') and not get('napTicks') and not get('rested')

    # Releasing on a display-only frame breaks the hold too. Without
    # the release, tick 32 would be reached on PAL frame 39.
    start()
    place(BASKET)
    for _ in range(34):
        frame(DOWN)
    assert get('napTicks') == 28
    frame()
    assert not get('napTicks')
    for _ in range(38):
        frame(DOWN)
    assert get('napTicks') == 31 and not get('rested')
    frame(DOWN)
    assert get('napTicks') == 32 and get('rested') == 1
    frame()
    assert not get('napTicks') and get('rested') == 1

    # Sneaking, attacks and a jump must each break the hold.
    start()
    place(BASKET-20)
    tick(RIGHT | DOWN, 36)
    assert word('worldX') == BASKET+16 and not get('napTicks')
    tick(LEFT | DOWN, 16)
    assert word('worldX') == BASKET and not get('napTicks')
    for key in (0, LEFT, RIGHT, FIRE1 | DOWN, FIRE2 | DOWN):
        tick(DOWN, 31)
        assert not get('rested') and get('napTicks') == 31
        tick(key)
        assert not get('napTicks') and not get('rested'), key
        if key & FIRE1:
            tick(DOWN, 10)
            assert get('attack') and not get('napTicks')
    assert word('feet') == GROUND-11
    for _ in range(40):
        tick(DOWN)
        if get('grounded'):
            break
        assert not get('napTicks')
    assert word('feet') == GROUND and not get('napTicks')
    tick(DOWN, 31)
    assert not get('rested')
    tick(DOWN)
    assert get('rested') == 1
    print('Buffered taps, sneaking, releases, changing direction, swats and jumps OK')

    # Stay asleep past the byte boundary. Neither breathing nor a second
    # nap in the same basket may play the activation note again.
    for key, base in ((RIGHT, 168), (LEFT, 172)):
        start()
        place(BASKET-2 if key == RIGHT else BASKET+2)
        tick(key)
        ram[s['hp']] = 2
        tick(DOWN, 32)
        assert get('sound') and ram[0xd401] == 80
        poses = set()
        for i in range(300):
            frame(DOWN)
            assert 32 <= get('napTicks') < 96 and get('ducked')
            assert word('worldX') == BASKET and word('feet') == GROUND
            assert get('state') == PLAY and get('lives') == 3 and get('hp') == 2
            assert not word('points') and not any(get(k) for k in ('score', 'treats', 'coils'))
            assert get('rested') == 1
            if i >= 5:
                assert not get('sound')
            poses.add(call('choosePose'))
        assert poses == set(range(base, base+4)), poses
        frame()
        assert not get('napTicks') and not get('ducked')
        for _ in range(42):
            frame(DOWN)
            assert not get('sound')
        assert get('napTicks') >= 32
    for key in (LEFT, RIGHT, FIRE1, FIRE2, UP):
        start()
        place(BASKET)
        tick(DOWN, 32)
        tick(key)
        assert not get('napTicks') and call('choosePose') < 168 and get('rested') == 1
        if key in (LEFT, RIGHT):
            assert word('worldX') == BASKET+(-2 if key == LEFT else 2)
        elif key == FIRE1:
            assert get('attack')
        else:
            assert word('feet') == GROUND-11
    print('Eight sleeping poses, repeat nap, one chime, no healing and immediate wake OK')

    # Retry after losing a life anywhere in the level, including after
    # backtracking past the activated basket. Only that one save matters.
    for room in range(8):
        for saved in (False, True):
            start()
            if saved:
                place(BASKET-11)
                tick(DOWN, 32)
                assert word('worldX') == BASKET-11
                tick(RIGHT)  # Wake before moving the fixture to the hazard.
                assert not get('napTicks')
            # The scaffold has a dry retry area. Wait for the falling
            # pot on the far awning, or land in the other streets' puddles.
            ram[s['hp']] = 1
            if room % 4 == 1:
                place(room*SECTION+156, 640)
                tick(repeat=46)
            else:
                place(room*SECTION+320)
                tick()
            assert get('state') == RETRY and not get('napTicks')
            tick(FIRE1)
            spawn = BASKET if saved else 0
            check_spawn(spawn, 2)
            tick(repeat=100)
            assert get('hp') == 9 and not get('hurt') and word('worldX') == spawn

    # Running out of time while asleep wakes Ami. Retry with the full
    # 6:30 and the same activated basket, independent of movement.
    start()
    place(BASKET)
    tick(DOWN, 32)
    ram[s['timeLeft']:s['timeLeft']+2] = [1, 0]
    ram[s['subSecond']] = 39
    tick(DOWN)
    assert get('state') == RETRY and not get('napTicks') and not word('timeLeft')
    tick(FIRE1)
    check_spawn(BASKET, 2)
    assert word('timeLeft') == 390 and not get('subSecond')

    # From here on we also exercise the campaign transfers. The earlier
    # single-map probes include a cellar detour outside JourneyRam's scope.
    game.cpu.memory = game.ram = ram = JourneyRam(game, game.files)
    call('saveStreet')

    def check_gardens(lives):
        game.read_results()
        assert get('state') == PLAY and get('worldId') == 4 and get('trailBank') == 9
        assert word('worldX') == 0 and word('feet') == GROUND
        assert get('hp') and get('lives') == lives and not get('rested')
        assert not get('napTicks') and not get('score') and word('timeLeft') == 390
        assert bytes(ram[TERRAIN.start:OBJECTS.stop]) == game.files['GROVE'][0xc300:0xc900]
        wait_chapter(game, 4)

    def select_street():
        assert get('state') == 0 and get('homeMode') == 1 and not get('rested')
        game.set('selectWorld', 3)
        tick()
        assert get('worldId') == 3 and not get('homeMode')
        assert bytes(ram[TERRAIN]) == game.terrain
        check_spawn(0, 3)

    # The street basket is local to world 3. Sleep in the gardens too
    # so both endings have a real save to clear on returning to the title.
    for ending in (HOME, LOST):
        start()
        place(BASKET)
        tick(DOWN, 32)
        assert get('rested')
        if ending == HOME:
            place(GOAL-2)
            tick(RIGHT)
            check_gardens(3)
            place(2036)
            tick(DOWN, 32)
            assert get('rested')
            place(GOAL-2)
            tick(RIGHT)
            game.read_results()
            tick()
            assert get('homeMode') == 3
        else:
            ram[s['hp']] = ram[s['lives']] = 1
            place(320)
            tick()
        assert get('state') == ending
        tick(FIRE1)
        assert get('state') == 0 and get('homeMode') == 1 and not get('rested')
        tick()
        tick(FIRE1)
        assert get('homeMode') == 2
        tick()
        tick(FIRE1)
        assert get('worldId') == 1 and not get('homeMode')
        check_spawn(0, 3)
        call('returnTitle')
        select_street()
    print('All death locations return to origin or midpoint, both full resets OK')

    # A pause at the basket changes the phase at the bookshop.
    # Only advance the joystick schedule once the cradle returns.
    start()
    for t in range(STREET_TICKS):
        if t == BASKET_TICK:
            assert word('worldX') == BASKET
            tick(repeat=12)
            tick(DOWN, 32)
            assert get('napTicks') == 32 and get('rested') == 1
        if t == HALF+232:
            assert word('worldX') == 2048+464
            tick(repeat=84)  # 12 + 32 + 84 = one full return
        if word('worldX') == GOAL-2:
            assert get('rested') and bytes(ram[TERRAIN]) == game.terrain
        tick(route_keys(t))
        if get('chapterFrames') == 255:
            break
    assert t == STREET_TICKS - 1
    check_gardens(3)
    call('returnTitle')
    select_street()
    print('Gardens via the midpoint basket on one life and new-game reset OK')

    # One uninterrupted PAL run. Only joystick input from here onwards.
    # Collect a fish, retry at the start, then save, retry and finish.
    def travel(ticks, start=0):
        for t in range(start, start+ticks):
            if t % HALF == 364:
                assert word('worldX') == (t//HALF)*2048+464
                for _ in range(162):
                    if get('swingClock') == 108:
                        break
                    frame()
                assert get('swingClock') == 108
            keys = route_keys(t)
            if get('phase') == 4:
                frame(keys)
            frame(keys)

    # Drop through the decking directly over the puddle.
    def puddle(offset=0):
        travel(160-offset%HALF, offset)
        assert word('worldX') == (offset//HALF)*2048+320, (word('worldX'),word('feet'))
        for _ in range(10):
            frame(DOWN)
        for _ in range(5):
            frame(DOWN | FIRE1)
        for _ in range(35):
            frame()
        assert get('surface') == 3, (word('worldX'),word('feet'),get('surface'),get('attack'))

    def retry_at(spawn, lives):
        score = word('points')
        for _ in range(920):
            frame()
            if get('state') == RETRY:
                break
        assert get('state') == RETRY and get('lives') == lives
        frame(FIRE1)
        check_spawn(spawn, lives)
        assert word('points') == score and get('score') >= 1 and get('got', 8) == 1

    start()
    puddle()
    retry_at(0, 2)
    travel(BASKET_TICK)
    assert word('worldX') == BASKET, (word('worldX'), word('feet'), get('state'))
    for _ in range(15):
        frame()
    while get('phase'):
        frame()
    for f in range(1, 41):
        frame(DOWN)
        assert get('napTicks') == (4*f+4)//5
        assert get('rested') == int(f >= 39)
    # Cross the first barrier after the basket and return to the water.
    puddle(BASKET_TICK)
    assert get('surface') == 3 and not get('napTicks'), (word('worldX'),word('feet'))
    retry_at(BASKET, 1)
    travel(STREET_TICKS-BASKET_TICK-1, BASKET_TICK)
    assert get('worldId') == 3 and get('rested') and get('score') == 10
    assert bytes(ram[TERRAIN]) == game.terrain
    points = word('points')
    travel(1, STREET_TICKS-1)
    check_gardens(1)
    assert word('points') == points
    print('PAL route through a fish, both retry points and the garden passage OK')


if __name__ == '__main__':
    verify()
