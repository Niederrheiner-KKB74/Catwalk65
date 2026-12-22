"""Street fixtures for Stage 4d7. All positions are native world pixels."""
from facades import Painter
from street_layout import HOUSES, STOREFRONTS, SHOPS


def services(d, x, number):
    """Enamel house number, brass buzzer and a letter box on the jamb."""
    b = d.box
    digits = (7, 5, 5, 5, 7), (2, 6, 2, 2, 7), (7, 1, 7, 4, 7), (7, 1, 7, 1, 7), (
        5, 5, 7, 1, 1), (7, 4, 7, 1, 7), (7, 4, 7, 5, 7), (7, 1, 2, 2, 2), (
        7, 5, 7, 5, 7), (7, 5, 7, 1, 7)
    b(x-32, 664, 8, 8, 15)
    for i, n in enumerate(divmod(number, 10)):
        for y, row in enumerate(digits[n]):
            for j in range(3):
                if row & (4 >> j):
                    b(x-32+i*4+j, 665+y, 1, 1, 9)
    b(x+23, 683, 7, 14, 1)
    b(x+24, 684, 5, 12, 26)
    for v in (686, 691):
        b(x+25, v, 3, 3, 13)
        b(x+25, v, 2, 2, 8)
    b(x-32, 688, 16, 18, 1)
    b(x-31, 690, 14, 15, 20)
    b(x-30, 694, 12, 10, 21)
    b(x-29, 692, 10, 2, 1)
    b(x-27, 699, 6, 3, 9)
    b(x-32, 688, 16, 2, 6)


def roof_detail(d, x, y, dish):
    b = d.box
    b(x-5, y-5, 11, 5, 1)
    b(x-4, y-4, 8, 2, 11)
    if dish:
        b(x-2, y-20, 4, 17, 1)
        b(x-1, y-20, 1, 17, 10)
        d.pieslice((x-18, y-38, x+14, y-7), 45, 225, fill=12, outline=1)
        d.pieslice((x-17, y-39, x+14, y-10), 45, 225, fill=11, outline=1)
        d.line((x-13, y-34, x+10, y-12), 10, 2)
        d.line((x-3, y-20, x+8, y-33), 1, 2)
        b(x+6, y-35, 6, 6, 1)
        b(x+7, y-34, 3, 3, 10)
    else:
        b(x-1, y-49, 3, 45, 1)
        b(x, y-49, 1, 43, 11)
        for v in (y-42, y-31):
            d.line((x-16, v+3, x+16, v-3), 1, 2)
            for i in range(-2, 3):
                d.line((x+i*7-3, v-i-4, x+i*7+3, v-i+4), 1, 2)
        b(x, y-50, 2, 2, 21)


def houses(world, level):
    d = Painter(world)
    b = d.box
    number = 11
    for i, (x, w, floors, style) in enumerate(HOUSES):
        half, house = divmod(i, 6)
        top = 744-136*floors
        if house != 2:
            b(x, top-5, w, 5, 1)
            b(x, top-4, w, 2, 11)
            b(x, top-4, w, 1, 10)
            for u in range(x+4, x+w, 40):
                b(u, top-5, 3, 5, 12)
            u = x if house in (1, 4) else x+w-8
            if house != 3:
                b(u, top, 8, 616-top, 1)
                b(u+1, top, 5, 616-top, 17)
                b(u+2, top, 2, 616-top, 11)
                for v in range(top, 616, 48):
                    b(u, v, 8, 5, 1)
                    b(u+1, v, 6, 3, 11)
                    b(u+1, v, 6, 1, 10)
            roof_detail(d, x+(72 if house in (1, 4) else w-80), top-64, i % 2)
        for l, r, kind, cover in STOREFRONTS[house]:
            if kind == 'door':
                services(d, 2048*half+(l+r)//2, number)
                number += 2
    # Aerials on the high neighbour are often above the camera. Two
    # dishes on the parapet are visible during the playable roof walk.
    for origin, roof in ((0, 472), (2048, 336)):
        roof_detail(d, origin+984, roof, True)
        # A horizontal top crossbar gives the crow a solid perch.
        roof_detail(d, origin+928, roof, False)
        b(origin+910, roof-48, 36, 2, 1)
        b(origin+911, roof-48, 34, 1, 11)
        # Recessed windows with lowered slats or gathered side curtains.
        for cx, y, style in ((56, 368, 0), (400, 504, 1), (672, 368, 2),
                             (496, 232, 0), (1232, 368, 1), (1552, 504, 0),
                             (1904, 368, 2)):
            if level == 2 and cx == 1552:
                continue
            u = origin+cx-26
            if style == 0:
                for v in range(y+10, y+43, 4):
                    b(u, v, 52, 4, 1)
                    b(u, v, 52, 3, 12)
                    b(u, v, 52, 1, 11)
                b(u+23, y+43, 6, 2, 10)
            else:
                shadow, cloth, edge = (20, 28, 6) if style == 1 else (16, 17, 19)
                for side in (-1, 1):
                    for j in range(62):
                        width = 4+abs(36-j)//3
                        v = y+14+j
                        left = u if side < 0 else u+52-width
                        b(left, v, width, 1, shadow)
                        b(left+1, v, width-2, 1, cloth)
                        b(left+width//2, v, 1, 1, edge)
                    b(u+(0 if side < 0 else 44), y+50, 8, 2, 23)
        # Anchors for the wash line in the open span above the escape.
        for a in (1284, 1368):
            b(origin+a, 461, 5, 8, 1)
            b(origin+a+1, 462, 3, 3, 10)
        # Tensioned wire. Its top follows the collision row along
        # the entire crossing, including the pigeon perch.
        b(origin+1288, 464, 80, 1, 1)
        b(origin+1288, 465, 80, 1, 10)


def bench(d, x):
    b = d.box
    for u in (x+5, x+45):
        b(u, 710, 4, 34, 1)
        b(u+1, 711, 1, 32, 18)
        b(u-2, 742, 8, 2, 1)
    for v in (710, 716, 724):
        b(x, v, 56, 6, 1)
        b(x+1, v+1, 54, 4, 24)
        b(x+1, v+1, 54, 2, 26)
        for a in (x+6, x+46):
            b(a, v+2, 2, 2, 13)
    for u in (x+1, x+49):
        b(u, 720, 6, 3, 1)
        b(u, 720, 6, 1, 18)
        b(u+2, 722, 2, 6, 1)


def posters(d, x):
    b = d.box
    b(x, 663, 32, 81, 1)
    b(x+2, 666, 28, 72, 17)
    b(x+4, 674, 24, 60, 10)
    b(x+7, 674, 14, 60, 9)
    for y, c in ((677, 28), (706, 15)):
        b(x+5, y, 22, 26, c)
        b(x+8, y+2, 16, 2, 8)
        b(x+8, y+22, 15, 1, 10)
        b(x+11, y+24, 9, 1, 9)
    d.polygon([(x+7, 696), (x+10, 684), (x+15, 688), (x+22, 683), (x+24, 696)], 1)
    for u in (x+11, x+19):
        b(u, 691, 3, 2, 23)
    for u, y in ((x+11, 714), (x+20, 712)):
        b(u, y, 2, 10, 9)
        d.ellipse((u-5, y+8, u+1, y+11), 9)
    d.line((x+11, 714, x+21, 712), 9, 2)
    d.polygon([(x-3, 664), (x+16, 653), (x+34, 664)], 1)
    b(x-2, 665, 36, 4, 1)
    b(x-1, 665, 34, 1, 19)
    b(x+13, 651, 6, 6, 1)
    b(x+14, 651, 4, 3, 23)
    b(x-2, 736, 36, 8, 1)
    b(x-1, 737, 34, 2, 18)


def street(world, level):
    d = Painter(world)
    b = d.box
    for half in (0, 1):
        o = half*2048
        # Two event posters in a recessed frame beside the iron stair.
        u = o+968
        b(u, 512, 40, 40, 1)
        b(u+1, 513, 38, 38, 11 if level == 1 else 17)
        b(u+2, 514, 36, 36, 3)
        for i, ink in enumerate((28, 15) if level == 1 else (18, 20)):
            x = u+3+18*i
            b(x, 516, 16, 32, ink)
            b(x+2, 519, 12, 2, 9)
            b(x+4, 523, 8, 1, 10)
            b(x+2, 542, 12, 1, 9)
            b(x+3, 544, 10, 1, 10)
            if i:
                d.ellipse((x+3, 527, x+12, 538), 23)
                d.ellipse((x+6, 526, x+13, 535), ink)
                b(x+3, 527, 2, 2, 9)
            else:
                d.ellipse((x+2, 529, x+11, 536), 9)
                d.polygon([(x+9, 533), (x+13, 529), (x+13, 536)], 9)
                b(x+4, 531, 2, 2, 1)
        bench(d, o+464)
        posters(d, o+1792)
        for x in (o+168, o+600, o+1200, o+1720):
            d.ellipse((x, 753, x+24, 763), 1, outline=11)
            for dx in (5, 9, 13, 17):
                b(x+dx, 756, 2, 5, 3)
        lights = (272, 1488) if level == 2 else (272, 560, 1488)
        for x in (o+u for u in lights):
            b(x-4, 662, 8, 82, 1)
            b(x-2, 663, 4, 78, 16)
            b(x-1, 663, 1, 77, 18)
            for y, w in ((670, 6), (716, 5), (735, 8)):
                b(x-w, y, w*2, 744-y if y >= 716 else 4, 1)
                b(x-w+1, y, w*2-2, 1, 18)
            b(x-2, 648, 4, 5, 1)
            d.polygon([(x-11, 655), (x, 650), (x+10, 655)], 1)
            b(x-9, 655, 18, 14, 1)
            b(x-7, 656, 14, 12, 22)
            for dx in (-6, 1):
                b(x+dx, 656, 5, 11, 8)
                b(x+dx+1, 658, 3, 7, 9)
            b(x-10, 668, 20, 3, 1)
            b(x-9, 668, 18, 1, 26)
            b(x-1, 648, 2, 2, 23)
            if x == o+560:
                b(x-13, 678, 26, 13, 1)
                b(x-12, 679, 24, 11, 9)
                b(x-11, 680, 22, 9, 15)
                b(x-8, 683, 14, 3, 9)
                for j in range(4):
                    b(x+4+j, 681+j, 2, 7-2*j, 9)
        for cx, name in ((104, SHOPS[level][6*half]), (1136, SHOPS[level][6*half+3])):
            if name in ('CAFE', 'BACKSTUBE'):
                u = o+cx
                b(u-8, 694, 16, 2, 1)
                b(u-7, 694, 14, 1, 10)
                b(u-5, 686, 10, 8, 1)
                b(u-4, 687, 8, 6, 10)
                b(u-4, 687, 8, 1, 24)
                b(u-4, 688, 5, 4, 9)
                b(u+5, 687, 3, 5, 1)
                b(u+5, 688, 2, 3, 10)
