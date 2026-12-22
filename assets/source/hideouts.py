"""Three detours for Ami. All rooms use the street cellar's shelf geometry.

The extra palette entries refer to the current outdoor world. Repeating
decorations on an eight-pixel grid keeps each room in its own 264 cells.
"""
import struct

from PIL import Image

import cellar
from facades import Painter


SHELVES = ((80, 120), (168, 72), (232, 32))
TREASURE = ((104, 112), (192, 64), (64, 160))


def threshold(d, n):
    """The rim catches the same light as the opening on the path."""
    b = d.box
    dark, rim, sky, horizon, ground = {
        1: (32, 35, 59, 52, 50),
        2: (1, 17, 7, 28, 54),
        4: (48, 18, 56, 52, 50),
    }[n]
    b(256, 8, 48, 24, dark)
    b(257, 9, 46, 22, rim)
    b(260, 10, 40, 20, dark)
    b(264, 11, 32, 18, sky)
    b(264, 18, 32, 11, horizon)
    for x, y, w in ((264, 13, 7), (270, 15, 5), (284, 16, 5), (288, 13, 8)):
        b(x, y, w, 7, horizon)
    b(264, 20, 32, 7, ground)
    b(264, 26, 32, 3, 8)
    b(264, 29, 32, 1, 26)
    for x in (257, 297):
        for y in range(12, 28, 4):
            b(x, y, 6, 2, dark)
            b(x, y, 6, 1, 25)


def ledge(d, n, x, y):
    """Make all walkable edges exactly nine cells wide and brightly lit."""
    b = d.box
    if n == 1:
        for i in range(1, 8):
            u = x+i*8
            depth = 14 if 1 < i < 7 else 9
            b(u, y+5, 8, depth, 32)
            b(u, y+5, 7, depth-2, 24)
            b(u+1, y+5, 2, depth-4, 25)
        b(x, y, 72, 8, 32)
        b(x+1, y, 70, 6, 25)
        b(x, y, 72, 3, 52)
        b(x, y, 72, 1, 55)
        for u in range(x, x+72, 8):
            b(u+2, y+2, 2, 2, 53)
            b(u+5, y+1, 3, 1, 54)
            b(u, y+6, 4, 1, 24)
        return
    for u, sign in ((x+5, 1), (x+66, -1)):
        d.line((u, y+21, u+sign*16, y+5), 1, 4)
        d.line((u, y+21, u+sign*16, y+5), 25, 2)
        b(u-2, y+8, 5, 15, 1)
        b(u-1, y+8, 3, 14, 25)
        b(u-1, y+19, 2, 2, 47)
    b(x, y, 72, 8, 1)
    b(x+1, y+1, 70, 5, 24)
    b(x+1, y+1, 70, 3, 26)
    b(x, y, 72, 2, 8)
    for u in range(x, x+72, 8):
        b(u+4, y+3, 2, 2, 13)
        b(u+4, y+3, 1, 1, 40)


def fern(d, x, y, shades):
    """Two tiers of fronds around a curled shoot, inside a 24 by 16 cell group."""
    shadow, mid, light = shades
    for i, tip in ((0, 7), (5, 3), (10, 0), (17, 5), (21, 9)):
        u, v = x+i, y+tip
        d.line((x+12, y+15, u, v+1), shadow, 3)
        d.line((x+12, y+14, u, v+1), mid)
        for h in range(3):
            a = u+(12-i)*h//5
            d.line((a-1, v+3*h+1, a+2, v+3*h), mid, 2)
            d.line((a, v+3*h, a+1, v+3*h), light)


def mushroom(d, x, y):
    """A pair of fluorescent caps casting a pool of light."""
    b = d.box
    d.ellipse((x, y+26, x+31, y+31), 50)
    for u, v, r in ((x+11, y+9, 11), (x+23, y+19, 7)):
        b(u-3, v+1, 7, y+29-v, 49)
        b(u-2, v+1, 4, y+28-v, 51)
        b(u-1, v+4, 2, y+22-v, 54)
        d.ellipse((u-r, v-r*3//4, u+r, v+4), 52, outline=49)
        d.ellipse((u-r+2, v-1, u+r-2, v+4), 54)
        b(u-r+2, v, 2*r-3, 1, 8)
        for s in (-4, 0, 4):
            b(u+s, v+1, 1, 3, 53)
            b(u+s, v-3, 2, 1, 55)
        b(u-2, v-5, 3, 2, 54)


def root(d, x, length):
    """Gnarled roots descend from a recurring rib in the ceiling."""
    b = d.box
    for dx, h in ((0, length), (20, 16), (39, 32)):
        u = x+dx
        d.polygon([(u, 0), (u+16, 0), (u+7, h-4), (u+6, h), (u+5, h-9)], 32)
        d.line((u+2, 0, u+5, h//2, u+6, h-6), 34, 2)
        d.line((u+6, 0, u+7, 9, u+6, h-6), 33)
        b(u+2, 0, 1, 6, 35)
    d.polygon([(x, 0), (x+62, 0), (x+40, 9), (x+24, 10),
               (x+12, 18), (x+7, 29)], 33)
    d.line((x+6, 20, x+21, 7, x+40, 6, x+54, 1), 34, 3)
    d.line((x+6, 19, x+21, 6, x+40, 5), 35)
    for i in range(3):
        v = x+24+8*i
        h = (23, 36, 16)[i]
        b(v+1, 8, 1, h, 50)
        for y in range(12, h+6, 8):
            b(v, y, 3, 3, 51)
            b(v+2, y+2, 3, 2, 52)
            b(v+3, y+2, 2, 1, 53)


def hollow(d):
    b = d.box
    b(0, 0, 320, 168, 48)
    b(0, 56, 320, 72, 56)
    b(0, 96, 320, 32, 57)
    for x in range(0, 320, 64):
        # Distant trunks seen through mist, behind the roots.
        for u in (x+8, x+40):
            b(u, 40, 8, 80, 48)
            b(u+2, 40, 2, 80, 49)
            d.polygon([(u+8, 76), (u+18, 67), (u+8, 83)], 48)
            d.polygon([(u, 92), (u-6, 85), (u, 99)], 48)
        for u in range(x, x+64, 16):
            d.ellipse((u, 106, u+23, 130), 49)
            d.ellipse((u+5, 112, u+22, 126), 50)
    b(0, 128, 320, 40, 48)
    for x in range(0, 320, 32):
        b(x, 128, 32, 2, 56)
        b(x+3, 130, 9, 1, 58)
        b(x+15, 134, 13, 1, 57)
    for x in (0, 128, 232, 296):
        # Bevelled ridges down the near side of the tree.
        for u, w, ink in ((0, 24, 32), (1, 20, 33), (2, 4, 34), (11, 5, 34),
                          (12, 1, 35), (17, 2, 32), (19, 3, 33)):
            b(x+u, 0, w, 168, ink)
        for y in range(16, 148, 32):
            d.line((x+3, y, x+8, y+10, x+11, y+10, x+11, y+19), 32)
            d.line((x+3, y+3, x+7, y+10), 35)
        d.polygon([(x+20, 144), (x+35, 164), (x+47, 167), (x+18, 167)], 33)
    # A fork of the middle trunk supports the second mossy branch.
    d.polygon([(143, 111), (154, 97), (182, 77), (213, 78),
               (173, 95), (151, 129)], 32)
    d.line((144, 117, 161, 98, 185, 84), 33, 6)
    d.line((144, 112, 161, 95, 183, 82), 34, 3)
    d.line((151, 100, 161, 93, 179, 82), 35)
    for x, length in ((8, 56), (72, 40), (136, 56), (200, 40), (264, 56)):
        root(d, x, length)
    # Hanging leaves interrupt the rhythm of the darker roots.
    for x, y in ((8, 24), (64, 8), (120, 32), (224, 8)):
        for dx, dy in ((1, 7), (9, 0), (17, 7)):
            u, v = x+dx, y+dy
            d.polygon([(u, v+1), (u+5, v), (u+8, v+5), (u+8, v+10),
                       (u+2, v+8)], 49)
            d.line((u, v, u+4, v+1, u+7, v+7), 50, 2)
            d.line((u+2, v+1, u+5, v+6), 51)
    for x, y in ((32, 48), (88, 72), (104, 48), (176, 40), (208, 104),
                 (16, 88), (56, 104), (120, 144), (184, 136), (280, 88)):
        d.ellipse((x, y, x+7, y+7), 50)
        b(x+2, y+2, 4, 4, 52)
        b(x+3, y+2, 2, 3, 55)
        b(x+3, y+3, 2, 1, 9)
    for x in (16, 88, 192, 264):
        mushroom(d, x, 136)
    for x in (0, 40, 120, 152, 224, 240, 296):
        fern(d, x, 152, (49, 51, 53))
    for x in range(0, 320, 16):
        b(x, 168, 16, 24, 32)
        b(x, 168, 16, 8, 49)
        b(x, 168, 16, 3, 51)
        b(x, 168, 16, 1, 54)
        b(x+2, 171, 4, 1, 52)
        b(x+8, 170, 4, 2, 53)
        b(x+13, 173, 2, 5, 49)
        b(x+6, 179, 6, 2, 33)
        b(x, 184, 5, 1, 34)
        b(x+3, 188, 8, 2, 33)



def wheel(d, x, y):
    """The same steel rim hangs on the wall as a spare."""
    d.ellipse((x, y, x+31, y+31), 1)
    d.ellipse((x+2, y+2, x+29, y+29), 54, outline=11)
    for dx, dy in ((12, 0), (11, 6), (6, 11), (0, 12), (6, -11), (11, -6)):
        d.line((x+16-dx, y+16-dy, x+16+dx, y+16+dy), 58)
    d.ellipse((x+14, y+14, x+18, y+18), 11)
    d.point((x+16, y+16), 1)


def bicycle(d, x):
    b = d.box
    for u in (x, x+48):
        wheel(d, u, 136)
    d.line(((x+16, 152), (x+28, 132), (x+56, 132), (x+36, 152),
            (x+16, 152)), 20, 3)
    d.line(((x+16, 151), (x+28, 131), (x+56, 131), (x+36, 151),
            (x+16, 151)), 29)
    for dx, dy, end in ((24, 123, 36), (53, 121, 64)):
        d.line((x+dx, dy, x+end, 152), 21, 3)
        d.line((x+dx+1, dy, x+end+1, 152), 6)
    b(x+15, 121, 17, 4, 1)
    b(x+16, 121, 14, 1, 12)
    d.line((x+48, 117, x+56, 117, x+53, 122), 11, 2)
    b(x+44, 116, 7, 3, 1)
    b(x+57, 123, 4, 4, 23)
    b(x+60, 123, 2, 4, 8)
    d.ellipse((x+31, 147, x+41, 157), 1, outline=12)
    d.line((x+36, 152, x+40, 158), 11, 2)
    b(x+38, 158, 7, 2, 1)


def workbench(d, x):
    b = d.box
    b(x, 120, 56, 48, 1)
    b(x+1, 120, 54, 6, 25)
    b(x+1, 120, 54, 2, 26)
    for y in range(128, 160, 8):
        for u in (x+4, x+28):
            b(u, y, 23, 7, 16)
            b(u, y, 23, 4, 17)
            b(u+8, y+2, 8, 3, 1)
            b(u+9, y+2, 6, 2, 26)
            b(u+10, y+2, 4, 1, 7)
    for u in (x+4, x+44):
        b(u, 162, 8, 6, 24)
    for u in (x+5, x+32):
        b(u, 108, 11, 12, 16)
        b(u+1, 109, 4, 11, 18)
        b(u-1, 107, 12, 2, 12)
        for i, ink in enumerate((21, 26, 20)):
            d.line((u+2+3*i, 111, u-2+6*i, 96+i*3), ink, 2)


def workshop(d):
    b = d.box
    b(0, 0, 320, 168, 54)
    for y in range(0, 168, 8):
        for x in range(-8*(y//8 % 2), 320, 16):
            b(x, y, 15, 7, 55)
            b(x+1, y+1, 13, 1, 56)
    for x in range(0, 320, 80):
        b(x, 0, 8, 168, 1)
        b(x+1, 0, 5, 168, 24)
        b(x+1, 0, 1, 168, 25)
    b(0, 0, 320, 8, 1)
    b(0, 2, 320, 3, 24)
    # Lamps with a pool of warm reflected light on the brickwork.
    for x in (24, 184):
        b(x+15, 0, 2, 24, 1)
        d.ellipse((x+1, 21, x+30, 47), 56)
        d.ellipse((x+6, 22, x+25, 41), 57)
        d.ellipse((x+11, 23, x+20, 34), 8)
        d.ellipse((x+3, 16, x+28, 29), 1)
        d.ellipse((x+5, 16, x+26, 28), 16)
        b(x+10, 18, 8, 2, 18)
        b(x+1, 25, 30, 4, 1)
        b(x+3, 28, 26, 2, 26)
        b(x+6, 29, 20, 1, 8)
    for x in (16, 256):
        # A row of three open-ended spanners and two screwdrivers.
        b(x, 56, 56, 32, 1)
        b(x+2, 58, 52, 28, 16)
        b(x+3, 59, 50, 1, 17)
        for i in range(3):
            u = x+8+10*i
            b(u, 66, 3, 16-2*i, 12)
            b(u, 66, 1, 15-2*i, 10)
            d.ellipse((u-3, 61, u+5, 69), 11)
            b(u-1, 61, 5, 5, 16)
            d.ellipse((u-2, 77-i*2, u+4, 83-i*2), 11)
            b(u, 79-i*2, 3, 3, 16)
        for u, col in ((x+38, 21), (x+46, 26)):
            b(u+1, 63, 2, 19, 11)
            b(u, 62, 4, 10, col)
            b(u, 63, 1, 7, 7)
        workbench(d, x)
    for x in (96, 128):
        b(x+15, 8, 2, 18, 12)
        wheel(d, x, 24)
    # A tarnished brass clock over the tool shelf.
    d.ellipse((96, 64, 127, 95), 1)
    d.ellipse((97, 65, 126, 94), 25, outline=26)
    d.ellipse((99, 67, 124, 92), 16, outline=24)
    for dx, dy in ((10, 0), (9, 5), (5, 9), (0, 10), (5, -9), (9, -5)):
        for sign in (-1, 1):
            b(111+sign*dx, 79+sign*dy, 2, 2, 26)
    d.line((106, 76, 112, 80, 119, 73), 10, 2)
    b(111, 79, 2, 2, 23)
    bicycle(d, 160)
    for x in range(0, 320, 16):
        for y in (168, 176, 184):
            b(x, y, 15, 7, 12)
            b(x, y, 15, 1, 11 if y == 168 else 58)
            b(x+1, y+1, 14, 4, 58)


def planter(d, x, y):
    b = d.box
    for i, ink in enumerate((13, 24, 25)):
        d.polygon([(x+i, y), (x+31-i, y), (x+26-i, y+23-i),
                   (x+5+i, y+23-i)], ink)
    d.line((x+5, y+5, x+8, y+19), 26, 3)
    d.line((x+25, y+5, x+23, y+21), 24, 4)
    b(x, y, 32, 7, 24)
    b(x+1, y+1, 30, 4, 25)
    b(x+2, y+1, 22, 1, 26)
    b(x+4, y+2, 6, 2, 26)
    b(x+1, y+8, 29, 1, 7)
    for u in range(x+6, x+29, 5):
        d.line((u, y+8, u-2, y+11, u-4, y+8), 7)


def citrus(d, x):
    b = d.box
    b(x+21, 112, 6, 36, 24)
    b(x+22, 118, 2, 30, 25)
    d.line((x+10, 112, x+24, 138, x+40, 116), 24, 3)
    for u, v in ((14, 111), (32, 111), (24, 94), (14, 100), (35, 101)):
        d.ellipse((x+u-12, v-11, x+u+12, v+12), 48)
        d.ellipse((x+u-11, v-10, x+u+11, v+7), 49)
        d.ellipse((x+u-9, v-10, x+u+9, v+3), 50)
        for i in (-6, -1, 4):
            d.line((x+u+i, v-7, x+u+i+4, v-4), 51, 2)
            d.line((x+u+i, v-7, x+u+i+2, v-6), 52)
    for u, v in ((12, 97), (10, 111), (24, 102), (35, 95), (32, 113)):
        d.ellipse((x+u-4, v-4, x+u+4, v+4), 20)
        d.ellipse((x+u-4, v-4, x+u+3, v+2), 22)
        d.ellipse((x+u-3, v-4, x+u+1, v), 23)
        b(x+u-2, v-3, 2, 1, 8)
        d.line((x+u, v-4, x+u+4, v-6), 52, 2)
    planter(d, x+8, 144)


def hanging(d, x):
    for u in (x+2, x+29):
        d.line((x+16, 5, u, 32), 48)
    planter(d, x, 32)
    fern(d, x+4, 16, (48, 50, 52))
    for u, v in ((x+6, 26), (x+16, 17), (x+24, 24)):
        d.ellipse((u-3, v-3, u+3, v+3), 21, outline=20)
        d.box(u-1, v-2, 3, 4, 29)
        d.box(u, v, 2, 1, 8)


def orangery(d):
    b = d.box
    b(0, 0, 320, 168, 54)
    b(0, 32, 320, 64, 55)
    b(0, 64, 320, 32, 56)
    b(0, 96, 320, 72, 58)
    for x in range(-32, 320, 64):
        d.ellipse((x, 65, x+63, 130), 59)
        d.ellipse((x+22, 79, x+76, 134), 58)
    for x in range(0, 320, 16):
        d.ellipse((x, 92, x+22, 116), 50)
        d.ellipse((x+4, 101, x+27, 128), 49)
    for x in range(0, 320, 40):
        d.line((x+21, 14, x+10, 25), 55, 3)
        d.line((x+26, 14, x+18, 22), 55)
        b(x, 0, 3, 112, 49)
        b(x+3, 0, 1, 112, 56)
    for y in (0, 32, 72, 112):
        b(0, y, 320, 4, 49)
        b(0, y, 320, 1, 52)
    b(0, 112, 320, 56, 48)
    for x in range(0, 320, 16):
        b(x, 112, 16, 3, 49)
        b(x, 112, 16, 1, 58)
        b(x, 124, 15, 41, 49)
        b(x+1, 125, 14, 40, 48)
    for x in (16, 192, 264):
        citrus(d, x)
    for x in (56, 136):
        hanging(d, x)
    for x in (88, 120, 152, 240):
        planter(d, x, 144)
        fern(d, x+4, 128, (49, 51, 53))
    for x in (104, 168, 256):
        for dx, dy in ((-6, 0), (2, -3), (6, 4)):
            u, v = x+dx, 132+dy
            d.ellipse((u-3, v-3, u+3, v+3), 20)
            d.ellipse((u-3, v-3, u+2, v+2), 21)
            b(u-2, v-2, 4, 2, 29)
            b(u-1, v-1, 2, 2, 8)
    for x in range(0, 320, 16):
        for y in (168, 176, 184):
            b(x, y, 16, 8, 24)
            b(x, y, 15, 7, 25)
            b(x+1, y+1, 13, 5, 26)
            b(x, y, 16, 1, 8 if y == 168 else 7)
            d.line((x+5, y+3, x+7, y+1, x+10, y+3, x+7, y+5, x+5, y+3), 25)


def room(n):
    im = Image.new('L', (320, 192), 1)
    d = Painter(im)
    {1: hollow, 2: workshop, 4: orangery}[n](d)
    threshold(d, n)
    for x, y in SHELVES:
        ledge(d, n, x, y)
    return im


def fish_cells(im):
    """Each pickup has a different backdrop. Keep its four poses together."""
    for x, y in TREASURE:
        for phase in range(4):
            fish = cellar.fish(phase)
            # The cellar's dark backdrop and the fish's eye both use pen 1.
            mask = fish.point(lambda pen: 0 if pen == 1 else 255)
            mask.paste(255, (12, 2, 14, 4))
            cel = im.crop((x, y, x+16, y+8))
            cel.paste(fish, (0, 0), mask)
            for u in (0, 8):
                yield cel.crop((u, 0, u+8, 8)).tobytes()


def pack(n):
    """Up to 288 FCM glyphs, then 24 complete screen rows of 40 words."""
    im = room(n)
    tiles = {}
    out = bytearray()
    for y in range(0, 192, 8):
        for x in range(0, 320, 8):
            glyph = im.crop((x, y, x+8, y+8)).tobytes()
            index = tiles.setdefault(glyph, len(tiles))
            out.extend(struct.pack('<H', 0x1000+index))
    assert len(tiles) <= 264, len(tiles)
    return b''.join(tiles).ljust(264*64, b'\x00')+b''.join(fish_cells(im))+out


def exterior(image, n, x):
    """A cat-sized gap in the scenery. Limit edits to 4x4 FCM cells."""
    assert x % 8 == 0
    im = image.crop((x, 712, x+32, 744))
    d = Painter(im)
    b = d.box
    if n == 1:
        # Split in an old root, picked out by a pair of fireflies.
        for r, ink in ((15, 32), (14, 34), (12, 33), (10, 32), (9, 48)):
            d.ellipse((16-r, 19-r, 16+r, 19+r), ink)
            b(16-r, 19, r*2+1, 13, ink)
        d.line((2, 22, 4, 12, 10, 7, 16, 5), 35)
        d.line((19, 7, 25, 10, 28, 17), 24, 2)
        d.line((2, 10, 12, 2, 23, 3), 49, 3)
        d.line((2, 10, 12, 2, 22, 3), 51)
        b(7, 5, 5, 1, 53)
        b(13, 1, 3, 1, 52)
        for u, v in ((11, 20), (17, 16)):
            b(u, v, 3, 3, 50)
            b(u+1, v+1, 1, 1, 55)
    elif n == 2:
        # Recessed grate with an open centre in the wooden siding.
        b(0, 9, 32, 21, 1)
        b(1, 10, 30, 19, 58)
        b(2, 11, 28, 17, 54)
        b(6, 12, 20, 17, 1)
        for u in (2, 26):
            for v in range(12, 28, 4):
                b(u, v, 4, 2, 12)
                b(u+1, v, 3, 1, 11)
        b(2, 10, 28, 1, 11)
        b(6, 11, 20, 1, 12)
    elif n == 4:
        # Cold frame with a propped lid among the roses.
        b(0, 15, 32, 17, 48)
        b(1, 16, 30, 16, 25)
        b(3, 17, 26, 15, 24)
        b(5, 18, 22, 14, 48)
        b(7, 19, 18, 11, 1)
        d.polygon([(3, 10), (28, 10), (31, 16), (0, 16)], 48)
        d.polygon([(4, 11), (27, 11), (29, 15), (2, 15)], 58)
        b(15, 11, 2, 5, 49)
        b(2, 15, 28, 1, 52)
        for u in (8, 21):
            d.line((u, 12, u-2, 14), 55, 2)
    else:
        raise ValueError(n)
    b(7, 28, 18, 2, 24)
    b(9, 28, 14, 1, 25)
    b(12, 27, 8, 1, 26)
    b(13, 26, 3, 1, 25)
    image.paste(im, (x, 712))
