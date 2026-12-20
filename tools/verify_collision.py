"""Exercise compact collision rows directly from the assembled disk.

Run from build/ after tools/build.py. The oracle reads the approved
Stage 3h disk, independent of the generator and the new row index.
"""
from itertools import groupby
from pathlib import Path

from py65.devices.mpu6502 import MPU

import d81
from lzpack import unpack
from verify_loader import assets, expand_collision, symbols
from verify_pace import view


AIR, LEDGE, SOLID, WATER = range(4)
LEFT, RIGHT, SWAT, JUMP = 4, 8, 16, 32
SECTION, GROUND, GOAL = 512, 744, 4048
COLLISION = 0x8500


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg, collision = files['CATWALK'], files['L1COL']
    release = Path(__file__).resolve().parents[1]/'releases/stage3h/CATWALK65.D81'
    original = unpack(d81.read_file(release.read_bytes(), 'L1COL'))
    assert prg[:2] == b'\x01\x20' and len(original) == 256*48
    assert expand_collision(collision) == original
    ram[0x2001:0x2001+len(prg)-2] = prg[2:]
    ram[0x5800:0x5800+len(files['META'])] = files['META']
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

    # Each byte describes four 8x8 squares. The last column needs the
    # full range of the indirect index, including $ff for world X=4095.
    rows = []
    for y in range(96):
        row = []
        for cell in original[256*(y//2):256*(y//2+1)]:
            pair = cell >> (4*(y % 2))
            row.extend((pair & 3, (pair >> 2) & 3))
        rows.append(row)
        for x, expected in enumerate(row):
            for offset in (0, 7):
                put('probeX', x*8+offset)
                put('probeY', y*8+offset)
                cpu.x = 0xa5
                actual = call('material')
                assert cpu.x == 0xa5, 'Row lookup clobbered the caller index'
                assert actual == expected, (x, y, offset, expected, actual)
    print('All 49,152 collision squares match Stage 3h at both corners, X preserved')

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
    assert puddles == [room*SECTION+320 for room in range(8)]
    assert set(rows[GROUND//8]) == {SOLID, WATER}
    landings = {(88, 160, 584), (896, 952, 584)}
    assert len(ledges) == 98 and landings.issubset(ledges)
    assert min(y for _, _, y in ledges) == 104

    # One-way support depends on the centre, even when both paws span
    # an edge. A 32-pixel step can cross four different tile rows.
    for left, right, top in ledges:
        for centre in (left-2, left, (left+right)//2, right-2, right):
            if not 0 <= centre-12 < GOAL:
                continue  # An edge behind the left clamp or past the door.
            setup(centre-12, top-27, 32)
            tick()
            hit = left <= centre < right
            assert word('feet') == (top if hit else top+5), (centre, top)
            assert get('grounded') == hit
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

    # Derive a route from the disk, with no imported platform table.
    # Each street has a launch awning on the left and another low
    # platform on the right. Keep the original route through each street
    # independent of the two new wall jumps checked in verify_wall.py.
    for room in range(8):
        base = room*SECTION
        route = sorted((span for span in ledges
                        if span[0]//SECTION == room and span not in landings),
                       key=lambda span: -span[2])
        assert route[0][2] == route[1][2] == 696
        del route[1]
        setup(base)
        put('camera', max(0, base-132))
        takeoff = base+48
        for i, (left, right, y) in enumerate(route):
            # Walk to the takeoff point, then hold towards the next
            # ledge until grounded. No coordinates change outside tick().
            dx = takeoff-word('worldX')
            for _ in range(abs(dx)//2):
                tick(RIGHT if dx > 0 else LEFT)
                assert get('grounded')
            assert word('worldX') == takeoff
            key = RIGHT if takeoff+12 < left else LEFT
            for t in range(24):
                tick(key | (JUMP if t == 0 else 0))
                assert 32 <= word('feet')-word('cameraY') <= 188
                if get('grounded'):
                    break
            assert get('grounded') and word('feet') == y, (room, i, y, word('feet'))
            assert left <= word('worldX')+12 < right
            if i+1 < len(route):
                takeoff = right-14 if route[i+1][0] >= right else left-12
        # Two sections also offer a second fish on the first ledge.
        assert get('got', room) and get('score') == 1 + (room in (0, 4))
        assert get('hp') == 9
    print('All four roof routes climbed across all eight sections, including all ten fish')

    # Jump from the last two pixels of a real roof ledge. The first
    # alley leads to a low awning and the second to street 3. Check
    # every PAL frame, including when a fall crosses both Y pages.
    for edge, hold, target in ((80, 3, 696), (SECTION+456, 36, GROUND)):
        start = edge-14
        assert (edge, 104) in {(r, y) for _, r, y in ledges}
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
    cell = collision[-48 + y//16]*256 + x//16
    saved = ram[cell]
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
    ram[cell] = saved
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
            assert word('worldX') == left and word('feet') == GROUND-24 and get('grounded')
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

    # Leave Ami at the start. The two balcony rats must still turn at
    # both ends of their ledge. The crows stay on their perches.
    elevated = (1, 5, 9, 13)
    setup(0, patrols=True)
    assert tuple(i for i in range(16) if rat_y(i) < GROUND) == elevated
    visited = {i: set() for i in elevated}
    for _ in range(128):
        tick()
        for i in elevated:
            x, y = rat_x(i), rat_y(i)
            assert x//SECTION == i//2 and y % 8 == 0
            assert all(rows[y//8][u//8] == LEDGE for u in range(x, x+24))
            visited[i].add(x)
    for i, seen in visited.items():
        left, right, _ = next(span for span in ledges if span[0] <= min(seen) < span[1]
                              and span[2] == rat_y(i))
        expected = {(left+right-24)//2} if i in (1, 9) else set(range(left, right-23, 2))
        assert seen == expected, (i, seen)

    for i in elevated:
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
