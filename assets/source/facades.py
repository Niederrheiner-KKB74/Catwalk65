"""Stage 2i. Modular brick townhouses in the street's 32-colour palette.

All pieces are in world pixels. Keeping the furniture, shutters and
roof courses aligned to 8-pixel cells lets different houses share tiles.
"""
from PIL import ImageDraw
from street_layout import BOOKSHOP, COLUMNS, STOREFRONTS


# Deep joints, shaded brick, face, sunlit edge.
BRICK = ((13, 24, 25, 26), (2, 3, 4, 5), (1, 16, 17, 18), (13, 27, 28, 29),
         (24, 25, 26, 7), (16, 17, 18, 19), (2, 12, 11, 10), (27, 28, 29, 6))


class Painter(ImageDraw.ImageDraw):
    """Rectangles use width and height so touching parts share a grid."""
    def box(self, x, y, w, h, color):
        self.rectangle((x, y, x+w-1, y+h-1), color)


def flowers(draw, x, y):
    """Geraniums and trailing leaves, 48 by 24 pixels."""
    b = draw.box
    b(x+3, y+13, 42, 11, 1)
    b(x+4, y+15, 40, 7, 24)
    b(x+5, y+17, 35, 4, 25)
    b(x+1, y+12, 46, 4, 13)
    b(x+2, y+12, 44, 2, 26)
    for i, colour in enumerate((21, 8, 29, 21, 23, 21)):
        u = x+i*7+6
        v = y+(7, 4, 6)[i % 3]
        b(u-4, v+2, 9, 6, 16)
        b(u+2, v+5, 5, 3, 17)
        for j in (0, 3):
            b(u-5+j, v+3+j, 3, 2, 18)
            b(u-4+j, v+4+j, 3, 2, 18)
            b(u-5+j, v+3+j, 2, 1, 19)
            b(u-3+j, v+5+j, 1, 1, 17)
        b(u-2, v-2, 6, 4, colour)
        b(u-1, v-3, 3, 6, colour)
        b(u, v+2, 2, 1, 20 if colour in (21, 29) else 26)
        b(u-1, v-3, 2, 1, 9 if colour == 8 else 7)
        b(u, v-1, 2, 2, 26 if colour == 8 else 8)
        b(u+1, v-1, 1, 1, 9)
        b(u+2, v+1, 2, 1, 16)
        b(u-1, y+18, 1, 3, 26)
        b(u, y+21, 4, 1, 13)
    for dx in (4, 37):
        b(x+dx, y+11, 4, 6, 16)
        b(x+dx, y+11, 3, 2, 18)
        b(x+dx+2, y+16, 3, 4, 17)
        b(x+dx+2, y+16, 1, 2, 18)
        b(x+dx, y+11, 2, 1, 19)


def sash(draw, x, y, lit, garden, cat=False, arch=False, lamp=False):
    """64 by 80 double casement and two 8-pixel louvred shutters."""
    b = draw.box
    # Splayed stone lintel and a deeply recessed timber frame.
    b(x, y, 64, 88, 1)
    b(x, y, 64, 2, 10)
    b(x, y+2, 64, 4, 11)
    for dx in range(7, 64, 8):
        b(x+dx, y+2, 1, 4, 12)
    b(x+28, y, 8, 8, 12)
    b(x+29, y, 6, 7, 10)
    if arch:
        # Inlaid fanlight above some casements, 64 by 16.
        for i in range(8):
            dx = (23, 16, 11, 8, 5, 3, 1, 0)[i]
            b(x+dx, y-16+i*2, 64-2*dx, 2, 11)
            b(x+dx, y-16+i*2, 64-2*dx, 1, 10)
            if i > 1:
                b(x+dx+5, y-16+i*2, 54-2*dx, 2, 13)
        for dx in (13, 22, 32, 42, 51):
            draw.line((x+32, y, x+dx, y-9+abs(dx-32)//4), 26, 2)
        b(x+27, y-15, 10, 5, 10)
        b(x+29, y-10, 6, 6, 11)
    for dx in (-8, 64):
        b(x+dx, y+8, 8, 72, 1)
        b(x+dx+1, y+8, 6, 70, 16)
        b(x+dx+1, y+8, 1, 70, 18)
        for v in range(y+11, y+76, 4):
            b(x+dx+2, v, 5, 2, 17)
            b(x+dx+2, v, 4, 1, 18)
        for v in (y+15, y+68):
            b(x+dx, v, 7, 3, 1)
            b(x+dx+3, v+1, 1, 1, 11)
    b(x+3, y+10, 58, 68, 12)
    b(x+4, y+10, 56, 67, 1)
    for dx in (6, 33):
        u = x+dx
        b(u, y+12, 25, 62, 7 if lit else 17)
        b(u, y+12, 25, 14, 8 if lit else 18)
        b(u, y+12, 25, 3, 26 if lit else 17)
        b(u, y+28, 25, 12, 8 if lit else 17)
        b(u, y+59, 25, 15, 26 if lit else 16)
        b(u+11, y+12, 2, 62, 24 if lit else 2)
        # Small reflections on the transoms, above the waving hand.
        for j in (2, 15):
            draw.line((u+j, y+22, u+j+5, y+16), 9 if lit else 19)
            draw.line((u+j+3, y+22, u+j+5, y+20), 9 if lit else 19)
        b(u, y+26, 25, 3, 13)
        b(u, y+26, 25, 1, 25 if lit else 16)
        b(u, y+29, 25, 1, 25 if lit else 16)
    # Curtains gathered at the jambs. Keep the centre lit behind the cat.
    for side in (-1, 1):
        for i in range(45):
            w = 3+abs(i-26)**2//60
            u = x+6 if side < 0 else x+58-w
            b(u, y+29+i, w, 1, 25 if lit else 16)
            b(u+(w-3 if side < 0 else 0), y+29+i, 3, 1, 22 if lit else 2)
            # A fine inside piping and one fold drawn into each tieback.
            inner = u+w-1 if side < 0 else u
            b(inner, y+29+i, 1, 1, 8 if lit else 16)
            if w > 5:
                b(inner+side*(w//2), y+29+i, 1, 1, 26 if lit else 17)
        tie = x+(6 if side < 0 else 53)
        b(tie, y+54, 5, 2, 23 if lit else 17)
        b(tie+1, y+54, 2, 1, 9 if lit else 18)
        b(tie+2, y+56, 1, 3, 23 if lit else 17)
    if not lit:
        # Streaks in the two dark glass panes.
        for dx, dy in ((19, 34), (46, 44)):
            for k in range(7):
                b(x+dx+k, y+dy+14-k*2, 3, 2, 18)
                b(x+dx+k+3, y+dy+19-k*2, 1, 2, 18)
    if lamp:
        b(x+38, y+29, 1, 16, 13)
        b(x+36, y+42, 5, 6, 13)
        for k in range(6):
            b(x+34-k, y+45+k, 9+2*k, 1, 20)
        for k in (-1, 1):
            draw.line((x+38+k*2, y+45, x+38+k*5, y+50), 21)
        b(x+34, y+45, 9, 1, 22)
        b(x+30, y+51, 17, 2, 8)
        b(x+36, y+53, 5, 3, 9)
    if cat:
        draw.ellipse((x+30, y+56, x+43, y+78), 1)
        draw.ellipse((x+32, y+50, x+43, y+61), 1)
        for u, step in ((x+32, 4), (x+43, -4)):
            draw.polygon(((u, y+47), (u+step, y+52), (u, y+55)), 1)
        draw.line(((x+32, y+71), (x+23, y+71), (x+19, y+67), (x+19, y+61)), 1, 3)
    b(x, y+80, 64, 2, 10)
    b(x, y+82, 64, 3, 11)
    b(x, y+85, 64, 2, 12)
    if garden:
        flowers(draw, x+8, y+56)
    b(x+5, y+88, 8, 4, 12)
    b(x+51, y+88, 8, 4, 12)


def brickwork(draw, x, y, width, height, style):
    joint, shade, face, edge = BRICK[style]
    b = draw.box
    b(x, y, width, height, face)
    for row in range(height//8):
        v = y+row*8
        b(x, v+7, width, 1, shade)
        for i in range(0, width-16, 16):
            u = x+i+8*(row % 2)
            b(u, v+1, 1, 6, shade)
            # Break up the long walls without producing diagonal rows of marks.
            if (i//16+(1, 4, 0, 3, 5, 2)[row % 6]) % 7 == 0:
                b(u+2, v, 6, 1, edge)
                b(u+2, v+1, 1, 2, edge)
                b(u+10, v, 2, 1, edge)
                b(u+12, v+5, 2, 1, shade)
                b(u+14, v+6, 1, 1, shade)
    for dx in (0, width-16):
        for v in range(y, y+height, 8):
            b(x+dx, v, 16, 8, joint)
            b(x+dx+1, v, 14, 7, shade)
            b(x+dx+2, v, 12, 1, edge)
            b(x+dx+2, v+1, 10, 4, face)


def ivy(draw, x, y):
    """Two trailing stems in the 32-pixel pier between windows."""
    b = draw.box
    for u, count in ((x+10, 12), (x+22, 7)):
        for i in range(count):
            v = y+i*6
            dx = (0, 3, 3, 0, -3, -3)[i % 6]
            b(u+dx, v, 2, 8, 16)
            if i % 2:
                dx -= 6
            b(u+dx, v, 8, 5, 16)
            b(u+dx+2, v+5, 4, 2, 16)
            b(u+dx+1, v, 6, 3, 17)
            b(u+dx+2, v, 3, 2, 18)
            if i in (0, 4, 7):
                b(u+dx, v+1, 3, 3, 29)
                b(u+dx+1, v+1, 1, 1, 23)


def cornice(draw, x, y, width):
    b = draw.box
    b(x, y, width, 16, 1)
    b(x, y, width, 2, 10)
    b(x, y+2, width, 4, 11)
    b(x, y+8, width, 5, 12)
    for u in range(x, x+width, 8):
        b(u, y+6, 4, 6, 13)
        b(u, y+6, 3, 4, 11)
        b(u, y+6, 1, 3, 10)
        b(u+1, y+11, 3, 1, 12)
        b(u+4, y+4, 4, 1, 12)


def roof(draw, x, y, width, style, kind):
    b = draw.box
    joint, shade, face, edge = BRICK[style]
    for u in (x+24, x+width-48):
        b(u, y-88, 24, 64, 13)
        b(u+3, y-88, 19, 62, 24)
        for v in range(y-84, y-31, 8):
            b(u+3, v, 11, 2, 25)
            b(u+12, v+4, 9, 2, 25)
            b(u+3, v+1, 1, 5, 26)
            b(u+10, v+4, 1, 3, 13)
            b(u+14, v, 1, 3, 13)
            b(u+5, v, 4, 1, 26)
        b(u-4, y-88, 32, 7, 13)
        b(u-4, y-88, 32, 2, 26)
        for dx in (1, 13):
            b(u+dx, y-96, 9, 8, 13)
            b(u+dx+2, y-96, 4, 6, 25)
    # Bevelled tiles on a gently sloped mansard.
    b(x+8, y-64, width-16, 64, 1)
    for i in range(8):
        v = y-64+8*i
        b(x+8, v, width-16, 6, 30)
        b(x+8, v, width-16, 2, 3)
        for u in range(x+12+4*(i % 2), x+width-8, 8):
            b(u, v, 1, 5, 2)
            b(u+1, v, 3, 1, 31)
            b(u+1, v+1, 1, 3, 3)
            b(u+3, v+6, 3, 1, 30)
            b(u+2, v+5, 5, 1, 2)
    b(x+8, y-64, width-16, 3, 4)
    for u in (x, x+width-8):
        b(u, y-64, 8, 64, joint)
        b(u+1, y-64, 4, 64, shade)
        b(u+1, y-64, 2, 64, edge)

    if kind == 0:
        # A pair of jackdaws perched on the ridge between the dormers.
        for u, step in ((x+width//2-13, 1), (x+width//2+12, -1)):
            for dx in (-2, 1):
                b(u+dx, y-68, 1, 4, 1)
            draw.ellipse((u-6, y-76, u+5, y-67), 1)
            draw.line((u, y-72, u-11*step, y-66), 1, 3)
            z = u+step*4
            draw.ellipse((z-3, y-80, z+3, y-73), 1)
            b(z, y-78, 1, 1, 11)
            draw.line((z+step*2, y-76, z+step*6, y-76), 25, 2)
            draw.line((u, y-73, u-4*step, y-70), 3, 2)
        centres = [x+64, x+width-64]
    else:
        centres = [x+width//2]
    for u in centres:
        if kind == 1:  # Tapering Dutch gable, with pale coping stones.
            for i in range(6):
                size = 96-i*16
                v = y-16*i-16
                b(u-size, v, size*2, 16, face)
                b(u-size, v, size*2, 3, 10)
                b(u-size, v+3, size*2, 3, shade)
                b(u-size, v+8, size*2, 1, shade)
                for k in range(-size+8, size, 16):
                    b(u+k, v+6, 1, 3, shade)
                    b(u+k+4, v+9, 1, 7, shade)
                for dx in (-size, size-4):
                    b(u+dx, v, 4, 16, 11)
                    b(u+dx+1, v, 2, 16, 10)
        else:
            size = 32 if kind == 0 else 80
            peak = y-(64 if kind == 0 else 96)
            b(u-size, y-32, size*2, 32, shade)
            draw.polygon(((u-size, y-32), (u-1, peak), (u+size-1, y-32)), shade)
            for k, colour in ((7, joint), (4, edge), (0, 10)):
                draw.line(((u-size, y-32+k), (u-1, peak+k),
                           (u+size-1, y-32+k)), colour, 2)
            if kind:
                for i in range(-7, 8):
                    inset = 76-abs(i)*6
                    b(u+i*8, y-inset, 2, inset, joint)
                    b(u+i*8+2, y-inset, 1, inset, face)
        if kind:
            for k in (-54, 38):
                b(u+k-2, y-26, 20, 26, 1)
                b(u+k, y-23, 16, 18, 30)
                for j in range(4):
                    b(u+k+1, y-22+j*4, 14, 2, 3)
                b(u+k-1, y-4, 18, 2, 11)
        # Attic light.
        b(u-16, y-40, 32, 40, 1)
        for dx in (-12, 2):
            b(u+dx, y-36, 10, 32, 7)
            b(u+dx, y-36, 10, 10, 8)
            b(u+dx, y-26, 10, 2, 13)
            b(u+dx, y-10, 10, 6, 25)
        if kind:
            draw.ellipse((u-9, y-71, u+8, y-54), 1)
            draw.ellipse((u-6, y-68, u+5, y-57), 8)
            b(u-1, y-69, 2, 15, 13)
            b(u-7, y-64, 14, 2, 13)


# Five-bit rows for the gilded shop lettering. The font has no host
# dependencies, so Linux and Windows emit exactly the same tiles.
# Hand-lettered signwriter's alphabet. Each byte describes one scanline,
# right aligned. Short letters sit on the same baseline as the capitals.
LETTERS = {
    'B': 'fc666363667e63636366fc', 'C': '3e63c1c0c0c0c0c0c1633e',
    'E': 'ff636160647c64606163ff', 'G': '3e63c1c0c0cfc3c3c3633e',
    'K': 'e762646870786c666363e7', 'P': 'fc66636363667c606060f0',
    'T': 'ffc399181818181818183c',
    'a': '3c66063e66666e37', 'b': 'e060606c7663636363766c',
    'c': '1e3361606061331e', 'd': '0703031b3763636363371b',
    'e': '3c66667e6061321e', 'f': '0e1b183e18181818183c3c',
    'h': 'e060606c766666666666e7', 'i': '0606000e0606060606060f',
    'k': 'e0606067666c78786c66e7', 'l': '0e0606060606060606060f',
    'm': 'ecf6d6d6d6d6d6d6', 'n': 'ec766666666666e7',
    'p': 'ec76636363766c6060f0', 'r': '366f6360606060f0',
    's': '1f3160380e03313e', 't': '0818183e18181818191a0c',
    'u': 'ee66666666666e37', 'ü': '660000ee66666666666e37',
    'é': '0c18003c66667e6061321e',
}
NAMES = {'CAFE': 'Café'}
# Recess, painted timber, highlight.
PAINT = {'BACKSTUBE': (13, 24, 26), 'KUCHEN': (13, 24, 26),
         'BÜCHER': (1, 3, 4), 'PAPIER': (1, 3, 4),
         'CAFE': (13, 28, 6), 'EIS': (13, 28, 6)}


MENUS = {
    'BACKSTUBE': ('loaf', 'torte', 'bun'),
    'BÜCHER': ('books', 'stack', 'books'),
    'BLUMEN': ('flowers', 'pot', 'flowers'),
    'CAFE': ('cup', 'torte', 'cup', 'bun'),
    'PAPIER': ('stack', 'books', 'stack'),
    'EIS': ('ice', 'bun', 'ice'),
    'GARTEN': ('pot', 'flowers', 'pot'),
    'KUCHEN': ('torte', 'bun', 'torte'),
    'TEE': ('cup', 'pot', 'cup')
}


def shop_sign(draw, x, y, width, title):
    b = draw.box
    dark, paint, light = PAINT.get(title, (16, 17, 18))
    b(x, y, width, 24, 1)
    b(x+1, y+1, width-2, 22, paint)
    b(x+2, y+2, width-4, 20, light)
    b(x+3, y+3, width-6, 18, dark)
    b(x+3, y+20, width-6, 1, paint)
    text = NAMES.get(title, title.capitalize())
    glyphs = [bytes.fromhex(LETTERS[c]) for c in text]
    length = sum(max(g).bit_length()+2 for g in glyphs)-2
    margin = (width-length)//2
    assert margin >= 5, (title, width)
    if margin >= 17:
        for center in (x+margin//2+1, x+width-margin//2-2):
            for i in range(-3, 4):
                r = 3-abs(i)
                b(center-r, y+11+i, 2*r+1, 1, 26)
            b(center-1, y+10, 3, 3, 8)
            b(center, y+11, 1, 1, 9)
            for dx in (-6, 6):
                b(center+dx, y+11, 1, 1, 7)
    for shadow in (1, 0):
        u = x+margin
        for char, glyph in zip(text, glyphs):
            w = max(glyph).bit_length()
            for row, bits in enumerate(glyph):
                v = 17-len(glyph)+row+2*(char == 'p')
                for i in range(w):
                    if bits & (1 << (w-1-i)):
                        b(u+i+shadow, y+v+shadow, 1, 1, 1 if shadow else
                          (9 if v < 11 else 8 if v < 16 else 7))
            u += w+2


def ware(draw, x, y, kind):
    """Merchandise at native pixel size. Base lines up with shelf row 20."""
    b = draw.box
    if kind == 'books':
        for i, (spine, trim) in enumerate(((16, 17), (20, 21), (17, 18), (16, 17),
                                          (28, 29), (20, 21), (16, 17))):
            h = (16, 13, 17)[i % 3]
            v, u = y+20-h, x+3+i*5
            b(u, v, 5, h, 13)
            b(u, v, 4, h-1, spine)
            b(u, v+1, 1, h-3, trim)
            b(u, v, 4, 1, 10)
            b(u+1, v+3, 2, 1, 23)
            b(u+1, v+5, 2, 1, 8)
            b(u, v+h-4, 4, 1, 26)
    elif kind == 'stack':
        for i, color in enumerate((16, 20, 28, 17)):
            u, v = x+2+i % 3*4, y+16-i*4
            b(u, v, 27, 4, 1)
            b(u, v, 26, 3, color)
            b(u+1, v+1, 1, 2, 23)
            b(u+4, v+1, 22, 1, 9)
            b(u+4, v+2, 21, 1, 7)
            b(u+6, v+1, 1, 2, 26)
    elif kind == 'cup':
        # Fine china with a blue flower, a gilded rim and a curved handle.
        draw.ellipse((x+4, y+16, x+35, y+19), 10, 13)
        b(x+6, y+17, 27, 1, 9)
        draw.ellipse((x+23, y+6, x+34, y+14), outline=13, width=3)
        draw.ellipse((x+24, y+7, x+33, y+13), outline=9, width=2)
        for j, inset in enumerate((1, 0, 0, 0, 0, 1, 1, 2, 2, 3, 4, 5, 6, 6)):
            u, v, w = x+7+inset, y+4+j, 22-2*inset
            b(u, v, w, 1, 13)
            b(u+1, v, w-2, 1, 10)
            if j < 11:
                b(u+2, v, w-6, 1, 9)
        draw.ellipse((x+7, y+3, x+28, y+7), 9, 13)
        b(x+10, y+5, 16, 1, 24)
        b(x+12, y+5, 4, 1, 26)
        b(x+8, y+8, 20, 1, 23)
        b(x+16, y+10, 2, 4, 17)
        b(x+15, y+11, 4, 2, 18)
        b(x+16, y+11, 1, 1, 23)
        b(x+14, y+17, 8, 1, 16)
    elif kind == 'ice':
        for j, (cream, shadow) in enumerate(((19, 17), (8, 26), (6, 20))):
            u = x+1+13*j
            # Cross-hatched waffle cones, with one drip on the right.
            for k in range(10):
                for i in range(k//2, 11-k//2):
                    edge = min(i, 10-i) == k//2
                    lattice = (i+k)%5 == 0 or (i-k)%5 == 0
                    draw.point((u+i, y+10+k), 13 if edge else 8 if lattice else 26)
            b(u, y+9, 11, 3, 24)
            b(u+1, y+10, 9, 1, 23)
            draw.ellipse((u, y+2, u+10, y+10), shadow, 16)
            draw.ellipse((u+1, y+3, u+8, y+9), cream)
            b(u+2, y+5, 2, 1, 9)
            b(u+3, y+4, 2, 1, 9)
            b(u+7, y+8, 2, 3, cream)
            b(u+7, y+11, 1, 1, cream)
    elif kind == 'pot':
        # Layered foliage with a bright vein along each folded leaf.
        for u, v, sign in ((20, 7, -1), (20, 7, 1), (15, 10, -1),
                           (25, 10, 1), (20, 12, -1), (20, 12, 1)):
            draw.line((x+20, y+13, x+u, y+v), 16, 2)
            for i, h in enumerate((0, 1, 2, 2, 2, 2, 1, 0)):
                a, t = x+u+i*sign, y+v-i//2
                b(a, t-h, 1, h*2+1, 16)
                if h:
                    b(a, t-h, 1, h+1, 18)
                    b(a, t-1, 1, 1, 19 if 2 <= i <= 5 else 17)
        b(x+14, y+12, 12, 8, 13)
        b(x+15, y+14, 9, 5, 25)
        b(x+16, y+14, 2, 4, 26)
        b(x+12, y+11, 16, 4, 13)
        b(x+13, y+12, 14, 2, 25)
        b(x+14, y+12, 10, 1, 7)
    elif kind == 'flowers':
        for j in range(3):
            u, v = x+7+j*13, y+11
            b(u-4, v+1, 8, 8, 13)
            b(u-3, v+1, 6, 7, 25)
            b(u-2, v+4, 1, 3, 26)
            b(u-5, v+1, 10, 3, 13)
            b(u-4, v+2, 8, 1, 7)
            b(u-4, v-5, 9, 6, 16)
            for i, c in enumerate((21, 8, 29)):
                a = u-6+4*i
                t = y+(4, 1, 3)[i]
                b(a, t+3, 4, 4, 17)
                b(a-1, t+6, 3, 2, 18)
                b(a, t+6, 1, 1, 19)
                b(a, t+1, 5, 3, c)
                b(a+1, t, 3, 5, c)
                b(a+1, t+1, 1, 1, 9)
                b(a+2, t+2, 1, 1, 23)
    elif kind == 'torte':
        # Cherry sponge with two layers, cream and glossy berries.
        b(x+4, y+17, 32, 2, 10)
        b(x+4, y+17, 32, 1, 9)
        b(x+5, y+7, 30, 10, 13)
        for dy, ink in enumerate((9, 10, 24, 29, 9, 20, 29, 6, 24)):
            b(x+6, y+7+dy, 28, 1, ink)
        for dx in range(5, 34, 6):
            u = x+dx
            draw.ellipse((u, y+5, u+5, y+10), 9)
            b(u+1, y+9, 3, 2, 8)
            b(u+2, y+10, 1, 2, 8)
            draw.ellipse((u+1, y+3, u+4, y+6), 20)
            b(u+1, y+4, 2, 2, 21)
            b(u+2, y+4, 1, 1, 9)
    elif kind == 'loaf':
        # Warm crust, three scored seams and scattered flour.
        b(x+3, y+17, 34, 2, 24)
        b(x+4, y+17, 32, 1, 8)
        draw.ellipse((x+3, y+4, x+36, y+18), 24, 13)
        draw.ellipse((x+5, y+5, x+33, y+15), 25)
        draw.ellipse((x+6, y+5, x+32, y+13), 26)
        for dx in (13, 20, 27):
            for i in range(6):
                u, v = x+dx-(i+1)//2, y+5+i
                b(u, v, 3, 1, 24)
                b(u+1, v, 2, 1, 25)
                b(u+2, v, 1, 1, 8 if i < 4 else 7)
        for dx, dy in ((8, 10), (13, 12), (15, 11), (19, 7), (22, 12), (26, 11), (30, 9)):
            b(x+dx, y+dy, 1, 1, 8)
    else:
        for u, icing, shade in ((x+1, 6, 20), (x+21, 9, 29)):
            b(u+2, y+18, 14, 1, 10)
            for j in range(8):
                inset = j//3
                b(u+2+inset, y+10+j, 14-inset*2, 1, 13)
                b(u+3+inset, y+10+j, 12-inset*2, 1, 25)
            for i in (5, 8, 11):
                b(u+i, y+12, 1, 4, 7)
            for j, inset in enumerate((2, 3, 5)):
                v = y+8-j*2
                b(u+inset, v, 18-2*inset, 4, shade)
                b(u+inset+1, v, 16-2*inset, 3, icing)
                b(u+inset+2, v, 4, 1, 8)
                b(u+inset, v, 1, 1, icing)
            draw.ellipse((u+7, y+3, u+10, y+6), 20)
            b(u+7, y+4, 2, 2, 21)
            b(u+8, y+4, 1, 1, 9)


def shop_window(draw, x, y, width, title, label=True):
    b = draw.box
    dark, paint, edge = PAINT.get(title, (16, 17, 18))
    if label:
        shop_sign(draw, x, y, width, title)
    else:
        b(x, y, width, 24, 16)
        b(x, y+5, width, 2, 17)
        b(x, y+16, width, 2, 17)
    count = max(1, (width-12)//48)
    pane = min(64, (width-12)//count)
    b(x, y+24, width, 104, 1)
    b(x+3, y+24, width-6, 82, paint)
    b(x+6, y+24, width-12, 80, 13)
    # The light fades from the shelf lamps into the back of the shop.
    # Food counters are warm. Plants and paper have a cooler backing.
    light, glass, shade = ((8, 7, 25) if title in ('BACKSTUBE', 'CAFE', 'KUCHEN', 'TEE')
                           else (19, 18, 17))
    # Cool the opening flower shop display in Level 2 so
    # the gold fish on the first awning stands out against the glass.
    if title == 'BLUMEN':
        light, glass, shade = 18, 17, 16
    menu = MENUS[title]
    for j in range(count):
        u = x+(width-count*pane)//2+j*pane
        for i in range(3):
            v = y+32+i*24
            b(u+2, v-6, pane-4, 23, shade)
            b(u+2, v-6, pane-4, 13, glass)
            b(u+2, v-6, pane-4, 3, light)
            b(u+2, v+7, pane-4, 2, 26 if light == 8 else 17)
            b(u+2, v+17, pane-4, 5, 24)
            kind = menu[(i+j) % len(menu)]
            ware(draw, u+pane//2-20, v-3, kind)
            b(u+2, v+17, pane-4, 1, 7)
            b(u+2, v+20, pane-4, 2, 13)
        b(u+2, y+26, 2, 74, 25)
        b(u+4, y+26, 1, 74, 7)
        b(u+2, y+109, pane-4, 16, paint)
        b(u+4, y+111, pane-8, 12, dark)
        b(u+4, y+122, pane-8, 1, edge)
        # Recessed wooden panel with a copper rosette.
        cx = u+pane//2
        for sign in (-1, 1):
            b(cx+sign*11-6, y+115, 11, 1, paint)
            b(cx+sign*11-3, y+117, 6, 1, paint)
        draw.polygon(((cx-4, y+116), (cx, y+112),
                      (cx+4, y+116), (cx, y+120)), paint)
        b(cx-1, y+115, 3, 3, edge)
    b(x, y+104, width, 2, 10)
    b(x, y+106, width, 2, 11)


def doorstep(draw, x, y, brass):
    b = draw.box
    dark, body, light = 16, 17, 18
    # The upper fascia carries a little brass paw above each shop.
    b(x+14, y-15, 36, 14, 1)
    b(x+15, y-14, 34, 12, 24 if brass else 3)
    b(x+16, y-13, 32, 1, 26 if brass else 11)
    draw.ellipse((x+28, y-8, x+35, y-4), 8)
    for dx, dy in ((24, -9), (28, -11), (33, -11), (37, -9)):
        b(x+dx, y+dy, 3, 3, 8)
    for dx in (18, 44):
        b(x+dx, y-9, 2, 2, 23)
    b(x, y, 64, 112, 1)
    b(x, y, 64, 3, 10)
    b(x, y+3, 64, 3, 11)
    b(x+2, y+6, 60, 99, 13)
    for dx in (2, 55):
        b(x+dx, y+8, 7, 96, 11)
        b(x+dx, y+8, 2, 96, 10)
        b(x+dx+3, y+10, 1, 83, 12)
        for dy in (8, 94):
            b(x+dx, y+dy, 7, 2, 12)
            b(x+dx, y+dy, 6, 1, 10)
        b(x+dx, y+96, 7, 8, 12)
    b(x+12, y+10, 40, 94, body)
    b(x+12, y+10, 2, 94, light)
    b(x+14, y+10, 36, 3, dark)
    b(x+16, y+16, 32, 34, 1)
    for dx in (18, 33):
        b(x+dx, y+18, 13, 30, 7)
        b(x+dx, y+18, 13, 13, 8)
        b(x+dx, y+29, 13, 2, 13)
        b(x+dx, y+41, 13, 7, 26)
        u = x+dx
        b(u, y+18, 13, 1, 26)
        b(u, y+19, 1, 29, 25)
        b(u+1, y+31, 12, 1, 26)
        for dy, ink in ((20, 9), (33, 8)):
            draw.line((u+2, y+dy+6, u+8, y+dy), ink)
            draw.line((u+6, y+dy+5, u+10, y+dy+1), ink)
        b(u+6, y+19, 1, 10, 24)
        b(u+6, y+31, 1, 17, 24)
        b(x+dx+2, y+57, 9, 40, dark)
        b(x+dx+4, y+59, 7, 37, body)
        b(x+dx+10, y+59, 1, 37, light)
        b(u+3, y+96, 8, 1, light)
        b(u+5, y+62, 4, 30, dark)
        b(u+6, y+63, 3, 29, body)
    # Brass mail slot and a turned knob with a keyhole.
    b(x+17, y+50, 30, 1, light)
    b(x+23, y+52, 18, 5, 1)
    b(x+24, y+52, 16, 4, 26)
    b(x+24, y+52, 16, 1, 8)
    b(x+26, y+54, 12, 1, 13)
    b(x+42, y+56, 7, 12, 1)
    b(x+43, y+57, 5, 6, 23)
    b(x+43, y+57, 3, 3, 8)
    for k in (43, 47):
        b(x+k, y+57, 1, 1, 1)
        b(x+k, y+62, 1, 1, 1)
    b(x+44, y+58, 1, 1, 9)
    b(x+44, y+64, 3, 1, 26)
    b(x+45, y+65, 1, 2, 26)
    b(x, y+104, 64, 3, 10)
    b(x, y+107, 64, 3, 11)


def garden_passage(draw, x, y):
    """The last 80-pixel bay opens onto a sunlit path between two hedges."""
    b = draw.box

    # Concentric stone courses, with the recess in shadow under the arch.
    for inset, ink in ((0, 1), (1, 10), (3, 11), (7, 12), (9, 1), (12, 7)):
        draw.ellipse((x+inset, y+1+inset, x+79-inset, y+80-inset), ink)
        b(x+inset, y+40, 80-2*inset, 88, ink)
    for dx in (0, 69):
        for v in range(42, 123, 16):
            b(x+dx+1, y+v, 9, 1, 1)
            b(x+dx+1, y+v+1, 7, 1, 10)
        for v in (38, 118):
            b(x+dx, y+v, 11, 6, 12)
            b(x+dx, y+v, 11, 2, 10)
            b(x+dx+1, y+v+2, 8, 2, 11)
    draw.polygon(((x+33, y), (x+46, y), (x+43, y+14), (x+36, y+14)), 10, 1)
    b(x+35, y+1, 10, 2, 9)
    b(x+38, y+6, 4, 5, 11)

    # The setting sun behind the distant crowns.
    b(x+16, y+30, 48, 30, 8)
    draw.ellipse((x+33, y+22, x+48, y+37), 9)
    for dx, dy, width in ((26, 21, 12), (21, 24, 10), (46, 26, 16)):
        b(x+dx, y+dy, width, 2, 8)
    b(x+12, y+56, 56, 72, 19)
    for dx, dy, radius in ((21, 33, 6), (27, 38, 8), (57, 37, 9), (50, 42, 7),
                           (21, 47, 9), (33, 51, 7), (60, 53, 7)):
        u, v = x+dx, y+dy
        for offset, ink in ((0, 19), (3, 18), (8, 17)):
            draw.ellipse((u-radius, v-radius+offset, u+radius, v+radius+offset), ink)
    for dx, dy in ((18, 40), (24, 44), (28, 52), (20, 53), (55, 39), (52, 48), (62, 54)):
        b(x+dx, y+dy, 3, 2, 18)
        b(x+dx+3, y+dy+2, 1, 2, 18)
    for dx, dy, width in ((16, 63, 18), (49, 67, 16), (18, 74, 25), (39, 82, 27)):
        b(x+dx, y+dy, width, 2, 18)

    # A winding path widens to meet the pavement flush with the threshold.
    bends = ((55, 39, 3), (61, 48, 8), (65, 50, 9), (70, 32, 13),
             (75, 28, 16), (82, 42, 20), (93, 46, 26), (107, 40, 32),
             (128, 40, 56))
    for (v, centre, width), (end, target, span) in zip(bends, bends[1:]):
        for row in range(v, end):
            w = width+(row-v)*(span-width)//(end-v)
            u = x+centre+(row-v)*(target-centre)//(end-v)-w//2
            b(u, y+row, w, 1, 7)
            b(u, y+row, w-1, 1, 8 if row < 96 else 26)
    # Paving glints at the far lip of the arch's shadow.
    for dx, dy, width in ((36, 92, 12), (47, 94, 8), (31, 96, 14), (41, 98, 11),
                          (36, 102, 5), (46, 105, 3), (30, 110, 9), (33, 111, 4),
                          (43, 116, 10), (40, 117, 5), (23, 121, 7), (31, 123, 5)):
        b(x+dx, y+dy, width, 1, 7)

    for dx, dy in ((17, 69), (19, 66), (38, 75), (53, 78), (34, 84)):
        b(x+dx, y+dy, 2, 2, 9)
        b(x+dx+2, y+dy+1, 1, 1, 23)

    # White pickets flank the opening, leaving space for Ami in the middle.
    for dx in (12, 56):
        u = x+dx
        for dy in (84, 95):
            b(u, y+dy, 12, 4, 12)
            b(u, y+dy, 12, 2, 10)
        for i in (0, 6):
            b(u+i, y+79, 4, 26, 9)
            b(u+i+1, y+77, 2, 2, 9)
            b(u+i+3, y+80, 1, 25, 11)
    for dx in (22, 51):
        u = x+dx
        b(u, y+72, 7, 35, 12)
        b(u+1, y+72, 5, 34, 10)
        b(u+1, y+75, 2, 29, 9)
        b(u-1, y+71, 9, 3, 9)
        draw.ellipse((u, y+64, u+6, y+70), 23, 24)
        b(u+2, y+65, 2, 2, 9)

    # Rose bushes spill over both sides of the arch.
    for dx, dy in ((10, 105), (17, 100), (23, 106), (12, 115),
                   (68, 102), (60, 98), (55, 108), (65, 116)):
        u, v = x+dx, y+dy
        draw.ellipse((u-8, v-7, u+8, v+8), 16)
        draw.ellipse((u-7, v-7, u+6, v+4), 18)
        for k in (-5, 2):
            b(u+k, v-4, 4, 2, 19)
            b(u+k+1, v-2, 2, 1, 19)
        draw.ellipse((u-3, v-5, u+3, v+1), 20)
        b(u-2, v-5, 5, 4, 21)
        b(u-1, v-4, 2, 2, 9)


def frontage(draw, x, ground, width, garden_exit, title, index, works):
    # A canopy covers one complete bay, including its two masonry piers.
    # No fabric or bracket is positioned from the jump path.
    b = draw.box
    y = ground-128
    b(x, y, width, 128, 1)
    dark, paint, edge = PAINT.get(title, (16, 17, 18))
    b(x, y, width, 124, dark)
    bays = BOOKSHOP if works else STOREFRONTS[index]
    for left, right, kind, cover in bays:
        l, r = x-x % 2048+left, x-x % 2048+right
        for u in (l, r-8):
            b(u, y, 8, 120, 1)
            b(u+1, y+4, 6, 112, paint)
            b(u+1, y+4, 2, 110, edge)
            for v in (0, 112):
                b(u, y+v, 8, 8, paint)
                b(u, y+v, 8, 2, edge)
        if kind == 'door':
            if garden_exit:
                garden_passage(draw, l+8, y)
            else:
                doorstep(draw, (l+r)//2-32, y+16, title in ('BACKSTUBE', 'EIS', 'GARTEN'))
        elif garden_exit:
            sash(draw, (l+r)//2-32, y+32, True, True)
        else:
            name = title if kind in ('shop', 'display') else kind
            shop_window(draw, l+8, y, r-l-16, name, kind != 'display')


def french_door(draw, cx, base, fire_exit):
    """Tall paired doors on the same lintel line as the adjacent windows."""
    b = draw.box
    x, y = cx-24, base-80
    b(x, y, 48, 80, 1)
    b(x, y, 48, 2, 10)
    b(x, y+2, 48, 4, 11)
    for u in (x+3, x+25):
        b(u, y+7, 20, 72, 17 if fire_exit else 25)
        b(u+1, y+8, 18, 70, 13)
        for v in (y+10, y+27, y+44):
            b(u+2, v, 16, 15, 18 if fire_exit else 7)
            b(u+2, v, 16, 8, 19 if fire_exit else 8)
            b(u+2, v, 2, 15, 9)
            b(u+9, v, 1, 15, 16 if fire_exit else 25)
            b(u+4, v, 14, 1, 18 if fire_exit else 26)
            for dx in (4, 11):
                draw.line((u+dx, v+6, u+dx+4, v+2), 9)
        b(u+2, y+61, 16, 15, 16 if fire_exit else 24)
        b(u+4, y+63, 12, 11, 17 if fire_exit else 25)
    b(cx-6, y+47, 4, 3, 23)
    b(cx-6, y+47, 3, 1, 9)


def paint(world, n, x, w, ground, floors, style, title, garden_exit=False, works=False,
          clock=False):
    """Every storey shares a cornice, lintel and window line."""
    d = Painter(world)
    y = ground-136*floors
    index = n % len(COLUMNS)
    origin = x-x % 2048
    brickwork(d, x, y, w, ground-y, style)
    if index != 2:
        roof(d, x, y, w, style, n % 3)
    for story in range(floors-1):
        v = y+136*story
        cornice(d, x, v, w)
        for j, (axis, column) in enumerate(COLUMNS[index]):
            cx = origin+axis
            kind = column[floors-2-story]
            if clock and axis == 1552 and story == floors-2:
                # The clock is fixed to a solid brick pier above the entrance.
                continue
            if kind in 'be':
                french_door(d, cx, v+112, kind == 'e')
            elif kind in 'ws':
                # The two cradle tracks share one strip of window artwork.
                panel = index if works and story == floors-2 else n
                lit = kind == 's' or (panel+story+2*j) % 4 < 2
                garden = not works and kind == 'w' and (n+story+j) % 3 == 0
                cat = kind == 'w' and lit and not garden and (panel+story+j) % 5 == 2
                lamp = kind == 'w' and lit and not cat and not garden
                sash(d, cx-32, v+32, lit, garden, cat, story == 0, lamp)
    cornice(d, x, ground-136, w)
    frontage(d, x, ground, w, garden_exit, title, index, works)
