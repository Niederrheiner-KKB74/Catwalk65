"""Moonwood. Index-colour FCM scenery for Ami's first steps outside.

The distances between trunks vary. The bark, tree crowns and distant
clearings repeat on 8-pixel boundaries to share cells between trees.
"""
from PIL import Image, ImageDraw
from breakables import AUTO
from trail_layout import WIDTH


RGB = [(16, 36, 54), (19, 56, 57), (20, 84, 81), (38, 113, 88),
       (65, 146, 81), (112, 182, 70), (167, 219, 84), (225, 239, 134),
       (36, 73, 86), (48, 95, 105), (68, 128, 134), (116, 173, 160)]


def spray(d, x, y, side, shade):
    """Three pointed leaflets meet on a sloping stem. Light catches the top edges."""
    def shape(colour, *points):
        d.polygon([(x+side*u, y+v) for u, v in points], colour)
    shape(shade, (0, 0), (3, -3), (8, -4), (6, -1), (3, 0))
    shape(shade, (1, -1), (0, -4), (-3, -6), (-3, -3))
    shape(shade, (1, 0), (5, 1), (7, 4), (3, 3))
    d.line((x+side, y-1, x+5*side, y-3), shade+1)
    d.line((x-side, y-2, x-2*side, y-5), shade+1)
    d.line((x+2*side, y+1, x+4*side, y+1), shade+1)


def foliage(d, x, y, side, compact=False):
    """Draw overlapping lobes from the shaded underside towards the lit rim."""
    if compact:
        lobes = ((-17, 1, 9), (15, 2, 10), (4, -5, 12), (-7, 1, 11))
    else:
        lobes = ((-30, 2, 12), (31, -1, 11), (19, 6, 14),
                 (-16, -5, 16), (5, -12, 15), (0, 5, 15))
    for k, (dx, dy, r) in enumerate(lobes):
        u, v = x+side*dx, y+dy
        # Slightly offset lobes break the outline. Never stamp a sky colour.
        d.ellipse((u-r, v-r+1, u+r, v+r), 48)
        d.ellipse((u-r+2, v-r, u+r-1, v+r-3), 49)
        d.ellipse((u-r+1, v-r+2, u+r//2, v+1), 50)
        s = side if k % 2 else -side
        spray(d, u+s*(r//2), v+r//3, s, 49)
        spray(d, u-s*(r//2), v-2, -s, 50)
        spray(d, u+s*2, v-r+3, s, 51)
        if r >= 12:
            spray(d, u+2, v-2, 1, 50)


def treetops(d):
    """Overhang the trunk ends with a continuous, uneven ceiling of leaves."""
    d.rectangle((0, 0, WIDTH-1, 359), 49)
    for x in range(0, WIDTH+1, 128):
        for u, y, r in ((0, 352, 32), (44, 356, 22), (87, 349, 36)):
            d.ellipse((x+u-r, y-r//2, x+u+r, y+r//2+2), 48)
            d.ellipse((x+u-r, y-r//2-2, x+u+r, y+r//2-3), 49)
        for u, y, s in ((-12, 365, 1), (3, 368, -1), (20, 362, -1),
                        (43, 366, 1), (66, 361, 1), (78, 368, -1), (106, 362, 1)):
            spray(d, x+u, y, s, 49)
        foliage(d, x+24, 344, 1, compact=True)
        if x % 256 == 0:
            foliage(d, x+83, 352, -1, compact=True)
        else:
            foliage(d, x+91, 337, -1, compact=True)


def distant():
    # High, hazy light behind layers of silhouetted branches. The last
    # low band is dark enough to keep the feet of pale actors legible.
    layer = Image.new('L', (256, 768), 49)
    d = ImageDraw.Draw(layer)
    for y, shade in ((360, 56), (448, 57), (520, 58), (592, 59)):
        d.rectangle((0, y, 255, 743), shade)
    for x in range(-24, 288, 32):
        phase = x % 256
        d.ellipse((x-8, 519, x+32, 543-phase % 13), 57)
        d.ellipse((x-8, 586+phase % 7, x+32, 600+phase % 12), 58)
    for x, w, y in ((4, 11, 552), (26, 6, 528), (72, 10, 600), (103, 5, 584),
                    (170, 15, 560), (243, 9, 536), (-13, 9, 536),
                    (260, 11, 552), (282, 6, 528)):
        d.polygon(((x, 400), (x+w, 400), (x+w, y), (x+w+5, 689),
                   (x-7, 689), (x, y+26)), 58)
        for dy, sign in ((0, 1), (-40, -1)):
            xx, yy = x+w//2, y+dy
            d.polygon(((xx, yy+20), (xx+sign*10, yy+2),
                       (xx+sign*42, yy-26), (xx+sign*12, yy+6),
                       (xx, yy+32)), 58)
    for x in range(-32, 289, 64):
        d.ellipse((x-30, 642-(x % 256) % 11, x+75, 712), 58)
    # Repeat the neighbouring trees across the seam of this 256 px layer.
    for x, bottom, shade in ((-40, 704, 57), (48, 688, 57), (128, 712, 56),
                             (216, 704, 57), (304, 688, 57)):
        width = 8 if shade == 57 else 15
        d.polygon(((x, 380), (x+width, 380), (x+width, 544),
                   (x+width+4, bottom-26), (x+width+20, bottom+4), (x-17, bottom+4),
                   (x-3, bottom-36), (x-2, 568)), shade)
        for sign, y in ((1, 540), (-1, 596)):
            xx = x+width//2
            d.polygon(((xx, y), (xx+18*sign, y-18), (xx+52*sign, y-24),
                       (xx+22*sign, y-14), (xx, y+24)), shade)
            d.line((xx+28*sign, y-17, xx+36*sign, y-39), shade, 3)
            for dx, dy, rx, ry in ((-11, 0, 15, 9), (15, 1, 18, 11),
                                    (3, -6, 17, 10), (6, 6, 12, 7)):
                cx, cy = xx+12*sign+dx, y-35+dy
                d.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), shade)
    for x in range(-32, 289, 64):
        d.ellipse((x-16, 661-(x % 256) % 18, x+80, 728), 57)
    for x in range(-32, 289, 64):
        d.ellipse((x-20, 688+(x % 256) % 17, x+70, 729), 56)
    d.rectangle((0, 704, 255, 743), 56)
    for x, y, shade in ((8, 661, 57), (50, 666, 57), (146, 683, 56),
                        (174, 668, 57), (226, 661, 57), (-30, 661, 57)):
        for dx in (0, 6, 20, 34):
            d.ellipse((x+dx-7, y-dx % 11-2, x+dx+14, y+15), shade)
            d.line((x+dx-4, y-3, x+dx-8, y-11), shade, 2)
            d.point((x+dx-8, y-13), shade)
    # Wisps of reflected light on the two rear planes.
    for u, y in ((9, 632), (37, 608), (64, 637), (176, 598), (198, 606)):
        d.line((u, y, u+4, y-5), 59)
        d.point((u+2, y-4), 59)
        d.line((u+2, y+5, u+3, y+4), 59)
    # A dim roof of small leaves hangs behind the taller beeches.
    d.rectangle((0, 0, 255, 424), 49)
    for x in range(0, 257, 32):
        y = 444 + (x % 256)*3 % 17
        d.ellipse((x-24, 408, x+24, y-8), 49)
        d.ellipse((x-11, 422, x+14, y), 49)
        d.ellipse((x+5, 420, x+22, y-5), 49)
        spray(d, x+4, y-3, 1, 49)
    return layer


def bole(d, x, foot, w=48):
    """An old copper beech with deeply furrowed bark and small bracket fungi."""
    d.rectangle((x, 320, x+w-1, foot-1), 32)
    d.rectangle((x+2, 320, x+w-3, foot-1), 33)
    for u in range(x+4, x+w-5, 8):
        bright = u > x+w-20
        a, b, c = (34, 24, 25) if bright else (13, 33, 34)
        for v in range(288+16*((u//8) % 3), foot-40, 64):
            d.rectangle((u, v, u+5, min(foot-1, v+63)), a)
            d.polygon(((u, v), (u+3, v+16), (u+2, v+39), (u+5, v+51),
                       (u+5, v), (u, v)), b)
            d.line(((u+3, v+14), (u+3, v+37), (u+5, v+45)), c)
            d.line(((u+1, v+22), (u+1, v+29)), c)
            d.line(((u-1, v+46), (u+2, v+51), (u+2, v+58)), 32)
            d.line(((u+3, v+50), (u+4, v+53)), c)
    d.line((x+w-3, 320, x+w-3, foot-2), 25)
    if x % 96 == 0:
        knot(d, x+w-8, 528+16*((x//8) % 3), 1)
    if x % 96 == 24:
        knot(d, x+8, 609+8*((x//8) % 4), -1)
    for sign, u in ((-1, x), (1, x+w-1)):
        for dy, col in ((0, 32), (3, 33), (6, 34)):
            y = foot-1
            d.polygon(((u-sign*dy, y-38), (u+sign*(8-dy), y-14),
                       (u+sign*(32-dy*2), y), (u-sign*(12+dy), y)), col)
    for dx in (4, w//2-4, w-14):
        yy = foot-38
        d.polygon(((x+dx, yy-18), (x+dx+2, yy-8), (x+dx+8, foot),
                   (x+dx-1, foot), (x+dx, yy+8)), 13)
        d.line((x+dx+3, yy, x+dx+9, foot), 34, 2)
        d.line((x+dx+3, yy+4, x+dx+6, yy+21), 24)
    # Wide roots fade into the grass.
    d.line(((x+w-14, foot-33), (x+w-8, foot-14), (x+w+9, foot-5)), 25, 2)


def knot(d, x, y, sign):
    d.ellipse((x-4, y-9, x+4, y+9), 34)
    d.ellipse((x-3, y-7, x+3, y+5), 32)
    d.ellipse((x-2, y-5, x+2, y+2), 13)
    for dx, dy, w in ((6, 11, 11), (11, 5, 8), (5, 0, 6)):
        u = x+sign*dx
        d.ellipse((u-w//2, y+dy-2, u+w//2, y+dy+3), 32)
        d.ellipse((u-w//2, y+dy-2, u+w//2, y+dy+1), 25)
        d.line((u-w//2+2, y+dy-2, u+w//2-2, y+dy-2), 7)


def fern(d, x, y):
    """Fiddlehead fronds on each side of the crown."""
    for side in (-1, 1):
        for dx, dy, ink in ((16, 11, 51), (8, 18, 52), (20, 6, 50)):
            for step in range(1, 8):
                u = x+side*(step*dx//8)
                v = y-(step*(16-step)*dy//64)
                d.line((u, v+1, u+4*side, v+2), 49, 3)
                d.line((u, v, u+side*2, v-1), ink, 2)
                d.line((u, v, u+side*3, v+1), ink)
                d.point((u+2*side, v-2), 53)
    d.line((x, y-15, x, y-1), 53, 2)
    d.arc((x-2, y-19, x+4, y-12), 160, 440, 54, 2)


def foxglove(d, x, y):
    for u, size in ((x, 20), (x+8, 12)):
        d.line((u, y-1, u-2, y-size-2), 49, 2)
        d.line((u-1, y-1, u-3, y-size-2), 53)
        for t in range(0, size-4, 4):
            v = y-size+t
            side = 1 if t % 8 else -1
            q = u+side*2-2
            d.line((q, v-1, q+side*2, v), 27, 4)
            d.line((q, v-2, q+side*2, v-1), 28, 3)
            d.line((q, v-3, q+side*2, v-2), 6, 2)
            d.point((q+side*2, v-1), 8)
        d.line((u-2, y-2, u-6, y-7), 52, 3)
        d.line((u-2, y-3, u-6, y-8), 54)


def toadstools(d, x, y):
    for dx, h, w in ((-5, 14, 8), (6, 8, 5)):
        u, v = x+dx, y-h
        d.rectangle((u-2, v, u+2, y-1), 13)
        d.rectangle((u-1, v, u+1, y-2), 26)
        d.line((u-1, v, u-1, y-3), 8)
        d.ellipse((u-w, v-w+1, u+w, v+4), 13)
        d.ellipse((u-w+1, v-w+1, u+w-1, v+3), 7)
        d.pieslice((u-w+1, v-w+1, u+w-1, v+w-1), 180, 360, 20)
        d.pieslice((u-w+1, v-w+1, u+w-3, v+w-1), 180, 360, 21)
        d.line((u-w+2, v, u+w-2, v), 22)
        d.line((u-2, v-w+2, u+1, v-w+2), 8)
        for k in (-3, 0, 3):
            d.point((u+k, v-2), 9)
        d.point((u-3, v-3), 9)


def moss(d, l, r, y):
    # The brightest row is always the exact horizontal landing surface.
    d.rectangle((l, y, r-1, y+5), 49)
    for x in range(l, r, 8):
        d.line((x, y, x+7, y), 55)
        d.line((x, y+1, x+7, y+1), 54)
        d.line((x, y+2, x+6, y+2), 53)
        d.line((x+1, y+3, x+5, y+3), 52)
        d.line((x+3, y+4, x+4, y+4), 51)
        if x % 24:
            d.line((x+1, y, x+3, y), 54)
            d.line((x+5, y+4, x+5, y+7), 51)
            d.point((x+1, y+2), 54)
        else:
            d.line((x+1, y+3, x+1, y+6), 53)
            d.point((x+1, y+7), 52)


def bough(d, l, r, y):
    d.rectangle((l, y, r-1, y+11), 32)
    d.rectangle((l+2, y+4, r-3, y+10), 34)
    for x in range(l+8, r-8, 8):
        d.line((x, y+8, x+7, y+8), 24)
        if x % 16 == 0:
            d.line((x+2, y+9, x+5, y+9), 25)
            d.line((x+5, y+7, x+7, y+7), 13)
            d.line((x+3, y+10, x+6, y+10), 33)
        else:
            d.point((x+2, y+8), 26)
            d.line((x+3, y+9, x+5, y+9), 33)
    for u, step in ((l, 1), (r-1, -1)):
        d.ellipse((min(u, u+7*step), y+3, max(u, u+7*step), y+11), 32)
        d.ellipse((min(u, u+7*step)+1, y+4, max(u, u+7*step)-1, y+10), 25)
        d.line((u+3*step, y+7, u+4*step, y+8), 13)
        d.line((u+2*step, y+7, u+2*step, y+9), 7)
    moss(d, l, r, y)


def vine(d, x, top, bottom):
    """Braided stems, rounded leaves, bare central grip."""
    for v in range(top, bottom, 8):
        for offset, s in ((0, 1), (4, -1)):
            u = x+12-2*s
            y = v+offset
            d.line((u, y, u+s*4, y+4), 48, 7)
            d.line((u, y, u+s*4, y+4), 52, 4)
            d.line((u, y, u+s*4, y+4), 54, 2)
            d.point((u, y), 8)
        s = 1 if v % 16 else -1
        for offset, ink in ((0, 49), (1, 52)):
            leaf = [(9, 0), (10, 4), (6, 7), (0, 7), (1, 3), (4, 1)]
            d.polygon([(x+12+s*(u-offset), v+h) for u, h in leaf], ink)
        d.line((x+12+s*2, v+5, x+12+s*7, v+2), 54)
        d.point((x+12+s*6, v+2), 55)


def pillar(d, l, r, top, bottom):
    """The same paired paw markers as the roofs, cut into the timber."""
    d.rectangle((l, top, r-1, bottom-1), 32)
    for x in range(l+3, r-3, 6):
        d.rectangle((x, top, x+3, bottom-2), 34)
        for v in range(top+4, bottom-16, 16):
            d.line((x+1, v, x+1, v+9), 25)
            d.line((x+2, v+7, x+2, v+11), 25)
            d.point((x+1, v+2), 26)
    for x in (l+1, r-2):
        d.line((x, top, x, bottom-2), 25)
        for v in range(top+2, bottom-14, 16):
            d.line((x, v, x, v+10), 7)
    u = (l+r)//2
    for v in range(top+24, bottom-8, 64):
        d.ellipse((u-9, v-9, u+8, v+8), 32)
        d.ellipse((u-8, v-8, u+7, v+7), 26)
        d.ellipse((u-7, v-7, u+6, v+6), 13)
        d.ellipse((u-3, v, u+2, v+3), 23)
        for dx, dy in ((-5, -2), (-3, -4), (1, -4), (3, -2)):
            d.rectangle((u+dx, v+dy, u+dx+1, v+dy+1), 8)
    moss(d, l, r, top)


def path(d):
    d.rectangle((0, 744, WIDTH-1, 767), 33)
    for x in range(0, WIDTH, 48):
        for u, y, w, h in ((0, 749, 18, 9), (18, 750, 14, 5),
                           (32, 747, 16, 11), (10, 759, 20, 8), (30, 759, 18, 7)):
            l, r = x+u, x+u+w-1
            d.polygon(((l, y+1), (l+w//3, y), (r-3, y), (r, y+h-4),
                       (r-3, y+h), (l+3, y+h), (l, y+h//2)), 13)
            d.line((l+1, y+2, r-5, y+1), 34)
            d.line((l+3, y+2, l+5, y+2), 24)
            d.line((l+5, y+3, r-5, y+4), 33)
    moss(d, 0, WIDTH, 744)


def water(d, l, r):
    d.rectangle((l, 744, r-1, 767), 16)
    d.rectangle((l, 744, r-1, 751), 15)
    for x in range(l, r, 8):
        d.line((x, 744, x+7, 744), 14)
        if x % 32 == 0:
            d.line((x+1, 744, x+6, 744), 9)
            d.line((x, 748, x+4, 748), 14)
            d.line((x+4, 752, x+7, 752), 15)
        else:
            d.line((x+3, 756, x+7, 756), 15)
            d.point((x+5, 749), 14)
        if x % 24 == 0:
            d.line((x+2, 750, x+6, 750), 45)
            d.line((x+1, 760, x+7, 760), 17)
    for e, s in ((l, 1), (r-1, -1)):
        d.line((e, 744, e, 767), 13)
        d.line((e+s, 745, e+s, 752), 14)
        d.line((e+2*s, 745, e+4*s, 745), 9)


def nest(d, x, y):
    d.ellipse((x-28, y-14, x+27, y-1), 13)
    d.ellipse((x-26, y-13, x+25, y-3), 17)
    d.ellipse((x-24, y-12, x+23, y-6), 18)
    d.line((x-15, y-11, x+10, y-11), 19)
    for delta in (-1, 1):
        d.ellipse((x+23*delta-5, y-16, x+23*delta+5, y-6), 13)
        d.ellipse((x+23*delta-4, y-15, x+23*delta+4, y-7), 25)
    for u in range(x-24, x+24, 6):
        for k in (0, 3):
            d.line((u, y-8+k, u+4, y-6+k), 25, 2)
            d.line((u+1, y-9+k, u+4, y-8+k), 7)
            d.point((u+5, y-7+k), 34)
    d.ellipse((x-6, y-14, x+5, y-3), 13)
    d.ellipse((x-4, y-12, x+3, y-5), 8)
    d.ellipse((x-2, y-13, x+4, y-7), 13)


def arch(d, x):
    # Beyond the roots a narrow vaulted opening looks into a warm yard.
    d.rectangle((x-30, 701, x+30, 743), 32)
    d.ellipse((x-31, 671, x+31, 729), 32)
    for n, col in enumerate((33, 24, 34, 25, 32, 2, 30, 4, 5, 6, 7, 8)):
        d.ellipse((x-30+n, 672+n*2, x+30-n, 731), col)
        d.rectangle((x-30+n, 703, x+30-n, 743), col)
    for side in (-1, 1):
        u = x+5*side
        d.polygon(((u, 718), (u+7*side, 709), (u+22*side, 710),
                   (u+22*side, 740), (u, 740)), 30)
        for dy in (718, 727):
            for dx in (9, 14):
                a = x+dx*side
                d.rectangle((a, dy, a+1, dy+3), 8)
    # Chimneys, stepped eaves and birds framed by the opening.
    for u, h in ((-16, 704), (12, 706)):
        d.rectangle((x+u, h, x+u+2, 712), 30)
        d.line((x+u-1, h, x+u+3, h), 30)
    for u, y in ((-5, 697), (2, 703)):
        d.line(((x+u-3, y), (x+u, y+1), (x+u+3, y-1)), 4)
    d.rectangle((x-5, 730, x+5, 733), 6)
    for i in range(7):
        d.line((x-7+i, 730-i, x+7, 730-i), 5 if i < 5 else 6)
    for y in range(734, 744):
        d.line((x-y+736-4, y, x+y-736+4, y), 26 if y % 3 else 7)
    fern(d, x-31, 741)
    fern(d, x+31, 741)


def lower_crowns(art):
    """Paint the seven chestnut branches directly on their own trunks."""
    d = ImageDraw.Draw(art)
    for (x, y, _), side in zip(AUTO[1], (1, -1, 1, -1, 1, -1, -1), strict=True):
        # The burr occupies x..x+15, y-16..y-1. Retain the stem when it drops.
        u, v = x+8, y-26
        d.line((u+side*18, v+13, u+side*7, v+4, u, v+3), 48, 4)
        d.line((u+side*17, v+11, u+side*7, v+3, u, v+2), 49, 2)
        foliage(d, u, v, side, compact=True)
        d.line((u-side*3, v+6, u, y-11), 49, 2)
        d.line((u-side*3, v+6, u-1, y-12), 51)
        spray(d, u-side*4, v+11, -side, 50)


def draw(layout):
    """Build the whole playfield using the authoritative collision intervals."""
    art = Image.new('L', (WIDTH, 768), 0)
    sky = distant()
    for x in range(0, WIDTH, sky.width):
        art.paste(sky, (x, 0))
    d = ImageDraw.Draw(art)
    trunks = ((136, 48), (264, 48), (408, 72), (592, 56), (840, 56),
              (1088, 56), (1288, 56), (1456, 32), (1584, 56), (1752, 48),
              (1880, 32), (1984, 64), (2128, 48), (2240, 56), (2360, 48),
              (2576, 48), (2672, 56), (2800, 56), (2904, 48), (3008, 64),
              (3136, 56), (3336, 56), (3504, 32), (3616, 48), (3728, 40),
              (3824, 56), (3936, 48))
    for x, width in trunks:
        bole(d, x, 744, width)
    # Rooted stumps provide short steps at the pools.
    for x, h in ((672, 696), (944, 648), (1168, 640)):
        d.rectangle((x, h, x+15, 743), 32)
        d.rectangle((x+2, h, x+13, 743), 33)
        for u in range(x+5, x+13, 4):
            d.line((u, h+6, u-2, 743), 34, 2)
            d.line((u, h+19, u, h+26), 24)
    # From below the left wall is a cut limb hanging from a taller oak.
    d.polygon(((608, 416), (632, 400), (720, 440), (735, 480), (712, 480),
               (700, 458), (620, 438)), 32)
    d.polygon(((626, 406), (716, 444), (732, 480), (715, 480), (703, 453), (610, 424)), 34)
    treetops(d)
    for x, y in ((136, 520), (400, 448), (608, 432), (712, 448), (840, 448),
                 (1088, 448), (1304, 432), (1592, 448), (1736, 432), (1992, 448),
                 (2128, 448), (2240, 432), (2360, 448), (2576, 432), (2672, 448),
                 (2800, 448), (2904, 432), (3008, 552), (3136, 448),
                 (3352, 432), (3504, 432), (3616, 448), (3728, 448), (3824, 432),
                 (3936, 448)):
        foliage(d, x+20, y, 1 if x % 3 else -1)
        for i in range(4):
            u, v = (x & ~7)+3, (y & ~7)+8+i*5
            d.line((u, v, u, v+5), 49)
            side = 1 if i % 2 else -1
            d.polygon(((u, v), (u+side*2, v-1), (u+side*4, v+1),
                       (u+side*5, v+4), (u+side*2, v+3)), 51)
            d.line((u+side*2, v, u+side*4, v+2), 52)
    for x in (104, 456, 824, 1128, 1904, 2592, 2944, 3176, 3576, 3696):
        fern(d, x, 744)
    for x in (88, 472, 1584, 1936, 2096, 2504, 2960, 3184, 3560, 3704):
        toadstools(d, x, 744)
    for x in (32, 224, 640, 1152, 2560, 2928, 3200, 3600, 3952):
        foxglove(d, x, 744)
    for x, y in ((88, 616), (360, 696), (904, 704), (1280, 696),
                 (1816, 616), (2072, 584), (2480, 560), (2848, 576),
                 (3096, 632), (3328, 696), (3656, 576), (3864, 536)):
        for u, v in ((x, y), (x+24, y-32)):
            d.line((u-1, v, u+3, v), 53)
            d.line((u+1, v-2, u+1, v+2), 53)
            d.rectangle((u, v-1, u+1, v), 8)
            d.point((u, v), 9)
    for x, top, bottom in layout['vines']:
        vine(d, x, top, bottom)
    path(d)
    for left, right in layout['water']:
        water(d, left, right)
    roots = [(x, x+w) for x, w in trunks]+[(672, 688), (944, 960), (1168, 1184), (784, 808)]
    for left, right, y in layout['platforms']:
        # Dark fork under each mossy branch. Its junction lies within
        # the trunk so there is no suggestion of a second platform.
        a, b = max(roots, key=lambda span: min(span[1], right)-max(span[0], left))
        assert min(b, right) >= max(a, left), (left, right, y)
        for u, step in ((a+5, -1), (b-5, 1)):
            reach = min(40, (right-u if step == 1 else u-left)-4)
            if reach < 16:
                continue
            d.polygon(((u-step*2, y+41), (u+step*8, y+24), (u+step*reach, y+10),
                       (u, y+9)), 32)
            d.polygon(((u, y+32), (u+step*6, y+22), (u+step*(reach-8), y+10),
                       (u, y+9)), 34)
            d.line((u, y+26, u+step*7, y+14), 24)
        bough(d, left, right, y)
    for left, right, top, bottom in layout['walls']:
        pillar(d, left, right, top, bottom)
    nest(d, WIDTH//2, 744)
    arch(d, WIDTH-36)
    lower_crowns(art)
    return art
