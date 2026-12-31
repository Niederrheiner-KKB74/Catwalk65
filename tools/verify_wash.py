"""Check Ami's grooming at 40 Hz, including input and drawing at 50 Hz.

Run in build/ after tools/build.py. Use the actual PRG, collision data,
pose banks and DMA descriptors. No ROM or emulator is required.
"""
from verify_loader import SLOTS, StartupRam, install_level
from verify_perf import Meter
from verify_route import Street, UP, DOWN, LEFT, RIGHT, PAW, JUMP

GROUND = 744
WALL_BUFFER = 0x59c00
STEPS = (0, 1, 2, 1, 2, 3, 4, 5, 4, 3, 1, 0)


def game_with_graphics():
    game = Street(1)
    startup = StartupRam()
    startup[:65536] = game.ram
    for name, (source, target, _) in SLOTS.items():
        data = game.files[name]
        startup.attic.update(enumerate(data, source))
        if target:
            startup[target:target+len(data)] = data
    install_level(startup, game.files, game.s)
    game.ram = game.cpu.memory = Meter(startup, game.s)
    game.call('saveStreet')
    return game


def verify():
    game = game_with_graphics()
    get, word, call = game.get, game.word, game.call

    def start(world=3, x=30, face=0):
        game.reset()
        game.cpu.a = world
        call('startWorld')
        game.place(x, GROUND)
        game.set('face', face)
        assert not get('washTicks')

    def frame(keys=0):
        game.set('keys', keys)
        call('palFrame')

    def drawn():
        # Project onto a fixed visible row. Read the actual RRB word, since
        # phases 3 and 4 can display fromPose instead of choosePose.
        game.put('viewFeet', GROUND)
        game.put('viewY', 568)
        game.put('coarseY', 568)
        address = 0x8500+19*192+2*90
        game.ram[address:address+2] = [0, 0]
        call('drawAmi')
        glyph = game.ram.word(address)
        if glyph == (WALL_BUFFER >> 6)+1:
            pose = get('wallCache')
            if pose >= 176:
                # Check the DMA source, including the last pose's blank guard.
                src = (48+pose-176)*1024
                assert bytes(game.ram[WALL_BUFFER:WALL_BUFFER+1088]) == game.files['AMIWALL'][src:src+1088]
            return pose
        assert 0x481 <= glyph < 0x7d9, hex(glyph)
        return 0

    # Two complete byte wraps in both directions. Repeated reads must not
    # advance time. This also covers the stand-to-stream handoff and back.
    for face, base in ((0, 176), (5, 182)):
        start(face=face)
        for f in range(1, 641):
            frame()
            ticks = f-f//5
            age = ticks % 256
            expected = base+STEPS[(age-160)//8] if age >= 160 else 23*bool(face)
            assert call('choosePose') == call('choosePose') == expected, (face, f, age)
            pose = drawn()
            assert get('washTicks') == age and get('phase') == f % 5
            # At 3/5 and 4/5 interpolation the previous tick is closer.
            shown = (ticks - (f % 5 >= 3)) % 256
            assert pose == (base+STEPS[(shown-160)//8] if shown >= 160 else 0), (face, f)
            assert (word('worldX'), word('feet'), word('points')) == (30, GROUND, 0)
            assert (390-word('timeLeft'))*40 + get('subSecond') == ticks
    print('Two full idle cycles per direction, 40/50 Hz and all twelve RRB poses OK')

    # A one-frame tap must cancel on the sampled frame, with the original
    # input latency. Only the fifth display frame defers simulation.
    for face in (0, 5):
        for phase in range(5):
            for key in (LEFT, RIGHT, UP, DOWN, PAW, JUMP):
                start(face=face)
                game.set('washTicks', 200)
                game.set('phase', phase)
                game.set('fromPose', call('choosePose'))
                assert drawn() >= 176
                frame(key)
                assert not get('washTicks') and drawn() < 176, (face, phase, key)
                if phase == 4:
                    assert get('edge') & key and not get('subSecond')
                    frame()
                assert get('subSecond') == 1 and call('choosePose') < 176
                if key in (LEFT, RIGHT):
                    assert word('worldX') == (28 if key == LEFT else 32)
                elif key in (UP, JUMP):
                    assert not get('grounded') and word('feet') == GROUND-11
                elif key == DOWN:
                    assert get('ducked')
                else:
                    assert get('attack') == 11
    print('60 one-frame taps including both fire buttons and every PAL phase OK')

    # A buffered action must finish before the next four-second wait begins.
    for key in (JUMP, PAW):
        start()
        game.set('washTicks', 224)
        game.set('phase', 4)
        frame(key)
        idle = 0
        for _ in range(250):
            frame()
            if get('grounded') and not (get('landing') or get('attack')):
                idle += bool(get('phase'))
            assert get('washTicks') == idle
            if idle == 160:
                break
            assert call('choosePose') < 176
        assert idle == 160 and call('choosePose') == 176
    print('Fresh four-second wait after jump, landing and paw strike OK')

    # Holding against the left boundary is movement intent even at X=0.
    start(x=0)
    for _ in range(240):
        frame(LEFT)
        assert not get('washTicks') and word('worldX') == 0
    start(x=2060)
    game.set('washTicks', 200)
    for _ in range(40):
        frame(DOWN)
    assert get('rested') and get('napTicks') == 32 and not get('washTicks')
    assert 168 <= call('choosePose') < 176

    start(x=152)
    frame(UP)
    for _ in range(220):
        frame()
        assert get('climbing') and not get('washTicks')
    start(x=1040)
    frame(DOWN)
    for _ in range(220):
        frame()
        assert get('inCellar') and not get('washTicks')

    # The swing transports Ami before prevX is stored. Standing on it
    # therefore looks like idling if only worldX == prevX is considered.
    start(world=4, x=748)
    game.place(748, 641)
    game.put('camera', 604)
    game.set('surface', 1)
    for _ in range(320):
        frame()
        assert get('grounded') and not get('washTicks')
        assert word('feet') == 512+get('seatY', get('swingFrame'))
    print('Blocked movement, sleeping, stationary grip, cellar and two swing trips OK')

    # No stale fromPose on the same tick as a hit. Retry and chapter
    # entry must both invalidate any pre-existing post-loader state.
    for phase in (2, 3):
        start(x=320)
        game.set('phase', phase)
        game.set('washTicks', 200)
        frame()
        assert get('hp') == 8 and get('hurt') == 90
        assert not get('washTicks') and drawn() < 176
    start()
    game.set('washTicks', 200)
    game.put('timeLeft', 1)
    game.set('subSecond', 39)
    frame()
    assert get('state') == 4
    frame(PAW)
    assert get('state') == 1 and not get('washTicks') and get('lives') == 2
    game.set('washTicks', 200)
    call('nextWorld')
    assert get('worldId') == 4 and get('chapterFrames') == 100
    for _ in range(100):
        frame()
        assert not get('washTicks')
    game.set('washTicks', 200)
    call('returnTitle')
    assert get('homeMode') == 1 and not get('washTicks')
    print('Hits, timeout, retry, chapter card and return to title OK')


if __name__ == '__main__':
    verify()
