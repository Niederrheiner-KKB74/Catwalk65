"""Ami's living room in the native 320 x 192 playfield.

Ami is drawn separately by the RRB actor. Toffi and the glowing flap are
part of the tiled playfield, so his reaction follows Ami's approach.
"""
from PIL import Image
import toffi
from facades import Painter
from flap import portraits


def star(d, x, y, radius, colour, centre):
    b = d.box
    b(x-radius, y, radius*2+1, 1, colour)
    b(x, y-radius, 1, radius*2+1, colour)
    if radius >= 3:
        b(x-1, y-1, 3, 3, colour)
        b(x, y-1, 1, 3, centre)
        b(x-1, y, 3, 1, centre)
    b(x, y, 1, 1, centre)


def panelling(d):
    b = d.box
    # Small damask flowers, in shadow towards the hall.
    for u in range(0, 320, 16):
        for v in range(0, 112, 16):
            light = 27 if u < 192 else 3
            b(u, v, 16, 16, light)
            for x, y in ((u+4, v+4), (u+12, v+12)):
                b(x, y-3, 1, 7, 12 if u < 192 else 30)
                for dx in (-2, 1):
                    b(x+dx, y-1, 2, 2, 12 if u < 192 else 30)
                b(x, y-1, 1, 2, 4)
    for y, h, c in ((0, 8, 13), (2, 3, 12), (3, 1, 35), (8, 4, 3),
                    (104, 7, 13), (104, 1, 35), (105, 3, 24), (108, 1, 12),
                    (111, 48, 13), (154, 4, 24), (154, 1, 35)):
        b(0, y, 320, h, c)
    for u in range(0, 320, 16):
        b(u+1, 112, 15, 41, 12)
        b(u+2, 113, 12, 38, 13)
        b(u+3, 114, 11, 37, 34)
        b(u+2, 152, 12, 1, 35)
    # Parquet and a faded round rug under the chair.
    for v in range(160, 192, 8):
        for u in range(-32 if v % 16 else 0, 320, 64):
            b(u, v, 63, 7, 12)
            b(u, v, 63, 1, 24)
            b(u+1, v+5, 2, 1, 13)
            b(u+5, v+2, 23, 1, 34)
            b(u+33, v+4, 19, 1, 13)
            b(u+58, v+4, 3, 1, 13)
    for i, c in ((0, 1), (2, 16), (4, 18), (6, 16), (9, 17), (13, 16)):
        d.ellipse((i, 153+i//2, 167-i, 183-i//2), c)
    for u in range(30, 138, 12):
        y = 179-((u-80)**2)//550
        d.polygon([(u-3, y), (u, y-1), (u+3, y), (u, y+1)], 18)
        b(u, y, 1, 1, 39)
    d.ellipse((19, 157, 139, 169), 1)


def window(d):
    """Cool evening light, rooftops and a crescent between the curtains."""
    b = d.box
    b(73, 17, 100, 84, 1)
    b(76, 19, 96, 80, 35)
    b(79, 19, 90, 78, 13)
    for v, c in enumerate((16, 16, 16, 17, 17, 31, 4, 5, 6)):
        b(81, 23+8*v, 86, 8, c)
    d.ellipse((129, 28, 144, 43), 8)
    d.ellipse((134, 26, 146, 39), 16)
    for x, y in ((88, 30), (116, 35), (103, 28), (149, 27), (141, 49), (129, 43)):
        star(d, x, y, int(x in (103, 141)), 18, 9)
    for x, y, w in ((94, 40, 13), (119, 53, 14), (145, 56, 20), (106, 62, 33)):
        b(x, y, w, 1, 11)
        b(x+4, y-1, w//2, 1, 11)
    for x, y in ((90, 57), (113, 63), (135, 57), (155, 67)):
        b(x, y, 6, 18, 2)
        b(x-1, y, 8, 2, 1)
        b(x-9, y+10, 23, 95-(y+10), 2)
        d.polygon([(x-11, y+12), (x-4, y+4), (x+11, y+4), (x+16, y+12)], 1)
        for u in range(x-6, x+12, 7):
            b(u, y+16, 4, 7, 1)
            b(u+1, y+17, 2, 4, 7 if u % 3 else 25)
    for x in (101, 123, 145):
        b(x, 21, 3, 76, 13)
        b(x+2, 23, 1, 72, 35)
    b(80, 47, 86, 3, 13)
    b(80, 47, 86, 1, 35)
    b(72, 95, 106, 7, 13)
    b(72, 95, 106, 1, 39)
    b(73, 96, 104, 3, 35)
    # Bunched fabric, with gold tiebacks and a dark edge against the sky.
    b(64, 15, 120, 4, 13)
    b(64, 15, 120, 1, 26)
    for x, sign in ((68, 1), (179, -1)):
        u = x-5*sign
        d.ellipse((u-3, 13, u+3, 19), 24)
        b(u-1, 14, 3, 1, 7)
        for y in range(18, 99):
            width = 8+(y-63)**2//90
            u = x if sign > 0 else x-width+1
            b(u, y, width, 1, 20)
            for k, colour in ((0, 13), (1, 27), (3, 28), (4, 29),
                              (width//2, 27), (width-4, 29), (width-2, 28), (width-1, 13)):
                b(x+sign*k, y, 1, 1, colour)
        u = x if sign > 0 else x-8
        b(u, 60, 9, 3, 24)
        b(u, 60, 9, 1, 47)
        b(x+5*sign, 63, 1, 7, 23)
        b(x+5*sign-1, 69, 3, 4, 26)


def floor_lamp(d):
    b = d.box
    # Pools of amber light behind the pleated shade.
    for r, ink in ((48, 28), (39, 29), (30, 6)):
        d.ellipse((26-r, 57-r, 26+r, 57+r), ink)
    d.ellipse((9, 154, 46, 163), 13)
    d.ellipse((13, 155, 42, 159), 25)
    b(25, 34, 6, 123, 13)
    b(26, 34, 3, 122, 25)
    b(26, 34, 1, 122, 8)
    for y in (35, 75, 80, 148, 153):
        b(23, y, 10, 4, 13)
        b(23, y, 10, 1, 26)
        b(25, y, 3, 2, 47)
    b(13, 64, 1, 24, 13)
    b(12, 85, 3, 5, 8)
    d.ellipse((18, 61, 37, 72), 9)
    for i in range(28):
        x = i//3
        b(13-x, 39+i, 30+2*x, 1, 24)
        b(14-x, 39+i, 28+2*x, 1, 26)
        b(17-x, 39+i, 22+2*x, 1, 7 if i < 13 else 8)
        b(21-x//2, 40+i, 14+x, 1, 8 if i < 13 else 9)
        for k in (-2, -1, 1, 2):
            b(27+k*(5+i//8), 39+i, 1, 1, 47)
    b(12, 38, 32, 2, 24)
    b(13, 39, 30, 1, 47)
    b(4, 66, 48, 3, 25)
    b(4, 66, 48, 1, 47)
    for x in range(6, 51, 4):
        b(x, 69, 2, 2, 47)


def chair(d):
    """Velvet wing chair with wooden feet, brass tacks and a separate cushion."""
    b = d.box
    for u in (38, 110):
        b(u, 145, 12, 21, 32)
        b(u+2, 147, 7, 17, 24)
        b(u+2, 151, 2, 12, 25)
        b(u, 154, 11, 2, 13)
        b(u, 154, 8, 1, 26)
    for i, ink in ((0, 1), (2, 25), (4, 20), (8, 27), (10, 28), (12, 20)):
        d.rounded_rectangle((40+i, 58+i, 119-i, 141), 18-i, fill=ink)
    d.rounded_rectangle((54, 72, 105, 121), 8, fill=28)
    for j in range(3):
        for i in range(3-j%2):
            x, y = 63+i*16+8*(j%2), 80+13*j
            d.line((x-4, y-3, x+4, y+3), 20)
            d.line((x+4, y-3, x-4, y+3), 20)
            d.ellipse((x-2, y-2, x+2, y+2), 27)
            b(x-1, y-1, 3, 3, 20)
            b(x-1, y-1, 2, 1, 6)
    for x in (37, 106):
        d.rounded_rectangle((x, 65, x+16, 131), 8, fill=1)
        d.rounded_rectangle((x+2, 67, x+15, 128), 6, fill=20)
        d.rounded_rectangle((x+3, 68, x+11, 120), 4, fill=29)
        b(x+3, 75, 2, 32, 6)
        b(x+10, 87, 2, 25, 28)
        for v in range(72, 111, 6):
            b(x+7, v, 2, 2, 24)
            b(x+7, v, 1, 1, 8)
    d.rounded_rectangle((34, 128, 125, 155), 8, fill=1)
    b(40, 133, 80, 19, 27)
    b(49, 142, 62, 8, 20)
    b(47, 150, 67, 1, 25)
    for u in range(53, 108, 6):
        b(u, 147, 2, 1, 29)
    for i, colour in enumerate((13, 25, 6, 6, 29, 29, 29, 29, 28, 20, 20, 21, 20, 27)):
        b(48, 123+i, 64, 1, colour)
    b(51, 125, 28, 1, 7)
    for u in (53, 102):
        b(u, 125, 5, 6, 20)
        b(u+1, 126, 3, 4, 28)
        b(u+2, 127, 2, 1, 29)
    for x in (30, 106):
        for i, ink in ((0, 1), (2, 25), (3, 20), (5, 28)):
            d.rounded_rectangle((x+i, 107+i, x+23-i, 152-i), 11-i, fill=ink)
        d.ellipse((x+4, 111, x+19, 127), 29)
        d.ellipse((x+5, 111, x+15, 117), 6)
        b(x+8, 112, 6, 1, 7)
        b(x+4, 125, 2, 18, 29)
        for v in (127, 134, 141):
            b(x+10, v, 4, 4, 20)
            b(x+11, v, 2, 2, 26)
            b(x+11, v, 1, 1, 8)


def side_table(d):
    b = d.box
    for x in (144, 178):
        b(x, 117, 6, 46, 1)
        b(x+1, 119, 3, 42, 24)
        b(x+1, 119, 1, 38, 26)
    b(142, 120, 44, 15, 13)
    b(146, 122, 36, 10, 25)
    b(148, 123, 32, 8, 24)
    b(162, 125, 4, 4, 13)
    b(162, 125, 4, 2, 23)
    b(139, 115, 50, 6, 1)
    b(139, 115, 50, 2, 26)
    b(140, 115, 48, 1, 7)
    # Books, a china mug, and a leafy plant by the window.
    for x, y, colour in ((141, 110, 16), (143, 105, 20)):
        b(x, y, 23, 5, colour)
        b(x+5, y+1, 17, 3, 38)
        b(x+5, y+1, 17, 1, 40)
        b(x+1, y+1, 1, 3, 26)
    d.ellipse((155, 97, 161, 103), outline=40)
    b(146, 96, 11, 8, 39)
    b(146, 96, 11, 2, 41)
    b(148, 98, 2, 5, 41)
    b(147, 104, 9, 1, 38)
    b(150, 99, 4, 3, 29)
    b(151, 102, 2, 1, 29)
    d.polygon([(166, 100), (184, 100), (181, 114), (169, 114)], 24)
    b(169, 101, 9, 12, 25)
    b(170, 105, 2, 6, 7)
    b(165, 100, 20, 4, 13)
    b(165, 100, 20, 2, 26)
    for x, y in ((179, 77), (166, 81), (159, 89), (191, 84), (192, 94), (173, 89)):
        d.line((175, 99, x, y), 16, 2)
        dx = 1 if x < 175 else -1
        d.polygon([(x, y), (x+dx*8, y+1), (x+dx*11, y+8), (x+dx*2, y+6)], 16)
        d.polygon([(x, y), (x+dx*6, y+1), (x+dx*8, y+6), (x+dx, y+4)], 18)
        d.line((x, y, x+dx*5, y+4), 19)
        d.line((x+dx*4, y+5, x+dx*7, y+6), 17)


def door(d):
    b = d.box
    for i, ink in ((0, 1), (2, 12), (4, 24), (6, 25), (8, 13),
                   (11, 16), (13, 17), (14, 16)):
        b(200+i, 16+i, 96-2*i, 150-i, ink)
    b(197, 15, 102, 7, 13)
    b(197, 15, 102, 1, 26)
    b(198, 16, 100, 3, 24)
    for x in (200, 288):
        b(x+1, 22, 1, 135, 35)
        b(x, 155, 8, 11, 13)
        b(x+1, 156, 5, 8, 24)
    # The upper panels borrow the outside sky and the little paw escutcheon.
    b(218, 34, 60, 59, 1)
    b(219, 35, 58, 57, 35)
    b(220, 36, 56, 55, 13)
    for x in (222, 240, 258):
        for y in (38, 64):
            b(x, y, 16, 24, 17)
            b(x, y, 16, 10, 18)
            b(x, y+10, 16, 1, 16)
            d.line((x+2, y+9, x+9, y+2), 19)
            d.line((x+6, y+9, x+10, y+5), 19)
            b(x, y+20, 16, 4, 16)
    d.polygon([(247, 43), (268, 63), (248, 83), (227, 63)], 13)
    d.polygon([(247, 45), (266, 63), (248, 81), (229, 63)], 26)
    d.polygon([(247, 47), (264, 63), (248, 79), (231, 63)], 16)
    d.ellipse((242, 63, 253, 70), 8)
    for x, y in ((238, 60), (243, 56), (249, 56), (254, 60)):
        d.ellipse((x, y, x+3, y+4), 8)
    for x in (224, 249):
        b(x, 97, 23, 19, 17)
        b(x, 97, 22, 18, 1)
        b(x+2, 99, 19, 15, 16)
        b(x+2, 99, 19, 1, 17)
    b(214, 90, 8, 18, 13)
    b(215, 91, 6, 16, 25)
    b(217, 101, 2, 4, 1)
    d.ellipse((212, 90, 223, 100), 1)
    d.ellipse((213, 91, 222, 99), 26)
    d.ellipse((214, 91, 220, 97), 47)
    b(215, 93, 3, 2, 9)
    for y in (43, 134):
        b(281, y, 7, 12, 13)
        b(281, y+1, 6, 10, 24)
        b(284, y+1, 1, 10, 7)
        b(286, y, 1, 12, 25)
        b(283, y+5, 4, 1, 13)
    b(199, 165, 98, 3, 1)
    b(200, 165, 96, 1, 35)


def passage(d, phase):
    b = d.box
    room = phase in (0, 5)
    peak = phase == 4
    if not room:
        d.ellipse((216, 112, 279, 174), 15)
        d.ellipse((220, 116, 275, 172), 43 if not peak else 44)
    # Flap and its two bronze hinges.
    b(224, 124, 48, 41, 1)
    b(225, 125, 46, 39, 25 if room else 14)
    b(225, 125, 46, 1, 26 if room else 45)
    b(228, 128, 40, 36, 13 if room else 44)
    b(230, 131, 36, 32, 16 if room else 45)
    for x in (232, 256):
        b(x, 123, 8, 6, 13)
        b(x+1, 124, 6, 3, 26 if room else 45)
    if room:
        b(231, 132, 34, 29, 17)
        b(232, 133, 32, 26, 16)
        b(231, 162, 34, 1, 25)
        b(241, 159, 14, 2, 34)
        for x in (226, 269):
            for y in (127, 161):
                b(x, y, 1, 1, 7)
        if phase == 5:
            portraits(d, 232, 136)
        else:
            d.line((233, 147, 245, 135), 17, 2)
            d.line((238, 148, 243, 143), 17)
        return
    if peak:
        for x, y in ((210, 115), (222, 106), (253, 105), (279, 109), (287, 146),
                     (280, 172), (213, 164), (220, 173), (208, 135)):
            d.line((248, 146, x, y), 45, 2)
        d.ellipse((222, 119, 273, 170), 45)
        d.ellipse((226, 123, 269, 166), 42)
    else:
        b(232, 133, 32, 28, 14)
        b(234, 135, 28, 24, 44 if phase == 1 else 45)
        d.ellipse((237, 135, 258, 156), 45)
        star(d, 248, 146, 3+phase*2, 42, 42)
        b(235, 166, 26, 2, 14)
    # Glints travel upwards and cross in front of the frame.
    for j, (x, y) in enumerate(((215, 132), (228, 152), (236, 120), (258, 115),
                                (276, 138), (264, 158), (279, 161), (226, 168))):
        radius = (phase+j) % 4
        star(d, x+((phase+j) % 3)*2, y-2*phase, radius, 45, 42)


# Retain the guide's mask, leaf-green eyes and cream ruff. The sleepy
# lids replace the three rows containing the two bright irises.
ASLEEP = toffi.FACE[:8] + (
    'TMBDDDDDDBDDDDDDBMT',
    '.MBKDDDKDBDKDDDKBM.',
    'MBBMKKKMBBBMKKKMBBM',
) + toffi.FACE[11:]
WAKING = toffi.FACE[:8] + (
    'TMBDDDDDDBDDDDDDBMT',
    '.MBKgKKGDBDKgKKGBM.',
) + toffi.FACE[10:]

# His spine stays level while he raises his head above the velvet.
FLANK = (
    '......MTTCTTTTMTTT......',
    '....MTTTCCTTTMTTTTTT....',
    '...MTTTTMTTMTTTTMTTTTT..',
    '..MTTTMMTTTTTTMTTTTCCTT.',
    '.MTMMTTTMTTTMTTTCCCTCCT.',
    '.MMTMTTMTTTTTMTCCTCCCWWT',
    'MTTMMTMTTTMTTTTCCTCCWWCT',
    'TMMMTMMTMTTMTTCCTCCWWWCC',
    'MMTMMMMMTMMTTTCTCCWWWWCT',
    'MMMBMMMBBMMMTTTCTCWWWCT.',
    'BMBBMBMBMMBMMTMTTCWCTT..',
    '.BBMDBBBMBMMTMMTCCCTT...',
    '..DDBBDBBMBMMMMTTTCT....',
    '.....DDDBBBMMMTTT.......',
)
PLUME = (
    '......TTM',
    '....MTMMB',
    '...MTMMBB',
    '..MTMBMBD',
    '..TMMBBBD',
    '.MTMBMBD.',
    '.TMMBBBD.',
    '.MMBMBD..',
    'TMMBBBD..',
    'TMBMBD...',
    'MMBBBD...',
    'MBBMBD...',
    'MMBBBD...',
    'BMBBBD...',
    'BBMBBBDM.',
    '.BMMBBBD.',
    '.DBMMBBD.',
    '..DBBBD..',
    '....DD...',
)


def toffi_pose(d, phase):
    """Toffi hangs his tail over the backrest until the two share the seat."""
    fur = {}

    def stamp(x, y, rows):
        for j, row in enumerate(rows):
            for i, ink in enumerate(row):
                if ink != '.':
                    fur[x+i, y+j] = toffi.INK[ink]

    if phase == 5:
        # Draw him behind Ami. His tucked tail curves round the outside
        # of the cushion and their paws meet just under the two noses.
        stamp(86, 111, FLANK)
        stamp(83, 122, ('...MBTTMTMTTM...', '..MTCCCTMTCCCT..',
                        '..CWWWWTCWWWCT..', '...TCCCTMTCTT...'))
        stamp(94, 117, ('...........TMBB.', '..........MTMBD.',
                        '.........MTMMBD.', '.......MTMMMBB..',
                        '....MTTTMMBBBD..', '..TTMMMBBBDBD...',
                        '.TMMBMBBDDDD....', 'MMBBBBBDD.......',
                        'BBDDDD..........'))
        stamp(82, 106, ASLEEP)
    else:
        stamp(60, 46, FLANK)
        stamp(54, 51, PLUME)
        stamp(80, 46, toffi.SIT[:11])
        stamp(77, 56, ('...BMMMTTMTTMMMBBBMMMM...', '..MTCCCTTTTMMMMBMTCCCTT..',
                       '..CWWWWCCTTMMBBBBTWWWWC..', '..CWCCWTTTTTMMBBMTWWCWC..',
                       '...TCCCTT......BMTTCCCT..', '................BMTTTT...'))
        if phase in (4, 7):
            stamp(83, 35, toffi.LOOK)
        elif phase == 6:
            stamp(81, 39, WAKING)
        else:
            stamp(80, 43, ASLEEP)

    # Same one-pixel silhouette as the moving guide.
    for x, y in fur:
        for pos in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
            if pos not in fur:
                d.point(pos, toffi.INK['K'])
    for pos, ink in fur.items():
        d.point(pos, ink)


def homecoming(d):
    """Fine stitching and warm glints visible below the ending banner."""
    b = d.box
    # Scalloped stitching on the cushion and a little jacquard throw.
    for x in range(55, 105, 6):
        d.line((x, 134, x+2, 132, x+4, 134), 6)
        b(x+2, 134, 1, 1, 7)
    for x in range(50, 109, 8):
        d.line((x, 145, x+4, 141, x+8, 145, x+4, 149, x, 145), 28)
        b(x+3, 144, 3, 3, 25)
        b(x+4, 145, 1, 1, 7)
    for x in (37, 113):
        for y in range(129, 147, 4):
            b(x, y, 1, 2, 6)
            b(x+10, y, 1, 2, 27)
    # A flowering plant at the window, with a warm rim on the leaves.
    for x, y, light in ((169, 84, 6), (176, 89, 8), (186, 92, 7)):
        d.line((x, y, 175, 99), 18)
        for dx, dy in ((0,-2), (-2,0), (2,0), (0,2)):
            b(x+dx-1, y+dy-1, 3, 3, 28)
            b(x+dx, y+dy-1, 2, 2, light)
        b(x, y, 1, 1, 47)
    # A little of the portal light lingers around the brass frame.
    for x,y,r in ((219,133,2), (221,151,1), (232,118,1), (257,119,2),
                  (278,126,1), (276,147,2), (266,169,1), (224,170,1)):
        star(d, x, y, r, 47, 9)


def scene(phase):
    """Render the flap, flash, return and two waking poses."""
    if phase not in range(8):
        raise ValueError(phase)
    world = Image.new('L', (320, 192), 13)
    d = Painter(world)
    panelling(d)
    floor_lamp(d)
    window(d)
    chair(d)
    side_table(d)
    door(d)
    if phase == 5:
        homecoming(d)
    toffi_pose(d, phase)
    passage(d, {6: 2, 7: 3}.get(phase, phase))
    return world
