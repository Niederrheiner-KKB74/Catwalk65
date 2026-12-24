"""Native FCM artwork for the short stops on Ami's journey."""
import struct

from PIL import Image
import ami_rrb
import toffi
import title
from facades import Painter


# The four animated tiles lie in a single row of every card.
PAWS = (18, 19, 20, 21)
SPECIAL = tuple(6*40+i for i in PAWS)
CARDS = (
    ('KAPITEL  2 / 4', 'HINTERHÖFE'),
    ('KAPITEL  3 / 4', 'STRASSE'),
    ('KAPITEL  4 / 4', 'GÄRTEN'),
    ('WEITER AM START', 'LEBEN VERLOREN'),
    ('WEITER AM KORB', 'LEBEN VERLOREN'),
    ('WEITER AM START', 'ZEIT ABGELAUFEN'),
    ('WEITER AM KORB', 'ZEIT ABGELAUFEN'),
    ('AMI GIBT NICHT AUF', 'SPIEL VORBEI'),
    ('AMI UND TOFFI', 'WIEDER ZU HAUSE'),
)


def lettering(d, name):
    """Raised ivory letters, with a warm bevel along the baseline."""
    x = 161 - 6*len(name)
    for shadow in (True, False):
        for k, char in enumerate(name):
            for j, bits in enumerate(bytes.fromhex(title.LETTERS[char])):
                for i in range(5):
                    if bits & (16 >> i):
                        u, v = x + k*12 + i*2, 24 + j*2
                        if shadow:
                            d.box(u-1, v-1, 4, 6, 1)
                        else:
                            d.box(u, v+2, 2, 2, 25)
                            d.box(u, v, 2, 2, 41 if j < 5 else 8)


def footsteps(step):
    image = Image.new('L', (32, 8), 2)
    d = Painter(image)
    for i in range(4):
        x, y = 8*i, 1 if i % 2 == 0 else 0
        for j, bits in enumerate((0x14, 0x55, 0x41, 0x1c, 0x3e, 0x3e, 0x14)):
            for k in range(7):
                if bits & (1 << k):
                    d.point((x+k, y+j), (8 if i+1 == step else 26) if i < step else 3)
    return image


def face(d, x, y, cat=False):
    mask, ink = (toffi.FACE, toffi.INK) if cat else (ami_rrb.MASK, ami_rrb.INK)
    for j, row in enumerate(mask):
        for i, pixel in enumerate(row):
            if pixel != '.':
                d.box(x+2*i, y+2*j, 2, 2, ink[pixel])


def rosette(d, x):
    for radius, colour in ((25, 1), (23, 26), (22, 8), (21, 2), (19, 30)):
        d.ellipse((x-radius, 31-radius, x+radius, 31+radius), colour)
    for k in (x-21, x+21):
        title.star(d, k, 31, 2)


def heart(d, x, y):
    for j, width in enumerate((5, 9, 11, 12, 12, 12, 12, 11, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1)):
        gap = (4, 2, 1, 1)[j] if j < 4 else 0
        for side in (-1, 1):
            for k in range(gap, width+1):
                colour = 20 if k == width or j > 14 else 21 if j > 7 else 6
                d.point((x+side*k, y+j), colour)
    d.box(x-7, y+3, 4, 2, 9)
    d.box(x-9, y+5, 2, 3, 9)


def window(d, x, y, shade):
    d.box(x-1, y-1, 10, 14, 1)
    d.box(x, y, 8, 12, shade)
    d.box(x, y, 8, 3, 26 if shade == 8 else 15)
    d.box(x+3, y, 2, 12, 2)
    d.box(x, y+5, 8, 1, 2)
    d.box(x-2, y+12, 12, 2, 11)


def houses(d, x, street):
    # The roofline and shop sit behind the dark edge of the frame.
    b = d.box
    for i, height in enumerate((28, 17) if street else (17, 26)):
        u = x+i*32
        b(u, height, 32, 60-height, 24 if i else 3)
        b(u+5, height-8, 5, 8, 13)
        b(u+4, height-9, 7, 2, 25)
        b(u, height-3, 32, 3, 1)
        b(u, height-4, 32, 1, 5)
        for j in range(2):
            window(d, u+4+j*16, height+3, 8 if i == j else 18)
        b(u, height+18, 32, 2, 1)
        for j in range(2):
            window(d, u+4+j*16, height+22, 18 if i == j else 8)
    if street:
        b(x+6, 46, 52, 16, 16)
        for i in range(13):
            b(x+6+i*4, 46, 4, 6, 9 if i%2 else 21)
            b(x+6+i*4, 50, 4, 3, 7 if i%2 else 20)
        for i in range(3):
            b(x+8+i*16, 54, 14, 5, 8)
            b(x+8+i*16, 55, 14, 4, 26)
    else:
        d.line((x, 27, x+16, 33, x+40, 35, x+63, 26), 1)
        for i, colour in enumerate((9, 5, 19)):
            u = x+14+i*13
            y = (33, 35, 34)[i]
            b(u, y, 9, 10, colour)
            b(u, y+7, 9, 1, 3)
            b(u, y-1, 1, 3, 25)
            b(u+7, y-1, 1, 3, 25)


def garden(d, x):
    b = d.box
    for y, start, count, colour in ((45, 0, 6, 16), (53, 1, 5, 17)):
        for i in range(count):
            u = x+start+i*12
            d.ellipse((u, y-6-i%3*3, min(x+63, u+14), y+12), colour)
    for y in (45, 54):
        b(x, y, 64, 3, 25)
    for i in range(6):
        u = x+3+10*i
        b(u, 39, 5, 22, 26)
        b(u, 39, 2, 20, 8)
        b(u+1, 37, 3, 3, 7)
        b(u+2, 36, 1, 2, 8)
    for i, (off, y) in enumerate(((8, 48), (22, 26), (42, 42), (55, 31))):
        u = x+off
        b(u-1, y, 3, 60-y, 16)
        b(u, y, 1, 60-y, 19)
        for sign in (-1, 1):
            v = y+8+(sign+1)*2
            d.polygon([(u, v+4), (u+sign*2, v), (u+sign*7, v-1), (u+sign*4, v+4)], 18)
        for dx, dy in ((0,-3), (0,3), (3,0), (-3,0)):
            b(u+dx-2, y+dy-2, 5, 5, (6, 21, 9, 5)[i])
            b(u+dx-1, y+dy-2, 3, 1, 8)
        b(u-2, y-2, 5, 5, 24)
        b(u-1, y-1, 3, 3, 23)


def scene(card, step=0):
    caption, name = CARDS[card-1]
    image = Image.new('L', (320, 64), 2)
    d = Painter(image)
    b = d.box
    for i in range(2):
        x = i*256
        b(x, 0, 64, 64, 1)
        for y in range(30):
            w = min(21, 2+y, 2+(y*2)//3)
            b(x+(0 if i else 64-w), y+2, w, 60-2*y, 2)
    for x, y, r in ((9, 14, 1), (25, 9, 0), (50, 8, 2), (60, 21, 1),
                    (55, 47, 1), (39, 54, 2), (86, 13, 1), (71, 50, 2)):
        title.star(d, x, y, r)
        title.star(d, 319-x, y, r)
    if card <= 3:
        # The chapter number sits on the left. A glimpse of the next
        # destination fills the opposite end of the little panorama.
        rosette(d, 30)
        for j, bits in enumerate(bytes.fromhex(title.LETTERS[str(card+1)])):
            for k in range(5):
                if bits & (16 >> k):
                    b(21+k*4, 20+j*4, 4, 4, 25)
                    b(21+k*4, 18+j*4, 4, 4, 8 if j < 5 else 47)
        if card == 3:
            garden(d, 256)
        else:
            houses(d, 256, card == 2)
    else:
        rosette(d, 30)
        rosette(d, 289)
        face(d, 14, 16)
        if card == 9:
            face(d, 270, 16, True)
        elif card in (6, 7):
            # A brass clock, both hands at twelve.
            d.ellipse((276, 18, 302, 44), 25)
            d.ellipse((277, 19, 301, 43), 8)
            for x, y in ((289, 21), (289, 41), (279, 31), (299, 31)):
                b(x-1, y-1, 3, 3, 26)
            b(288, 22, 2, 10, 1)
            b(287, 30, 4, 4, 20)
        else:
            heart(d, 289, 23)
            if card == 8:
                for j in range(17):
                    b(288+abs(j%6-3)-1, 23+j, 3, 1, 30)
    x = 161-4*len(caption)
    title.label(d, x, 10, caption, 47)
    for u in (x-19, 320-x+18):
        title.star(d, u, 13, 2)
    lettering(d, name)
    for x in (88, 184):
        b(x, 51, 48, 1, 31)
        b(x+16, 51, 16, 1, 26)
    image.paste(footsteps(step), (144, 48))
    for y in (0, 60):
        for j, colour in enumerate((1, 25, 8, 1)):
            b(0, y+j, 320, 1, colour)
    return image


def pack(gen, art_cells):
    """Reuse the gaps after the pickup cells and before the reed path."""
    ids = {}
    maps = bytearray()
    for card in range(1, 10):
        image = scene(card)
        # Map the animated cells separately. Reuse an existing solid tile
        # for their placeholders, so no inaccessible art enters the bank.
        image.paste(2, (144, 48, 176, 56))
        words = art_cells(image, ids)
        for i, pos in enumerate(SPECIAL):
            words[pos] = i-4
        maps.extend(struct.pack('<320H', *(0x484+w for w in words)))
    frames = b''.join(footsteps(step).crop((x, 0, x+8, 8)).tobytes()
                      for step in range(5) for x in range(0, 32, 8))
    atlas = frames[:256] + b''.join(ids)
    assert 0x7bc0 < len(atlas) <= 0xd600, len(atlas)//64
    for name, tiles in (('loft', atlas[:0x7bc0]), ('rose', atlas[0x7bc0:])):
        path = gen/(name+'.bin')
        assert path.stat().st_size == 0x8400
        with path.open('ab') as stream:
            stream.write(tiles)
    print(f'Postcards: {len(atlas)//64} FCM tiles, {9*320} map words, 5 paw frames')
    return maps.ljust(0x2000, b'\0') + frames
