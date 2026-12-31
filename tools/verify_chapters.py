"""Check Stage 6b chapter pauses in the assembled PAL loop. Run from build/."""
from verify_route import Street, RIGHT, JUMP, PAW


def frozen(game):
    """Everything that should stay still while the new chapter is shown."""
    words = ('worldX', 'feet', 'camera', 'cameraY', 'timeLeft', 'points')
    flags = ('worldId', 'state', 'homeMode', 'phase', 'hp', 'lives', 'hurt',
             'timer', 'subSecond', 'vy', 'grounded', 'attack', 'swingClock',
             'swingFrame', 'rideId')
    foes = ('rats', 'ratHi', 'ratY', 'ratYHi', 'dir', 'foePhase', 'foeFrame')
    return (tuple(map(game.word, words)), tuple(map(game.get, flags)),
            tuple(bytes(game.ram[game.s[k]:game.s[k]+16]) for k in foes))


def wait_chapter(game, world, held=None):
    # Keep holding the input from the preceding exit, even if it includes
    # fire. The first regular tick must receive exactly the old edge history.
    get = game.get
    assert (get('worldId'), get('state'), get('homeMode'), get('phase')) == (world, 1, 0, 0)
    if world == 1:
        assert get('chapterFrames') == 0
        return
    assert get('chapterFrames') == 100
    if held is None:
        held = get('last')
    start = frozen(game)
    for remaining in reversed(range(100)):
        game.set('keys', held)
        game.call('palFrame')
        assert get('chapterFrames') == remaining and not get('edge'), (world, remaining)
        assert frozen(game) == start, (world, remaining)


def verify():
    game = Street(1, campaign=True)
    get, word = game.get, game.word

    def frame(keys=0):
        game.set('keys', keys)
        game.call('palFrame')

    def cross(world):
        game.call('returnTitle')
        assert (get('state'), get('homeMode'), get('chapterFrames')) == (0, 1, 0)
        game.set('selectWorld', world)
        frame()
        assert (get('worldId'), get('state'), get('chapterFrames')) == (world, 1, 0)
        game.place(4046, 744)
        game.put('points', 1234)
        game.put('timeLeft', 95)
        game.set('lives', 2)
        game.set('hp', 6)
        frame(RIGHT | PAW)
        assert get('chapterFrames') == 255 and get('worldId') == world
        start = frozen(game)
        for _ in range(270):
            frame(RIGHT | PAW)
            assert get('chapterFrames') == 255 and frozen(game) == start
        game.read_results()
        assert (word('points'), get('lives'), get('hp')) == (1234, 2, 6)
        if world == 4:
            assert (get('state'), get('homeMode'), get('chapterFrames')) == (2, 3, 0)
            return
        assert get('worldId') == world+1 and get('chapterFrames') == 100
        assert (word('worldX'), word('timeLeft'), get('subSecond')) == (0, 390, 0)

    for world in (1, 2, 3):
        cross(world)
        wait_chapter(game, world+1)
        frame(RIGHT | PAW)
        assert (word('worldX'), get('subSecond'), get('attack')) == (2, 1, 0)

        cross(world)
        start = frozen(game)
        frame(RIGHT | PAW)
        frame(JUMP)
        assert get('chapterFrames') == 98 and not get('edge')
        frame(PAW)
        assert not get('chapterFrames') and not get('edge') and frozen(game) == start
        frame(PAW)
        assert get('subSecond') == 1 and get('grounded') and not get('attack')
        frame()
        frame(PAW)
        assert get('attack') > 0

    cross(1)
    cross(4)  # Return to the menu during a pause, then go straight home.
    print('Three 100-frame pauses, frozen simulation, held and fresh fire, '
          'menu, direct starts and homecoming OK')


if __name__ == '__main__':
    verify()
