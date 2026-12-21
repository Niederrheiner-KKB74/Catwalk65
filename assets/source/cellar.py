"""Bakery cellar. One screen of 40 x 24 cells, drawn below the HUD."""
import struct

from PIL import Image

from facades import Painter


def draw_window(world, x, y=727):
    """A low vent set into one existing panel beneath the cafe window."""
    b = Painter(world).box
    # Keep the timber border, cornice and sill of the neighbouring panels.
    b(x+10, y, 41, 11, 13)
    b(x+16, y, 28, 11, 1)
    b(x+16, y, 28, 1, 12)
    b(x+17, y+1, 26, 1, 13)
    for u in (x+16, x+39):
        b(u, y+1, 5, 10, 12)
        for v in range(y+2, y+10, 3):
            b(u+1, v, 3, 1, 28)
    # A shaft of warm light through the partly open shutters.
    b(x+21, y+9, 18, 2, 24)
    b(x+23, y+9, 14, 1, 25)
    b(x+24, y+8, 8, 1, 26)
    b(x+25, y+7, 3, 1, 25)


def inside_window(d):
    """The interior faces the pavement. Cool light picks out the threshold."""
    b = d.box
    b(262, 8, 36, 24, 1)
    b(263, 9, 34, 23, 24)
    b(265, 11, 30, 21, 1)
    b(266, 12, 28, 19, 16)
    # A sliver of pavement and a strip of sky through the recess.
    b(266, 12, 28, 6, 17)
    b(266, 17, 28, 2, 18)
    b(266, 19, 28, 1, 10)
    b(266, 20, 28, 2, 11)
    b(280, 20, 1, 2, 12)
    b(266, 28, 28, 3, 17)
    for u in (256, 296):
        b(u, 10, 8, 22, 1)
        b(u+1, 11, 6, 20, 12)
        for v in range(12, 30, 4):
            b(u+1, v, 6, 2, 28)
        b(u+2, 26, 4, 2, 26)
    b(264, 31, 32, 1, 10)


def alcove(d, x):
    """Recessed brick arch with timber uprights and a brass lantern."""
    b = d.box
    b(x, 0, 80, 168, 1)
    for y in range(0, 168, 8):
        for u in range(x, x+80, 16):
            b(u, y, 16, 1, 13)
            b(u+8*((y//8) % 2), y, 1, 7, 13)
    for side in (-1, 1):
        for i in range(32):
            h = max(0, 32-int((32*32-i*i)**0.5))
            u = x+40+i if side > 0 else x+39-i
            b(u, 0, 1, 9+h, 2)
            b(u, 9+h, 1, 9, 12)
            b(u, 9+h, 1, 2, 24)
            b(u, 16+h, 1, 2, 27)
            if i in (0, 11, 20, 27, 31):
                b(u, 9+h, 1, 9, 13)
    for u in (x, x+72):
        b(u, 0, 8, 168, 13)
        b(u+1, 0, 6, 168, 12)
        b(u+1, 0, 1, 168, 24)
        for y in (32, 136):
            b(u, y, 8, 8, 1)
            b(u, y+1, 8, 5, 16)
            b(u+2, y+2, 2, 2, 11)
    b(x, 0, 80, 8, 13)
    b(x, 1, 80, 4, 24)
    b(x, 1, 80, 1, 25)
    if x == 240:
        return
    b(x+39, 3, 2, 26, 1)
    for y in range(7, 27, 4):
        b(x+39, y, 2, 2, 11)


def lamp(d, x):
    b = d.box
    for radius, ink in ((15, 27), (12, 24), (9, 25)):
        d.ellipse((x-radius, 32-radius, x+radius-1, 31+radius), ink)
    d.polygon([(x-9, 28), (x-2, 21), (x+1, 21), (x+8, 28)], 1)
    b(x-8, 27, 16, 2, 16)
    b(x-3, 24, 5, 2, 18)
    b(x-6, 29, 12, 12, 13)
    b(x-5, 29, 10, 10, 22)
    b(x-4, 30, 8, 8, 23)
    b(x-3, 31, 6, 5, 8)
    b(x-2, 31, 3, 4, 9)
    b(x-7, 39, 14, 2, 1)
    b(x-6, 39, 12, 1, 17)
    b(x-2, 41, 4, 2, 1)
    for u in (-11, 12):
        b(x+u, 32, 1, 2, 7)


def pantry(d, x, y):
    """An inset cupboard of bottled fruit and jam."""
    b = d.box
    b(x, y, 48, 48, 13)
    b(x+2, y+2, 44, 44, 24)
    for row in (0, 1):
        v = y+4+row*21
        b(x+4, v, 40, 19, 1)
        b(x+4, v+19, 40, 1, 25)
        for j in range(3):
            u = x+7+j*12
            c, shine = ((16, 18), (20, 29), (24, 26))[(row+j) % 3]
            if not row:
                b(u+3, v+3, 4, 9, c)
                b(u+3, v+3, 4, 2, 25)
                b(u+2, v+7, 6, 3, c)
            else:
                b(u, v+6, 10, 3, 25)
                b(u+1, v+6, 8, 1, 26)
            b(u+1, v+9, 8, 10, c)
            b(u+2, v+9, 1, 8, shine)
            b(u+2, v+12, 6, 4, 11)
            b(u+4, v+13, 3, 1, 12)


def oven(d, x):
    b = d.box
    d.ellipse((x, 104, x+63, 167), 24, outline=13, width=2)
    b(x, 136, 64, 32, 24)
    d.ellipse((x+6, 111, x+57, 162), 13, outline=25, width=2)
    b(x+6, 136, 52, 23, 13)
    for u in (7, 18, 31, 44, 55):
        v = 104 + (u-32)**2//60
        b(x+u, v, 2, 7, 13)
    b(x+28, 104, 8, 9, 26)
    for j, h in enumerate((8, 14, 21, 16, 26, 10, 17)):
        u = x+14+6*j
        for height, width, ink in ((h, 6, 20), (h-3, 5, 22), (h//2, 3, 23)):
            d.polygon([(u-width, 151), (u-3, 151-height//2),
                       (u+2, 151-height), (u+width, 151)], ink)
    for u in range(x+12, x+56, 8):
        b(u, 145, 2, 10, 1)
    b(x+7, 150, 50, 3, 1)
    b(x+4, 155, 56, 5, 25)
    b(x, 163, 64, 5, 13)


def shelf(d, x, y, w):
    b = d.box
    for u, side in ((x+7, 1), (x+w-8, -1)):
        d.line((u, y+21, u+side*14, y+6), 1, 5)
        d.line((u, y+21, u+side*14, y+6), 17, 2)
        b(u-2, y+6, 5, 17, 1)
        b(u-1, y+6, 3, 15, 17)
        b(u-1, y+18, 2, 2, 23)
    b(x, y, w, 9, 1)
    b(x, y, w, 2, 8)
    b(x+1, y+2, w-2, 5, 25)
    b(x+1, y+2, w-2, 2, 26)
    for u in (x+5, x+w-7):
        b(u, y+3, 2, 2, 13)
    for u in range(x+12, x+w-8, 16):
        b(u, y+4, 6, 1, 24)


def flour(d, x, y):
    """Tied flour sack carrying a wheat-sheaf stencil."""
    b = d.box
    for ink, dx in ((1, 0), (11, 1)):
        d.ellipse((x+dx, y+6+dx, x+23-dx, y+19), ink)
        b(x+dx, y+14, 24-2*dx, 11-dx, ink)
    d.polygon([(x+7, y), (x+16, y), (x+14, y+6), (x+9, y+6)], 11)
    b(x+7, y+4, 10, 2, 24)
    b(x+6, y+8, 8, 2, 10)
    b(x+3, y+11, 3, 9, 10)
    b(x+18, y+12, 3, 10, 12)
    b(x+11, y+12, 2, 10, 24)
    for v in (13, 16, 19):
        for dx in (8, 13):
            b(x+dx, y+v, 3, 2, 24)


def bakery_sign(d, x, y):
    """Painted loaf on a hanging round sign."""
    b = d.box
    for u in (x+12, x+34):
        d.line((x+23, y-7, u, y+5), 11)
    d.ellipse((x, y, x+47, y+47), 1)
    d.ellipse((x+1, y+1, x+46, y+46), 24, outline=25, width=2)
    d.ellipse((x+3, y+3, x+44, y+44), 13, outline=26)
    d.ellipse((x+9, y+16, x+38, y+31), 25)
    b(x+10, y+25, 28, 6, 25)
    b(x+12, y+28, 22, 2, 26)
    d.ellipse((x+9, y+15, x+38, y+26), 26)
    for i in (0, 8, 16):
        d.line((x+14+i, y+21, x+18+i, y+16), 24, 2)
        d.line((x+13+i, y+20, x+17+i, y+16), 7, 2)
    for u, v in ((x+23, y+9), (x+17, y+10), (x+29, y+10),
                 (x+23, y+36), (x+17, y+35), (x+29, y+35)):
        b(u, v, 2, 2, 25)


def fish(phase=0):
    """Two golden reward cells. The dark slot underneath uses glyph zero."""
    im = Image.new('L', (16, 8), 1)
    d = Painter(im)
    d.polygon([(0, 1), (6, 4), (0, 7)], 22)
    d.line((0, 1, 3, 3), 8)
    d.ellipse((4, 1, 15, 7), 22)
    d.ellipse((4, 0, 15, 6), 23)
    d.line((6, 1, 12, 1), 8)
    d.line((7, 4, 9, 3), 22)
    d.box(12, 2, 2, 2, 1)
    tail = (0, 1, 2, 1)[phase]
    if tail:
        im.paste(im.crop((0, 0, 4-tail, 8)), (tail, 0))
        d.box(0, 0, tail, 8, 1)
    d.box(7+phase, 0, 1, 3, 42)
    d.box(6+phase, 1, 3, 1, 42)
    return im


def room():
    """Return palette indices, with empty slots for the collectible overlay."""
    im = Image.new('L', (320, 192), 1)
    d = Painter(im)
    b = d.box
    for x in range(0, 320, 80):
        alcove(d, x)
        if x != 240:
            lamp(d, x+40)
    for x, y in ((16, 56), (256, 96)):
        pantry(d, x, y)
    oven(d, 168)
    bakery_sign(d, 96, 56)
    for x in (88, 112):
        flour(d, x, 143)
    # A stock of split logs and a bundle of drying herbs.
    for x, y in ((256, 156), (272, 156), (288, 156), (264, 145), (280, 145)):
        d.ellipse((x, y, x+13, y+11), 24, outline=13)
        d.ellipse((x+1, y+1, x+10, y+10), 25, outline=12)
        d.ellipse((x+4, y+3, x+8, y+7), 24, outline=26)
    for x, y in ((260, 68), (277, 59), (294, 72)):
        b(x, 40, 1, y-40, 12)
        for i in range(6):
            v = y+i*3
            w = 3+min(i, 5-i)
            d.line((x, v, x-w, v+4), 16, 3)
            d.line((x, v, x+w, v+4), 17, 3)
            d.line((x-1, v, x-w, v+3), 18)
        b(x-3, y-1, 7, 2, 25)
    inside_window(d)
    for x in range(0, 320, 32):
        for y in range(168, 192, 8):
            b(x, y, 32, 8, 13)
            b(x, y, 32, 5, 12)
            b(x, y, 32, 1, 25 if y == 168 else 24)
            b(x+2+16*((y//8) % 2), y, 2, 7, 13)
    for y, edge in ((169, 0), (177, 8), (185, 16)):
        for u in range(176-edge, 224+edge, 8):
            b(u, y, 7, 2, 24)
            b(u+2, y, 5, 1, 25)
    for x, y, w in ((80, 120, 72), (168, 72, 72), (232, 32, 72)):
        shelf(d, x, y, w)
    for x, y in ((104, 112), (192, 64), (64, 160)):
        b(x, y, 16, 8, 1)
    return im


def pack():
    """Up to 288 FCM glyphs, then 24 complete screen rows of 40 words."""
    im = room()
    tiles = {bytes([1])*64: 0}
    out = bytearray()
    for y in range(0, 192, 8):
        for x in range(0, 320, 8):
            glyph = im.crop((x, y, x+8, y+8)).tobytes()
            index = tiles.setdefault(glyph, len(tiles))
            out.extend(struct.pack('<H', 0x1000+index))
    assert len(tiles) <= 280, len(tiles)
    cels = b''.join(fish(phase).crop((x, 0, x+8, 8)).tobytes()
                    for phase in range(4) for x in (0, 8))
    return b''.join(tiles).ljust(280*64, b'\x00')+cels+out
