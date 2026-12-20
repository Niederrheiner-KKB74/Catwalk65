"""Exercise Stage 3j sleep and the single midpoint checkpoint from the D81. Run in build/."""
from py65.devices.mpu6502 import MPU

from verify_loader import assets, install_level, symbols


UP, DOWN, LEFT, RIGHT, FIRE1, FIRE2 = 1, 2, 4, 8, 16, 32
PLAY, NEXT, LOST, RETRY = 1, 5, 3, 4
SECTION, GROUND, BASKET, GOAL = 512, 744, 2048, 4048


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    install_level(ram, files, s)
    terrain = slice(0x8500, 0x8500+len(files['L1COL']))
    ram[terrain] = files['L1COL']

    def call(name):
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == 0xfff:
                return cpu.a
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def get(name, i=0):
        return ram[s[name]+i]

    def word(name):
        return cpu.WordAt(s[name])

    def place(x, y=GROUND):
        ram[s['room']] = x//SECTION
        for name, value in (('worldX', x), ('prevX', x), ('feet', y)):
            ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def start():
        call('reset')
        for name in ('timer', 'keys', 'last', 'edge'):
            ram[s[name]] = 0

    def tick(keys=0, count=1):
        for _ in range(count):
            ram[s['keys']] = keys
            call('sampleInput')
            call('tick')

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

    # The cushion straddles the boundary between the two middle sections.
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

    # Every old basket and every other matching low byte must be bare
    # pavement. Hold past activation and check every tick for a cue.
    for base in range(0, 4096, 256):
        if base == BASKET:
            continue
        for x in (base-12, base, base+12):
            if x < 0:
                continue
            start()
            place(x)
            ram[0xd401] = 0
            for _ in range(40):
                tick(DOWN)
                assert get('ducked') and not get('napTicks') and not get('rested')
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
            assert not word('points') and not any(get(k) for k in ('score', 'treats', 'yarn'))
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
            place(room*SECTION+320)
            ram[s['hp']] = 1
            tick()
            assert get('state') == RETRY and not get('napTicks')
            tick(FIRE1)
            spawn = BASKET if saved else 0
            check_spawn(spawn, 2)
            tick(count=100)
            assert get('hp') == 9 and not get('hurt') and word('worldX') == spawn

    # Running out of time while asleep wakes Ami. Retry with five fresh
    # minutes and the same activated basket, independent of movement.
    start()
    place(BASKET)
    tick(DOWN, 32)
    ram[s['timeLeft']:s['timeLeft']+2] = [1, 0]
    ram[s['subSecond']] = 39
    tick(DOWN)
    assert get('state') == RETRY and not get('napTicks') and not word('timeLeft')
    tick(FIRE1)
    check_spawn(BASKET, 2)
    assert word('timeLeft') == 300 and not get('subSecond')

    # M during the intermission or fire after loss clears the basket.
    for ending in (NEXT, LOST):
        start()
        place(BASKET)
        tick(DOWN, 32)
        if ending == NEXT:
            place(GOAL-2)
            tick(RIGHT)
        else:
            ram[s['hp']] = ram[s['lives']] = 1
            place(320)
            tick()
        assert get('state') == ending
        tick(FIRE1)
        if ending == NEXT:
            assert get('state') == NEXT
            call('returnTitle')
        assert get('state') == 0 and not get('rested')
        tick()
        tick(FIRE1)
        check_spawn(0, 3)
    print('All death locations return to origin or midpoint, both full resets OK')

    def run_keys(x):
        room, local = divmod(x, SECTION)
        jump = local == 300 or (room in (2, 5) and local == 408)
        return RIGHT | (FIRE1 if x % 18 == 0 else 0) | (FIRE2 if jump else 0)

    # Reach home on a single life and save on the way.
    start()
    for x in range(0, GOAL, 2):
        assert word('worldX') == x and get('room') == x//SECTION
        if x == BASKET:
            tick(count=12)  # Let the previous swat finish.
            tick(DOWN, 32)
            assert get('napTicks') == 32 and get('rested') == 1
        tick(run_keys(x))
    assert get('state') == NEXT and get('hp') == 9 and get('lives') == 3
    assert get('rested') == 1
    tick()
    tick(FIRE1)
    assert get('state') == NEXT and get('rested')
    call('returnTitle')
    assert get('state') == 0 and not get('rested')
    tick()
    tick(FIRE1)
    check_spawn(0, 3)
    print('Home via the midpoint basket with full hearts and new-game reset OK')

    # One uninterrupted PAL run. Only joystick input from here onwards.
    # Collect a fish, retry at the start, then save, retry and finish.
    def walk_to(stop):
        start_x = word('worldX')
        assert get('phase') == 0 and (stop-start_x) % 8 == 0
        for f in range((stop-start_x)//8*5):
            step = 4*(f//5)+min(3, f % 5)  # Hold through the fifth PAL frame.
            frame(run_keys(start_x+2*step))
        assert word('worldX') == stop

    def retry_at(spawn, lives):
        score = word('points')
        for _ in range(920):
            frame()
            if get('state') == RETRY:
                break
        assert get('state') == RETRY and get('lives') == lives
        frame(FIRE1)
        check_spawn(spawn, lives)
        assert word('points') == score and get('score') == get('got', 8) == 1

    start()
    for f in range(1, 201):
        frame(RIGHT | (FIRE2 if f == 31 else 0))
    assert word('worldX') == 320 and get('surface') == 3 and word('points') == 100
    retry_at(0, 2)
    walk_to(BASKET)
    for _ in range(15):
        frame()
    for f in range(1, 41):
        frame(DOWN)
        assert get('napTicks') == (4*f+4)//5
        assert get('rested') == int(f >= 39)
    for _ in range(200):
        frame(RIGHT)
    assert word('worldX') == BASKET+320 and not get('napTicks')
    retry_at(BASKET, 1)
    walk_to(GOAL)
    assert get('state') == NEXT and get('lives') == 1 and get('score') == 1
    assert bytes(ram[terrain]) == files['L1COL']
    print('PAL route through a fish, both retry points and the heart door OK')


if __name__ == '__main__':
    verify()
