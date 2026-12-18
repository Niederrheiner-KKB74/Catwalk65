"""Exercise the Stage 2h collision code directly from the assembled disk.

Run from build/ after tools/build.py. The oracle expands L1COL without
using the generator or any of the engine's lookup tables.
"""
from itertools import groupby

from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols


AIR, LEDGE, SOLID, WATER = range(4)
LEFT, RIGHT, SWAT, JUMP = 4, 8, 16, 32


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg, collision = files['CATWALK'], files['L1COL']
    assert prg[:2] == b'\x01\x20' and len(collision) == 160*17
    ram[0x2001:0x2001+len(prg)-2] = prg[2:]
    ram[0x8500:0x8500+len(collision)] = collision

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

    def setup(x, feet=240, speed=0, patrols=False):
        call('reset')
        for name in ('timer', 'keys', 'last', 'edge'):
            ram[s[name]] = 0
        ram[s['room']] = x//320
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

    # Each byte describes four 8x8 squares, two per row. The second
    # half of the final metatile row lies beyond the bottom of the map.
    rows = []
    for y in range(33):
        row = []
        for cell in collision[160*(y//2):160*(y//2+1)]:
            pair = cell >> (4*(y % 2))
            row.extend((pair & 3, (pair >> 2) & 3))
        rows.append(row)
        for x, expected in enumerate(row):
            for offset in (0, 7):
                put('probeX', x*8+offset)
                put('probeY', y*8+offset)
                actual = call('material')
                assert actual == expected, (x, y, offset, expected, actual)
    print('All 10,560 collision squares match the disk at both corners')

    ledges, puddles = [], []
    for y, row in enumerate(rows):
        left = 0
        for kind, group in groupby(row):
            right = left + 8*len(list(group))
            if kind == LEDGE:
                ledges.append((left, right, y*8))
            if kind == WATER:
                assert y == 30 and right-left == 24
                puddles.append(left)
            left = right
    assert len(ledges) == 32 and len(puddles) == 8
    assert set(rows[30]) == {SOLID, WATER}

    # One-way support depends on the centre, even when both paws span
    # an edge. A 20-pixel step can cross three different tile rows.
    for left, right, top in ledges:
        for centre in (left-2, left, right-2, right):
            setup(centre-12, top-15, 20)
            tick()
            hit = left <= centre < right
            assert word('feet') == (top if hit else top+5), (centre, top)
            assert get('grounded') == hit
        setup(left, top+5, -11)
        tick()
        assert word('feet') == top-6 and not get('grounded')

    # The uncorrected Y would be 256. Only the exact wet strip hurts.
    for left in puddles:
        for centre in (left-2, left, left+22, left+24):
            setup(centre-12, 236, 20)
            tick()
            assert word('feet') == 240 and get('grounded')
            assert get('hp') == 3-int(left <= centre < left+24), centre
    print('32 one-way spans, upward passage, fast falls and 8 puddle edges OK')

    # Add two temporary ledges in RAM at X=256 to distinguish map reads
    # from fixed street tables. Enter from the preceding X page and sweep
    # both tops in a single tick. Removing the upper one must cause a fall.
    cell = 0x8500 + (176//16)*160 + 256//16
    assert ram[cell] == 0
    ram[cell] = LEDGE | (LEDGE << 4)
    setup(242, 171, 20)
    tick(RIGHT)
    assert word('worldX') == 244 and word('feet') == 176 and get('grounded')
    ram[cell] = LEDGE << 4
    for _ in range(6):
        tick()
    assert word('feet') == 184 and get('grounded')

    # Replace the ledges with a single suspended solid at (256,176).
    # Check its underside at zero and two pixels of horizontal overlap,
    # then its left wall at the top and bottom extremes of Ami's box.
    ram[cell] = SOLID
    for x, expected in ((232, 204), (234, 208)):
        setup(x, 215, -11)
        tick()
        assert word('feet') == expected and not get('grounded')
        assert get('vy') == (0 if x == 234 else 246)
    for feet in (176, 177, 207, 208):
        setup(232, feet)
        tick(RIGHT)
        assert word('worldX') == (232 if 176 < feet < 208 else 234)
    ram[cell] = 0
    print('Synthetic stacked ledges, ceiling and single-pixel side contacts at X=256 OK')

    for room in (2, 5):
        left = room*320+280
        assert all(row[left//8:left//8+3] == [SOLID]*3 for row in rows[27:30])
        for key, step, stop in ((RIGHT, 2, left-24), (LEFT, -2, left+24)):
            setup(stop-step)
            for _ in range(5):
                tick(key)
                assert word('worldX') == stop and word('feet') == 240
            assert get('grounded') and not get('strideTick')
            # Start flush with the wall, hold towards the bin, then let
            # go above it. Continue to the opposite edge after landing.
            for t in range(28):
                tick((JUMP if t == 0 else 0) | (key if word('worldX') != left else 0))
            assert word('worldX') == left and word('feet') == 216 and get('grounded')
            for t in range(1, 13):
                tick(key)
                assert word('worldX') == left+t*step
                assert get('grounded') == (t < 12), (room, key, t)
            for _ in range(10):
                tick()
            assert word('feet') == 240 and get('grounded')
            # Start below the nearby awning at Y=208. Even two pixels
            # of overlap with the solid top must catch a fast fall.
            setup(stop+step, 209, 20)
            tick()
            assert word('feet') == 216 and get('grounded')
    # In street 6 the same sweep from higher up hits the awning first.
    setup(1858, 201, 20)
    tick()
    assert word('feet') == 208 and get('grounded')
    print('Solid bins block both sides and support Ami through the last two pixels')

    def rat_x(i):
        return get('rats', i) + 256*get('ratHi', i)

    # Leave Ami at the start. All four elevated patrols must turn at
    # both ends of their ledge, even when their street is not visible.
    elevated = (1, 5, 9, 13)
    setup(0, patrols=True)
    assert tuple(i for i in range(16) if get('ratY', i) < 240) == elevated
    visited = {i: set() for i in elevated}
    for _ in range(128):
        tick()
        for i in elevated:
            x, y = rat_x(i), get('ratY', i)
            assert x//320 == i//2 and y % 8 == 0
            assert all(rows[y//8][u//8] == LEDGE for u in range(x, x+24))
            visited[i].add(x)
    for i, seen in visited.items():
        left, right, _ = next(span for span in ledges if span[0] <= min(seen) < span[1]
                              and span[2] == get('ratY', i))
        assert seen == set(range(left, right-23, 2)), (i, seen)

    for i in elevated:
        setup(0, patrols=True)
        x, y = rat_x(i), get('ratY', i)
        for feet in (y-13, y-12, y, y+12, y+13, 240):
            for key in (0, SWAT):
                setup(x, feet, patrols=True)
                tick(key)
                close = abs(feet-y) <= 12
                assert get('hp') == 3-int(close and not key), (i, feet, key)
                assert (rat_x(i) == 65535) == (close and bool(key)), (i, feet, key)

    # Identical low bytes in the same street are still 256 pixels apart.
    setup(16, 240, patrols=True)
    ram[s['rats']], ram[s['ratHi']] = 16, 1
    tick(SWAT)
    assert rat_x(0) == 272 and get('hp') == 3
    setup(0, patrols=True)
    start = rat_x(1)
    setup(start, get('ratY', 1), patrols=True)
    tick(SWAT)
    for key in (RIGHT, LEFT):
        for _ in range(48):
            tick(key)
            assert rat_x(1) == 65535
        assert get('room') == int(key == RIGHT)
    call('reset')
    assert rat_x(1) == start
    assert bytes(ram[0x8500:0x8500+len(collision)]) == collision
    print('Balcony patrols, vertical attack and damage bounds, persistence and reset OK')


if __name__ == '__main__':
    verify()
