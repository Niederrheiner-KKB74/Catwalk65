"""Verify long DOWN on the roofs and lower EIS sills. Run from build/."""
from verify_enemies import HIGH
from verify_pace import view
from verify_route import DOWN, Street


def encounter(game, slot, offset, wait=0, repeat=False):
    """Keep the stick down through the entire attack, then stand up safely."""
    get, word = game.get, game.word

    def bird():
        return (get('rats', slot) + 256*get('ratHi', slot),
                get('ratY', slot) + 256*get('ratYHi', slot))

    game.reset()
    perch_x, perch_y = bird()
    assert get('foeKind', slot) == 2
    window = perch_y == 448
    floor = perch_y + (136 if window else 48)
    x = perch_x + offset
    game.place(x, floor)
    game.put('camera', x-144)
    # Actual 40 Hz warning, lowest point, turn and landing. The higher
    # window grants 16 extra warning ticks and uses a half-speed dive.
    warning, low, turn, land = (28, 58, 88, 130) if window else (12, 27, 42, 84)
    # A stationary Ami retriggers the bird on the last cooldown tick.
    # Keep DOWN held across the cooldown into a second attack.
    period = land + 31
    release = land + 8 + (period if repeat else 0)
    samples = []
    tick = 0
    for _ in range((release+16)*5//4):
        down = wait <= tick < release
        game.set('keys', DOWN if down else 0)
        game.call('palFrame')
        game.call('projectFrame')
        left, top, feet, dx = view(get, word)
        if get('phase'):
            tick += 1
            assert bool(get('ducked')) == down, (x, tick, 'posture')
        bx, by = bird()
        age = (tick-1) % period + 1
        phase = get('foePhase', slot)
        detail = (x, tick, phase, feet-top, by-top)
        assert word('worldX') == x and feet == floor and get('grounded'), detail
        assert get('hp') == 9 and get('lives') == 3, detail
        assert 64 <= feet-top <= 192 and 0 <= x+dx-left <= 296, detail
        samples.append(feet-top)
        # Allow the camera to reveal the upper window during the warning.
        # The 16px crow must fit below the 8px HUD throughout the dive.
        # On roofs the lower perch also leaves room for the entire return.
        if warning <= age <= (turn if window else land):
            assert 24 <= by-top <= 200 and 0 <= bx-left <= 296, detail
        if age == warning:
            assert phase == 12 and (bx, by) == (perch_x, perch_y), detail
        if age == low:
            assert phase == 27 and by == floor-18, detail
            assert bx == perch_x + (30 if offset >= 0 else -30), detail
        if age == turn:
            assert phase == 42 and by == perch_y, detail
        if age >= land:
            assert phase == 84 + age-land and (bx, by) == (perch_x, perch_y), detail
    assert tick == release+16, detail
    assert not get('ducked') and not get('looking') and not get('lookDelay'), detail
    return samples


def survey():
    """Check all four worlds, including a steep descent already in view."""
    game = Street(1, campaign=True)
    for world, x, floor, normal in (
            (1, 836, 528, 116), (2, 844, 472, 116),
            (3, 112, 448, 116), (3, 1120, 448, 56), (4, 360, 480, 116)):
        game.reset()
        game.cpu.a = world
        game.call('startWorld')
        game.place(x, floor)
        game.put('camera', max(0, x-144))
        game.tick(0, 18)
        assert game.word('cameraY') == floor-normal, (world, x, floor)
        previous = normal
        for t in range(1, 301):
            game.tick(DOWN)
            row = game.word('feet')-game.word('cameraY')
            assert game.get('ducked') and game.word('feet') == floor
            assert game.word('worldX') == x and game.get('hp') == 9
            assert bool(game.get('looking')) == (t >= 20)
            assert game.get('lookDelay') == min(t, 20)
            assert row == max(min(normal, 64), previous - (6 if t >= 20 else 0))
            previous = row
        assert game.word('timeLeft') == 383
        for _ in range(10):
            game.tick()
            row = floor-game.word('cameraY')
            assert not game.get('looking') and not game.get('ducked')
            assert previous <= row <= previous+6
            previous = row
        assert row == normal
    print('Four worlds, 300 ticks each, capped view and smooth return OK')


def verify():
    survey()
    game = Street(1)
    samples = []
    for slot in HIGH:
        samples.extend(encounter(game, slot, -30, repeat=slot in (3, 5)))
    # Across the grate or at the far end of each sill, a standing Ami
    # would still be struck. Test both initial directions and a late duck.
    for slot in (3, 5, 11):
        # Directly beneath a perch the bird takes the positive X arc.
        # The wall to the left of EIS shortens the accessible sill.
        for dx in ((-52, 0) if slot == 5 else (-64, 0, 64)):
            samples.extend(encounter(game, slot, dx))
        samples.extend(encounter(game, slot, -48))
        samples.extend(encounter(game, slot, 8 if slot == 5 else 30, wait=10))
    print(f'Eight elevated crows, both approach directions, safe release, '
          f'{len(samples)} PAL frames, paw rows {min(samples)}..{max(samples)} OK')


if __name__ == '__main__':
    verify()
