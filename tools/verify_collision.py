"""Exercise compact collision strips directly from the assembled disk.

Run from build/ after tools/build.py. Compare the CPU with the original
uncompressed layout. The complete playthrough lives in verify_route.py.
"""
from itertools import groupby
from pathlib import Path

from py65.devices.mpu6502 import MPU

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"assets/source"))
from street_layout import collision_map
from verify_loader import assets, expand_collision, install_level, symbols
from verify_pace import view


AIR, LEDGE, SOLID, WATER = range(4)
LEFT, RIGHT, SWAT, JUMP = 4, 8, 16, 32
SECTION, GROUND, GOAL = 512, 744, 8144
COLLISION = 0x6700


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg, collision = files['CATWALK'], files['L1COL']
    original = collision_map()
    assert prg[:2] == b'\x01\x20' and len(original) == 256*48
    assert expand_collision(collision) == original
    ram[0x2001:0x2001+len(prg)-2] = prg[2:]
    install_level(ram, files, s)
    terrain = slice(COLLISION, COLLISION+len(collision))
    ram[terrain] = collision

    def get(name, i=0):
        return ram[s[name]+i]

    def word(name):
        return cpu.WordAt(s[name])

    def put(name, value):
        ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def call(name):
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == 0xfff:
                return cpu.a
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def setup(x, feet=GROUND, speed=0, patrols=False):
        call('reset')
        for name in ('timer', 'keys', 'last', 'edge'):
            ram[s[name]] = 0
        ram[s['room']] = x//SECTION
        put('worldX', x)
        put('feet', feet)
        ram[s['vy']] = speed & 255
        if not patrols:
            for name in ('rats', 'ratHi'):
                ram[s[name]:s[name]+16] = [255]*16

    def tick(keys=0):
        ram[s['keys']] = keys
        call('sampleInput')
        call('tick')

    # Each byte describes four 8x8 squares. Include both sides of
    # every strip boundary and the two extra eastern barriers.
    east = collision_map(2)
    rows = []
    for y in range(96):
        row = []
        start = 256*(y//2)
        for cell in original[start:start+256]+east[start:start+256]:
            pair = cell >> (4*(y % 2))
            row.extend((pair & 3, (pair >> 2) & 3))
        rows.append(row[:512])
        for x, expected in enumerate(row):
            for offset in (0, 7):
                put('probeX', x*8+offset)
                put('probeY', y*8+offset)
                cpu.x = 0xa5
                actual = call('material')
                assert cpu.x == 0xa5, 'Row lookup clobbered the caller index'
                assert actual == expected, (x, y, offset, expected, actual)
    print('All 98,304 collision squares match the uncompressed layout at both corners, X preserved')

    ledges, puddles = [], []
    for y, row in enumerate(rows):
        left = 0
        for kind, group in groupby(row):
            right = left + 8*len(list(group))
            if kind == LEDGE:
                ledges.append((left, right, y*8))
            if kind == WATER:
                assert y*8 == GROUND and right-left == 24
                puddles.append(left)
            left = right
    assert puddles == [base+x for base in (0, 2048) for x in (320, 528, 1344, 1856)]
    assert set(rows[GROUND//8]) == {SOLID, WATER}
    landings = {(96, 192, 496), (112, 176, 448), (808, 888, 472), (2856, 2936, 336), (648, 784, 640)}
    assert len(ledges) == 76 and landings.issubset(ledges)
    assert min(y for _, _, y in ledges) == 336

    # One-way support depends on the centre, even when both paws span
    # an edge. A 32-pixel step can cross four different tile rows.
    for left, right, top in ledges:
        for centre in (left-2, left, (left+right)//2, right-2, right):
            if not 0 <= centre-12 < GOAL:
                continue  # An edge behind the left clamp or past the door.
            # An adjoining solid cap can catch a paw first.
            if any(rows[v][u//8] != AIR for v in range(top//8-3, top//8)
                   for u in range(centre-12, centre+12)) or any(
                    rows[top//8][u//8] == SOLID for u in range(centre-12, centre+12)):
                continue
            setup(centre-12, top-27, 32)
            tick()
            hit = left <= centre < right
            assert word('feet') == (top if hit else top+5), (centre, top)
            assert get('grounded') == hit
        if any(rows[v][u//8] == SOLID for v in range(top//8-4, top//8+1)
               for u in range(left, left+24)):
            continue
        setup(left, top+5, -11)
        tick()
        assert word('feet') == top-6 and not get('grounded')

    # The uncorrected Y would be 772. Only the exact wet strip hurts.
    for left in puddles:
        for centre in (left-2, left, left+22, left+24):
            setup(centre-12, GROUND-4, 32)
            tick()
            assert word('feet') == GROUND and get('grounded')
            assert get('hp') == 9-int(left <= centre < left+24), centre
    print(f'{len(ledges)} one-way spans, upward passage, fast falls and 8 puddle edges OK')

    # Start above the new roofs to retain the terminal-speed stress
    # test. Real terrace descents are covered by verify_route.py.
    for edge, hold, target in ((80, 3, 640), (456, 36, GROUND)):
        start = edge-14
        setup(start, 104)
        put('camera', max(0, start-132))
        put('cameraY', 0)
        speed = lowest = 0
        apex = 104
        for frame in range(80):
            ram[s['keys']] = (JUMP if frame == 0 else 0) | (RIGHT if frame < hold else 0)
            call('palFrame')
            call('projectFrame')
            _, top, feet, _ = view(get, word)
            apex = min(apex, word('feet'))
            if get('vy') < 128:
                speed = max(speed, get('vy'))
            lowest = max(lowest, word('feet')-word('cameraY'))
            assert 0 <= top <= 568 and 32 <= feet-top <= 189, (frame, top, feet)
            if get('grounded'):
                break
        assert speed == 32 and apex == 38 and lowest <= 188, (edge, speed, apex, lowest)
        assert get('grounded') and word('feet') == target and get('hp') == 9
    print('Roof jumps to low awning and pavement, terminal speed and PAL tracking OK')

    # Inject two ledges near the end of the map. Cross X and Y pages in
    # one step and sweep both tops. Remove the upper one to cause a fall.
    x, y = 3840, 512
    # The empty strip is shared with the rows above and below. Give
    # this synthetic obstacle a private strip in unused test screen RAM.
    entry = COLLISION+len(collision)-384+(y//16)*8+x//512
    saved = ram[entry]
    src = COLLISION+32*saved
    ram[entry] = 240
    dst = COLLISION+32*ram[entry]
    ram[dst:dst+32] = ram[src:src+32]
    cell = dst+(x//16)%32
    ram[cell] = LEDGE | (LEDGE << 4)
    setup(x-14, y-5, 20)
    tick(RIGHT)
    assert word('worldX') == x-12 and word('feet') == y and get('grounded')
    ram[cell] = LEDGE << 4
    for _ in range(6):
        tick()
    assert word('feet') == y+8 and get('grounded')

    # Replace the ledges with a single suspended solid.
    # Check its underside at zero and two pixels of horizontal overlap,
    # then its left wall at the top and bottom extremes of Ami's box.
    ram[cell] = SOLID
    for overlap in (0, 2):
        setup(x-24+overlap, y+39, -11)
        tick()
        assert word('feet') == y+(32 if overlap else 28) and not get('grounded')
        assert get('vy') == (0 if overlap else 246)
    for feet in (y, y+1, y+31, y+32):
        setup(x-24, feet)
        tick(RIGHT)
        assert word('worldX') == x-(24 if y < feet < y+32 else 22)
    ram[entry] = saved
    print('Synthetic stacked ledges, ceiling and single-pixel side contacts at X=3840, Y=512 OK')

    for room in (2, 5):
        left = room*SECTION+448
        assert rows[90][left//8:left//8+3] == [SOLID]*3
        lower = AIR if room == 2 else SOLID
        assert all(row[left//8:left//8+3] == [lower]*3 for row in rows[91:93])
        for key, step, stop in ((RIGHT, 2, left-24), (LEFT, -2, left+24)):
            setup(stop-step)
            for _ in range(5):
                tick(key)
                assert word('worldX') == stop and word('feet') == GROUND
            assert get('grounded') and not get('strideTick')
            # Start flush with the wall, hold towards the obstacle, then let
            # go above it. Continue to the opposite edge after landing.
            for t in range(28):
                tick((JUMP if t == 0 else 0) | (key if word('worldX') != left else 0))
            assert word('worldX') == left and get('grounded')
            # The planter and small bin have their own clear footprint.
            assert word('feet') == GROUND-24
            setup(left, GROUND-24)
            assert word('feet') == GROUND-24
            for t in range(1, 13):
                tick(key)
                assert word('worldX') == left+t*step
                assert get('grounded') == (t < 12), (room, key, t)
            for _ in range(10):
                tick()
            assert word('feet') == GROUND and get('grounded')
            # Even two pixels of overlap must catch a fast fall.
            setup(stop+step, GROUND-31, 32)
            tick()
            assert word('feet') == GROUND-24 and get('grounded')
    print('Stand and bin stop a standing Ami on both sides and support her through the last two pixels')

    def rat_x(i):
        return get('rats', i) + 256*get('ratHi', i)

    def rat_y(i):
        return get('ratY', i) + 256*get('ratYHi', i)

    # Leave Ami at the start. All six western crows stay on their perches.
    elevated = (1, 3, 5, 9, 11, 13)
    setup(0, patrols=True)
    assert tuple(i for i in range(16) if rat_y(i) < GROUND) == elevated
    visited = {i: set() for i in elevated}
    for _ in range(128):
        tick()
        for i in elevated:
            x, y = rat_x(i), rat_y(i)
            assert x//SECTION == i//2 and y % 8 == 0
            if i in (3, 11):
                assert all(rows[y//8][u//8] == AIR for u in range(x, x+24))
                y += 48  # antenna is supported by the walkable roof
            assert all(rows[y//8][u//8] in (LEDGE,SOLID) for u in range(x, x+24))
            visited[i].add(x)
    for i, seen in visited.items():
        expected = {rat_x(i)}
        assert seen == expected, (i, seen)

    for i in (1,9):
        setup(0, patrols=True)
        x, y = rat_x(i), rat_y(i)
        for feet in (y-512, y-256, y-13, y-12, y, y+12, y+13, GROUND):
            for key in (0, SWAT):
                setup(x, feet, patrols=True)
                tick(key)
                close = abs(feet-y) <= 12
                assert get('hp') == 9-int(close and not key), (i, feet, key)
                hit = close and bool(key)
                crow = i in (1, 9)
                assert (rat_x(i) == 65535) == (hit and not crow), (i, feet, key)
                assert (get('foePhase', i) == 120) == (hit and crow)
                assert word('points') == 50*int(hit and crow)

    # Identical low bytes in the same street are still 256 pixels apart.
    setup(16, patrols=True)
    ram[s['rats']], ram[s['ratHi']] = 16, 1
    tick(SWAT)
    assert rat_x(0) == 272 and get('hp') == 9
    setup(0, patrols=True)
    start = rat_x(1)
    setup(start, rat_y(1), patrols=True)
    tick(SWAT)
    assert get('foePhase', 1) == 120 and word('points') == 50
    for key in (RIGHT, LEFT):
        for _ in range(48):
            tick(key)
            assert rat_x(1) == start and 120 <= get('foePhase', 1) < 240
        assert get('room') == int(key == RIGHT)
    call('reset')
    assert rat_x(1) == start and not get('foePhase', 1) and not word('points')
    assert word('cameraY') == 568 and word('feet') == GROUND
    print('Balcony patrols, vertical attack and damage bounds, persistence and reset OK')

    # Identical low bytes on upper floors cannot collect a distant fish
    # or open the heart door. Positive controls use the real height.
    for offset in (512, 256, 0):
        setup(7*SECTION+192, 640-offset)
        tick()
        assert get('score') == int(offset == 0)
    for feet in (GROUND-512, GROUND-256, GROUND):
        setup(GOAL-2, feet)
        tick(RIGHT)
        assert word('worldX') == (GOAL if feet == GROUND else GOAL-2)
        assert get('state') == (2 if feet == GROUND else 1)
    assert bytes(ram[terrain]) == collision
    print('Fish and heart door check full world heights, L1COL intact')


if __name__ == '__main__':
    verify()
