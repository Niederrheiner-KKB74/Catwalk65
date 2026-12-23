"""Run from build/. Exercise the hunters and raised paw routes on the assembled PRG."""
from verify_route import Street, PAW
from verify_trail_actions import start, material, project


def pose(a, n, slot, phase, side):
    if 120 <= phase < 240:
        expected = range(35, 39) if side < 0 else range(31, 35)
    elif 1 <= phase <= 12:
        expected = (10, 11) if side < 0 else (2, 3)
    elif 13 <= phase <= 60 or phase == 240:
        direction = side if phase <= 36 else -side
        expected = range(12, 16) if direction < 0 else range(4, 8)
    else:
        expected = (0, 1, 8, 9)
    a.cpu.x = slot
    assert a.call('actorPose') == 2
    frame = a.get('foeFrame', slot)
    assert frame in expected, (n, slot, frame, expected)
    # Dogs use the original street bank. Fox and marten omit the crow
    # poses between the two runs of dog frames (0..15 and 31..38).
    if n == 2:
        bank, index = 'FOES', frame
    else:
        bank = 'TRICKS'
        index = (24 if n == 4 else 0) + (frame if frame < 16 else frame-15)
    off = index*512
    art = bytes(a.ram[0xbc00:0xbd80])
    assert art == a.files[bank][off:off+384] and any(art), (n, slot, frame)
    return frame, art


def encounter(a, n, i, side, swat, offset):
    x = i*256 + a.get('ratStart', i)
    start(a, n, x+side*44, 744, i)
    a.set('animalRequest', 0)
    assert a.get('ratHi', i) == i and a.get('rats', i) == x % 256
    assert a.get('ratY', i) + 256*a.get('ratYHi', i) == 744
    assert all(material(a, u, 744) for u in range(x-48, x+72, 8))
    a.set('face', int(side == 1))
    # Staying still or creeping keeps the hunter asleep.
    a.call('enemies')
    assert not a.get('foePhase', i)
    a.put('prevX', x+side*46)
    a.set('ducked', 1)
    a.call('enemies')
    assert not a.get('foePhase', i)
    a.set('ducked', 0)
    assert not a.get('animalRequest')
    for t in range(1, 157 if swat else 94):
        a.set('attack', 10 if swat and t == 24 else 0)
        # Shift the sleep animation by one pose on the second trial.
        a.set('timer', t+offset)
        a.call('enemies')
        assert a.get('animalRequest') == ({1:13, 2:12, 4:14}[n] if t == 13 else 0)
        a.set('animalRequest', 0)
        a.put('prevX', a.word('worldX'))
        phase = a.get('foePhase', i)
        if swat and t >= 24:
            # Stunned for three seconds, then return without damage.
            assert phase == (min(t+96, 240) if t < 156 else 61)
            assert a.word('points') == 50 and a.get('hp') == 9
            dist = 24 if t < 144 else max(0, 24-2*(t-143))
        else:
            assert phase == t % 93
            assert a.get('hp') == (9 if t < 27 else 8)
            dist = max(0, 48-2*abs(t-36))
        assert a.get('rats', i) == x % 256 + side*dist
        yield pose(a, n, i, phase, side)


def hunters(a, n):
    start(a, n, 0, 744)
    slots = [i for i in range(16) if a.get('foeKind', i) == 1]
    assert len(slots) == 3
    poses = {}
    for trial, i in enumerate(slots):
        for side in (-1, 1):
            for swat in (False, True):
                poses.update(encounter(a, n, i, side, swat, trial*16))
    assert set(poses) == set(range(16)) | set(range(31, 39)), sorted(poses)
    assert len(set(poses.values())) == 24
    print(f'{n}: three hunters, both directions, alarm, contact, swat, recovery, 24 poses OK')


def route(a, n, half):
    dx = half*2048
    y = {1:584, 2:472, 4:528}[n]
    start(a, n, 1256+dx, y+56)
    off = 0x6000 + (n-1)*1024
    assert bytes(a.ram[0x56200:0x56400]+a.ram[0x56c00:0x56e00]) == a.files['TRICKS'][off:off+1024]
    expected = {}
    if n != 2:
        x, top, width = (1256, 584, 4) if n == 1 else (1296, 464, 2)
        expected = {(dx+x+8*(i % width), top+8*(i//width)): 32+i+32*(i>=8) for i in range(16)}
    for t in range(11):
        a.tick(PAW if t == 1 else 0)
        assert a.get('escapeStep',half) == t
        cell = project(a, dx+1120, y-112, 'drawStreetActions')
        a.call('drawWeb')
        actual = {(u,v): cell(u,v) for u in range(dx+1120,dx+1440,8) for v in range(y-112,y+80,8)
                  if 32 <= cell(u,v) < 40 or 72 <= cell(u,v) < 80}
        assert actual == (expected if t == 0 else {}), (n, t, actual)
    print(f'{n}, bridge {half+1}: raised route tiles, projection and release OK')


if __name__ == '__main__':
    game = Street(1, campaign=True)
    # JourneyRam normally does not fetch the street dogs.
    game.ram.banks[0x833] = game.files['FOES']
    for world in (1, 2, 4):
        hunters(game, world)
        for half in (0,1):
            route(game, world, half)
