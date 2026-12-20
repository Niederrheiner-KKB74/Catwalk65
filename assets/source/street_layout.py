"""Play surfaces, objects and street furniture for both Stage 4d1 test levels."""
SECTION, WIDTH, HEIGHT = 512, 4096, 768
GROUND = HEIGHT - 24
AIR, LEDGE, SOLID, WATER = range(4)
ELEVATED_PATROLS = (0, 2, 4, 6)
STAND = 2  # Street 3 has a raised planter instead of a solid bin.
OBSTACLES = {STAND: 448, 5: 448}

# Pixel coordinates within one half. The house edges at 736 and 784
# leave a 48px passage. The recessed ground floor leads under the west
# gable. The east wall ends flush with the roof terrace.
FRONTS = [(0, 288, 4), (352, 384, 4), (784, 240, 3),
          (1024, 264, 3), (1368, 456, 3), (1856, 192, 3)]
HOUSES = [(base+x, w, floors, style)
          for base, styles in ((0, (0, 1, 2, 3, 1, 0)), (2048, (2, 3, 0, 1, 3, 2)))
          for (x, w, floors), style in zip(FRONTS, styles)]
EDGES = [(288, 584, 320, GROUND), (712, 200, 736, 608),
         (736, 696, 784, GROUND), (784, 336, 808, GROUND), (1368, 528, 1400, GROUND)]
TRELLISES = [(base+x, top, bottom) for base in (0, 2048) for x, top, bottom in
             ((208, 528, GROUND), (816, 392, 584), (1248, 416, 640), (1744, 416, 528))]

# Keep the comparison route, but open at the florist in Level 2.
SHOPS = {
    1: ('BACKSTUBE', 'BÜCHER', 'BLUMEN', 'CAFE', '', 'PAPIER',
        'EIS', 'GARTEN', 'KUCHEN', '', 'TEE', ''),
    2: ('BLUMEN', 'BÜCHER', 'KUCHEN', 'BACKSTUBE', '', 'PAPIER',
        'EIS', 'GARTEN', 'CAFE', '', 'TEE', ''),
}

# The first two entries are the approach and the last is the patrol.
# Others describe a specific opening or part of the street furniture.
# Left/right are local pixels, right exclusive. Only a scaffold, the
# retractable fire escape or a works deck may bridge an alley.
FEATURES = [
    [(64, 160, 696, 'bench'), (176, 264, 640, 'awning'),
     (208, 272, 584, 'sill'), (192, 264, 528, 'balcony'),
     (96, 192, 496, 'balcony'), (112, 176, 448, 'sill'),
     (272, 288, 584, 'deck'), (320, 368, 584, 'deck'),
     (352, 432, 640, 'awning'), (392, 464, 696, 'bench')],
    [(64, 160, 696, 'bench'), (176, 224, 640, 'awning'),
     (224, 272, 640, 'deck'), (296, 344, 336, 'terrace'),
     (296, 368, 392, 'stairs'), (296, 392, 448, 'stairs'),
     (296, 416, 496, 'stairs'), (296, 440, 544, 'stairs'),
     (296, 464, 584, 'stairs'), (296, 424, 640, 'awning'), (424, 488, 640, 'awning'),
     (440, 512, 696, 'bench'), (360, 440, 696, 'bench')],
    [(64, 160, 696, 'bench'), (176, 264, 640, 'awning'),
     (96, 168, 584, 'balcony'), (8, 88, 528, 'balcony'),
     (96, 176, 472, 'balcony'), (192, 256, 416, 'balcony'),
     (376, 416, 528, 'balcony'), (400, 464, 584, 'sill'),
     (416, 488, 640, 'awning'), (472, 512, 696, 'bench'), (376, 472, 696, 'bench')],
    [(64, 160, 696, 'bench'), (176, 264, 640, 'awning'),
     (240, 288, 584, 'balcony'), (176, 248, 528, 'balcony'),
     (88, 168, 472, 'balcony'), (176, 256, 416, 'balcony'),
     (288, 320, 584, 'deck'), (320, 368, 584, 'deck'),
     (344, 424, 640, 'awning'), (392, 464, 696, 'bench')],
]


def openings():
    for n in range(8):
        for l, r, y, kind in FEATURES[n % 4]:
            assert 0 <= l < r <= SECTION and (l | r | y) % 8 == 0
            assert kind in ('bench', 'deck', 'terrace', 'stairs', 'balcony', 'sill', 'awning')
            left, right = n*SECTION+l, n*SECTION+r
            if kind not in ('bench', 'deck'):
                owner, = [(x, w, GROUND-136*h) for x, w, h, _ in HOUSES
                          if x <= left < right <= x+w]
                roof = owner[2]
                if kind == 'terrace':
                    assert y == roof and left % 2048 == 808
                elif kind == 'awning':
                    assert y == GROUND-104
                else:
                    headroom = 80 if kind == 'sill' and y != 584 else 40
                    assert roof+headroom <= y <= GROUND-144
                    assert r-l >= 40 and (kind != 'sill' or r-l == 64)
            yield left, right, y, kind


SURFACES = list(openings())
# The actor compositor uses the same fixed offsets in both halves.
for origin in (0, 2048):
    assert (origin+112, origin+176, 448, 'sill') in SURFACES
    assert (origin+208, origin+272, 584, 'sill') in SURFACES
    assert (origin+96, origin+192, 496, 'balcony') in SURFACES
assert (712, 200, 736, 608) in EDGES
assert (784, 336, 808, GROUND) in EDGES


def route(n):
    return [(l//8, r//8, y//8) for l, r, y, _ in FEATURES[n % 4]]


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
        if n in ELEVATED_PATROLS:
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
    edges = EDGES + ([(1824, 592, 1856, GROUND)] if level == 2 else [])
    return [(x+base, y, r+base, b) for base in (0, 2048) for x, y, r, b in edges]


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
    return bytes(data)
