"""Garden swing. A static timber frame and sparse 8x8 FCM overlays."""
import math

from facades import Painter
from yards import rose, spray


_PIVOT = (840, 544)
_LENGTH = 126
_LIMIT = math.asin(80 / _LENGTH)
_WINDOW = (736, 544, 944, 680)


def _frame(image):
    """The right post rests on the raised deck, the left on a stone footing."""
    d = Painter(image)
    b = d.box
    for x, side, bottom in ((736, 1, 736), (944, -1, 672)):
        # Weathered posts and timber stays behind the crossbar.
        b(x-6, 529, 12, bottom-529, 13)
        b(x-5, 530, 10, bottom-531, 24)
        b(x-4, 530, 6, bottom-531, 25)
        b(x-4, 530, 2, bottom-531, 26)
        for y in range(551, bottom-16, 32):
            b(x-1, y+1, 1, 11, 24)
            b(x, y, 1, 6, 26)
            b(x-3, y+12, 1, 3, 25)
        for i in range(34):
            u, v = x+side*(4+i), 570-i
            b(u, v, 1, 11, 13)
            b(u, v+2, 1, 7, 24)
            b(u, v+2, 1, 4, 25)
            b(u, v+2, 1, 1, 26)
        for y in (570, bottom-11):
            b(x-7, y, 14, 7, 13)
            b(x-6, y+1, 12, 4, 17)
            b(x-6, y+1, 9, 1, 18)
            for dx in (-4, 2):
                b(x+dx, y+2, 2, 2, 23)
                b(x+dx, y+2, 1, 1, 9)

    b(728, 736, 17, 8, 13)
    b(729, 736, 15, 6, 12)
    b(729, 736, 15, 2, 11)
    b(730, 736, 8, 1, 39)
    # The beam has a shaded cap, unlike the bright walkable ledges.
    b(728, 528, 224, 13, 13)
    b(729, 529, 222, 10, 24)
    b(729, 529, 222, 7, 25)
    b(729, 529, 222, 2, 26)
    for u in range(730, 932, 24):
        b(u+3, 534, 12, 1, 24)
        b(u+7, 533, 4, 1, 26)
        b(u+17, 532, 3, 1, 26)
    for x in (820, 860):
        # Brass hangers meet the first rope pixels on the next tile row.
        b(x-5, 528, 10, 14, 13)
        b(x-4, 529, 8, 11, 17)
        b(x-3, 529, 2, 9, 18)
        b(x-1, 532, 3, 3, 13)
        b(x-1, 532, 2, 2, 10)
        b(x-3, 538, 6, 6, 13)
        b(x-2, 539, 4, 4, 23)
        b(x-2, 539, 1, 2, 9)
        b(x-1, 540, 2, 2, 13)
    for x, side in ((736, 1), (944, -1)):
        # A climbing rose winds around each post and onto the crossbar.
        for y in range(584, 641, 24):
            spray(d, x-8, y+8, False)
            spray(d, x-8, y)
        for i in range(3):
            u = x+i*side*15
            spray(d, u-8, 528+i, i != 1)
            rose(d, u-4, 530+i*2)
        rose(d, x-4, 612)


def _draw(d, x, y):
    """Two equal-length ropes keep the seat level through the entire arc."""
    b = d.box
    cx = _PIVOT[0] - _WINDOW[0]
    for side in (-20, 20):
        for row in range(y):
            u = cx + side + round((x-cx)*row/y)
            b(u-1, row, 1, 1, 13)
            b(u, row, 1, 1, 8 if row % 4 else 26)
    left = x-24
    b(left, y, 48, 6, 13)
    b(left, y, 48, 2, 9)
    b(left+1, y+2, 46, 1, 23)
    b(left+1, y+3, 46, 2, 20)
    b(left+10, y+3, 28, 1, 21)
    for side in (-20, 20):
        b(x+side-2, y+1, 4, 5, 13)
        b(x+side-1, y+1, 2, 4, 26)
        b(x+side-1, y+2, 2, 2, 8)


def pack(image):
    """Draw the fixed support and return the 64 left-to-right half-cycle poses.

    Collision and art use the same integer seat centre and top. Each overlay
    replaces only cells that changed, including the actual garden under the
    moving pixels so a rope can pass in front of foliage or a distant cloud.
    """
    assert image.mode == 'L' and image.size == (4096, 768)
    _frame(image)
    base = image.crop(_WINDOW)
    tiles = []
    for y in range(0, base.height, 8):
        for x in range(0, base.width, 8):
            box = (x, y, x+8, y+8)
            tiles.append((box, base.crop(box).tobytes()))
    poses = []
    for i in range(64):
        angle = -_LIMIT * math.cos(math.pi*i/63)
        cx = _PIVOT[0] + round(_LENGTH*math.sin(angle))
        top = _PIVOT[1] + round(_LENGTH*math.cos(angle))
        frame = base.copy()
        _draw(Painter(frame), cx-_WINDOW[0], top-_WINDOW[1])
        cells = []
        for box, original in tiles:
            tile = frame.crop(box).tobytes()
            if tile != original:
                cells.append((box[0]+_WINDOW[0], box[1]+_WINDOW[1], tile))
        assert 760 <= cx <= 920 and 641 <= top <= 670 and len(cells) <= 61
        poses.append((cx, top, cells))
    return poses
