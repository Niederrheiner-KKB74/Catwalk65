"""Street geometry shared by the tile painter and the Stage 2h collision map."""
# Stage 2d extends the street upwards. Keep the original three one-way
# awnings in street coordinates and add a fourth at the roof in each section.
# Platform triples are (left tile, right exclusive, top). Puddles use pixels.
RISE = 64
STREET = [
    ([(8, 17, 18), (20, 28, 14), (31, 37, 18), (28, 35, 6)], 216),
    ([(5, 11, 19), (14, 20, 15), (24, 30, 11), (29, 36, 5)], 144),
    ([(6, 12, 17), (16, 23, 13), (27, 34, 17), (9, 16, 5)], 192),
    ([(6, 13, 18), (16, 22, 14), (25, 31, 18), (22, 29, 6)], 168),
    ([(7, 14, 17), (17, 24, 12), (28, 36, 16), (10, 17, 5)], 232),
    ([(5, 12, 16), (15, 22, 13), (26, 34, 18), (22, 29, 5)], 152),
    ([(8, 14, 18), (18, 26, 15), (29, 36, 11), (24, 30, 5)], 200),
    ([(6, 13, 17), (16, 23, 12), (26, 32, 16), (10, 16, 5)], 176),
]

# Street numbers here are zero-based. The third awning in alternate
# streets is an iron balcony with a patrol. Both types are one-way.
BALCONIES = (0, 2, 4, 6)
BINS = {2: 280, 5: 280}
GROUND = RISE + 176
AIR, LEDGE, SOLID, WATER = range(4)


def patrols():
    """World X at spawn, left/right turns and foot Y for the 16 rats."""
    for n, (platforms, _) in enumerate(STREET):
        x = n*320
        yield x+120, x+50, x+144, GROUND
        if n in BALCONIES:
            left, right, row = platforms[2]
            lo, hi = x+left*8, x+right*8-24
            if hi <= lo:
                raise ValueError('Balcony too short for a rat patrol')
            yield (lo+hi)//2, lo, hi, RISE+row*8
        else:
            yield x+224, x+168, x+252, GROUND


def collision_map():
    """Each byte describes four 8x8 quadrants of a 16x16 metatile."""
    width, height = len(STREET)*320, RISE+200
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
        base = n*320
        for x in range(0, 320, 8):
            put(base+x, GROUND, WATER if puddle <= x < puddle+24 else SOLID)
        for left, right, row in platforms:
            for col in range(left, right):
                put(base+col*8, RISE+row*8, LEDGE)
        if n in BINS:
            for dx in range(0, 24, 8):
                for dy in range(8, 25, 8):
                    put(base+BINS[n]+dx, GROUND-dy, SOLID)
    return bytes(data)
