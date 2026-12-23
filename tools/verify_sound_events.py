"""Run from build/. Exercise gameplay sound requests on the assembled D81.

The simulation runs without audioTick. Read and consume each pending cue
after a tick so consecutive requests cannot hide behind an unchanged byte.
"""
from verify_route import Street, DOWN, PAW


def start(a, world):
    a.reset()
    a.cpu.a = world
    a.call('startWorld')
    for label in ('sampleRequest', 'hissLock', 'birdRequest', 'sceneRequest'):
        a.set(label, 0)


def take(a, label):
    cue = a.get(label)
    a.set(label, 0)
    return cue


def encounters(a, world):
    birds = small = 0
    for i in range(16 if world == 3 else 24):
        start(a, world)
        if a.get('ratHi', i) == 255:
            continue
        x = a.get('rats', i) + 256*a.get('ratHi', i)
        y = a.get('ratY', i) + 256*a.get('ratYHi', i)
        if a.get('foeKind', i) == 0:
            # Stand just outside the damage box, then hit a rat or hedgehog.
            a.place(x-16, y)
            a.set('timer', 1)
            a.call('enemies')
            assert not a.get('sampleRequest') and a.get('ratHi', i) != 255
            a.set('attack', 10)
            a.call('enemies')
            assert a.get('ratHi', i) == 255 and take(a, 'sampleRequest') == 2, (world, i)
            assert a.get('hissLock') == 40
            a.call('enemies')
            assert not a.get('sampleRequest')
            small += 1
        elif a.get('foeKind', i) == 2:
            # Above EIS the extra warning and half steps make phase 13
            # last two ticks. The return and cooldown must stay quiet.
            window = y == 448
            a.place(x-30, 584 if window else y+48)
            a.set('ducked', 1)
            for tick in range(1, 163 if window else 117):
                a.call('enemies')
                expected = world+2 if tick == (30 if window else 13) else 0
                assert take(a, 'birdRequest') == expected, (world, i, tick)
            assert a.get('foePhase', i) == 1, (world, i)
            birds += 1
    assert birds == (5, 6, 6, 4)[world-1] and small > 0
    print(f'World {world}: {birds} single takeoff calls and {small} small-enemy hits OK')


def pigeons(a):
    start(a, 3)
    for half in (0, 2048):
        for x, y in ((472, 744), (1056, 584), (1352, 464), (1544, 584)):
            a.place(half+x, y)
            # Each delay plus four ticks reaches the first flying pose.
            calls = (12, 24) if x == 472 else (10,)
            for tick in range(1, 151):
                a.call('startleBirds')
                assert take(a, 'birdRequest') == (7 if tick in calls else 0), (half, x, tick)
    # Enter the cellar one tick before the front pigeon would take off.
    start(a, 3)
    a.set('birdTime', 10)
    a.place(1048, 744)
    a.tick(DOWN)
    assert a.get('inCellar') and a.get('birdTime') == 11
    a.tick(repeat=14)
    assert not a.get('birdRequest') and a.get('birdTime') == 11
    print('Street: both pigeon pairs, all six single takeoffs and a quiet cellar OK')


def bridges(a, world):
    impact = 8 if world in (1, 4) else 9
    for half in (0, 1):
        start(a, world)
        a.place(1256+2048*half, (640, 528, 640, 584)[world-1])
        a.tick()
        assert not a.get('sceneRequest')
        for tick in range(1, 14):
            a.tick(PAW if tick == 1 else 0)
            assert a.get('escapeStep', half) == min(tick, 10)
            assert take(a, 'sceneRequest') == (impact if tick == 10 else 0), (world, half, tick)


def rides(a, world):
    # Keep Ami off the seat. Move the camera alone to exclude the
    # platform horizontally and vertically, including across X pages.
    centres = ((332, 1752), (448, 2496), (584, 2632), (840, 2496))
    for x in centres[world-1]:
        start(a, world)
        a.place(x-12, 744)
        a.set('grounded', 0)
        wind = world == 1 or (world == 4 and x == 840)
        y = 440 if world == 3 else 568
        for left, top, visible in ((x-160, y, True), (x+352, y, False), (x-160, y-256, False)):
            a.put('camera', left)
            a.put('cameraY', top)
            for tick in range(1, 129):
                a.call('stepSwing')
                due = tick % 64 == 32 if wind else tick % 16 == 8
                expected = (10 if wind else 11) if visible and due else 0
                assert take(a, 'sceneRequest') == expected, (world, x, left, top, tick)
            assert a.get('swingClock') == 0


if __name__ == '__main__':
    game = Street(1, campaign=True)
    for level in range(1, 5):
        encounters(game, level)
        bridges(game, level)
        rides(game, level)
    print('Eight bridge impacts and eight rides, in view and off screen, OK')
    pigeons(game)
