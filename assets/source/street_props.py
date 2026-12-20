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


def board(d, x, y, w):
    """Painted bookshop sign with an open book and chalk lines."""
    b, m = d.box, x+w//2
    for p in (x+4, x+w-10):
        b(p, y, 6, 48, 1)
        b(p+1, y+1, 4, 45, 25)
        b(p+1, y+1, 1, 44, 7)
    b(x, y, w, 6, 1)
    b(x+1, y, w-2, 2, 8)
    b(x+1, y+2, w-2, 3, 26)
    b(x+9, y+5, w-18, 37, 1)
    b(x+10, y+5, w-20, 36, 25)
    b(x+12, y+6, w-24, 32, 16)
    for sign in (-1, 1):
        for i in range(1, 14):
            v = y+10+max(0, 4-i//2)
            b(m+i*sign, v+2, 1, 11, 21)
            if i < 12:
                b(m+i*sign, v, 1, 11, 8 if sign < 0 else 9)
                if i > 2:
                    for dy in (3, 6):
                        b(m+i*sign, v+dy, 1, 1, 26)
        b(m+sign*16-1, y+13, 3, 1, 23)
        b(m+sign*16, y+12, 1, 3, 23)
    b(m-14, y+28, 28, 2, 10)
    b(m-9, y+33, 18, 1, 9)
    for p in (x+6, x+w-8):
        b(p, y+2, 2, 2, 1)
        b(p, y+40, 2, 2, 23)


def bins(d, x, y, w):
    """A closed wheeled bin or a sorted pair."""
    b = d.box
    for i in range(1 if w < 60 else 2):
        width = w if w < 60 else w//2
        u = x+i*width
        dark, body, light = (16, 17, 18) if i == 0 else (24, 25, 26)
        for p in (u+4, u+width-10):
            b(p, y+41, 6, 7, 1)
            b(p+2, y+44, 2, 2, 11)
        b(u+2, y+4, width-4, 40, 1)
        b(u+4, y+5, width-8, 37, dark)
        b(u+4, y+9, width-11, 31, body)
        b(u+4, y+10, 2, 29, light)
        for dx in range(9, width-8, 6):
            b(u+dx, y+26, 2, 12, dark)
            b(u+dx+2, y+26, 1, 11, light)
        b(u, y, width, 7, 1)
        b(u+1, y, width-2, 2, 9)
        b(u+1, y+2, width-2, 3, light)
        p = u+width//2
        b(p-5, y+3, 10, 3, dark)
        b(p-7, y+12, 14, 11, 1)
        b(p-6, y+13, 12, 9, 8)
        b(p-4, y+15, 8, 2, dark)
        b(p-4, y+18, 5, 1, dark)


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
    which = {64: shops[0], 392: 'bike', 576: shops[1], 888: shops[2],
             984: 'bin', 1088: shops[3], 1400: 'EIS', 1600: 'bike',
             1880: 'bin'}[local]
    paint = {'bike': bike, 'bin': bins, 'PAPIER': board, 'BÜCHER': board,
             'BLUMEN': florist, 'GARTEN': florist}.get(which, bistro)
    paint(Painter(world), x, y, width)
