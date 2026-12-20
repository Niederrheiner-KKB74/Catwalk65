"""Play surfaces, objects and street furniture for both Stage 4d test levels."""
SECTION, WIDTH, HEIGHT = 512, 4096, 768
GROUND = HEIGHT - 24
AIR, LEDGE, SOLID, WATER = range(4)
BALCONIES = (0, 2, 4, 6)
STAND = 2  # Street 3 has a raised planter instead of a solid bin.
OBSTACLES = {STAND: 448, 5: 448}

# Three climbs per half. Narrow gates leave the puddle and patrol lanes
# clear. The tall pier requires a kick to reach the west balcony.
GATES = ((288, 584, 320), (272, 480, 320), (344, 528, 376))
WALLS = [(32, 512, 56, 648)] + [
    (i*SECTION+x, top, i*SECTION+right, GROUND)
    for i in range(8) if i % 4 < 3
    for x, top, right in [GATES[i % 4]]]
LANDINGS = [(88, 160, 584)]

# Free sills receive a light lip. Their casements have no static planter,
# lamp or sleeping cat. These two windows hold interactive pots.
SILLS = {(n*SECTION+x, y) for n in (0, 4)
         for x, y in ((144, 448), (240, 584))}
SILLS.update((x, 584) for x in (440, 2488))

# Each street has one 24px wide climbing lane. X denotes the left edge.
# From either end the centre of the lane rests on an existing walkable row.
TRELLISES = [
    (208, 528, GROUND), (840, 304, 528),
    (1248, 416, 640), (1744, 416, 528),
    (2256, 528, GROUND), (2888, 304, 528),
    (3296, 416, 640), (3896, 360, 584),
]

# Building origin, width, storeys and facade style. Each block contains
# four 128px sections. The alleys between buildings expose the skyline.
HOUSES = [
    (0, 288, 4, 0), (384, 224, 3, 1), (704, 256, 4, 2),
    (1024, 288, 3, 3), (1440, 224, 4, 1), (1744, 256, 3, 0),
    (2048, 288, 4, 2), (2432, 224, 3, 3), (2752, 256, 4, 0),
    (3072, 288, 3, 1), (3456, 224, 4, 3), (3840, 256, 4, 2),
]

# Keep the comparison route, but open at the florist in Level 2.
SHOPS = {
    1: ('BACKSTUBE', 'BÜCHER', 'BLUMEN', 'CAFE', '', 'PAPIER',
        'EIS', 'GARTEN', 'KUCHEN', '', 'TEE', ''),
    2: ('BLUMEN', 'BÜCHER', 'KUCHEN', 'BACKSTUBE', '', 'PAPIER',
        'EIS', 'GARTEN', 'CAFE', '', 'TEE', ''),
}

# The first two shelves and the east balconies lead back to the pavement.
# Above them the routes weave past windows to different roof heights.
# Ledges are in 8px units, right exclusive. The kick spans 112 pixels.
ROUTES = [
    [(35, 46), (24, 33), (12, 22), (1, 10), (12, 22),
     (24, 34), (36, 46), (24, 34), (12, 22), (1, 10)],
    [(35, 46), (48, 57), (36, 46), (24, 34), (36, 46),
     (48, 58), (36, 46), (24, 34), (36, 46), (48, 57)],
    [(12, 20), (1, 10), (12, 22), (24, 34), (36, 46),
     (24, 34), (12, 22), (1, 10)],
    [(35, 46), (23, 33), (11, 21), (23, 33), (35, 45),
     (47, 57), (35, 45), (23, 33)],
]


def route(n):
    ledges = [(8, 20, 87), (22, 33, 80)]
    for i, (left, right) in enumerate(ROUTES[n % 4]):
        ledges.append((left, right, max(13, 73-7*i)))
    k = n % 4
    if k == 0:
        ledges[2] = (34, 36, 73)   # west cap of the low gate
        ledges[4] = (13, 24, 62)
        ledges.extend([(40, 46, 73), (44, 54, 80)])
    elif k == 1:
        ledges[1] = (22, 34, 80)
        ledges[2] = (43, 48, 73)
        ledges[3] = (40, 45, 66)
        ledges[4] = (38, 48, 59)
        ledges[7] = (40, 58, 38)
        ledges.extend([(22, 33, 66), (46, 51, 80)])
    elif k == 2:
        # The folded escape is generated separately, not baked into L1COL.
        ledges.extend([(47, 52, 73), (48, 56, 80)])
    else:
        ledges.append((44, 54, 80))
    for x, y in sorted(SILLS):
        if x//SECTION == n:
            centre = (x % SECTION)//8
            ledges.append((centre-4, centre+4, y//8))
    ledges.append((47, 59, 87) if k == 2 else
                  (45, 54, 87) if n in OBSTACLES else (49, 58, 87))
    return ledges


# Puddle X is local to the block, in pixels.
STREET = [(route(n), 320) for n in range(WIDTH//SECTION)]

# The midpoint is Ami's saved X. The 48-pixel basket extends beyond her box.
BED_X = WIDTH//2


def patrols(level):
    """World X at spawn, left/right turns, foot Y and enemy type."""
    rat, dog, crow = 0, 1, 2
    kennels = {1: (1, 3, 5, 7), 2: (2, 3, 5, 6)}[level]
    for n, (platforms, _) in enumerate(STREET):
        x = n*SECTION
        kind = dog if n in kennels else rat
        start = 132 if level == 2 and kind == rat else 120
        yield x+start, x+50, x+144, GROUND, kind
        left, right, row = platforms[-1]
        lo, hi = x+left*8, x+right*8-24
        if n in BALCONIES:
            yield (lo+hi)//2, lo, hi, row*8, crow if n in (0, 4) else rat
        else:
            yield lo+32, lo, hi+16, GROUND, rat


def compact_collision(data):
    """Keep distinct 256-byte rows once, then append the CPU page of each row."""
    if len(data) != 48*256:
        raise ValueError('L1COL needs 48 rows of 256 metatiles')
    rows = [bytes(data[i:i+256]) for i in range(0, len(data), 256)]
    pages = {}
    index = bytes(pages.setdefault(row, 0x85+len(pages)) for row in rows)
    # $8500 up to the clean page at $9F00, including the 48-byte directory.
    if 256*len(pages) + len(index) > 0x9f00 - 0x8500:
        raise ValueError(f'L1COL needs {len(pages)} distinct rows, maximum 25')
    return b''.join(pages) + index


def walls(level):
    # The final shops of each half stay open at street height in Level 1.
    # In Level 2 the existing awning at 584 caps a solid pier below it.
    if level == 2:
        return WALLS + [(n*SECTION+288, 592, n*SECTION+320, GROUND) for n in (3, 7)]
    return WALLS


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
            put(base+x, GROUND, WATER if puddle <= x < puddle+24 else SOLID)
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
    for left, right, top in LANDINGS:
        for x in range(left, right, 8):
            put(x, top, LEDGE)
    return bytes(data)
