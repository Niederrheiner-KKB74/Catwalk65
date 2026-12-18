"""Ami's street, drawn at native resolution. Reuse Stage 1's font and icons."""
from pathlib import Path
import struct
import sys

from PIL import Image, ImageDraw
from street_layout import BALCONIES, BINS, RISE, STREET, collision_map, patrols

SRC = Path(__file__).resolve().parents[2] / 'src/street'
OUT = Path(sys.argv[1])
# Wall shadow, midtone, lit edge, shutter. Dusk palette from street.py.
PAINT = [(27, 28, 29, 16), (24, 25, 26, 13), (2, 17, 18, 1),
         (3, 4, 5, 27)]
WIDTH = len(STREET) * 320
city = Image.new('P', (WIDTH, 200), 1)
draw = ImageDraw.Draw(city)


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
    if n == 0:
        draw.ellipse((x+144, 56, x+175, 87), 8)
    for i in range(20):
        u, y = x+16*i, 80+8*((n+i) % 4)
        box(u, y, 16, 176-y, 4)
        box(u+3, y-4, 4, 4, 4)
        for v in range(y+4, 131, 8):
            box(u+3, v, 3, 3, 6)
            box(u+10, v, 3, 3, 5)
    if n in (2, 6):
        # Silhouettes of the old town, further away than the window ledges.
        for u, y in [(x+136, 64), (x+168, 48)]:
            box(u, y, 16, 64, 3)
            draw.polygon([(u-2, y), (u+7, y-22), (u+17, y)], 3)
            for dx in (3, 10):
                box(u+dx, y+5, 3, 7, 7)
    if n in (1, 5, 7):
        # String of multi-colour bulbs across the alley.
        for i in range(120):
            u, v = x+88+i, 60-(i-60)**2//144
            box(u, v, 1, 1, 2)
            if i % 12 == 0:
                box(u-1, v+1, 3, 2, 2)
                box(u-2, v+3, 5, 3, [8, 21, 19, 23][(i//12) % 4])
                box(u-1, v+6, 3, 1, 8)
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
    if style == 1:
        # Dutch stepped gable and an attic light.
        u = x+w//2
        for i in range(4):
            box(u-32+8*i, roof+8-8*i, 64-16*i, 10, wall)
            box(u-32+8*i, roof+8-8*i, 64-16*i, 2, edge)
        # Leave the roof line clear for the top awning.
        box(u-8, roof-14, 16, 14, 1)
        for dx in (-6, 1):
            box(u+dx, roof-12, 5, 10, 8)
    for i, u in enumerate((x+16, x+w-48)):
        window(u, roof+24, (i+n) % 3 != 1, shutter, i == n % 2)
        window(u, 120, i != n % 2, shutter, False)
    if style == 2:
        # Wrought iron balconies.
        for u in (x+8, x+w-56):
            box(u, 92, 48, 3, 1)
            box(u, 92, 48, 1, 11)
            for v in range(u+1, u+48, 5):
                box(v, 95, 2, 12, 1)
            box(u, 106, 48, 4, 1)
    box(x, 168, w, 8, 2)
    box(x, 168, w, 2, dark)


def shop(x, books):
    # Recessed plate-glass window with two illuminated shelves.
    box(x, 112, 80, 56, 1)
    box(x+3, 115, 74, 49, 13)
    for y in (119, 141):
        box(x+5, y, 70, 18, 24)
        box(x+5, y, 70, 2, 26)
        box(x+5, y+18, 70, 2, 25)
        for i in range(5):
            u = x+7+i*14
            if books:
                for j, c in enumerate((18, 29, 23)):
                    h = 8+((i+j) % 3)*3
                    box(u+j*4, y+18-h, 3, h, c)
                    box(u+j*4, y+20-h, 3, 1, 8)
            else:
                draw.ellipse((u, y+8, u+10, y+16), 26)
                box(u+2, y+9, 6, 2, 7)
                box(u+4, y+11, 3, 3, 24)
                box(u, y+16, 11, 2, 10)
    box(x+39, 114, 2, 50, 1)
    box(x-2, 164, 84, 3, 11)


def tree(x):
    box(x+17, 128, 6, 40, 13)
    box(x+18, 132, 2, 35, 25)
    for dx, y, size, color in [(0, 108, 39, 1), (1, 105, 37, 16),
                               (3, 103, 30, 17), (6, 104, 18, 18)]:
        draw.ellipse((x+dx, y, x+dx+size, y+size), color)
    for dx, y in [(9, 113), (16, 118), (26, 123), (11, 130), (22, 111)]:
        box(x+dx, y, 4, 2, 19)
        box(x+dx+3, y-1, 2, 2, 19)
    box(x+6, 161, 28, 15, 13)
    box(x+8, 164, 24, 10, 24)
    box(x+3, 160, 34, 5, 25)
    box(x+4, 160, 32, 1, 7)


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


def balcony(x, y, width):
    # Wrought iron against the lit windows. The brass lip is the walking line.
    box(x, y-11, width, 2, 1)
    box(x+1, y-11, width-2, 1, 25)
    for dx in range(0, width, 8):
        box(x+dx, y-12, 2, 12, 1)
        box(x+dx, y-12, 1, 2, 23)
        box(x+dx+4, y-9, 1, 9, 2)
    box(x+width-2, y-12, 2, 12, 1)
    box(x+width-1, y-12, 1, 2, 23)
    for dx, step in ((4, 1), (width-6, -1)):
        for dy in range(6):
            box(x+dx+step*dy, y+10-dy, 2, 1, 1)
    box(x, y, width, 5, 1)
    box(x+1, y, width-2, 1, 8)
    box(x+1, y+1, width-2, 1, 26)
    box(x+3, y+3, width-6, 1, 17)


def wheelie_bin(x):
    # A 24x24 solid obstacle, with the rim exactly 24 px above the pavement.
    y = 176-24
    for dx in (3, 17):
        box(x+dx, y+20, 4, 4, 1)
        box(x+dx+1, y+21, 2, 2, 11)
    box(x+1, y+2, 22, 20, 1)
    box(x+2, y+4, 20, 17, 16)
    box(x+3, y+5, 15, 15, 17)
    box(x+3, y+5, 2, 14, 18)
    for dx in (7, 11, 15, 19):
        box(x+dx, y+8, 1, 11, 16)
        box(x+dx-1, y+8, 1, 10, 18)
    box(x, y, 24, 4, 1)
    box(x+1, y, 22, 3, 18)
    box(x+2, y, 17, 1, 19)
    box(x+9, y+2, 6, 2, 16)
    box(x+9, y+8, 7, 6, 8)
    box(x+10, y+9, 5, 1, 22)
    box(x+11, y+11, 3, 2, 25)


def street(x, n, awnings, water):
    sky(x, n)
    w = [120, 104, 128, 112][n % 4]
    facade(x, w, 32+8*(n % 3), n % 4, n)
    facade(x+w+72, 248-w, 48-8*(n % 3), (n+1+n//4) % 4, n+1)
    if n in (1, 3, 6):
        shop(x+16, n == 3)
    if n in (0, 2, 5):
        shop(x+224, n != 2)
    if n in (0, 2, 4, 7):
        tree(x+[8, 0, 264, 0, 72, 0, 0, 16][n])
    if n in (0, 2, 3, 5, 7):
        lantern(x+w+(48 if n in (2, 5, 7) else 8))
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
    if n in BINS:
        wheelie_bin(x+BINS[n])
    for index, (left, right, row) in enumerate(awnings):
        if n in BALCONIES and index == 2:
            balcony(x+left*8, row*8, (right-left)*8)
            continue
        for i in range(left, right):
            u, y = x+i*8, row*8
            box(u, y, 8, 8, 1)
            box(u, y, 8, 5, 21 if i % 2 else 9)
            box(u+1, y+5, 6, 2, 20 if i % 2 else 10)
            box(u, y, 8, 1, 6 if i % 2 else 8)


def rooftops(world):
    # The former HUD row is now part of the sky. Dusk continues down into
    # the sunset painted in sky(). Draw the high silhouettes across the join.
    pen = ImageDraw.Draw(world)
    for y, color in [(0, 1), (24, 2), (48, 30)]:
        pen.rectangle((0, y, WIDTH-1, y+23), color)
    for n in range(len(STREET)):
        x = n*320
        for i, y in enumerate((19, 52, 33, 14, 43, 61, 25, 38, 17, 58)):
            u = x+((8+32*i+24*n) % 320)+3
            if (n+i) % 4:
                pen.point((u, y), 10)
            else:
                pen.line((u-1, y, u+1, y), 10)
                pen.line((u, y-2, u, y+2), 10)
                pen.point((u, y), 9)

        # Thin banks of cloud with peach light on their lower edges.
        for dx, y in [(16+32*(n % 3), 48), (176+24*((n+1) % 3), 64)]:
            u = x+dx
            for left, right, level, height, c in [
                (0, 56, 1, 2, 3), (12, 49, -1, 2, 3), (23, 38, -3, 2, 3),
                (5, 65, 3, 1, 4), (19, 46, 4, 1, 5), (72, 81, 3, 1, 4),
                (26, 38, 4, 1, 6),
            ]:
                pen.rectangle((u+left, y+level, u+right, y+level+height-1), c)

        if n == 5:
            # Crescent above the alley.
            pen.ellipse((x+172, 28, x+191, 47), 8)
            pen.ellipse((x+177, 24, x+196, 43), 2)
        if n % 2 == 0:
            # Rooftop aerials. The mast meets the slate roof, with no gap
            # when it scrolls past the former top edge of the street.
            u, roof = x+56, RISE+32+8*(n % 3)
            pen.line((u, roof-40, u, roof), 1, 2)
            for i, half in enumerate((12, 9, 6)):
                y = roof-36+i*5
                pen.line((u-half, y, u+half, y), 1)


def tables(fish_words):
    # Keep the frozen glyph IDs. Replace the denominator and geometry.
    hud = (SRC/'hud.asm').read_text(encoding='ascii').split('lefts:')[0]
    lines = hud.splitlines()
    digits = lines[4].split('.byte ')[1].split(',')
    msg = lines[1].split('.byte ')[1].split(',')
    msg[35] = digits[len(STREET)]
    lines[1] = 'msg1: .byte ' + ','.join(msg)
    # Split absolute pixel coordinates for indexed 6502 loads.
    def positions(name, values):
        assert all(0 <= v < 65536 for v in values)
        for suffix, shift in (('', 0), ('Hi', 8)):
            lines.append(name + suffix + ': .byte ' +
                         ','.join(str((v >> shift) & 255) for v in values))

    positions('fishX', [n*320+(p[1][0]+2)*8 for n, (p, _) in enumerate(STREET)])
    positions('fishY', [RISE+p[1][2]*8-16 for p, _ in STREET])
    start, lo, hi, floor = zip(*patrols())
    positions('ratStart', start)
    positions('minX', lo)
    positions('maxX', hi)
    if max(floor) > 255:
        raise ValueError('Rat compositor expects a byte for patrol height')
    lines.append('ratY: .byte ' + ','.join(map(str, floor)))
    # Keep logical IDs on disk. Pin the small contiguous fish range
    # after the HUD in chip RAM so collection never mutates the cache.
    first, last = min(fish_words), max(fish_words)
    if first < 0x1020 or last-first >= 32:
        raise ValueError('Fish overlays must fit in the pinned 32-tile range')
    lines.append(f'.const CW_FISH_FIRST = {first-0x1000}')
    lines.append(f'.const CW_FISH_COUNT = {last-first+1}')
    lines.append('fishTiles: .word ' + ','.join(f'(FISH >> 6)+{i-first}' for i in fish_words))
    (OUT/'hud.asm').write_text('\n'.join(lines)+'\n', encoding='ascii')


for n, (platforms, puddle) in enumerate(STREET):
    street(320*n, n, platforms, puddle)
world = Image.new('P', (WIDTH, city.height+RISE), 1)
world.paste(city, (0, RISE))
rooftops(world)
# Seed with HUD and hearts. Deduplicate all eight views together.
source = (SRC/'tiles.bin').read_bytes()
atlas = {source[i*64:(i+1)*64]: i for i in range(31)}
words = bytearray()
for y in range(0, world.height, 8):
    for x in range(0, WIDTH, 8):
        tile = world.crop((x, y, x+8, y+8)).tobytes()
        slot = atlas.setdefault(tile, len(atlas))
        words.extend(struct.pack('<H', 0x1000+slot))
# Fish corners are transparent. Bake only two overlay tiles per location
# against its actual backdrop, leaving the map intact for collection.
fish_words = []
for n, (platforms, _) in enumerate(STREET):
    left, _, top = platforms[1]
    for part in range(2):
        x, y = 320*n+(left+2+part)*8, RISE+top*8-16
        bg = world.crop((x, y, x+8, y+8)).tobytes()
        icon = source[(31+part)*64:(32+part)*64]
        tile = bytes(b if c == 4 else c for b, c in zip(bg, icon))
        fish_words.append(0x1000+atlas.setdefault(tile, len(atlas)))
tables(fish_words)
(OUT/'tiles.bin').write_bytes(b''.join(atlas))
(OUT/'maps.bin').write_bytes(words)
(OUT/'collision.bin').write_bytes(collision_map())
print(f'{WIDTH} x {world.height} street, {len(atlas)} FCM tiles, {len(words)} map bytes')
