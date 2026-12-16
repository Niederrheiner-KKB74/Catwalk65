"""Ami's street, drawn at native resolution. Reuse Stage 1's font and icons."""
from pathlib import Path
import struct
import sys

from PIL import Image, ImageDraw

SRC = Path(__file__).resolve().parents[2] / 'src/street'
OUT = Path(sys.argv[1])
# Three one-way awnings (left tile, right exclusive, top) and puddle X in px.
# Keep the first four routes. Only the last house has a heart door.
STREET = [
    ([(8, 17, 18), (20, 28, 14), (31, 37, 18)], 216),
    ([(5, 11, 19), (14, 20, 15), (24, 30, 11)], 144),
    ([(6, 12, 17), (16, 23, 13), (27, 34, 17)], 192),
    ([(6, 13, 18), (16, 22, 14), (25, 31, 18)], 168),
    ([(7, 14, 17), (17, 24, 12), (28, 36, 16)], 232),
    ([(5, 12, 16), (15, 22, 13), (26, 34, 18)], 152),
    ([(8, 14, 18), (18, 26, 15), (29, 36, 11)], 200),
    ([(6, 13, 17), (16, 23, 12), (26, 32, 16)], 176),
]
# Wall shadow, midtone, lit edge, shutter. Dusk palette from street.py.
PAINT = [(27, 28, 29, 16), (24, 25, 26, 13), (2, 17, 18, 1),
         (3, 4, 5, 27)]
WIDTH = len(STREET) * 320
world = Image.new('P', (WIDTH, 200), 1)
draw = ImageDraw.Draw(world)


def box(x, y, w, h, color):
    draw.rectangle((x, y, x+w-1, y+h-1), color)


def sky(x, n):
    for row, color in enumerate([30, 3, 31, 4, 5, 6, 7, 7, 7, 6, 6, 5, 4]):
        box(x, 8+row*8, 320, 8, color)
    for dx, y in [(21, 20), (93, 26), (154, 14), (196, 23), (275, 16), (303, 30)]:
        box(x+dx-1, y, 3, 1, 8)
        box(x+dx, y-1, 1, 3, 8)
    for dx, y in [(128, 45), (168, 37), (96, 51)]:
        box(x+dx, y, 24, 2, 6)
        box(x+dx+5, y-2, 9, 2, 6)
    if n in (0, 4, 7):
        draw.ellipse((x+144, 56, x+175, 87), 8)
    for i in range(20):
        u, y = x+16*i, 80+8*((n+i) % 4)
        box(u, y, 16, 176-y, 4)
        box(u+3, y-4, 4, 4, 4)
        for v in range(y+4, 131, 8):
            box(u+3, v, 3, 3, 6)
            box(u+10, v, 3, 3, 5)
    box(x, 128, 320, 48, 30)
    for u in range(x, x+320, 8):
        box(u, 145, 7, 31, 2)
        box(u, 145, 7, 2, 31)


def window(x, y, lit, shutter, flowers):
    # Recessed double sash, open shutters and stone sill.
    box(x-8, y, 48, 40, shutter)
    for u in (x-7, x+33):
        for v in range(y+3, y+38, 4):
            box(u, v, 6, 1, 30)
    box(x, y, 32, 40, 1)
    box(x+2, y+2, 28, 36, 24)
    box(x+3, y+3, 26, 34, 7 if lit else 17)
    box(x+3, y+3, 26, 8, 8 if lit else 18)
    for u in (x+3, x+25):
        box(u, y+14, 4, 23, 22 if lit else 16)
    box(x+15, y+2, 2, 36, 1)
    box(x+2, y+11, 28, 3, 1)
    box(x-3, y+40, 38, 4, 1)
    box(x-3, y+40, 38, 2, 10)
    if flowers:
        box(x, y+34, 32, 7, 13)
        box(x, y+35, 32, 3, 25)
        for i in range(5):
            u, v = x+2+6*i, y+29+(i % 2)*2
            box(u-1, v+1, 6, 4, 17)
            box(u, v, 3, 3, 19)
            box(u+2, v-2, 3, 3, 21 if i % 2 else 23)


def facade(x, w, roof, style, n):
    dark, wall, edge, shutter = PAINT[style]
    box(x, roof, w, 176-roof, dark)
    box(x+4, roof, w-8, 168-roof, wall)
    for y in range(roof+24, 168, 16):
        for u in range(x+8, x+w-16, 32):
            box(u, y, 7, 2, dark)
            box(u+8, y+3, 5, 2, edge)
    # Chimney, slate courses, eaves, masonry bands and downpipe.
    box(x+24, roof-16, 16, 16, dark)
    box(x+22, roof-16, 20, 3, 1)
    box(x+24, roof-13, 3, 13, edge)
    box(x, roof, w, 20, 1)
    for y in range(roof+2, roof+16, 4):
        box(x+2, y, w-4, 3, 30)
        for u in range(x+4, x+w-4, 8):
            box(u, y, 1, 2, 3)
    box(x, roof+16, w, 2, edge)
    box(x, 104, w, 4, dark)
    box(x, 104, w, 1, edge)
    for u in (x+2, x+w-6):
        box(u, roof+20, 4, 156-roof, 1)
        box(u+1, roof+20, 1, 156-roof, 11)
    for i, u in enumerate((x+16, x+w-48)):
        window(u, roof+24, (i+n) % 3 != 1, shutter, i == n % 2)
        window(u, 120, i != n % 2, shutter, False)
    box(x, 168, w, 8, 2)
    box(x, 168, w, 2, dark)


def lantern(x):
    box(x+6, 96, 4, 80, 1)
    box(x+7, 99, 1, 72, 11)
    box(x+3, 169, 10, 7, 1)
    box(x+6, 84, 4, 5, 1)
    box(x, 89, 16, 3, 1)
    box(x+1, 92, 14, 19, 1)
    box(x+3, 93, 10, 14, 23)
    box(x+5, 94, 6, 10, 9)


def door(x):
    box(x, 104, 48, 72, 1)
    box(x+3, 107, 42, 69, 25)
    box(x+6, 110, 36, 66, 24)
    box(x+8, 112, 32, 64, 25)
    box(x+9, 114, 30, 26, 8)
    box(x+23, 114, 2, 26, 24)
    box(x+9, 125, 30, 2, 24)
    box(x+33, 155, 5, 4, 23)
    draw.polygon([(x+15, 149), (x+19, 146), (x+24, 150), (x+29, 146),
                  (x+33, 149), (x+33, 154), (x+24, 163), (x+15, 154)], 20)
    box(x+18, 149, 3, 2, 9)


def street(x, n, awnings, water):
    sky(x, n)
    w = [120, 104, 128, 112][n % 4]
    facade(x, w, 32+8*(n % 3), n % 4, n)
    facade(x+w+72, 248-w, 48-8*(n % 3), (n+1+n//4) % 4, n+1)
    lantern(x+w+8 if n % 2 else x+w+48)
    if n == len(STREET)-1:
        door(x+264)
    for u in range(x, x+320, 8):
        box(u, 176, 8, 8, 2)
        box(u, 176, 7, 6, 11)
        box(u, 176, 7, 1, 9)
        box(u, 186, 8, 1, 30)
        if u % 32 < 16:
            box(u, 193, 8, 2, 25)
    u = x+water
    box(u, 176, 24, 8, 16)
    box(u, 177, 24, 3, 15)
    for dx, y, length, color in [(1, 176, 22, 14), (4, 177, 6, 9), (14, 179, 7, 14)]:
        box(u+dx, y, length, 1, color)
    for left, right, row in awnings:
        for i in range(left, right):
            u, y = x+i*8, row*8
            box(u, y, 8, 8, 1)
            box(u, y, 8, 5, 21 if i % 2 else 9)
            box(u+1, y+5, 6, 2, 20 if i % 2 else 10)
            box(u, y, 8, 1, 6 if i % 2 else 8)


def tables():
    # Keep the frozen glyph IDs. Replace the denominator and geometry.
    hud = (SRC/'hud.asm').read_text(encoding='ascii').split('lefts:')[0]
    lines = hud.splitlines()
    digits = lines[4].split('.byte ')[1].split(',')
    msg = lines[1].split('.byte ')[1].split(',')
    msg[35] = digits[len(STREET)]
    lines[1] = 'msg1: .byte ' + ','.join(msg)
    for name, pos, scale in [('lefts', 0, 4), ('rights', 1, 4), ('tops', 2, 8)]:
        values = [p[pos]*scale for platforms, _ in STREET for p in platforms]
        lines.append(name + ': .byte ' + ','.join(map(str, values)))
    for name, values in [('fishX', [(p[1][0]+2)*4 for p, _ in STREET]),
                         ('fishY', [p[1][2]*8-16 for p, _ in STREET]),
                         ('water', [x//2-6 for _, x in STREET]),
                         ('fishTiles', [31, 32])]:
        lines.append(name + ': .byte ' + ','.join(map(str, values)))
    (OUT/'hud.asm').write_text('\n'.join(lines)+'\n', encoding='ascii')


for n, (platforms, puddle) in enumerate(STREET):
    street(320*n, n, platforms, puddle)
tables()
# Seed with HUD, hearts and fish. Deduplicate all eight views together.
source = (SRC/'tiles.bin').read_bytes()
atlas = {source[i*64:(i+1)*64]: i for i in range(33)}
words = bytearray()
for y in range(0, 200, 8):
    for x in range(0, WIDTH, 8):
        tile = world.crop((x, y, x+8, y+8)).tobytes()
        slot = atlas.setdefault(tile, len(atlas))
        words.extend(struct.pack('<H', 0x1000+slot))
(OUT/'tiles.bin').write_bytes(b''.join(atlas))
(OUT/'maps.bin').write_bytes(words)
print(f'{WIDTH} x 200 street, {len(atlas)} FCM tiles, {len(words)} map bytes')
