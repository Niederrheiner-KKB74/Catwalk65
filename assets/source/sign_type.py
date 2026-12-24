"""Hand-set type for the 320-pixel picture strip.

The main face has twelve scan lines plus accents and a one-line shade.
Keep the counters open and draw diagonal stems at single-pixel steps.
Each hex row is the left-aligned set of lit columns within the given width.
"""

CAPS = {
    'A': (10, '030 078 078 0cc 0cc 186 186 1fe 303 303 303 303'),
    'B': (9, '1fc 1fe 183 183 186 1fc 1fe 183 183 183 1fe 1fc'),
    'D': (10, '3f8 3fc 30e 307 303 303 303 303 307 30e 3fc 3f8'),
    'E': (8, 'ff ff c0 c0 c0 fe fe c0 c0 c0 ff ff'),
    'F': (8, 'ff ff c0 c0 c0 fe fe c0 c0 c0 c0 c0'),
    'G': (10, '0fc 1fe 387 303 300 300 31f 31f 303 387 1ff 0fb'),
    'H': (9, '183 183 183 183 183 1ff 1ff 183 183 183 183 183'),
    'I': (4, 'f 6 6 6 6 6 6 6 6 6 6 f'),
    'L': (8, 'c0 c0 c0 c0 c0 c0 c0 c0 c0 c0 ff ff'),
    'N': (10, '303 383 3c3 3c3 363 333 333 31b 30f 30f 307 303'),
    'O': (10, '0fc 1fe 387 303 303 303 303 303 303 387 1fe 0fc'),
    'P': (9, '1fc 1fe 183 183 183 183 1fe 1fc 180 180 180 180'),
    'R': (9, '1fc 1fe 183 183 183 1fe 1fc 198 18c 18e 187 183'),
    'S': (9, '07c 0fe 187 180 1c0 0fc 03e 007 003 1c3 0fe 07c'),
    'T': (10, '3ff 3ff 030 030 030 030 030 030 030 030 030 030'),
    'U': (10, '303 303 303 303 303 303 303 303 303 387 1fe 0fc'),
    'V': (10, '303 303 303 303 186 186 186 0cc 0cc 078 078 030'),
    'W': (14, '3003 3003 3003 30c3 31e3 19e6 19e6 1b36 0f3c 0f3c 0e1c 060c'),
    'Z': (9, '1ff 1ff 007 00e 01c 038 070 0e0 1c0 180 1ff 1ff'),
}

# An independent face for the numbered chapter seals, 17 by 23.
FIGURES = {
    '2': '01fc0 07ff0 0fff8 1f07c 1c03e 0001e 0001e 0001e 0003e 0007c 000f8 001f0 003e0 007c0 00f80 01f00 03e00 07c00 0f800 1f007 1ffff 1ffff 1ffff',
    '3': '03fe0 0fff8 0fffc 1e03e 0001e 0001e 0001e 0003e 0007c 007f8 007e0 007f8 0007c 0003e 0001f 0000f 0000f 0001f 1c03e 1f07e 0fffc 07ff8 01fe0',
    '4': '00078 000f8 001f8 003f8 00778 00e78 01c78 03878 07078 0e078 1c078 1c078 1c078 1ffff 1ffff 1ffff 00078 00078 00078 00078 00078 001fe 001fe',
}


def pixels(width, rows):
    for y, row in enumerate(rows.split()):
        mask = int(row, 16)
        assert mask < 1 << width
        for x in range(width):
            if mask & (1 << (width-1-x)):
                yield x, y


def emboss(d, points, top, gold=False):
    for x, y in points:
        d.box(x-1, y-1, 3, 5, 1)
    for x, y in points:
        d.point((x, y+2), 24)
    for x, y in points:
        d.point((x, y+1), 25 if gold else 35)
    for x, y in points:
        if gold:
            ink = 9 if y-top < 2 else 8 if y-top < 10 else 47 if y-top < 19 else 22
        else:
            ink = 42 if y-top < 2 else 41 if y-top < 8 else 8 if y-top < 11 else 7
        d.point((x, y), ink)


def number(d, digit):
    emboss(d, [(22+x, 20+y) for x, y in pixels(17, FIGURES[digit])], 20, True)


def lettering(d, name):
    offset, top = 0, 26
    points = []
    for c in name:
        if c == ' ':
            offset += 6
            continue
        base = {'Ä':'A', 'Ö':'O'}.get(c, c)
        width, rows = CAPS[base]
        if base != c:
            points.extend((offset+i, top-j) for i in (1, 2, 7, 8) for j in (3, 4))
        points.extend((offset+x, top+y) for x, y in pixels(width, rows))
        offset += width+2
    assert offset <= 192
    left = 161-offset//2
    emboss(d, [(left+x, y) for x, y in points], top)
