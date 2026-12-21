"""Indexed 8x8 street art. All dimensions below are native world pixels."""
from facades import Painter, flowers
from street_layout import SHOPS


def bistro(d, x, y, w):
    """Two bentwood chairs either side of a checked tablecloth."""
    b, mid = d.box, x+w//2
    for side in (-1, 1):
        p = x if side < 0 else x+w-16
        post = p if side < 0 else p+12
        b(post, y, 4, 46, 1)
        b(post+1, y+1, 2, 43, 26)
        b(p, y, 16, 5, 1)
        b(p+1, y, 14, 2, 8)
        b(p+1, y+2, 14, 2, 25)
        for v in (6, 12):
            b(post, y+v, 4, 2, 23)
        b(p, y+23, 16, 6, 1)
        b(p+1, y+24, 14, 3, 25)
        b(p+2, y+24, 11, 1, 7)
        for dx in (0, 12):
            b(p+dx, y+28, 4, 20, 1)
            b(p+dx+1, y+28, 2, 18, 24)
            b(p+dx+1, y+28, 1, 14, 26)
        b(p+4, y+37, 8, 2, 24)
        d.line((mid, y+36, mid+side*10, y+45), 1, 5)
        d.line((mid, y+36, mid+side*10, y+45), 11, 2)
    b(mid-4, y+12, 8, 29, 1)
    b(mid-2, y+12, 3, 27, 11)
    for v in (18, 34):
        b(mid-5, y+v, 10, 4, 1)
        b(mid-4, y+v, 8, 2, 23)
    b(mid-14, y+45, 28, 3, 1)
    b(x+14, y, w-28, 14, 1)
    for u in range(x+15, x+w-15):
        i = (u-x)//4 % 2
        for j in range(3):
            b(u, y+j*4+1, 1, 4, ((9, 6), (6, 21))[i][j % 2])
        if i:
            b(u, y+13, 1, 3, 1)
            b(u, y+12, 1, 3, 20)
    b(x+15, y, w-30, 2, 9)


def bike(d, x, y, w):
    """Steel bicycle stand with a step-through city bike."""
    b, m = d.box, x+w//2
    b(x, y, w, 5, 1)
    b(x+1, y, w-2, 2, 9)
    b(x+1, y+2, w-2, 2, 11)
    for p in (x+2, x+w-6):
        b(p, y+4, 4, 44, 1)
        b(p+1, y+4, 2, 42, 11)
        b(p+1, y+4, 1, 38, 10)
        b(p-2, y+45, 8, 3, 1)
    v = y+34
    for c in (m-17, m+17):
        for a, h in ((10, 0), (0, 10), (7, 7), (7, -7)):
            d.line((c-a, v-h, c+a, v+h), 11)
        for r, ink in ((13, 1), (12, 1), (11, 10), (10, 1)):
            d.ellipse((c-r, v-r, c+r, v+r), outline=ink)
        b(c-2, v-2, 5, 5, 1)
    for ink, width in ((1, 4), (21, 2)):
        for path in (((-17, 0), (-6, -13), (-1, 0), (-17, 0)),
                     ((-1, 0), (10, -15), (17, 0)),
                     ((-4, -7), (8, -15)), ((-6, -13), (-8, -19))):
            d.line([(m+i, v+j) for i, j in path], ink, width)
    b(m-13, v-20, 11, 4, 1)
    b(m-12, v-20, 8, 1, 26)
    d.line((m+10, v-15, m+7, v-23, m+14, v-23), 1, 4)
    d.line((m+10, v-15, m+7, v-23, m+14, v-23), 9, 1)
    b(m+13, v-25, 5, 4, 1)
    d.ellipse((m-5, v-4, m+3, v+4), fill=1, outline=10)
    d.line((m-1, v, m+3, v+5), 10, 2)
    b(m+2, v+5, 6, 2, 1)
    for dx in (-17, 17):
        b(m+dx-1, v-1, 3, 3, 23)


def parcels(d, x, y, w):
    """Two tiers of taped book cartons with an open-book packing stamp."""
    assert w == 72
    b = d.box
    for v, widths in ((y, (40, 32)), (y+24, (24, 48))):
        u = x
        for width in widths:
            b(u, v, width, 24, 1)
            b(u+1, v+1, width-2, 22, 24)
            b(u+1, v+1, width-6, 20, 26)
            b(u+1, v+1, width-6, 2, 7)
            b(u+2, v+5, width-7, 1, 25)
            b(u+width-6, v+1, 4, 20, 25)
            # Pale packing tape and crimped ends.
            b(u+5, v+1, 5, 20, 7)
            b(u+6, v+1, 3, 5, 8)
            b(u+6, v+17, 3, 4, 8)
            b(u+7, v+18, 1, 3, 7)
            if width >= 40:
                m = u+width-16
                for sign in (-1, 1):
                    for i in range(1, 8):
                        edge = v+8+max(0, 3-i//2)
                        b(m+sign*i, edge+1, 1, 8, 24)
                        if i < 7:
                            b(m+sign*i, edge, 1, 6, 9)
            else:
                # Address sticker with a vermilion postmark.
                b(u+12, v+9, width-19, 8, 8)
                b(u+13, v+11, width-22, 1, 25)
                b(u+13, v+13, width-22, 1, 25)
                b(u+width-11, v+9, 4, 4, 20)
            u += width
    b(x+1, y, 38, 1, 8)


def tea_stall(d, x, y, w):
    """Tea counter with a canvas canopy. Its whole top is walkable."""
    assert w == 96
    b = d.box

    # Oak uprights with braces, in shadow just below the scallops.
    b(x+5, y+5, w-10, 25, 1)
    b(x+10, y+15, w-20, 13, 13)
    b(x+11, y+17, w-22, 10, 12)
    for u, sign in ((x+5, 1), (x+w-6, -1)):
        p = min(u, u+4*sign)
        b(p, y+8, 5, 40, 1)
        b(p+1, y+12, 3, 34, 24)
        b(p+1, y+17, 1, 13, 7)
        b(p+2, y+17, 1, 13, 26)
        for k in range(7):
            b(u+sign*(4+k), y+17-k, 1, 4, 1)
            b(u+sign*(4+k), y+18-k, 1, 2, 25)

    # The taut ridge aligns with the collision plane. Repeated 8px
    # panels share FCM tiles along the entire length of the canopy.
    b(x, y, w, 9, 1)
    for i, u in enumerate(range(x, x+w, 8)):
        shine, face, fold, shade = ((19, 18, 17, 16), (9, 8, 7, 25))[i%2]
        b(u, y, 8, 1, 9)
        b(u, y+1, 8, 6, face)
        b(u, y+1, 1, 6, shine)
        b(u+7, y+1, 1, 6, fold)
        b(u, y+2, 7, 1, shine)
        b(u+5, y+4, 2, 2, shine)
        b(u+3, y+6, 3, 1, shine)
        for j, depth in enumerate((2, 3, 4, 4, 4, 4, 3, 2)):
            b(u+j, y+8, 1, depth+2, 1)
            b(u+j, y+8, 1, depth, face if 0 < j < 6 else fold)
            b(u+j, y+8+depth, 1, 1, shade)

    # The counter is framed with brass, with short inset planks.
    b(x+4, y+30, w-8, 16, 1)
    for u in range(x+8, x+w-8, 8):
        b(u, y+34, 7, 10, 24)
        b(u, y+35, 6, 8, 25)
        b(u, y+35, 1, 8, 26)
        b(u+3, y+39, 1, 3, 24)
        b(u+3, y+36, 1, 1, 7)
    b(x+6, y+44, w-12, 1, 26)
    b(x+2, y+29, w-4, 5, 1)
    b(x+3, y+30, w-6, 1, 8)
    b(x+3, y+31, w-6, 1, 26)
    b(x+3, y+32, w-6, 1, 24)

    # Enamel cup sign with saucer and two wisps of steam.
    b(x+34, y+32, 28, 15, 1)
    b(x+35, y+33, 26, 13, 23)
    b(x+36, y+34, 24, 11, 16)
    for u in (x+38, x+57):
        b(u, y+39, 1, 1, 8)
    for u in (x+45, x+48):
        b(u, y+35, 1, 2, 10)
        b(u-1, y+36, 1, 2, 10)
    b(x+42, y+38, 12, 3, 9)
    b(x+51, y+39, 2, 1, 16)
    b(x+43, y+41, 7, 1, 10)
    b(x+50, y+41, 2, 1, 9)
    b(x+41, y+43, 13, 1, 8)

    # Loose tea in three labelled tins with gilded lids.
    for i, (light, dark) in enumerate(((21, 20), (18, 17), (7, 25))):
        u, v = x+26+i*7, y+18+i*2
        b(u, v, 7, y+30-v, 1)
        b(u+1, v+1, 5, 1, 23)
        b(u+1, v+3, 5, y+26-v, dark)
        b(u+1, v+3, 3, y+25-v, light)
        b(u+1, v+3, 1, 2, 8)
        b(u+2, v+4, 3, 2, 9)

    # Small irregular silhouettes use a single native pixel per mark.
    inks = {'#': 1, 'w': 9, 'h': 8, 'g': 23, 'o': 22, 'b': 25,
            's': 24, 'a': 10, 'l': 19, 'm': 18, 'd': 17, 'r': 21}

    def stamp(u, v, rows):
        for j, row in enumerate(rows):
            for i, ink in enumerate(row):
                if ink != '.':
                    d.point((x+u+i, y+v+j), inks[ink])

    stamp(10, 15, (
        '.......##.....',
        '...##.#lm#....',
        '..#lm##md#.##.',
        '.##lmd#d###lm#',
        '#ll#md#d#lmd#.',
        '#mml#d##mdd#..',
        '.#ddd#d#rrml#.',
        '..#lm#d#or##..',
        '.############.',
        '.#hgggoooobs#.',
        '..##########..',
        '..#ogooobbs#..',
        '..#ogooobbs#..',
        '...#boooos#...',
        '...########...',
    ))
    stamp(46, 15, (
        '..........###........',
        '.........#hgo#.......',
        '.......#######.......',
        '......#hhggoob#..###.',
        '......###########gho#',
        '.###.#hhgoooobs#o##b#',
        '#hgo#hhwoooooobs#.#s#',
        '.#gohgwoooooobbs#.###',
        '..#ooghoooooobbs##b#.',
        '...#bggooooobbbs#s#..',
        '....#oooooobbbs##....',
        '.....#bbbbbbss#......',
        '......########.......',
        '......#gggoobs#......',
        '......########.......',
    ))
    for i in range(2):
        stamp(65+9*i, 17, (
            '....a.....',
            '...a......',
            '...a......',
            '....a.....',
            '....a.....',
            '..........',
            '.#######..',
            '.#sbbbs##.',
            '.#wwwwaww#',
            '.#wwwwa#a#',
            '..#wwaaa#.',
            '...#aa#...',
            '.awwwwaa..',
        ))


def bins(d, x, y, w):
    """A closed wheeled bin or a sorted pair."""
    b = d.box
    # Deep shade between bins keeps all their glyphs reusable across shops.
    b(x, y, w, 48, 13)
    for i in range(1 if w < 60 else 2):
        width = w if w < 60 else w//2
        u = x+i*width
        dark, body, light = (16, 17, 18) if i == 0 else (24, 25, 26)
        # Narrow the right bin below its handle so the mouse hole beside
        # it stays clear. The paired lids still form one 72-pixel platform.
        body_width = width-6 if i else width
        for p in (u+4, u+body_width-10):
            b(p, y+41, 6, 7, 1)
            b(p+2, y+44, 2, 2, 11)
        b(u+2, y+4, body_width-4, 40, 1)
        b(u+4, y+5, body_width-8, 37, dark)
        b(u+4, y+9, body_width-11, 31, body)
        b(u+4, y+10, 2, 29, light)
        for dx in range(9, body_width-8, 6):
            b(u+dx, y+26, 2, 12, dark)
            b(u+dx+2, y+26, 1, 11, light)
        b(u, y, width, 7, 1)
        b(u+1, y, width-2, 2, 9)
        b(u+1, y+2, width-2, 3, light)
        b(u+width//2-5, y+3, 10, 3, dark)
        p = u+body_width//2
        # Both upward chevrons remain visible below the moving lid.
        b(p-8, y+9, 17, 16, 1)
        for v in (y+11, y+17):
            for dx in range(-6, 7):
                b(p+dx, v+abs(dx)//2, 1, 3, 23)
                b(p+dx, v+abs(dx)//2, 1, 1, 8)


def florist(d, x, y, w):
    """A timber flower cart with a slatted front and two wheels."""
    b = d.box
    b(x+2, y+2, w-4, 36, 1)
    for v in range(y+4, y+36, 8):
        b(x+3, v, w-6, 7, 24)
        b(x+3, v, w-6, 5, 25)
        b(x+3, v, w-6, 1, 26)
    for u in (x+13, x+w-14):
        d.ellipse((u-9, y+29, u+9, y+47), fill=1)
        d.ellipse((u-7, y+31, u+7, y+45), fill=24, outline=7)
        for dx, dy in ((6, 0), (0, 6), (4, 4), (4, -4)):
            d.line((u-dx, y+38-dy, u+dx, y+38+dy), 26)
        b(u-1, y+37, 3, 3, 8)
    flowers(d, x+w//2-24, y+3)
    b(x, y, w, 4, 1)
    b(x+1, y, w-2, 2, 8)


def furniture(world, x, y, width, level):
    half, local = divmod(x, 2048)
    shops = SHOPS[level][6*half:6*half+6]
    which = {64: shops[0], 392: 'bike', 576: 'parcels', 888: shops[2],
             984: 'bin', 1088: shops[3], 1400: 'EIS', 1600: 'tea',
             1880: 'bin'}[local]
    paint = {'bike': bike, 'bin': bins, 'parcels': parcels, 'tea': tea_stall,
             'BLUMEN': florist, 'GARTEN': florist}.get(which, bistro)
    paint(Painter(world), x, y, width)
