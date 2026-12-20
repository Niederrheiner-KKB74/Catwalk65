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
    def on_ledge(n, shelf, offset, height):
        left, right, row = street[n][0][shelf]
        assert left+offset+2 <= right
        return n*section+(left+offset)*8, row*8-height

    if level == 1:
        # Eight familiar fish on ledge two and two near the start of each half.
        fish = [on_ledge(n, 1, 2, 8) for n in range(len(street))]
        fish.extend(on_ledge(n, 0, 6, 8) for n in (0, 4))
        yarn_offsets = (5, 2, 2, 2, 2, 2, 2, 2)
    elif level == 2:
        # Bring the first fish into view and change the local item lists.
        fish = [on_ledge(n, 0, 3, 8) for n in range(len(street))]
        fish.extend(on_ledge(n, 1, 3, 8) for n in (1, 5))
        yarn_offsets = (6, 5, 3, 3, 3, 5, 3, 3)
    else:
        raise ValueError(f'No pickup layout for level {level}')
    # Climb five to ten ledges to earn a biscuit. Yarn is always on the
    # third or fourth ledge. Keep the first ball just beyond the opening HUD.
    biscuits = [on_ledge(n, shelf, 2 if level == 1 else 3, 16)
                for n, shelf in ((0, 4), (2, 4), (4, 6), (6, 8), (7, 9))]
    biscuits[0], biscuits[2] = (136, 432), (2184, 432)
    yarn = [on_ledge(n, 3 if n % 4 == 0 else 2+n%2, 1 if n % 4 == 1 else offset, 16) for n, offset in enumerate(yarn_offsets)]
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
