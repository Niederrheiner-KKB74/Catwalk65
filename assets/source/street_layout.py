"""Two playable blocks and the reserved second CWLV bank."""
SECTION, WIDTH, HEIGHT = 512, 4096, 768
EAST_WIDTH = 2048
BED_X = WIDTH//2
GROUND = HEIGHT - 24
AIR, LEDGE, SOLID, WATER = range(4)
STAND = 2  # Street 3 has a raised planter instead of a solid bin.
OBSTACLES = {STAND: 448, 5: 448}

# Pixel coordinates within one half. The house edges at 736 and 784
# leave a 48px passage. The recessed ground floor leads under the west
# gable. The east wall ends flush with the roof terrace.
FRONTS = [(0, 288, 4), (352, 384, 4), (784, 240, 3),
          (1024, 264, 4), (1368, 456, 3), (1856, 192, 3)]
HOUSES = [(base+x, w, 2 if base+x == 784 else floors, style)
          for base, styles in ((0, (4, 2, 6, 3, 5, 1)), (2048, (7, 2, 5, 4, 2, 1)))
          for (x, w, floors), style in zip(FRONTS, styles)]
EDGES = [(288, 584, 320, GROUND), (712, 200, 736, 608),
         (736, 696, 784, GROUND), (784, 336, 808, GROUND), (1368, 528, 1400, GROUND)]
TRELLISES = [(base+x, 528 if base+x == 888 else top, bottom) for base in (0, 2048) for x, top, bottom in
             ((152, 496, GROUND), (888, 448, 584), (1160, 448, 584), (1712, 448, 584))]

# Ground floor bays, in world pixels within a half. Each covered opening
# supplies the entire walking surface. The two outer 8px strips are piers.
# A blank shop label uses the house's own merchandise.
STOREFRONTS = [
    [(8, 152, 'shop', True), (176, 264, 'door', True)],
    [(352, 440, 'display', True), (440, 648, 'shop', False), (648, 736, 'door', True)],
    [(808, 888, 'door', True), (888, 1000, 'shop', True)],
    [(1024, 1200, 'shop', False), (1200, 1288, 'door', True)],
    [(1400, 1504, 'EIS', True), (1504, 1592, 'door', False),
     (1592, 1712, 'TEE', True), (1712, 1800, 'door', True)],
    [(1856, 1952, 'shop', True), (1952, 2048, 'door', False)],
]
# The 24px space between the display windows accommodates a solid scaffold.
BOOKSHOP = [STOREFRONTS[1][0], (440, 544, 'shop', True),
            (568, 648, 'display', True), STOREFRONTS[1][-1]]

# Each column is a fixed architectural axis. Entries run from street
# level upwards, one per residential floor, at a constant 136px pitch.
# w = window, s = walkable sill, b = balcony, e = fire exit, - = masonry.
COLUMNS = [
    [(56, 'www'), (144, '-sw'), (240, 'sww')],
    [(400, 'www'), (496, 'www'), (592, 'www'), (672, 'www')],
    [(840, 'ee'), (976, '--')],
    [(1064, 'sww'), (1136, 'bb-'), (1232, 'sww')],
    [(1448, 'ss'), (1552, 'ww'), (1656, 's-'), (1704, '-s'), (1776, 'b-')],
    [(1904, 'ww'), (2000, 'ww')],
]


def openings():
    for i, (x, width, storeys) in enumerate(FRONTS):
        last = x
        for l, r, kind, cover in STOREFRONTS[i]:
            assert last <= l < r <= x+width and r-l >= 80
            last = r
            if kind == 'door':
                center = (l+r)//2
                assert l+8 <= center-32 and center+32 <= r-8
            if cover:
                yield l, r, GROUND-104, 'awning'
        reserved = []
        for cx, column in COLUMNS[i]:
            assert len(column) == storeys-1
            for floor, kind in enumerate(column):
                if kind == '-':
                    continue
                y = GROUND-160-136*floor
                half = 40 if kind in 'ws' else 24
                assert x <= cx-half and cx+half <= x+width
                assert kind in 'wsbe'
                # A line of French doors serves exactly one axis. A
                # window cannot share that axis even on another floor.
                for u, row, hw in reserved:
                    if y == row or half != hw:
                        assert abs(cx-u) >= half+hw, (i, cx, y, u, row)
                for vine, top, bottom in TRELLISES[:4]:
                    if top < y and bottom > y-80:
                        assert vine+24 <= cx-half or vine >= cx+half, (i, vine, cx)
                reserved.append((cx, y, half))
                if kind == 's':
                    yield cx-32, cx+32, y, 'sill'
                if kind == 'b':
                    l, r = (cx-32, cx+56) if i == 3 else (cx-64, cx+48)
                    assert x <= l < r <= x+width
                    yield l, r, y, 'balcony'


# Keep the comparison route, but open at the florist in Level 2.
SHOPS = {
    1: ('BACKSTUBE', 'BÜCHER', 'BLUMEN', 'CAFE', '', 'PAPIER',
        'EIS', 'GARTEN', 'KUCHEN', 'BLUMEN', 'TEE', 'PAPIER'),
    2: ('BLUMEN', 'BÜCHER', 'KUCHEN', 'BACKSTUBE', '', 'PAPIER',
        'EIS', 'GARTEN', 'CAFE', 'PAPIER', 'TEE', 'PAPIER'),
}

# Independently supported structures. The fire escape has only two
# exits, both on the same axis. Short intermediate rests carry no door.
STRUCTURES = [
    (64, 152, 696, 'furniture'), (96, 192, 496, 'pergola'),
    (272, 288, 584, 'deck'), (320, 368, 584, 'deck'), (392, 464, 696, 'furniture'),
    (576, 648, 696, 'furniture'), (616, 648, 672, 'carton'), (1288, 1368, 464, 'line'), (736, 784, 640, 'deck'),
    (888, 960, 696, 'furniture'), (984, 1024, 696, 'furniture'),
    (1088, 1184, 696, 'furniture'), (1400, 1408, 528, 'deck'),
    (1400, 1472, 696, 'furniture'),
    (1600, 1696, 696, 'furniture'), (1824, 1856, 584, 'deck'),
    (1856, 1904, 584, 'deck'), (1880, 1952, 696, 'furniture'),
]
# First introduce a two-kick alley. After the basket the same
# movement spans one extra storey, with twice as many contacts.
# End the higher stair rest at 880 to give the camera a full view
# of the next descent before Ami runs out of the landing below.
# Grating over the fire escape, then a solid roof to the next house.
ROOF_END = 1024
GRATE_END = 888
TOWERS = [
    [(808, GRATE_END, 472, 'terrace'), (864, 912, 528, 'rest')],
    [(808, GRATE_END, 336, 'terrace'), (864, 880, 392, 'rest'),
     (808, 912, 448, 'landing'), (904, 944, 512, 'rest')],
]
SURFACES = list(openings()) + STRUCTURES + [(808, 976, 584, 'landing')]
FEATURES = [[] for _ in range(8)]
for half in (0, 1):
    for l, r, y, kind in SURFACES + TOWERS[half]:
        assert (l | r | y) % 8 == 0 and l//SECTION == (r-1)//SECTION
        base = l//SECTION*SECTION
        FEATURES[4*half+l//SECTION].append((l-base, r-base, y, kind))

# (centre, rim support, landing) in world pixels. Put both tutorial
# pots first. The same clay art hides a different set on each street.
POTS = [(144, 448, 496), (2192, 448, 496),
        (840, 472, 584), (872, 472, 528), (944, 472, 584),
        (2896, 336, 448), (2944, 336, 448), (3000, 336, 584),
        (1248, 584, 640), (1656, 584, 640),
        (3296, 584, 640), (3704, 584, 640)]
TREATS = {1: (0, 3, 1, 6, 11), 2: (0, 4, 1, 5, 8)}
# Window pots are widely spaced. One pair of RRB columns covers
# the whole viewport, including the warning wobble on both sides.
DANGER = [x+half for x in (240, 680, 1448, 1912) for half in (0, 2048)]
assert all(b-a >= 352 for a, b in zip(sorted(DANGER), sorted(DANGER)[1:]))
for centre, top, landing in POTS + [(x, 584, 640) for x in DANGER]:
    half, u = divmod(centre, 2048)
    steps = SURFACES + TOWERS[half] + [(GRATE_END, ROOF_END, (472, 336)[half], 'roof')]
    assert not (centre | top | landing) & 7
    assert centre in DANGER or any(l <= u < r and y == top for l, r, y, _ in steps)
    assert min(y for l, r, y, _ in steps if l <= u < r and y > top) == landing
    assert any(l <= u-8 and u+8 <= r and y == landing for l, r, y, _ in steps)
for indices in TREATS.values():
    assert len(set(indices)) == len(indices) == 5

# These sites have matching assembly probes and a specific drop target.
assert (112, 176, 448, 'sill') in SURFACES and (208, 272, 584, 'sill') in SURFACES
assert (96, 192, 496, 'pergola') in SURFACES
assert (712, 200, 736, 608) in EDGES and (784, 336, 808, GROUND) in EDGES

# Patrol limits are independent of feature order and street furniture.
# Aerials stand 48px above the playable roofs. The other perches
# use the bicycle racks and upper window sills.
CROW_PERCHES = {0: (416, 696), 1: (912, 424), 2: (1456, 448),
                4: (416, 696), 5: (912, 288), 6: (1456, 448)}


# The working stage clears the scaffold between the two bookshop windows.
# The launch deck ends 64 px before the scaffold. A running jump reaches
# 46 px at most on level ground, even less when landing 32 px higher.
# The two staggered decks at the far end lead safely down to the alley.
for half in (0,1):
    FEATURES[4*half+2].remove((376,384,528,'deck'))
    FEATURES[4*half+2].remove((80,168,448,'balcony'))
    FEATURES[4*half+2].remove((392,456,448,'sill'))
    for l,r,y,kind in ((368,480,584,'dock'), (648,712,488,'dock'),
                       (648,712,552,'dock'), (648,712,584,'sill'),
                       (440,512,640,'shelter'), (512,544,640,'shelter'),
                       (568,648,640,'awning'), (1104,1288,448,'balcony'),
                       (1400,1480,448,'sill')):
        col = l//SECTION
        assert (r-1)//SECTION == col
        FEATURES[4*half+col].append((l%SECTION,r-col*SECTION,y,kind))


def route(n, features=FEATURES):
    return [(l//8, r//8, y//8) for l, r, y, _ in features[n]]


# Keep the bookshop dry for a retry from the awning. Rain collects
# beside the other works and drains in each block.
PUDDLES = (320, 1344, 1856)
STREET = [(route(n), next((u % SECTION for u in PUDDLES if u//SECTION == n%4), None))
          for n in range(WIDTH//SECTION)]
for bays in STOREFRONTS:
    for l, r, kind, _ in bays:
        if kind == 'door':
            assert all(x+24 <= l or x >= r for x in PUDDLES)
            assert all(b <= l or a >= r for a, b, _, k in STRUCTURES if k == 'furniture')


def patrols(level):
    """World X at spawn, left/right turns, foot Y and enemy type."""
    rat, dog, crow = 0, 1, 2
    kennels = {1: (1, 3, 5, 7), 2: (2, 3, 5, 6)}[level]
    for n, (platforms, _) in enumerate(STREET):
        x = n*SECTION
        kind = dog if n in kennels else rat
        start = 132 if level == 2 and kind == rat else 120
        # Leave a clear approach to the basket and stay beyond each scaffold.
        lo = 88 if n % 4 == 1 or (level,n) == (1,4) else 50
        yield x+start, x+lo, x+144, GROUND, kind
        if n in CROW_PERCHES:
            local, perch_y = CROW_PERCHES[n]
            perch = (n//4)*2048 + local
            if n % 4 == 1:
                assert TOWERS[n//4][0][2] == perch_y + 48
                assert GRATE_END <= local and local+24 <= ROOF_END
            else:
                assert any(l <= local and local+24 <= r and top == perch_y and
                           kind in ('furniture', 'sill') for l, r, top, kind in SURFACES)
            span = 24 if perch_y == 696 else 16
            yield perch, perch-span, perch+span, perch_y, crow
        else:
            assert (344, 416, 696, 'furniture') in FEATURES[n]
            yield x+376, x+344, x+408, GROUND, rat


def compact_collision(data):
    """Encode 48 rows of eight strips with a per-map metatile dictionary.

    A strip is eight offsets into page zero of the collision buffer.
    Each offset selects four consecutive metatiles (64 horizontal pixels).
    The last 384 bytes still index strips, one per 512-pixel section.
    """
    if len(data) != 48*256:
        raise ValueError('L1COL needs 48 rows of 256 metatiles')
    strips = {}
    index = bytearray()
    for i in range(0, len(data), 32):
        key = bytes(data[i:i+32])
        index.append(strips.setdefault(key, len(strips)))
    if len(strips) > 44:
        raise ValueError(f'Collision directory exceeds 44 strips ({len(strips)})')
    groups = {}
    offsets = bytearray()
    for strip in strips:
        for i in range(0, 32, 4):
            group = strip[i:i+4]
            if group not in groups:
                if len(groups) == 64:
                    raise ValueError('Collision dictionary exceeds 64 groups')
                groups[group] = 4*len(groups)
            offsets.append(groups[group])
    table = b''.join(groups).ljust(256, b'\0')
    packed = table + offsets.ljust(384, b'\0') + index
    # Round-trip all metatiles, including repeats at row boundaries.
    expanded = bytearray()
    for slot in packed[640:]:
        start = 256+8*slot
        for offset in packed[start:start+8]:
            expanded.extend(packed[offset:offset+4])
    if len(packed) != 1024 or bytes(expanded) != bytes(data):
        raise ValueError('Collision round trip failed')
    return packed


def walls(level):
    edges = EDGES + [(544, 552, 568, GROUND), (1824, 592, 1856, GROUND)]
    returns = []
    for half, tower in enumerate(TOWERS):
        base, roof = half*2048, tower[0][2]
        neighbour, _, floors, _ = HOUSES[6*half+3]
        assert neighbour == base+ROOF_END
        # On the bookshop block, leave one cell under the downspout
        # for the outlet. Even crouched Ami needs two rows to pass.
        outlet = 8 if half == 0 else 0
        returns.extend([(base+GRATE_END, roof, neighbour, roof+8),
                        (neighbour, GROUND-136*floors, neighbour+8, roof-outlet)])
    def height(x, y):
        if x == 784:
            return 472
        return y

    return returns + [(x+base, height(x+base, y), r+base, b)
            for base in (0, 2048) for x, y, r, b in edges]


def collision_map(level=1):
    """Each byte describes four 8x8 quadrants of a 16x16 metatile."""
    width, height = WIDTH, HEIGHT
    stride = width//16
    data = bytearray(stride*((height+15)//16))

    def put(x, y, kind):
        if not (0 <= x < width and 0 <= y < height and x % 8 == y % 8 == 0):
            raise ValueError(f'Bad terrain cell at {x},{y}')
        cell = y//16*stride + x//16
        shift = 4*((y//8) % 2) + 2*((x//8) % 2)
        if (data[cell] >> shift) & 3:
            raise ValueError(f'Overlapping terrain at {x},{y}')
        data[cell] |= kind << shift

    for n, (platforms, puddle) in enumerate(STREET):
        base = n*SECTION
        for x in range(0, SECTION, 8):
            wet = puddle is not None and puddle <= x < puddle+24
            put(base+x, GROUND, WATER if wet else SOLID)
        for left, right, row in platforms:
            for col in range(left, right):
                put(base+col*8, row*8, LEDGE)
        if n in OBSTACLES:
            for dx in range(0, 24, 8):
                for dy in ((24,) if n == STAND else (8, 16, 24)):
                    put(base+OBSTACLES[n]+dx, GROUND-dy, SOLID)
    for left, top, right, bottom in walls(level):
        for x in range(left, right, 8):
            for y in range(top, bottom, 8):
                put(x, y, SOLID)
    return bytes(data)
