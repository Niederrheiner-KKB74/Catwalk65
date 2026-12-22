"""Stage 4d12. Mask four frames of each collectible against their own street cells.

A zero in the street reveals the scrolling backdrop. Preserve those
zeros along with all details of the facade behind the silhouette.
"""


INK = {'.': 1, 's': 2, 'b': 13, 'o': 25, 'r': 22, 'g': 23,
       'h': 8, 'w': 9, 'n': 16, 'd': 15, 'a': 14, 'm': 19}


BISCUIT = (
    '................',
    '.....ssssss.....',
    '...sshhhhhgs....',
    '..shhwgggggggs..',
    '..shggbbgbbggr..',
    '.shgggbbgbbggrs.',
    '.shgbbgggggbbrs.',
    '.shgbbgggggbbrs.',
    '.shggggbbbgggrs.',
    '.sggggbbbbbggrs.',
    '..gggbbbbbbbro..',
    '..rggbbgggbbro..',
    '...rgggggggro...',
    '....orrrrroo....',
    '......oooo......',
    '................',
)

# A bright blue flank with a coral tail and a white belly. Preserve
# the dark pupil on every frame, even when the tail folds forward.
FISH = (
    ".......kkkkkk...",
    "kk...kkcffcccsk.",
    "krk.kcbcffbwwbsk",
    "korkcbffbbbbekbk",
    "korrbbbbbbbbeebk",
    "krkkbbaacwwwwwsk",
    "kk..ksccwwwwask.",
    ".....kkkkkkkkk..",
)
FISH_INK = {'.': 0, 'k': 46, 's': 43, 'c': 44, 'b': 14, 'w': 42,
            'a': 45, 'e': 46, 'r': 21, 'o': 22, 'f': 45}


def fish_shape(phase):
    rows = [list(row) for row in FISH]
    tails = ("kk..", ".kk.", "..kk", ".kk.")
    for y, row in enumerate(rows):
        if y in (1, 6):
            row[:4] = tails[phase]
        if y in (2, 5):
            row[:4] = ("krk.", ".krk", "..kr", ".krk")[phase]
        if y in (3, 4):
            row[:4] = ("kork", ".kor", "..kr", ".kor")[phase]
    for x, y in ((7+phase, 1), (8+phase, 1), (6+phase, 2)):
        rows[y][x] = 'w'
    for x, y in ((7, 4), (7, 5), (8, 5), (8, 4)):
        rows[y][x] = 'c'
    rows[(4,5,5,4)[phase]][(7,7,8,8)[phase]] = 's'
    return bytes(FISH_INK[c] for row in rows for c in row)


def coil_shape(phase):
    """Project a short rolling plastic helix, rear turns first.

    Each turn advances four pixels. Keep the gaps open to the actual
    background and shade the far side of the coil in deep teal.
    """
    import math
    pixels = bytearray(256)
    points = []
    for t in range(3*48+1):
        angle = math.tau*(t/48+phase/4)
        x = round(2.3 + t*11/144 + 2.45*math.cos(angle))
        y = round(9.5 - (t/48-1.5)*1.25 + 4*math.sin(angle))
        points.append((math.cos(angle), x, y, math.sin(angle)))
    shift = 15-max(y for _,x,y,_ in points)
    for z, x, y, light in sorted(points):
        y += shift
        for dx in (-1, 0):
            if 0 <= x+dx < 16:
                pixels[16*y+x+dx] = ((17,18) if z < 0 else
                                     (19,42) if light < -.45 else
                                     (18,19) if light > .55 else (19,8))[dx+1]
    return bytes(pixels)


def biscuit_shape(phase):
    # Turn a paw biscuit about its vertical axis. The near rim and
    # highlight trade sides as it turns past the narrow edge.
    width = (16, 11, 3, 11)[phase]
    left = (16-width)//2
    pixels = bytearray(256)
    for y, row in enumerate(BISCUIT):
        for x in range(width):
            c = row[(x*16+8)//width]
            if c != '.':
                pixels[y*16+left+x] = INK[c]
        if phase and 2 <= y <= 13:
            rim = [x for x in range(16) if pixels[y*16+x]]
            edge = rim[-1] if phase == 1 else rim[0] if phase == 3 else left
            pixels[y*16+edge] = 25
            pixels[y*16+edge+(1 if phase == 1 else -1)] = 22
            if phase == 2:
                pixels[y*16+edge+1] = 8 if y < 5 else 23
                pixels[y*16+edge+2] = 25
    return bytes(pixels)


def cells(pixels):
    """16-pixel rows to 8-pixel FCM cells."""
    return bytes(pixels[y*16+x] for top in range(0,len(pixels)//16,8)
                 for left in (0,8) for y in range(top,top+8) for x in range(left,left+8))


def shapes(phase):
    return tuple(cells(draw(phase)) for draw in (fish_shape, biscuit_shape, coil_shape))


ICONS = (
    # Lowercase v, lowercase l and the countdown colon. Match the white
    # six-row font in src/street/tiles.bin and leave both bottom rows clear.
    ('........', '........', '.ww..ww.', '.ww..ww.',
     '..wwww..', '...ww...', '........', '........'),
    ('..www...', '...ww...', '...ww...', '...ww...',
     '...ww...', '...www..', '........', '........'),
    ('........', '...ww...', '...ww...', '........',
     '...ww...', '...ww...', '........', '........'),
    # Ami's mask and blue eyes, followed by the multiplication sign.
    ('w......w', 'wh....hw', 'whwwwwhw', 'wwssssww',
     'waswwsaw', 'waassaaw', '.wwssww.', '..wwww..'),
    ('........', '........', '..w..w..', '...ww...',
     '...ww...', '..w..w..', '........', '........'),
)


def tile(rows, x=0, y=0):
    return bytes(INK[c] for row in rows[y:y+8] for c in row[x:x+8])


FISH_COUNT, BISCUIT_COUNT, COIL_COUNT = 10, 5, 8


def layout(street, section, level=1):
    """Type-major slots. Sectors are only a search index within the level."""
    if level == 1:
        fish = [(n*section+192, 632) for n in range(8)]
        fish.extend((n*section+112, 688) for n in (0, 4))
    elif level == 2:
        fish = [(n*section+88, 688) for n in range(8)]
        fish.extend((n*section+200, 632) for n in (1, 5))
    else:
        raise ValueError(f'No pickup layout for level {level}')
    from street_layout import POTS, TREATS
    shift = 8*(level-1)
    biscuits = [(POTS[i][0]-8, POTS[i][2]-16) for i in TREATS[level]]
    coils = [(base+x, y) for base in (0, 2048) for x, y in
            ((104, 480), (816, 320 if base else 456), (1136+shift, 568), (1752+shift, 568))]
    # Loot is drawn after clay. A shared cell would erase part of a
    # standing pot, even if the foreground item has transparent pixels.
    for cx, rim, landing in POTS:
        for i, (x, y) in enumerate(fish+biscuits+coils):
            if cx+8 <= x or cx-8 >= x+16:
                continue
            h = 8 if i < FISH_COUNT else 16
            assert y+h <= rim-16 or y >= rim, (cx, rim, i)
            if y+h > landing-16 and y < landing:
                assert (x, y) in biscuits and (x, y) == (cx-8, landing-16)
    for x, y in fish+biscuits+coils:
        height = 8 if (x, y) in fish else 16
        assert any(l*8 <= x % section <= r*8-16 and row*8 == y+height
                   for l, r, row in street[x//section][0]), (x, y)
    assert (len(fish), len(biscuits), len(coils)) == (FISH_COUNT, BISCUIT_COUNT, COIL_COUNT)
    return fish + biscuits + coils


def masked(items, street, phase):
    assert len(items) == FISH_COUNT+BISCUIT_COUNT+COIL_COUNT
    frames = shapes(phase)
    data = bytearray()
    for slot, (x, y) in enumerate(items):
        assert x % 8 == y % 8 == 0
        kind = (slot >= FISH_COUNT) + (slot >= FISH_COUNT+BISCUIT_COUNT)
        shape = frames[kind]
        for offset in range(0, len(shape), 64):
            u, v = x + (offset//64 % 2)*8, y + offset//128*8
            bg = street.crop((u, v, u+8, v+8)).tobytes()
            data.extend(p or b for p, b in zip(shape[offset:offset+64], bg))
    assert len(data) == 72*64
    return data


def bridge(ink=INK):
    # Fire escape in the last eight cells. Zero reveals the distant
    # backdrop through the ironwork in the alley.
    data = bytearray()
    for rows in (
        ('wwwwwwww','hhhhhhhh','bbbbbbbb','naaaanan','nnnnnnnn','..nn..nn','..nn..nn','nnnnnnnn'),
        ('nnggggnn','ngwwwwgn','nggbbggn','nnggggnn','nnnoonnn','nnnggnnn','nnnoonnn','nnnggnnn'),
        ('..noogn.','..nggon.','..noogn.','..nggon.','..noogn.','..nggon.','..noogn.','..nggon.'),
        ('nnnrrnnn','nrrwwrrn','nrwrrwrn','nnrrrrnn','nrrrrrrn','nrnnnnrn','nrnnnnrn','nnnnnnnn'),
        ('nwnnnnwn','nhnnnnhn','nhnnnnhn','nwnwwnwn','nhnnnnhn','nhnnnnhn','nhnnnnhn','nbnnnnbn'),
        ('nnnnnnnn','nggggggn','ngnwwngn','ngnwwngn','ngnwwngn','ngnwwngn','nggggggn','nnnnnnnn'),
        ('......nn','.....nwn','....nwhn','...nwhnn','..nwhnn.','.nwhnn..','nwhnn...','whnn....'),
        ('nnnnnnnn','nwwwwwwn','nhhhhhhn','nabbaban','nnnnnnnn','..nnnn..','...nn...','........'),
    ):
        assert all(len(row) == 8 for row in rows)
        data.extend(0 if c == '.' else ink[c] for row in rows for c in row)

    return bytes(data)


def build(items, street):
    data = masked(items, street, 0)
    data.extend(bridge())

    # GOTOX can sample the end of the preceding glyph. As with the
    # main font, keep a solid sky guard before and after each symbol.
    sky = bytes([1])*64
    data.extend(sky*2)
    for art in ICONS:
        assert len(art) == 8 and all(len(row) == 8 for row in art)
        data.extend(tile(art))
        data.extend(sky)
    assert len(data) == 92*64
    return data
