"""Stage 3f. Mask static collectibles against their own street cells.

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
    ('........', '....gg..', 'g..ghgg.', 'ggggg.bg',
     'gggggggg', 'g..rggg.', '....rr..', '........'),
    ('..hggg..', '.hggggg.', 'hgbggbgg', 'gbggggbg',
     'gggbbggg', 'ggbbbbgr', '.rggggr.', '..rrrr..'),
    ('..aaad..', '.awadad.', 'awadadad', 'aadadaad',
     'ddaaaddd', '.aaddad.', '..dddd.a', '.....aa.'),
    # Ami's mask and blue eyes, followed by the multiplication sign.
    ('w......w', 'wh....hw', 'whwwwwhw', 'wwssssww',
     'waswwsaw', 'waassaaw', '.wwssww.', '..wwww..'),
    ('........', '........', '..w..w..', '...ww...',
     '...ww...', '..w..w..', '........', '........'),
)


def tile(rows, x=0, y=0):
    return bytes(INK[c] for row in rows[y:y+8] for c in row[x:x+8])


def build(items, street, fish):
    assert len(items) == 24 and len(fish) == 128
    # The original fish uses 4 for the outside and 1 for its eye.
    # Only the biscuit and yarn use 1 ('.') as the colour key.
    shapes = [(fish, 4)]
    for art in (BISCUIT, YARN):
        assert len(art) == 16 and all(len(row) == 16 for row in art)
        shapes.append((b''.join(tile(art, x, y) for y in (0, 8) for x in (0, 8)), INK['.']))

    data = bytearray()
    for slot, (x, y) in enumerate(items):
        assert x % 8 == y % 8 == 0
        shape, key = shapes[slot//8]
        for offset in range(0, len(shape), 64):
            u, v = x + (offset//64 % 2)*8, y + offset//128*8
            bg = street.crop((u, v, u+8, v+8)).tobytes()
            data.extend(b if p == key else p for p, b in zip(shape[offset:offset+64], bg))
    assert len(data) == 80*64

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
