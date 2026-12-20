"""Stage 3j. Mask static collectibles against their own street cells.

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

# Both the ball and the loose end touch the bottom row.
YARN = (
    '................',
    '................',
    '................',
    '....nndddnn.....',
    '...ndaaamadn....',
    '..nawwamdaaan...',
    '.ndamadadaaadn..',
    '.ndaadadaadadn..',
    '.ndadadaadaddn..',
    '.nadadaadaadnn..',
    '.ndaaaddaddadn..',
    '.ndddaaddadddn..',
    '..naadddaaddn...',
    '..ndddaaddddn.a.',
    '...nnddddannaaa.',
    '.....nnnn.ndddn.',
)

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


FISH_COUNT, BISCUIT_COUNT, YARN_COUNT = 10, 5, 8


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
    yarn = [(base+x, y) for base in (0, 2048) for x, y in
            ((104, 480), (816, 320 if base else 456), (1136+shift, 568), (1752+shift, 568))]
    # Loot is drawn after clay. A shared cell would erase part of a
    # standing pot, even if the foreground item has transparent pixels.
    for cx, rim, landing in POTS:
        for i, (x, y) in enumerate(fish+biscuits+yarn):
            if cx+8 <= x or cx-8 >= x+16:
                continue
            h = 8 if i < FISH_COUNT else 16
            assert y+h <= rim-16 or y >= rim, (cx, rim, i)
            if y+h > landing-16 and y < landing:
                assert (x, y) in biscuits and (x, y) == (cx-8, landing-16)
    for x, y in fish+biscuits+yarn:
        height = 8 if (x, y) in fish else 16
        assert any(l*8 <= x % section <= r*8-16 and row*8 == y+height
                   for l, r, row in street[x//section][0]), (x, y)
    assert (len(fish), len(biscuits), len(yarn)) == (FISH_COUNT, BISCUIT_COUNT, YARN_COUNT)
    return fish + biscuits + yarn


def build(items, street, fish):
    assert len(items) == FISH_COUNT+BISCUIT_COUNT+YARN_COUNT and len(fish) == 128
    # The original fish uses 4 for the outside and 1 for its eye.
    # Only the biscuit and yarn use 1 ('.') as the colour key.
    shapes = [(fish, 4)]
    for art in (BISCUIT, YARN):
        assert len(art) == 16 and all(len(row) == 16 for row in art)
        shapes.append((b''.join(tile(art, x, y) for y in (0, 8) for x in (0, 8)), INK['.']))

    data = bytearray()
    for slot, (x, y) in enumerate(items):
        assert x % 8 == y % 8 == 0
        kind = (slot >= FISH_COUNT) + (slot >= FISH_COUNT+BISCUIT_COUNT)
        shape, key = shapes[kind]
        for offset in range(0, len(shape), 64):
            u, v = x + (offset//64 % 2)*8, y + offset//128*8
            bg = street.crop((u, v, u+8, v+8)).tobytes()
            data.extend(b if p == key else p for p, b in zip(shape[offset:offset+64], bg))
    assert len(data) == 72*64
    # Fire escape in the last eight cells. Zero reveals the distant
    # backdrop through the ironwork in the alley.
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
        data.extend(0 if c == '.' else INK[c] for row in rows for c in row)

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
