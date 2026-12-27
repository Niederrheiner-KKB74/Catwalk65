"""Replay encounters from both playable street blocks. Run in build/."""
from math import pi, sin

from verify_route import Street


DOWN, LEFT, RIGHT, SWAT, FIRE2 = 2, 4, 8, 16, 32
GROUND, PERCH = 744, 696
CROWS = (1, 9)
HIGH = (3, 5, 11, 13)


def section_edges():
    """Let real hedgehogs approach Ami, then mirror the limits in RAM."""
    g = Street(1, campaign=True)
    for world, slot, x, y, contact in ((1, 14, 3582, 744, 16), (4, 2, 510, 592, 8)):
        for swat in (False, True):
            g.reset()
            g.cpu.a = world
            g.call('startWorld')
            g.set('animalRequest', 0)
            g.place(x, y)
            g.put('camera', x-132)
            g.tick()
            assert g.get('animalRequest') == 16
            g.set('animalRequest', 0)
            g.tick(0, contact-2)
            assert g.get('hp') == 9 and not g.get('animalRequest')
            g.tick(SWAT if swat else 0)
            assert g.get('room') == x//512 and g.word('worldX') == x
            assert g.get('hp') == (9 if swat else 8)
            assert (g.get('ratHi', slot) == 255) == swat
            if world == 4:
                assert g.get('got', 3) == 1 and g.word('points') == 100

    # Put one small patrol beside the seam on either side. An odd
    # timer holds its position. Test the original asymmetric hit box,
    # the 27px paw and the 72px warning at their exact limits.
    for side, slot, target in ((1, 2, 512), (-1, 0, 510)):
        g.reset()
        g.cpu.a = 4 if side == 1 else 1
        g.call('startWorld')
        g.set('timer', 1)
        g.set('surface', 0)
        g.set('face', 0 if side == 1 else 5)
        g.ram[g.s['ratHi']:g.s['ratHi']+32] = [255]*32
        y = g.get('ratY', slot) + 256*g.get('ratYHi', slot)
        for swat in (False, True):
            for distance in (14, 15, 16, 27, 28, 72, 73):
                g.place(target-side*distance, y)
                g.ram[g.s['rats']+slot] = target & 255
                g.ram[g.s['ratHi']+slot] = target//256
                g.ram[g.s['riseTick']+slot] = 0
                g.set('attack', 10 if swat else 0)
                g.set('animalRequest', 0)
                g.set('hurt', 0)
                g.set('hp', 9)
                g.call('enemies')
                assert g.get('animalRequest') == (16 if distance <= 72 else 0), (side, swat, distance)
                assert (g.get('ratHi', slot) == 255) == (swat and distance <= 27)
                hit = not swat and -14 <= side*distance <= 15
                assert g.get('hp') == (8 if hit else 9)
    print('Hedgehogs on forest floor and garden ledge, both seam directions and cue limits OK')


def check_flight(path):
    """Positions relative to the perch, reflected to face right on departure."""
    assert len(path) == 73
    # The bird keeps travelling at 2 px/tick even at the bottom of the dive.
    for t, (dx, dy) in enumerate(path[:31]):
        assert dx == 2*t and dy == round(30-(2*t-30)**2/30), (t, dx, dy)
    # A single bank beyond the end of the dive. As horizontal speed
    # drops to zero, the crow must still be climbing, with no hover.
    for t in range(31, 43):
        dx, dy = path[t]
        assert dx == 60+2*round(4*sin(pi*(t-30)/12)), (t, dx)
        assert 1 <= path[t-1][1]-dy <= 4, (t, dy)
    assert path[42] == (60, -35)
    # On the way home, pass over the outbound trajectory, crest once,
    # then descend gently onto the perch without snapping into place.
    heights = [dy for dx, dy in path[42:]]
    crest = heights.index(min(heights))
    assert -38 <= heights[crest] <= -36
    for t in range(43, 73):
        dx, dy = path[t]
        assert dx == 2*(72-t) and (dy < 0 if t < 71 else dy <= 0), (t, dx, dy)
        step = dy-path[t-1][1]
        assert (-2 <= step <= 0 if t <= 42+crest else 0 <= step <= 3), (t, step)
    assert path[-1] == (0, 0)


def verify(level, dogs, rat_x):
    print(f'LEVEL{level}')
    street = Street(level, campaign=True)
    cpu, ram, s = street.cpu, street.ram, street.s

    def get(name, i=0):
        return ram[s[name]+i]

    def put(name, value):
        ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def word(name):
        return cpu.WordAt(s[name])

    def pos(i):
        return (get('rats', i)+256*get('ratHi', i),
                get('ratY', i)+256*get('ratYHi', i))

    def call(name, stop=None):
        sp = cpu.sp
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == stop or cpu.pc == 0xfff:
                cpu.sp = sp
                return cpu.pc == stop
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def place(x, y=GROUND):
        ram[s['room']] = x//512
        put('worldX', x)
        put('feet', y)

    def setup(x, y=GROUND):
        call('reset')
        for name in ('keys', 'last', 'edge', 'timer'):
            ram[s[name]] = 0
        place(x, y)
        # Exclude points and healing from items, even at the perch.
        ram[s['got']:s['got']+46] = [1]*46

    def tick(keys=0, count=1):
        for _ in range(count):
            ram[s['keys']] = keys
            call('sampleInput')
            call('tick')

    setup(0)
    home = [pos(i) for i in range(16)]
    tick(count=2)
    for i, (x, y) in enumerate(home):
        if i in HIGH:
            assert get('foeKind', i) == 2 and pos(i) == (x,y)
            assert (x, y) == {3:(912,424), 5:(1456,448),
                              11:(2960,288), 13:(3504,448)}[i]
            continue
        kind = 1 if i in dogs else 2 if i in CROWS else 0
        assert get('foeKind', i) == kind and not get('foePhase', i)
        if kind:
            assert pos(i) == (x, y) == (512*(i//2)+(120 if i in dogs else 416),
                                        GROUND if i in dogs else PERCH)
        else:
            if i % 2 == 0:
                assert (x, y) == (512*(i//2)+rat_x, GROUND)
            assert pos(i) == (x+(2 if i % 2 else -2), y)
    # Keep a body length clear of the midpoint basket and both scaffolds.
    # Dogs lunge up to 48px from home, beyond the ordinary patrol limit.
    for i,edge in ((8,2096),(2,568),(10,2616)):
        assert get('foeKind', i) == int(i in dogs)
        assert get('minXHi',i)*256 + get('minX',i) >= edge+24
        if i in dogs:
            assert home[i][0]-48 >= edge+16
    print('Six rats, four dogs and six crows across two blocks OK')
    for i in HIGH:
        x, y = home[i]
        surface = 584 if y == 448 else y+48
        low, land = (57, 129) if y == 448 else (26, 83)
        if y == 448:
            # EIS. After the visible warning, even a late DOWN can duck
            # the attack. Holding it does not freeze the encounter.
            for dodge in (False, True):
                setup(x-30, surface)
                put('cameraY', surface-72)
                tick(count=28)
                assert word('cameraY') == 424 and pos(i) == home[i]
                tick(count=21)
                assert get('hp') == 9
                key = DOWN if dodge else 0
                tick(key)
                assert get('hp') == (9 if dodge else 8)
                tick(key, 38)
                assert get('foePhase', i) == 42 and not get('looking')
                assert get('hp') == (9 if dodge else 8)
                if dodge:
                    tick(DOWN, 21)
                    assert get('foePhase', i) == 63 and get('ducked')
                    assert not get('looking') and word('cameraY') == surface-160
            # Even after stopping at the right end, walking off the
            # sill must reveal the whole awning before Ami drops.
            setup(x, surface)
            put('cameraY', surface-72)
            tick(count=28)
            for _ in range(8):
                top = word('cameraY')
                tick(RIGHT)
                if not get('grounded'):
                    break
            assert not get('grounded') and 640-top <= 192
        for sign in (-1,1):
            setup(x+sign*40,744)
            cpu.x = i
            call('noticeFoe')
            assert not get('foePhase', i)
            place(x+sign*40, y)
            cpu.x = i
            call('noticeFoe')
            assert not get('foePhase', i)
            place(x+sign*40, surface)
            cpu.x = i
            call('noticeFoe')
            assert get('foePhase', i) == 1
            flight = []
            for _ in range(land):
                call('updateFoes')
                flight.append(pos(i))
            assert all(y-38 <= v <= surface-18 and 0 <= sign*(u-x) <= 68 for u,v in flight)
            assert flight[low-1] == (x+sign*30, surface-18)
            if y == 448:
                assert flight[:27] == [home[i]]*27 and flight[27][1] > y
                assert max(abs(a[1]-b[1]) for a,b in zip(flight, flight[1:])) <= 8
            assert (x+sign*60, y-35) in flight and pos(i) == home[i]
            # Stun at the low point. Check Y across a page transition
            # in both directions and on a retry mid-dive.
            for retry in (True, False):
                setup(x+sign*40, surface)
                cpu.x = i
                call('noticeFoe')
                for _ in range(low):
                    call('updateFoes')
                assert pos(i) == flight[low-1]
                if retry:
                    call('spawn')
                    assert pos(i) == home[i]
                    continue
                cpu.x = i
                call('swatFoe')
                for t in range(156):
                    call('updateFoes')
                    assert y-8 <= pos(i)[1] <= surface
                    if 5 <= t < 119:
                        assert pos(i)[1] == surface
                        if surface == 584:
                            assert 1416 <= pos(i)[0]%2048 <= 1456
                assert pos(i) == home[i] and word('points') == 50
            if surface == 584:
                # A mid-air hit beyond either edge must settle on the
                # lower sill, even at the widest point of the turn.
                for count in (87, 94):
                    setup(x+sign*40, surface)
                    cpu.x = i
                    call('noticeFoe')
                    for _ in range(count):
                        call('updateFoes')
                    assert not 1416 <= pos(i)[0]%2048 <= 1456
                    cpu.x = i
                    call('swatFoe')
                    for _ in range(60):
                        call('updateFoes')
                    px, py = pos(i)
                    assert 1416 <= px%2048 <= 1456 and py == surface
                    assert get('foePhase', i) == 180
                    for _ in range(96):
                        call('updateFoes')
                    assert pos(i) == home[i] and word('points') == 50
            setup(x,y)
            cpu.x = i
            call('swatFoe')
            assert word('points') == 50
            for _ in range(160):
                call('updateFoes')
            assert pos(i) == home[i] and not get('foePhase', i)
    print('High perches, two directions, swoop, stun and return OK')

    # Stop at pose selection, before any sprite DMA. Isolate the chosen
    # slot so a neighbouring patrol cannot hide a clipping error.
    for i in dogs+CROWS:
        x, y = home[i]
        setup(x)
        ram[s['section']] = i//2
        ram[s['rats']+(i ^ 1)] = ram[s['ratHi']+(i ^ 1)] = 255
        for left, top, visible in ((x-160, 568, True), (x-352, 568, False),
                                   (x+8, 568, False), (x-160, 312, False)):
            put('paddedX', left)
            put('coarseY', top)
            assert call('drawSection', s['actorPose']) == visible, (i, left, top)
        ram[s['rats']+i] = ram[s['ratHi']+i] = 255
        put('paddedX', 0xffe8)  # left camera limit, where $ffff could wrap on-screen
        put('coarseY', 568)
        assert not call('drawSection', s['actorPose'])
    print('Horizontal and vertical clipping and removal before pose DMA OK')

    for i in dogs+CROWS:
        x, y = home[i]
        dog = i in dogs
        reach, cooldown = (56, 61) if dog else (64, 84)
        for side, key in ((-1, RIGHT), (1, LEFT)):
            # Walk into range, then leave the street. Every phase must
            # advance off-screen, including the return and cooldown.
            setup(x+side*(reach+4))
            tick(key)
            assert get('foePhase', i) == 0
            tick(key)
            place(512 if i == 1 else 0)
            path = []
            for phase in range(1, cooldown+32):
                assert get('foePhase', i) == phase, (i, phase)
                if dog:
                    distance = max(0, min(phase-12, 24, 60-phase))
                    assert pos(i) == (x+side*2*distance, y), (i, phase)
                else:
                    if phase <= 12 or phase >= cooldown:
                        assert pos(i) == home[i], (i, phase)
                    if 12 <= phase <= cooldown:
                        px, py = pos(i)
                        path.append(((px-x)*side, py-y))
                        facing = side if phase < 49 else -side
                        assert get('dir', i) == (facing & 255), (i, phase)
                tick()
            assert get('foePhase', i) == 0 and pos(i) == home[i]
            if not dog:
                check_flight(path)
                place(x+side*reach)
                tick()
                assert get('foePhase', i) == 1 and get('dir', i) == (side & 255)

            # Walking straight into the attack costs one heart. A swat
            # during the approach has to connect before taking damage.
            for fight in (False, True):
                setup(x+side*(reach+2))
                tick(key, 12)
                assert get('foePhase', i) == 12 and get('hp') == 9
                tick(key | (SWAT if fight else 0))
                tick(key, 20)
                assert get('hp') == (9 if fight else 8), (i, side, fight)
                assert pos(i)[0] != 65535 and (get('foePhase', i) >= 120) == fight
                assert word('points') == (50 if fight else 0)
                if not dog and not fight:
                    # Run past the perch and reverse. A hit must not
                    # cause another dive or change the bank direction.
                    tick(key, 8)
                    for dx, dy in path[30:]:
                        tick(LEFT if side < 0 else RIGHT)
                        assert pos(i) == (x+side*dx, y+dy)
                    assert get('hp') == 8
                if fight:
                    place(512 if i == 1 else 0)
                    tick(count=160)
                    assert pos(i) == home[i] and word('points') == 50
                    call('reset')
                    assert pos(i) == home[i] and not get('foePhase', i)

        # Matching low bytes alone must never trigger, remove or hit.
        for px, py in ((x+(256 if dog else -256), GROUND), (x, y-256)):
            setup(px, py)
            tick(SWAT)
            assert get('hp') == 9 and not get('foePhase', i) and pos(i) == home[i]
    print('Both approaches, parabolic dives, banked returns, cooldown and swat scoring OK')

    # Each dog and crow can be stunned again after returning. Repeated
    # swings inside the first stun cannot earn points or restart the clock.
    seen = set()
    for i in dogs+CROWS:
        x, y = home[i]
        dog = i in dogs
        for side, key in ((-1, RIGHT), (1, LEFT)):
            setup(x+side*(58 if dog else 66))
            tick(key, 12)
            tick(key | SWAT)
            for _ in range(10):
                if get('foePhase', i) == 120:
                    break
                tick(key)
            assert get('foePhase', i) == 120 and word('points') == 50
            hit_x, hit_y = pos(i)
            assert hit_x != x and (dog or hit_y > y)
            for age in range(120):
                assert get('foePhase', i) == 120+age
                assert pos(i) == (hit_x, min(GROUND, hit_y+3*age))
                assert word('points') == 50 and get('hp') == 9
                cpu.x = i
                call('selectFoe')
                pose = (31 if dog else 39) + (4 if side < 0 else 0) + (((120+age)//8) % 4)
                assert cpu.a == pose
                seen.add(cpu.a)
                # Keep Ami in swat range, even after the crow drops.
                tick(SWAT if age % 16 == 1 else 0)
            last_x, last_y = hit_x, GROUND
            route = []
            while get('foePhase', i) == 240:
                px, py = pos(i)
                assert abs(px-last_x) <= 2 and abs(x-px) <= abs(x-last_x)
                assert abs(py-last_y) <= 6 and home[i][1]-8 <= py <= GROUND
                assert get('hp') == 9 and word('points') == 50
                route.append((px, py))
                assert len(route) <= 34
                last_x, last_y = px, py
                tick()
            assert pos(i) == home[i] and get('foePhase', i) == (61 if dog else 84)
            if not dog:
                assert len(route) == 34 and min(py for _, py in route) <= PERCH
            # Re-enter after cooldown and swat again. Isolate other slots.
            place(512 if i == 1 else 0)
            tick(count=32)
            assert get('foePhase', i) == 0
            place(x, y)
            tick(SWAT)
            assert pos(i) == home[i] and get('foePhase', i) == 120 and word('points') == 100
            place(512 if i == 1 else 0)
            tick(count=120)
            assert pos(i) == home[i] and get('foePhase', i) == (61 if dog else 84)
    assert seen == set(range(31, 47))
    print('Three-second stuns, sixteen star poses, one 50-point award per hit and smooth recovery OK')

    # Rats still disappear on the spot and give no stun bonus.
    setup(rat_x-12)
    tick(SWAT)
    assert pos(0)[0] == 65535 and word('points') == 0
    tick(count=200)
    assert pos(0)[0] == 65535 and get('hp') == 9 and word('points') == 0
    print('Rat removal without points OK')

    for i in dogs:
        x, _ = home[i]
        setup(x)
        tick(count=20)
        assert not get('foePhase', i) and get('hp') == 9
        tick(RIGHT)
        tick(count=11)
        assert get('foePhase', i) == 12 and get('hp') == 9
        tick()
        assert get('foePhase', i) == 13 and get('hp') == 8
        for side, key in ((-1, RIGHT), (1, LEFT)):
            setup(x+60*side)
            tick(DOWN | key, 120)
            assert cpu.WordAt(s['worldX']) == x-60*side and get('ducked')
            assert not get('foePhase', i) and pos(i) == home[i] and get('hp') == 9
            setup(x+60*side)
            tick(key, 10)
            tick(FIRE2 | key)
            tick(key, 40)
            assert get('hp') == 9 and (cpu.WordAt(s['worldX'])-x)*side < 0
        setup(x+40)
        tick(FIRE2)
        tick(count=21)
        assert not get('grounded') and not get('foePhase', i)
        tick()
        assert get('grounded') and get('foePhase', i) == 1
        setup(x-40)
        tick(DOWN | SWAT)
        assert get('ducked') and get('foePhase', i) == 1
        tick(DOWN, 32)
        assert get('hp') == 8  # ducking cannot protect against a ground attack
    print('Quiet stops, sneak past, jump over, landing and noisy swats OK')

    for i in CROWS:
        x, y = home[i]
        for feet in (719, 720):
            setup(x, feet)
            tick()
            assert get('foePhase', i) == int(feet >= 720)
        for dy in (-13, -12, 0, 12, 13):
            setup(x, y+dy)
            tick(DOWN)
            assert get('hp') == 9-int(abs(dy) <= 12)
        for side, key in ((-1, RIGHT), (1, LEFT)):
            # Meet at the very bottom, then keep sneaking as Ami and the
            # crow cross one another. A miss must also finish the flight.
            setup(x+57*side)
            tick(DOWN | key, 27)
            assert get('ducked') and pos(i) == (x+30*side, GROUND-18)
            assert cpu.WordAt(s['worldX']) == pos(i)[0] and get('hp') == 9
            tick(DOWN | key, 57)
            assert get('foePhase', i) == 84 and pos(i) == home[i] and get('hp') == 9

            # A stationary target under the low point is in horizontal
            # range throughout the danger window, including both edges.
            setup(x+30*side)
            tick(count=20)
            assert get('hp') == 9 and pos(i)[1] == GROUND-25
            tick()
            assert get('hp') == 8 and pos(i)[1] == GROUND-23
            for stand in range(21, 35):
                setup(x+30*side)
                tick(DOWN, stand-1)
                assert get('hp') == 9
                tick()
                assert get('hp') == 9-int(stand <= 33), (i, side, stand)
        tick(count=15)
        assert get('foePhase', i) == 49 and pos(i) != home[i]
        call('reset')
        assert pos(i) == home[i] and not get('foePhase', i)
    print('Crow height thresholds, same-level contact, ticks 21-33 and mid-bank reset OK')


if __name__ == '__main__':
    section_edges()
    verify(1, (2, 6, 10, 14), 120)
