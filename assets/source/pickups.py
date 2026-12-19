"""Stage 3e. Two 16x16 pickup tiles and three guarded 8x8 HUD symbols.

Draw directly in the existing FCM palette. The dark edge separates
the small shapes from both bright awnings and shaded shop windows.
"""
from pathlib import Path
import sys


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

YARN = (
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
    '..ndddaaddddn...',
    '...nnddddann..a.',
    '.....nnnn..aaa..',
    '..........ndddn.',
    '................',
)

ICONS = (
    ('........', '....gg..', 'g..ghgg.', 'ggggg.bg',
     'gggggggg', 'g..rggg.', '....rr..', '........'),
    ('..hggg..', '.hggggg.', 'hgbggbgg', 'gbggggbg',
     'gggbbggg', 'ggbbbbgr', '.rggggr.', '..rrrr..'),
    ('..aaad..', '.awadad.', 'awadadad', 'aadadaad',
     'ddaaaddd', '.aaddad.', '..dddd.a', '.....aa.'),
)


def tile(rows, x=0, y=0):
    return bytes(INK[c] for row in rows[y:y+8] for c in row[x:x+8])


def build():
    data = bytearray()
    for art in (BISCUIT, YARN):
        assert len(art) == 16 and all(len(row) == 16 for row in art)
        for y in (0, 8):
            for x in (0, 8):
                data.extend(tile(art, x, y))
    # GOTOX can sample the end of the preceding glyph. As with the
    # main font, keep a solid sky guard before and after each symbol.
    sky = bytes([1])*64
    data.extend(sky*2)
    for art in ICONS:
        assert len(art) == 8 and all(len(row) == 8 for row in art)
        data.extend(tile(art))
        data.extend(sky)
    assert len(data) == 1024
    return data


if __name__ == '__main__':
    (Path(sys.argv[1])/'loot.bin').write_bytes(build())
