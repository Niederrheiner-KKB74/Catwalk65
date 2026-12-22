"""Two parts of Ami's trip, built from repeatable full-colour character cells.

Rear courtyards in the blue hour and a garden on the edge of town.
The layout supplies every walking line, ladder and pool in world pixels.
"""
from PIL import Image
from facades import Painter
from flap import portraits
from trail_layout import WIDTH

# Moss, foliage and lime. Indices 48..53 are shared between the two areas.
_LEAVES = [(24, 50, 57), (29, 76, 69), (37, 114, 76),
           (74, 152, 74), (140, 191, 74), (210, 222, 113)]
RGB_YARD = _LEAVES + [(49, 42, 67), (69, 54, 74), (88, 63, 84),
                      (113, 74, 89), (96, 83, 106), (140, 107, 124)]
RGB_GARDEN = _LEAVES + [(113, 198, 208), (153, 222, 209), (208, 235, 182),
                        (255, 236, 166), (86, 164, 131), (104, 189, 141)]
GROUND = 744


def spray(d, x, y, bright=True):
    """16 by 16 pairs of scalloped leaves on the shade side of the plant."""
    b = d.box
    dark, body, tip = (49, 51, 52) if bright else (48, 50, 51)
    for dx, dy, side in ((7, 0, 1), (6, 3, -1), (9, 6, 1), (5, 9, -1)):
        u, v = x+dx, y+dy
        for i, size in enumerate((2, 4, 5, 4, 3, 1)):
            a = u+side*i
            b(a, v+4-i//2, 1, size, dark)
            b(a, v+3-i//2, 1, size-1 if size > 1 else 1, body)
            if i >= 2:
                b(a, v+3-i//2, 1, 1, tip)
            if i == 2:
                b(a, v+4, 1, 1, dark)
    b(x+6, y+10, 1, 4, dark)


def rose(d, x, y, shade=20, petal=21, edge=36):
    b = d.box
    for dy, (offset, width) in enumerate(((1, 2), (0, 6), (0, 7), (0, 7),
                                           (0, 7), (1, 5), (2, 3))):
        b(x+offset, y+dy, width, 1, shade)
    b(x+1, y+1, 4, 2, petal)
    b(x+1, y+2, 6, 2, petal)
    b(x+2, y+4, 3, 2, petal)
    b(x+1, y+1, 2, 1, edge)
    b(x+1, y+2, 1, 1, 9)
    b(x+5, y+2, 2, 1, edge)
    b(x+3, y+3, 2, 1, shade)
    b(x+3, y+4, 1, 1, 23)


def foliage(d, x, y, width, height, bloom=False):
    """Clipped hedge. The 32px period lets the map reuse the same vivid tips."""
    b = d.box
    b(x, y+5, width, height-5, 48)
    b(x, y+4, width, height//2, 49)
    for u in range(x, x+width, 16):
        for v in range(y+16, y+height-15, 16):
            if (v+u) % 32 == 0:
                spray(d, u, v, False)
        b(u, y+2, 16, 8, 50)
        b(u+3, y, 9, 5, 51)
        b(u+4, y, 5, 1, 53)
        spray(d, u, y, True)
        if bloom and u % 32 == 0:
            rose(d, u, y+5)
            rose(d, u+10, y+11, 28, 5, 10)


def bed(d):
    """A low wicker bed, its cushion visible around Ami's sleeping pose."""
    b = d.box
    d.ellipse((997, 731, 1050, 743), 1)
    b(1006, 731, 36, 11, 1)
    b(1004, 732, 40, 4, 17)
    b(1006, 732, 36, 2, 18)
    b(1009, 733, 30, 1, 19)
    b(1002, 738, 44, 5, 13)
    b(1003, 737, 42, 1, 7)
    for u in range(1000, 1047, 4):
        b(u, 738, 3, 2, 26)
        b(u+1, 740, 3, 2, 25)
        b(u+2, 740, 1, 1, 7)
    for x in (995, 1044):
        d.ellipse((x, 733, x+8, 742), 1)
        d.ellipse((x+1, 734, x+7, 740), 25)
        b(x+2, 735, 4, 1, 7)
        b(x+3, 737, 3, 1, 26)
        b(x+2, 738, 2, 1, 7)
    for v, (u, w) in enumerate(((3, 4), (2, 2), (1, 3), (0, 4), (0, 5),
                                 (0, 6), (1, 8), (2, 6), (3, 4))):
        b(993+u, 720+v, w, 1, 23)
        b(993+u, 720+v, 1, 1, 9)


def ground(d, pools, garden):
    b = d.box
    b(0, GROUND, WIDTH, 24, 1)
    for u in range(0, WIDTH, 32):
        for off, shift in ((1, 0), (9, 16), (17, 0)):
            x, y = u-shift, GROUND+off
            b(x, y, 31, 7, 12 if garden else 54)
            b(x, y, 29, 5, 35 if garden else 56)
            b(x+1, y, 27, 1, 38 if garden else 58)
            b(x+5, y+3, 6, 1, 12 if garden else 54)
            b(x+12, y+4, 2, 1, 12 if garden else 54)
        if garden:
            b(u, GROUND, 32, 6, 49)
            b(u+6, GROUND+6, 21, 2, 49)
            b(u, GROUND, 32, 4, 51)
            b(u, GROUND, 32, 1, 53)
            for off, size in ((3, 3), (7, 2), (10, 5), (14, 7), (19, 3), (27, 4)):
                b(u+off, GROUND+1, 2, size, 50)
                b(u+off, GROUND+1, 1, size//2+1, 52)
        else:
            b(u, GROUND, 31, 1, 10)
            b(u, GROUND+1, 31, 1, 11)
    for left, right in pools:
        b(left, GROUND, right-left, 24, 16)
        b(left, GROUND, right-left, 13, 15)
        b(left, GROUND, right-left, 2, 14)
        for u in range(left, right-15, 16):
            b(u+4, 744, 7, 1, 45)
            b(u+2, 746, 2, 1, 9)
            b(u+8, 750, 5, 1, 14)
            b(u, 755, 6, 3, 16)
            b(u+4, 758, 10, 1, 15)
            b(u+5, 765, 6, 1, 17)
        if garden:
            for x in range(left+16, right-24, 48):
                d.ellipse((x, 753, x+20, 757), 50)
                b(x+2, 754, 10, 1, 52)
                rose(d, x+8, 749, 28, 5, 10)



def brick(d, x, y, w, h, cool=False):
    """Running bond with a few chipped corners. Keep it darker than the route."""
    b = d.box
    shade, face, edge = (54, 55, 58) if cool else (55, 56, 57)
    b(x, y, w, h, shade)
    for v in range(y, y+h, 8):
        for u in range(x-8*(v//8 & 1), x+w, 16):
            l, r = max(u, x), min(u+15, x+w)
            b(l, v, r-l, 7, face)
            if r-l >= 10 and (u//16+v//8) % 4 == 0:
                b(l+2, v, 6, 1, edge)
                b(l+11, v+5, 2, 1, shade)
                b(l+13, v+6, 2, 1, shade)


def casement(d, x, y, lit):
    """Recessed industrial casement with a segmental brick arch."""
    b = d.box
    d.ellipse((x+3, y, x+44, y+23), 13)
    for u in range(5, 44, 4):
        v = (u-24)**2//48
        b(x+u, y+v, 3, 5, 59)
        b(x+u, y+v+1, 3, 4, 57)
    b(x+3, y+12, 42, 48, 1)
    d.ellipse((x+6, y+6, x+41, y+22), 1)
    d.ellipse((x+8, y+8, x+39, y+20), 26 if lit else 17)
    for dx in (-13, -7, 0, 7, 13):
        d.line((x+24, y+17, x+24+dx, y+7+abs(dx)//4), 13)
    b(x+6, y+16, 36, 44, 13)
    for u in (x+8, x+19, x+30):
        for j in range(3):
            v = y+18+13*j
            col = ((7, 26, 25) if lit else (17, 16, 2))[j]
            b(u, v, 10, 11, col)
            b(u, v, 1, 11, 24 if lit else 54)
            b(u+1, v, 9, 1, 8 if lit else 17)
            if j == 0:
                d.line((u+2, v+7, u+7, v+2), 8 if lit else 18)
            if j == 2:
                b(u+1, v+9, 9, 2, 24 if lit else 1)
    b(x, y+58, 48, 6, 1)
    b(x+1, y+58, 46, 1, 11)
    b(x+1, y+59, 46, 2, 58)
    if lit:
        # A small plant behind the last pane.
        b(x+32, y+49, 5, 4, 13)
        b(x+31, y+48, 7, 1, 1)
        b(x+34, y+42, 1, 6, 48)
        b(x+32, y+44, 3, 2, 49)
        b(x+35, y+41, 2, 2, 50)


def tenement(d, x, right, floors, cool):
    b = d.box
    y, width = GROUND-88*floors, right-x
    brick(d, x, y, width, GROUND-y, cool)
    # Rainwater pipe and brackets.
    for u in (x, right-8):
        b(u, y, 8, GROUND-y, 1)
        b(u+1, y, 5, GROUND-y, 16)
        b(u+2, y, 1, GROUND-y, 17)
        for v in range(y+16, GROUND, 40):
            b(u, v, 8, 4, 1)
            b(u, v, 6, 2, 58)
            b(u+1, v, 2, 1, 11)
    for floor in range(floors):
        v = y+88*floor
        b(x+8, v, width-16, 4, 54)
        b(x+8, v, width-16, 1, 58)
        for u in range(x+16, right-55, 64):
            casement(d, u, v+8, (floor+u//64) % 3 == 1)
    # Tiled eaves and chimney pots.
    b(x, y-24, width, 24, 1)
    for v in range(y-24, y-4, 5):
        b(x+2, v, width-4, 4, 2)
        for u in range(x+3, right-6, 8):
            b(u, v, 5, 1, 3)
            b(u+5, v+1, 1, 3, 30)
    b(x, y-25, width, 2, 58)
    for u in (x+24, x+40):
        b(u, y-47, 12, 23, 13)
        b(u+2, y-46, 8, 20, 57)
        b(u-1, y-47, 14, 4, 1)
        b(u-1, y-47, 14, 1, 11)
        b(u+3, y-41, 1, 14, 59)


def wash(d, x, y):
    """A fixed clothesline in the recess between two tenements."""
    b = d.box
    for i in range(144):
        v = y+i*(143-i)//512
        b(x+i, v, 1, 2, 1)
        b(x+i, v, 1, 1, 10)
    for dx, body, shade in ((12, 10, 11), (46, 29, 20), (84, 18, 17), (119, 8, 26)):
        u, v = x+dx, y+(dx+7)*(136-dx)//512
        b(u, v-2, 15, 26, shade)
        b(u+1, v, 13, 23, body)
        if dx == 84:  # Blue jeans
            b(u+6, v+8, 3, 16, 0)
            b(u+1, v+22, 5, 1, 19)
            b(u+9, v+22, 5, 1, 19)
            b(u+10, v+4, 3, 4, 17)
            b(u, v+2, 15, 2, 16)
            b(u+2, v+4, 1, 17, 19)
        elif dx == 46:
            b(u-5, v+2, 25, 9, shade)
            b(u-4, v+3, 23, 6, body)
            b(u+2, v+3, 1, 6, 20)
            b(u+12, v+3, 1, 6, 20)
            for j, wid in enumerate((2, 4, 7, 5, 3, 1)):
                b(u+7-wid//2, v+6+j, wid, 1, 9)
            b(u+5, v+5, 2, 2, 9)
            b(u+8, v+5, 2, 2, 9)
            b(u+3, v+17, 9, 1, 7)
        else:
            for j in (2, 18, 20):
                b(u+1, v+j, 13, 1, shade)
            b(u+2, v+4, 1, 12, 9)
        for j in (1, 12):
            b(u+j, v-4, 2, 6, 24)
            b(u+j, v-3, 1, 4, 7)


def lamp(d, x, y):
    b = d.box
    b(x-2, y-5, 5, 25, 1)
    b(x-1, y-5, 2, 4, 23)
    for i in range(5):
        b(x-i-3, y-2+i, 7+2*i, 1, 13)
        b(x-i-2, y-2+i, 2, 1, 25)
    b(x-6, y+3, 13, 14, 1)
    b(x-5, y+3, 11, 12, 26)
    b(x-4, y+4, 9, 10, 8)
    b(x-3, y+5, 4, 6, 9)
    b(x+1, y+3, 1, 11, 26)
    b(x-7, y+14, 15, 2, 24)
    b(x-3, y+17, 7, 1, 25)
    b(x, y+18, 1, 1, 23)


def back_door(d, x):
    b = d.box
    # Short skylight, frosted glass, diagonal brace and a brass handle.
    b(x, 650, 48, 94, 1)
    b(x+2, 653, 44, 91, 24)
    b(x+4, 654, 40, 90, 16)
    for u in range(x+6, x+42, 6):
        b(u, 658, 5, 86, 17)
        b(u, 661, 1, 77, 18)
    b(x+5, 659, 38, 29, 1)
    for u in range(x+7, x+39, 9):
        b(u, 661, 7, 24, 26)
        b(u, 662, 7, 17, 7)
        b(u+1, 662, 5, 9, 8)
        b(u+3, 667, 1, 10, 9)
        b(u+1, 672, 5, 1, 9)
    b(x+7, 681, 34, 1, 24)
    for u in (x+5, x+32):
        for v in (658, 694, 730):
            b(u, v, 11, 3, 1)
            b(u+2, v+1, 2, 1, 11)
    b(x+7, 700, 6, 10, 13)
    b(x+8, 702, 9, 3, 23)
    b(x+8, 702, 7, 1, 9)
    b(x+10, 706, 1, 3, 26)
    b(x-4, 740, 56, 4, 12)
    b(x-4, 740, 56, 1, 11)


def bike(d, x):
    # A step-through frame under the overhanging stairs.
    b = d.box
    for u in (x, x+31):
        d.ellipse((u, 721, u+22, 743), 1)
        d.ellipse((u+2, 723, u+20, 741), 11)
        d.ellipse((u+3, 724, u+19, 740), 54)
        for dx, dy in ((0, 7), (5, 5), (7, 0), (5, -5)):
            d.line((u+11-dx, 732-dy, u+11+dx, 732+dy), 58)
    d.line(((x+11, 732), (x+18, 719), (x+37, 720), (x+24, 732),
            (x+11, 732)), 20, 2)
    d.line(((x+11, 732), (x+18, 719), (x+37, 720), (x+24, 732),
            (x+11, 732)), 6)
    d.line((x+15, 714, x+24, 732), 21, 2)
    d.line((x+35, 709, x+42, 732), 29, 2)
    b(x+9, 712, 11, 3, 1)
    b(x+10, 712, 8, 1, 11)
    b(x+30, 709, 10, 2, 10)
    b(x+29, 708, 5, 2, 1)
    d.ellipse((x+21, 729, x+27, 735), 1)
    b(x+23, 731, 2, 2, 26)
    b(x+25, 735, 5, 1, 11)


def backyard(d):
    b = d.box
    for u, r, h, cool in ((0, 144, 3, False), (272, 488, 4, True),
                           (616, 736, 4, False), (784, 936, 2, True),
                           (1064, 1344, 3, False), (1472, 1688, 4, True),
                           (1816, 2048, 3, False), (2184, 2376, 3, True),
                           (2504, 2696, 4, False), (2824, 3024, 3, True),
                           (3152, 3392, 3, False), (3520, 3720, 2, True),
                           (3848, WIDTH, 3, False)):
        tenement(d, u, r, h, cool)
    for x, y in ((136, 576), (480, 536), (928, 600), (1336, 568), (1680, 520),
                 (2040, 568), (2368, 496), (2688, 568), (3016, 536),
                 (3384, 568), (3712, 600)):
        wash(d, x, y)
    for x in (136, 480, 928, 1336, 1680, 2040, 2368, 2688, 3016, 3384, 3712):
        brick(d, x, 672, 144, 72)
        b(x, 672, 144, 6, 54)
        b(x, 672, 144, 1, 58)
        for u in range(x, x+144, 16):
            b(u, 673, 15, 2, 56)
        for u in (x+8, x+104):
            for v in range(672, 716, 12):
                spray(d, u, v, False)
            spray(d, u+8, 696, True)
            spray(d, u+8, 684, True)
            rose(d, u+8, 688)
    for x in (72, 472, 688, 1136, 1264, 1592, 1888, 2240, 2560, 2912, 3224, 3608, 3912):
        lamp(d, x, 664)
    for x in (800, 1272, 1600, 1896, 2280, 2616, 2872, 3296, 3640, 3904):
        back_door(d, x)
    for x in (274, 617, 1064, 2184, 2512, 3152, 3856):
        for v in (496, 608):
            b(x+6, v-16, 2, 68, 1)
            for i in (0, 11, 21, 33):
                spray(d, x, v+i)
            rose(d, x+4, v+12)
            rose(d, x+6, v+32, 24, 23, 9)
    for x in (16, 1576, 1912, 2592, 3168, 3576):
        # Courtyard rubbish bins, arched lid and rolled lip.
        for u, color in ((x, 17), (x+32, 49)):
            b(u, 704, 26, 38, 1)
            b(u+2, 706, 22, 33, color)
            for dx in range(4, 23, 5):
                b(u+dx, 710, 2, 26, 16)
                b(u+dx, 710, 1, 26, 18)
            b(u-2, 703, 30, 4, 1)
            b(u, 701, 26, 3, 16)
            b(u+7, 698, 12, 4, 16)
            b(u+8, 698, 10, 1, 11)
            b(u-1, 703, 28, 1, 18)
            b(u+5, 713, 14, 10, 16)
            b(u+6, 714, 12, 8, 10)
            b(u+7, 715, 10, 2, 20)
            b(u+8, 718, 8, 1, 59)
            b(u+8, 720, 5, 1, 59)
            for dx in (2, 19):
                b(u+dx, 739, 4, 5, 1)
                b(u+dx+1, 741, 2, 1, 11)
    for x in (848, 1832, 2904):
        bike(d, x)
    # A small iron gate at the first gap, low enough to clear the laundry.
    for u in range(193, 241, 6):
        b(u, 653, 2, 91, 1)
        b(u, 658, 1, 84, 16)
        b(u-1, 654, 4, 3, 1)
        b(u, 653, 1, 3, 26)
    for v in (662, 668, 724):
        b(191, v, 50, 3, 1)
        b(191, v, 50, 1, 58)
    # A rain spout at the edge of each flooded crossing.
    for x in (392, 1744, 2392, 2752):
        b(x-8, 720, 64, 24, 13)
        b(x-7, 720, 62, 1, 11)
        for u in range(x-5, x+54, 6):
            b(u, 723, 3, 21, 2)
            b(u, 723, 1, 21, 58)
        b(x-4, 729, 56, 2, 58)



def tree(d, x, bottom):
    """Clipped topiary, built in 32px clusters to reuse the leaf shapes."""
    b = d.box
    b(x-5, bottom-96, 10, GROUND-bottom+96, 48)
    b(x-3, bottom-96, 3, GROUND-bottom+96, 49)
    b(x-1, bottom-96, 1, GROUND-bottom+96, 51)
    for sign in (-1, 1):
        d.line((x, bottom-53, x+sign*24, bottom-83), 48, 5)
        d.line((x-1, bottom-53, x+sign*24-1, bottom-83), 50, 2)
    for dx, dy in ((0, -104), (-24, -120), (24, -120), (0, -144), (0, -120)):
        u, v = x+dx-24, bottom+dy
        for pad, offset, c in ((0, 0, 48), (1, 0, 49), (3, -1, 50), (6, -4, 51)):
            d.ellipse((u+pad, v+pad+offset, u+47-pad, v+47-pad+offset), c)
        for i, j in ((4, 16), (12, 8), (23, 16), (16, 24), (25, 5)):
            spray(d, u+i, v+j, j < 20)
        if dx or dy == -120:
            rose(d, u+11, v+21, 28, 29, 8)
            rose(d, u+27, v+8, 24, 23, 9)
        for i, j in ((5, 14), (16, 5), (24, 7), (33, 17), (10, 28)):
            b(u+i, v+j, 4, 2, 52)
            b(u+i+2, v+j+2, 3, 2, 52)
            b(u+i+2, v+j, 2, 1, 53)


def glasshouse(d, x, y):
    """Glazed ridge and rows of small mint panes on a Victorian conservatory."""
    b = d.box
    for u in range(x, x+192, 16):
        for v in range(y, GROUND, 32):
            b(u, v, 16, 32, 48)
            b(u+2, v+2, 13, 29, 58 if v < y+64 else 50)
            b(u+2, v+2, 1, 29, 18)
            b(u, v, 1, 32, 19)
            b(u, v, 15, 1, 19)
            if v < y+64:
                for a in (5, 9):
                    d.line((u+a, v+10, u+a+4, v+4), 19)
    for u in range(x+4, x+180, 32):
        v = y+57
        b(u, v, 10, 6, 24)
        b(u+1, v, 7, 5, 25)
        b(u, v-1, 10, 2, 26)
        b(u+4, v-11, 1, 10, 48)
        b(u+2, v-7, 4, 2, 49)
        b(u+1, v-8, 2, 1, 49)
        b(u+5, v-6, 3, 2, 49)
        rose(d, u+1, v-15, 24, 26, 7)
    for v in range(y-64, y):
        dx = (y-v)*3//2
        b(x+dx, v, 192-2*dx+1, 1, 18)
        b(x+dx, v, 4, 1, 48)
        if y-v in (8, 16, 32, 48):
            b(x+dx, v, 192-2*dx+1, 1, 49)
        b(x+189-dx, v, 4, 1, 48)
    for i in range(-4, 5):
        d.line((x+96, y-64, x+96+i*24, y), 49, 3)
        d.line((x+95, y-64, x+95+i*24, y), 52)
    b(x-4, y-3, 200, 8, 48)
    b(x-3, y-2, 198, 1, 19)
    b(x+95, y-84, 3, 21, 48)
    d.ellipse((x+92, y-85, x+100, y-77), 25)
    b(x+93, y-83, 6, 4, 23)
    b(x+94, y-82, 2, 1, 9)


def garden_path(d):
    b = d.box
    # Sunlit sky with long pale wisps. Calm colours behind the climbing route.
    for y, ink in ((0, 54), (480, 55), (552, 56), (608, 57)):
        b(0, y, WIDTH, 768-y, ink)
    for x in range(32, WIDTH, 256):
        for y in (392, 504, 576):
            u = x+(y//8 % 3)*32
            b(u, y+5, 78, 2, 40)
            b(u+9, y+3, 48, 3, 9)
            b(u+24, y, 18, 5, 9)
            b(u+16, y+1, 11, 3, 9)
            b(u+85, y+6, 11, 1, 9)
    # A pale morning sun between the clouds and a flight over the ridge.
    d.ellipse((690, 474, 733, 517), 57)
    d.ellipse((693, 477, 730, 514), 9)
    b(674, 504, 71, 3, 57)
    b(694, 511, 51, 2, 57)
    for u, v in ((641, 481), (657, 471), (676, 469), (1108, 488), (1124, 478)):
        d.line(((u-6, v), (u-2, v+1), (u, v+4),
                (u+2, v+1), (u+6, v)), 17)
    # Distant ridge of pale trees beyond the fences.
    b(0, 672, WIDTH, 72, 58)
    for shade, angle in ((59, 0), (58, 24)):
        for x in range(-16, WIDTH, 32):
            y = 616+angle+(0, 8, -8, -16, 8, -8, 8, 16)[x//32 % 8]
            d.ellipse((x-8, y, x+39, y+47), shade)
            b(x-8, y+24, 48, 62, shade)
            d.ellipse((x-11, y+5, x+12, y+28), shade)
            d.ellipse((x+10, y-3, x+26, y+14), shade)
            if shade == 58:
                # Slivers of sunlight behind the shrubs.
                for u, v in ((2, 14), (9, 8), (12, 14), (21, 12)):
                    b(x+u, y+v, 3, 2, 59)
                    b(x+u+2, y+v+2, 2, 1, 59)
    for x in (216, 1160, 1440, 2080, 2576, 3208, 3488):
        glasshouse(d, x, 600)
    for x in (48, 496, 728, 928, 1320, 1760, 1880, 2200, 2728, 3040, 3368, 3752, 3872):
        tree(d, x, 720 if x % 32 else 664)
    for x in (112, 672, 1112, 1800, 2320, 2784, 3096, 3576, 3848):
        # A tiny nesting box on the fence.
        v = 618
        b(x+10, v+24, 5, 62, 24)
        b(x+11, v+24, 2, 62, 26)
        b(x, v+6, 25, 27, 24)
        b(x+1, v+7, 23, 24, 7)
        for u in range(3, 24, 5):
            b(x+u, v+9, 1, 21, 26)
        for i in range(15):
            b(x+12-i, v-6+i, 1+2*i, 1, 20)
        d.line(((x-3, v+8), (x+12, v-7), (x+27, v+8)), 13, 3)
        d.line(((x-3, v+7), (x+12, v-8), (x+27, v+7)), 22)
        d.ellipse((x+7, v+9, x+17, v+19), 26)
        d.ellipse((x+8, v+10, x+16, v+18), 13)
        b(x+9, v+22, 7, 3, 24)
        b(x+10, v+22, 3, 1, 8)
        b(x-2, v+30, 29, 3, 24)
        b(x-1, v+30, 27, 1, 26)
    # Fence boards in cool shade, recessed behind the brighter walkways.
    for y in (696, 728):
        b(0, y, WIDTH, 5, 48)
    for x in range(0, WIDTH, 16):
        b(x, 688, 12, 56, 49)
        b(x+1, 688, 9, 56, 58)
        b(x+1, 688, 2, 56, 19)
        for i in range(6):
            b(x+5-i, 682+i, 2+2*i, 1, 19)
        for y in (697, 729):
            b(x+5, y, 2, 2, 48)
    foliage(d, 0, 720, WIDTH, 24, True)
    for x in (64, 384, 640, 800, 1088, 1440, 1632, 1808, 1944, 2496, 2896, 3136, 3488, 3680, 3776):
        foliage(d, x, 688, 96, 56, True)
        for j in (0, 32, 64):
            spray(d, x+j+8, 714, True)
            spray(d, x+j+16, 728, False)
            rose(d, x+j+15, 715, 24, 23, 9)
    for x in (24, 304, 528, 760, 952, 1064, 1344, 1560, 1760, 1880, 1936, 2416, 2856, 3032, 3304, 3632, 3808):
        for j in range(4):
            u, v = x+8*j, (708, 700, 696, 705)[j]
            b(u+1, v+1, 2, 34, 49)
            b(u+2, v+1, 1, 34, 51)
            spray(d, u-5, v+10)
            rose(d, u-1, v, *((25, 8, 9), (24, 23, 9), (20, 21, 36), (28, 29, 8))[j])


def goal(d, garden):
    """The passage to the street or the lit porch on the return to Ami's door."""
    b = d.box
    if garden:
        b(1912, 552, 136, 192, 26)
        for y in range(552, 744, 8):
            b(1912, y, 136, 2, 25)
            b(1912, y+2, 136, 1, 7)
        for y in range(456, 552, 8):
            u = 2000-(y-456)
            b(u, y, 2049-u, 8, 20)
            b(u, y, 2049-u, 2, 29)
            for x in range(u, 2048, 16):
                b(x, y, 2, 8, 24)
            b(u-8, y, 12, 8, 13)
            b(u-6, y, 7, 3, 7)
        b(1904, 552, 144, 9, 24)
        b(1904, 552, 144, 3, 7)
        casement(d, 1920, 568, True)
        b(1974, 622, 76, 4, 13)
        b(1974, 622, 76, 1, 8)
        b(1979, 626, 3, 118, 24)
        b(1979, 626, 1, 118, 9)
        lamp(d, 1970, 648)
        spray(d, 1912, 620)
        spray(d, 1912, 632)
        rose(d, 1917, 628)
        for u in range(1984, 2048, 8):
            b(u, 560, 5, 7, 24)
            b(u+1, 560, 2, 5, 7)
        for u in (1995, 2019):
            b(u, 586, 10, 7, 25)
            b(u+2, 587, 5, 4, 7)
        b(1980, 624, 64, 120, 13)
        b(1983, 627, 58, 117, 41)
        b(1986, 630, 52, 114, 20)
        for x in (1991, 2014):
            b(x, 638, 19, 36, 1)
            b(x+2, 640, 15, 31, 8)
            b(x+2, 655, 15, 2, 25)
            b(x+9, 640, 1, 31, 25)
            d.line((x+4, 652, x+13, 643), 9, 2)
        b(1998, 683, 25, 6, 13)
        b(1999, 683, 23, 3, 26)
        b(2000, 683, 20, 1, 8)
        b(1991, 676, 42, 1, 21)
        b(1992, 700, 40, 1, 21)
        d.ellipse((2028, 689, 2035, 696), 1)
        d.ellipse((2029, 690, 2034, 695), 23)
        b(2030, 691, 2, 1, 9)
        b(1989, 704, 46, 40, 13)
        b(1991, 706, 42, 38, 23)
        b(1993, 708, 38, 36, 7)
        b(1995, 710, 34, 34, 16)
        portraits(d, 1996, 715)
    else:
        brick(d, 1968, 608, 80, 136, True)
        for pad, ink in ((0, 1), (2, 59), (7, 13), (11, 1), (14, 0)):
            d.ellipse((1976+pad, 632+pad, 2047-pad, 703-pad), ink)
            b(1976+pad, 668, 72-2*pad, 76, ink)
        b(1980, 608, 64, 24, 1)
        b(1982, 610, 60, 20, 17)
        b(1983, 611, 58, 18, 16)
        # A paw and a right arrow on blue enamel.
        d.ellipse((1994, 620, 2003, 625), 8)
        for u, v in ((1993, 617), (1996, 614), (2001, 614), (2004, 617)):
            b(u, v, 2, 3, 8)
        b(2013, 619, 17, 3, 9)
        for j in range(7):
            b(2024+j, 614+j, 3, 1, 9)
            b(2024+j, 626-j, 3, 1, 9)



def wall(d, x, right, y, bottom, garden):
    b = d.box
    w = right-x
    b(x, y, w, bottom-y, 1)
    for v in range(y+8, bottom-7, 8):
        b(x+2, v, w-4, 7, 49 if garden else 24)
        b(x+3, v+1, w-7, 5, 50 if garden else 25)
        b(x+3, v+1, w-8, 1, 52 if garden else 26)
        b(x+(w//2 if v % 16 else 5), v, 1, 7, 48 if garden else 13)
        if garden and v % 32 == 0:
            spray(d, x+8, v-4)
            rose(d, x+10, v-2)
    for u in (x+1, right-3):
        b(u, y+5, 2, bottom-y-9, 48 if garden else 16)
        b(u, y+5, 1, bottom-y-9, 51 if garden else 18)
    b(x, y, w, 2, 8)
    b(x+1, y+2, w-2, 3, 26)
    b(x, bottom-4, w, 2, 18)
    if w == 24:
        # Gold paw plaques mark wall kicks.
        for v in range(y+24, bottom-16, 48):
            b(x+3, v, 18, 17, 1)
            b(x+4, v+1, 16, 15, 23)
            b(x+5, v+2, 14, 13, 16)
            d.ellipse((x+9, v+8, x+14, v+12), 9)
            for u, j in ((7, 6), (10, 4), (13, 4), (16, 6)):
                b(x+u, v+j, 2, 3, 9)


def support(d, x, y, garden, bottom=GROUND):
    b = d.box
    b(x, y, 8, bottom-y, 1)
    b(x+1, y, 6, bottom-y, 24 if garden else 16)
    b(x+2, y, 2, bottom-y, 26 if garden else 17)
    for v in range(y+16, bottom-6, 40):
        b(x, v, 8, 5, 13)
        b(x+1, v, 6, 2, 25 if garden else 58)
        b(x+3, v+1, 1, 1, 7 if garden else 10)
    if bottom != GROUND:
        b(x-2, bottom-4, 12, 6, 13)
        b(x-1, bottom-3, 10, 2, 58)
        b(x+3, bottom-2, 2, 1, 10)
    if garden:
        for i in range(y+16, bottom-24, 48):
            spray(d, x-4, i)
            spray(d, x-4, i+10, False)


def trellis(d, x, y, bottom, garden):
    b = d.box
    for u in (x, x+19):
        b(u, y, 5, bottom-y, 1)
        b(u+1, y, 3, bottom-y, 49 if garden else 16)
        b(u+1, y, 1, bottom-y, 52 if garden else 18)
    for v in range(y+8, bottom-4, 12):
        b(x+1, v, 22, 5, 1)
        b(x+2, v, 20, 3, 25)
        b(x+2, v, 20, 1, 7)
        for u in (x+2, x+20):
            b(u, v+1, 2, 1, 8)
        if garden:
            u = x if v % 24 >= 12 else x+19
            b(u-1, v+1, 6, 2, 51)
            b(u+1, v+3, 4, 1, 52)
            b(u+2, v+4, 2, 1, 50)


def walkway(d, x, right, y, garden):
    """High contrast top edge. Decorative rail stays behind Ami."""
    b = d.box
    w = right-x
    if y == 696 and not garden:
        # Packing cases below the drying racks.
        b(x, y, w, 48, 1)
        for u in range(x+2, right-5, 8):
            b(u, y+5, 7, 37, 24)
            b(u+1, y+5, 4, 36, 25)
            b(u+2, y+9, 1, 6, 26)
            b(u+4, y+25, 1, 9, 24)
        b(x+1, y+41, w-2, 5, 25)
        b(x+1, y+41, w-2, 1, 26)
        for u in range(x+3, right-38, 40):
            for i in range(34):
                b(u+i, y+39-i, 3, 3, 13)
                b(u+i, y+36-i, 3, 3, 26)
                b(u+i, y+36-i, 1, 1, 7)
            for v in (u+2, u+34):
                b(v, y+43, 2, 2, 13)
    else:
        if not garden:
            b(x, y-13, w, 2, 1)
            b(x, y-13, w, 1, 58)
            for u in range(x, right, 8):
                b(u, y-13, 2, 13, 1)
                b(u, y-13, 1, 3, 18)
            b(right-2, y-13, 2, 13, 1)
        for u, sign in ((x+7, 1), (right-10, -1)):
            for dy in range(12):
                b(u+sign*dy, y+17-dy, 3, 2, 13)
                b(u+sign*dy, y+17-dy, 1, 1, 25 if garden else 17)
    b(x, y, w, 8, 1)
    b(x, y, w, 2, 9)
    b(x, y+2, w, 1, 23 if garden else 26)
    b(x+1, y+3, w-2, 3, 25 if garden else 16)
    for u in range(x+3, right-2, 8):
        b(u, y+4, 2, 1, 7 if garden else 18)
        b(u-2, y+1, 1, 2, 26)
    if garden:
        for u in (x+8, right-24):
            spray(d, u, y+5)
            rose(d, u+5, y+7)


def gantry(d, x, garden):
    """Anchor a 160-pixel trolley track at both edges of the water."""
    b = d.box
    if not garden:
        # A low retaining wall with two grated storm drains. Both rails
        # can now use a single set of opaque background composites.
        brick(d, x, 656, 160, 88, cool=True)
        for u in (x+24, x+96):
            for i, inset in enumerate((10,7,5,4,3,2,1,1,0)):
                b(u+inset, 712+i, 40-2*inset, 1, 1)
                b(u+inset, 709+i, 2, 1, 58)
                b(u+38-inset, 709+i, 2, 1, 58)
            b(u, 721, 40, 23, 1)
            for i in range(4,40,6):
                b(u+i, 719, 2, 25, 16)
                b(u+i, 719, 1, 22, 17)
            b(u, 730, 40, 2, 16)
            b(u, 730, 40, 1, 17)
    for u, sign in ((x, 1), (x+152, -1)):
        shade, face, edge = (35, 38, 26) if garden else (16, 17, 18)
        b(u, 656, 8, 88, 1)
        b(u+1, 656, 6, 88, shade)
        b(u+2, 656, 3, 88, face)
        b(u+2, 656, 1, 88, edge)
        for y in (666, 720, 736):
            b(u, y, 8, 5, 1)
            b(u+1, y+1, 6, 2, 17)
            b(u+3, y+1, 1, 1, 10)
        for i in range(16):
            p = u+3+sign*i
            b(p, 678-i, 2, 4, 1)
            b(p, 679-i, 2, 1, face)
        if garden:
            for y in (700,710,720):
                spray(d, u, y, False)
            rose(d, u, 708)
        else:
            spray(d, u, 715, False)


def draw(layout, garden=False):
    world = Image.new('L', (WIDTH, 768))
    d = Painter(world)
    if garden:
        garden_path(d)
    else:
        backyard(d)
    # Render the final facade in its original local coordinates.
    end = world.crop((WIDTH-2048, 0, WIDTH, 768))
    goal(Painter(end), garden)
    world.paste(end, (WIDTH-2048, 0))
    for left, right, y in layout['platforms']:
        if y != 696 or garden:
            # A post fits one FCM column and leaves the next column of
            # backdrop intact. Even the shortest walkway has two posts.
            for x in (left+8, right-16):
                if WIDTH//2-56 <= x < WIDTH//2+48:
                    # A bracket anchored in brick, clear of the checkpoint.
                    if not garden:
                        support(d, x, y, garden, 696)
                else:
                    support(d, x, y, garden)
    for coords in layout['walls']:
        wall(d, *coords, garden)
    for coords in layout['platforms']:
        walkway(d, *coords, garden)
    for coords in layout['vines']:
        trellis(d, *coords, garden)
    offset = WIDTH//2-1024
    basket = world.crop((offset, 0, WIDTH, 768))
    bed(Painter(basket))
    world.paste(basket, (offset, 0))
    if not garden:
        gantry(d, 368, False)
    gantry(d, 2416, garden)
    ground(d, layout['water'], garden)
    return world
