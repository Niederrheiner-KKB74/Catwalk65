"""Replay street damage, recovery, three lives and 6:30 timer from the D81. Run in build/."""
from verify_loader import TERRAIN
from verify_route import Street, route_keys


DOWN, LEFT, RIGHT, FIRE1, FIRE2 = 2, 4, 8, 16, 32
TITLE, PLAY, HOME, LOST, RETRY = range(5)
SECTION, GROUND = 512, 744
LEVEL_SECONDS = 390


def verify():
    game = Street(1, campaign=True)
    s, ram, call, get, word = game.s, game.ram, game.call, game.get, game.word

    def block(name, size):
        return bytes(ram[s[name]:s[name]+size])

    def start():
        call('reset')
        for name in ('timer', 'keys', 'last', 'edge'):
            ram[s[name]] = 0

    def place(x, y=GROUND):
        ram[s['room']] = x//SECTION
        for name, value in (('worldX', x), ('feet', y)):
            ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def tick(keys=0, count=1):
        for _ in range(count):
            ram[s['keys']] = keys
            call('sampleInput')
            call('tick')

    def frame(keys=0):
        ram[s['keys']] = keys
        call('palFrame')

    def status():
        return get('state'), get('lives'), get('hp')

    def foes():
        return tuple(block(name, 32) for name in
                     ('rats', 'ratHi', 'ratY', 'dir', 'foePhase', 'foeFrame'))

    def clock():
        return word('timeLeft'), get('subSecond')

    def scene():
        return (word('worldX'), word('feet'), word('camera'), word('cameraY'),
                get('timer'), get('phase'), get('hurt'), foes(), clock())

    def check_spawn(lives):
        assert status() == (PLAY, lives, 9) and get('room') == 0
        assert word('worldX') == word('prevX') == 0 and word('feet') == GROUND
        assert word('camera') == 0 and word('cameraY') == 568
        assert get('grounded') and get('hurt') == (0 if lives == 3 else 64)
        for name in ('pan', 'phase', 'vy', 'attack', 'landing', 'strideTick',
                     'wallTime', 'kickTicks', 'jumping', 'climbing', 'ducked'):
            assert not get(name), name
        assert foes() == home

    def restart(step):
        # A fresh press starts the introduction. Selecting 3 from the
        # title then restores the street data via the campaign DMA path.
        assert status() == (TITLE, 3, 9) and get('homeMode') == 1
        step()
        step(FIRE1)
        assert get('homeMode') == 2 and get('state') == TITLE
        ram[s['selectWorld']] = 3
        step()
        assert get('worldId') == 3 and not get('homeMode')
        check_spawn(3)

    start()
    home = foes()
    check_spawn(3)

    # Stop in the first puddle. A rat at the same spot in the same tick
    # cannot take a second heart. Protection expires exactly on tick 90.
    place(320)
    for hearts in range(8, -1, -1):
        ram[s['rats']], ram[s['ratHi']] = 64, 1
        tick()
        assert get('surface') == 3 and get('hurt') == 90
        assert status() == ((PLAY, 3, hearts) if hearts else (RETRY, 2, 0))
        if hearts:
            tick(count=89)
            assert get('hp') == hearts and get('hurt') == 1
    tick(FIRE1)
    check_spawn(2)
    place(320)
    tick(count=63)
    assert get('hp') == 9 and get('hurt') == 1
    tick()
    assert get('hp') == 8 and get('hurt') == 90
    print('Simultaneous hazards, 90-tick hit protection and 64-tick grace OK')

    # Start on a rat, wake a dog or stand under a diving crow. Each can
    # also take the final heart. Movement cannot pan the frozen scene.
    for x, delay in ((120, 1), (632, 13), (386, 21)):
        for hp in (9, 1):
            start()
            place(x)
            ram[s['hp']] = hp
            tick(RIGHT if x != 386 else 0)
            tick(count=delay-1)
            assert get('hurt') == 90 and get('hp') == hp-1, (x, hp)
            if hp == 9:
                assert status() == (PLAY, 3, 8)
                continue
            assert status() == (RETRY, 2, 0)
            frozen = scene()
            tick(RIGHT | FIRE2, 100)
            assert scene() == frozen
            assert status() == (RETRY, 2, 0)
            tick(FIRE1)
            check_spawn(2)
    print('Rat, dog and crow hits, last-heart loss and frozen retry scene OK')

    # Jump from a high awning into the third puddle. Follow the
    # last step of the fall before freezing, even on a fatal landing.
    start()
    place(1344, 360)
    ram[s['camera']:s['camera']+2] = (1216).to_bytes(2, 'little')
    ram[s['cameraY']:s['cameraY']+2] = (208).to_bytes(2, 'little')
    ram[s['hp']] = 1
    tick()
    tick(LEFT | FIRE2)
    tick(LEFT, 23)
    tick(RIGHT, 38)
    assert word('worldX') == 1344 and word('feet') == 464 and get('grounded')
    tick(DOWN | FIRE1)   # Drop off the new washing line over the puddle.
    tick(0, 25)
    assert status() == (RETRY, 2, 0) and word('feet') == GROUND
    assert word('feet')-word('cameraY') <= 188, scene()[:4]
    frozen = scene()
    tick(RIGHT, 10)
    assert scene() == frozen
    tick(FIRE1)
    check_spawn(2)
    print('Fatal puddle landing stays fully visible while waiting for fire OK')

    # Take every pickup before a retry. Each saved flag and point belongs
    # to the whole level. Movement back to the start cannot duplicate food.
    start()
    place(100)
    tick(FIRE1)
    assert block('ratHi', 16)[0] == 255 and word('points') == 0
    ram[s['hp']] = 1
    # Isolate healing from rooftop crow contact during these direct placements.
    ram[s['ratHi']:s['ratHi']+32] = [255]*32
    for i in range(46):
        x = block('fishX', 46)[i] + 256*block('fishXHi', 46)[i]
        y = block('fishY', 46)[i] + 256*block('fishYHi', 46)[i]
        if 20 <= i < 30:
            pot = block('biscuitPot', 10)[i-20]
            height = block('pawY', 24)[pot]+256*block('pawYHi', 24)[pot]+12
            place(x-16, height)
            ram[s['face']] = 0
            ram[s['attack']] = 1
            call('streetActions')
            ram[s['attack']] = 0
            assert get('rewardPhase') == 1
            for _ in range(24):
                if not block('covered', 24)[pot]:
                    break
                call('streetActions')
            assert not block('covered', 24)[pot]
            for _ in range(6):
                call('streetActions')
        place(x, y+(8 if 20 <= i < 30 else 16))
        call('collect')
        assert block('got', 46) == bytes([1])*(i+1) + bytes(45-i), i
        assert get('hp') == 1+max(0, min(i-19, 8)), (i,get("hp"),get("hurt"))
    assert word('points') == 8300
    assert (get('score'), get('treats'), get('coils')) == (20, 10, 16)
    for remaining in (2, 1, 0):
        ram[s['hp']] = 1
        place(136, 448)  # First biscuit already eaten.
        tick()
        assert get('hp') == 1
        place(7*SECTION+320)
        tick()
        assert status() == (RETRY if remaining else LOST, remaining, 0)
        stopped = clock()
        tick(count=100)
        assert clock() == stopped
        assert block('got', 46) == bytes([1])*46 and word('points') == 8300
        tick(FIRE1)
        if remaining:
            check_spawn(remaining)
            assert clock() == stopped
            assert block('got', 46) == bytes([1])*46 and word('points') == 8300
            tick(count=96)
            assert get('surface') == 2 and get('grounded') and not get('hurt')
            assert word('worldX') == 0 and get('hp') == 9
    restart(tick)
    assert not any(block('got', 46)) and not any(get(k) for k in ('score', 'treats', 'coils'))
    assert not word('points') and clock() == (LEVEL_SECONDS, 0)
    print('All 46 storage slots including unused records, ten biscuits, 8300 points, retries and reset OK')

    # One continuous PAL game from here on. No position or health edits.
    # Keep fire pressed from before each fatal hit until after the prompt.
    start()
    for lives in range(3, 0, -1):
        check_spawn(lives)
        # Drop from the first gate onto the puddle by the near pier.
        for f in range(200):
            frame(route_keys(4*(f//5)+min(3, f % 5)))
        for keys,frames in ((DOWN,10), (DOWN | FIRE1,5), (0,35)):
            for _ in range(frames):
                frame(keys)
        assert word('worldX') == 320 and get('surface') == 3
        for _ in range(920):
            frame(FIRE1)
            if get('state') != PLAY:
                break
        expected = (RETRY if lives > 1 else LOST, lives-1, 0)
        assert status() == expected, (lives, status())
        # A local branch through the checkpoint restore used to move Ami
        # out of bounds on the first idle frame after the final loss.
        frozen = scene()[:4]
        for _ in range(16):
            frame(FIRE1)
            assert status() == expected
            assert scene()[:4] == frozen, (expected, frozen, scene()[:4])
        frame()
        assert status() == expected
        assert scene()[:4] == frozen
        frame(FIRE1)
    for _ in range(25):
        frame(FIRE1)
        assert status() == (TITLE, 3, 9) and clock() == (LEVEL_SECONDS, 0)
    restart(frame)
    print('PAL joystick replay, two retries, held fire, game over and restart OK')

    # At PAL speed the clock must follow exactly the 40 Hz simulation.
    # The fifth PAL frame presents the previous state. Title, retry and
    # both endings consume no time. Cross the 256-second boundary in play.
    for state in (TITLE, HOME, LOST, RETRY):
        start()
        ram[s['state']] = state
        for _ in range(55):
            frame()
        assert clock() == (LEVEL_SECONDS, 0)
    start()
    for f in range(1, LEVEL_SECONDS*50+1):
        frame()
        steps = (4*f+4)//5
        assert clock() == (LEVEL_SECONDS-steps//40, steps % 40), (f, clock())
        assert status() == ((PLAY, 3, 9) if steps < LEVEL_SECONDS*40 else (RETRY, 2, 0))
    frame(FIRE1)
    check_spawn(2)
    assert clock() == (LEVEL_SECONDS, 0)

    # On the last tick the timer must take priority over an
    # otherwise fatal puddle tick and a simultaneous step through the door.
    for x, remaining in ((320, 1), (4046, 0)):
        place(x)
        ram[s['hp']] = 1
        ram[s['hurt']] = 0 if remaining else 4  # Timeout during a blink.
        ram[s['timeLeft']:s['timeLeft']+2] = [1, 0]
        ram[s['subSecond']] = 39
        tick(RIGHT)
        assert clock() == (0, 0)
        assert status() == (RETRY if remaining else LOST, remaining, 0)
        assert word('worldX') == x and not get('hurt')
        still = scene()
        tick(DOWN, count=60)
        assert scene() == still
        assert clock() == (0, 0) and get('lives') == remaining
        tick(FIRE1)
        if not remaining:
            restart(tick)
        else:
            check_spawn(remaining)
        assert clock() == (LEVEL_SECONDS, 0)
    assert bytes(ram[TERRAIN]) == game.terrain
    print(f'{LEVEL_SECONDS*50:,} PAL frames, menu pauses, timeout priority and countdown resets OK')


if __name__ == '__main__':
    verify()
