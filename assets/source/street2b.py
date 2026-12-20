"""Stage 3h1. Draw a 4096 x 768 native FCM world, then bank its unique tiles."""
from pathlib import Path
import struct
import sys

from PIL import Image, ImageDraw

import backdrop
import facades
import pickups
from street_layout import (BALCONIES, BED_X, OBSTACLES, STAND, GROUND,
                           HEIGHT, HOUSES, SECTION, LANDINGS, STREET, TRELLISES,
                           WALLS, WIDTH, collision_map, compact_collision, patrols)

SRC = Path(__file__).resolve().parents[2] / 'src/street'
OUT = Path(sys.argv[1])
LEVEL = int(sys.argv[2]) if len(sys.argv) > 2 else 1
if LEVEL == 2:
    # Cool brickwork against the original warm shop lighting.
    facades.BRICK = ((1, 16, 17, 18), (2, 30, 31, 4),
                     (13, 27, 28, 29), (2, 3, 4, 5))
world = Image.new('L', (WIDTH, HEIGHT))
pen = ImageDraw.Draw(world)


def box(x, y, w, h, color):
    pen.rectangle((x, y, x+w-1, y+h-1), color)


def lamp(x):
    """Tall fluted post with a gilt base, glass panels and finial."""
    y = GROUND-216
    box(x-4, y+42, 8, 166, 1)
    box(x-2, y+44, 3, 160, 17)
    box(x-2, y+45, 1, 152, 18)
    for dy, w in [(196, 8), (209, 12), (47, 7), (57, 6), (182, 6)]:
        box(x-w, y+dy, w*2, 216-dy if dy >= 196 else 6, 1)
        box(x-w+1, y+dy+1, w*2-2, 2, 17)
        box(x-w+2, y+dy+1, w-1, 1, 19)
    box(x-2, y, 4, 9, 1)
    box(x-2, y, 4, 3, 23)
    pen.polygon([(x-16, y+16), (x, y+4), (x+15, y+16),
                 (x+10, y+44), (x-11, y+44)], 1)
    pen.polygon([(x-11, y+13), (x, y+5), (x-4, y+13)], 17)
    box(x-17, y+14, 34, 3, 1)
    for dx in (-10, 0):
        box(x+dx+1, y+18, 8, 22, 23)
        box(x+dx+2, y+20, 6, 17, 8)
        box(x+dx+3, y+23, 4, 11, 9)
    box(x-12, y+41, 24, 4, 1)
    box(x-10, y+41, 20, 1, 26)


def tree(x):
    """Clipped linden in a terracotta planter."""
    y = GROUND-192
    box(x-7, y+72, 14, 100, 13)
    box(x-6, y+72, 4, 90, 24)
    for dx in (-27, 21):
        pen.line((x, y+120, x+dx, y+78), 13, 6)
        pen.line((x-2, y+118, x+dx-1, y+78), 25, 2)
    for dx, dy, size in [(0, 62, 46), (-24, 62, 31), (24, 56, 32),
                         (-13, 40, 35), (8, 33, 32)]:
        a, b = x+dx-size, y+dy-size
        for u, v, r, color in [(0, 0, size, 1), (2, 1, size-2, 16),
                               (4, 2, size*3//4, 17), (8, 4, size//2, 18)]:
            pen.ellipse((a+u, b+v, a+u+r*2, b+v+r*2), color)
        for u, v in ((11, 14), (22, 7), (18, 22), (9, 29), (31, 16)):
            box(a+u, b+v, 6, 3, 19)
            box(a+u+4, b+v-2, 4, 3, 19)
    box(x-20, y+164, 40, 28, 13)
    box(x-18, y+166, 36, 24, 24)
    box(x-16, y+169, 23, 19, 25)
    box(x-14, y+169, 4, 19, 26)
    box(x-24, y+159, 48, 10, 13)
    box(x-22, y+160, 44, 6, 25)
    box(x-21, y+160, 39, 2, 7)


def alley(x, right, n):
    # Ironwork, warm festoon bulbs and different silhouettes in each gap.
    for u in range(x, right, 16):
        box(u, GROUND-56, 3, 56, 1)
        box(u+1, GROUND-60, 1, 48, 3)
        box(u, GROUND-58, 3, 3, 11)
        box(u, GROUND-48, 16, 5, 1)
        box(u, GROUND-48, 16, 1, 11)
        box(u, GROUND-16, 16, 3, 1)
    if n % 3 != 1:
        for i in range(right-x):
            v = GROUND-264 + 4*i*(right-x-i)*24//((right-x)**2)
            pen.point((x+i, v), 2)
            if i % 16 == 8:
                box(x+i-1, v, 3, 5, 1)
                box(x+i-2, v+4, 5, 5, [22, 8, 19, 21][i//16 % 4])
                box(x+i-1, v+5, 2, 2, 9)
    # The second jump wall takes the place of this alley's lamp.
    for left, top, end, bottom in WALLS:
        if x <= left and end <= right:
            for y in (top+3, bottom-5):
                box(end, y-2, right-end+3, 5, 1)
                box(end, y-1, right-end+2, 1, 11)
                box(right-2, y-3, 5, 7, 1)
                box(right-1, y-1, 3, 3, 26)
                sign = 1 if y < (top+bottom)//2 else -1
                pen.line((end, y+sign*16, right-3, y+sign*2), 1, 3)
                pen.line((end, y+sign*15, right-3, y+sign), 17)
            return
    centre = (x+right)//2
    if n in (1, 3, 5, 7, 9):
        tree(centre)
    else:
        lamp(centre)


def pavement(x, puddle):
    y = GROUND
    box(x, y, SECTION, 24, 1)
    for u in range(x, x+SECTION, 24):
        width = min(23, x+SECTION-u)
        box(u, y, width, 9, 11)
        box(u, y, width, 2, 10)
        box(u, y, width, 1, 9)
        box(u, y+7, width, 2, 12)
    for u in range(x, x+SECTION, 32):
        box(u, y+12, 31, 5, 2)
        box(u+2, y+12, 24, 1, 30)
        box(u, y+18, 14, 5, 2)
        box(u+15, y+18, 17, 5, 30)
        box(u+16, y+18, 11, 1, 3)
    u = x+puddle
    box(u, y, 24, 10, 16)
    box(u, y+1, 24, 5, 15)
    for dx, dy, w, c in [(0, 0, 24, 14), (4, 1, 6, 9), (15, 3, 8, 14),
                         (3, 4, 8, 14), (6, 4, 2, 9), (12, 6, 7, 15)]:
        box(u+dx, y+dy, w, 1, c)


def canopy(x, y, width, shade):
    # The cream edge marks the exact landing line. A scalloped valance
    # and braces keep the shape distinct from the decorative stone sills.
    for end, sign in ((x+4, 1), (x+width-5, -1)):
        pen.line((end, y+7, end+sign*10, y+20), 1, 3)
        pen.line((end, y+7, end+sign*10, y+19), 24)
    box(x, y, width, 10, 1)
    for i, u in enumerate(range(x, x+width, 8)):
        body, edge, lip = (9, 10, 8) if i % 2 == 0 else shade
        box(u, y, 8, 6, body)
        box(u, y, 8, 1, 9)
        box(u, y+1, 8, 1, lip)
        box(u, y+6, 8, 2, edge)
        box(u+1, y+8, 6, 2, edge)
        box(u+2, y+10, 4, 1, 1)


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


def jump_wall(x, top, right, bottom):
    """Projecting brick pilaster with brass paw plaques and stone caps."""
    w = right-x
    box(x, top, w, bottom-top, 1)
    for i, y in enumerate(range(top+8, bottom-8, 8)):
        box(x+1, y, w-2, 7, 24)
        box(x+2, y, w-5, 5, 25)
        box(x+2, y, w-6, 1, 26)
        box(x+2, y, 1, 6, 7)
        for dx in ((6, 17) if i % 2 else (11,)):
            box(x+dx, y, 1, 7, 13)
            box(x+dx+1, y, 1, 5, 26)
    for y in (top, bottom-8):
        box(x+1, y+1, w-2, 6, 12)
        box(x+1, y+1, w-2, 2, 10)
        box(x+2, y+1, w-6, 1, 9)
        box(x+3, y+4, w-6, 1, 11)
    for y in range(top+20, bottom-20, 40):
        box(x+4, y, 16, 16, 1)
        box(x+5, y+1, 14, 14, 23)
        box(x+6, y+2, 12, 12, 16)
        for dx, dy in ((7, 6), (9, 4), (13, 4), (15, 6)):
            box(x+dx, y+dy, 2, 2, 9)
        box(x+9, y+10, 6, 2, 8)
        box(x+10, y+8, 4, 3, 9)


def trellis(x, top, bottom):
    """Cedar rungs and flowering vines against a recessed, shaded panel."""
    box(x, top, 24, bottom-top, 1)
    box(x+2, top, 20, bottom-top, 16)
    for y in range(top, bottom, 8):
        box(x+3, y+5, 18, 3, 13)
        box(x+4, y+4, 16, 2, 25)
        box(x+4, y+4, 16, 1, 7)
        for u in (x+3, x+18):
            box(u, y, 3, 8, 24)
            box(u+1, y, 1, 8, 26)
            box(u+1, y+4, 1, 1, 8)
    for side in range(2):
        def leaf(u, v, w, h, c):
            box(x+(24-u-w if side else u), v, w, h, c)
        for y in range(top, bottom, 8):
            phase = (y//8 + side*2) % 4
            leaf(1, y, 2, 8, 17)
            leaf(2, y, 1, 8, 18)
            leaf(0, y+1, 4, 3, 16)
            leaf(0, y+1, 2, 2, 18)
            leaf(0, y+1, 1, 1, 19)
            u = 3 if phase % 2 else 1
            leaf(u, y+4, 4, 3, 16)
            leaf(u+1, y+3, 4, 3, 18)
            leaf(u+3, y+3, 2, 2, 19)
            leaf(u+2, y+5, 1, 1, 19)
            if phase == 1:
                leaf(2, y+2, 3, 5, 20)
                leaf(1, y+3, 5, 3, 21)
                leaf(2, y+2, 1, 2, 6)
                leaf(3, y+4, 1, 1, 8)


def flower_stand(x):
    """Green planter on two recessed supports. Leave a 16px crawl space."""
    y = GROUND-24
    for u in (x+2, x+19):
        box(u, y+8, 3, 16, 1)
        box(u+1, y+8, 1, 15, 17)
        box(u-1, y+22, 5, 2, 1)
    for dx, dy, shade in ((3, 5, 21), (8, 8, 23), (14, 4, 6), (19, 7, 21)):
        u = x+dx
        box(u, y-dy, 1, dy, 18)
        box(u-2, y-3, 2, 2, 19)
        box(u+1, y-2, 2, 2, 18)
        box(u-1, y-dy-2, 3, 5, shade)
        box(u-2, y-dy-1, 5, 3, shade)
        box(u, y-dy, 1, 1, 9)
    box(x, y, 24, 8, 1)
    box(x+1, y, 22, 3, 18)
    box(x+1, y, 22, 1, 8)
    box(x+2, y+3, 20, 4, 17)
    box(x+3, y+4, 18, 2, 18)
    for u in (x+3, x+19):
        box(u, y+4, 2, 2, 23)


def wheelie_bin(x):
    # A 24x24 solid obstacle, with the rim exactly 24 px above the pavement.
    y = GROUND-24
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


def tables():
    # A vertical GOTOX offset can read into the previous glyph. For
    # spaces use the second of the two solid sky cells at $1600/$1601.
    # All other text uses an even glyph between two sky guards.
    # The former C and slash now hold the star and the dot in Lvl.
    glyph = {c: 2*i for i, c in enumerate(' AMIHEWGFURZST*.4!NOL012356789')}
    glyph.update({' ': 1, 'a': 0xfc, 'x': 0xfe, 'v': 0xf6, 'l': 0xf8, ':': 0xfa})
    assert len(STREET) == 8 and glyph['*'] == STAR_TILE
    # The cat, multiplication sign, v, l and colon use the icon bank.
    # Digits and hearts are patched by render only on a HUD change.
    rows = {
        'msg0':     ' AMI HEIMWEG    1  2    FEUER ZUM START ',
        'msg1':     ' ax3           Lvl.1  *00000     5:00   ',
        'msg2':     ' ZU HAUSE!  *00000 FEUER FUER NEUSTART  ',
        'msg3':     ' OH NEIN!   *00000 FEUER FUER NEUSTART  ',
        'msg4':     '0123456789',
        'retryMsg': ' ax2   WEITER MIT FEUER *00000   0:00   ',
    }
    text = bytearray()
    lines = ['.label HEART = 60']
    for label, row in rows.items():
        assert len(row) == (10 if label == 'msg4' else 40)
        lines.append(f'.label {label} = ACTOR_BASE+{len(text)}')
        text.extend(glyph[c] for c in row)
    # Reuse the tail of this page for the original enemy compositor
    # column offsets. This frees 32 bytes before the PRG loader.
    assert len(text) == 210
    lines.append(f'.label column = ACTOR_BASE+{len(text)}')
    text.extend(i//8*64 + i%8 for i in range(32))
    assert len(text) <= 256
    (OUT/'hud.bin').write_bytes(text.ljust(256, b'\0'))
    # CWLV v1. Keep all slot counts and split coordinate arrays fixed for
    # indexed loads. Export offsets only, never level positions in the PRG.
    record = bytearray(struct.pack('<4s6B3H', b'CWLV', 1, LEVEL, len(STREET),
                                   16, 23, len(TRELLISES), WIDTH, HEIGHT, BED_X))

    def field(name, values):
        lines.append(f'.label {name} = LEVEL_DATA+{len(record)}')
        record.extend(values)

    def positions(name, values):
        assert all(0 <= v < 65536 for v in values)
        for suffix, shift in (('', 0), ('Hi', 8)):
            field(name+suffix, ((v >> shift) & 255 for v in values))

    lines.append(f'.label CHECKPOINT_X = {BED_X}')
    if len(TRELLISES) != len(STREET):
        raise ValueError('Expected one trellis per section')
    for n, (x, top, bottom) in enumerate(TRELLISES):
        if not (x//SECTION == n and x % 8 == top % 8 == bottom % 8 == 0 and
                0 <= top < bottom <= GROUND and all(
            h == GROUND or any(l*8 <= x % SECTION and x % SECTION+24 <= r*8
                               and row*8 == h for l, r, row in STREET[n][0])
            for h in (top, bottom))):
            raise ValueError(f'Unsupported trellis in section {n}')
    for label, coords in zip(('vineX', 'vineTop', 'vineBottom'), zip(*TRELLISES)):
        positions(label, coords)
    # Traverse only the local items for both collection and rendering.
    items = pickups.layout(STREET, SECTION, LEVEL)
    if len(set(items)) != 23:
        raise ValueError('Duplicate or missing pickup')
    for i, (x, y) in enumerate(items):
        h = 8 if i < pickups.FISH_COUNT else 16
        if not (0 <= x <= WIDTH-16 and 0 <= y <= HEIGHT-h and
                x % 8 == y % 8 == 0 and
                any(l*8 <= x % SECTION <= r*8-16 and row*8 == y+h
                    for l, r, row in STREET[x//SECTION][0])):
            raise ValueError(f'Unsupported pickup {i} at {x},{y}')
    first, following = [255]*len(STREET), [255]*len(items)
    for slot in reversed(range(len(items))):
        n = items[slot][0]//SECTION
        following[slot], first[n] = first[n], slot
    lines.append(f'.label FISH_COUNT = {pickups.FISH_COUNT}')
    lines.append(f'.label BISCUIT_COUNT = {pickups.BISCUIT_COUNT}')
    lines.append(f'.label ITEM_COUNT = {len(items)}')
    field('pickupFirst', first)
    field('pickupNext', following)
    lines.extend((
        '.if (ITEM_COUNT > PICKUPS || ITEM_COUNT > 127) { .error "Invalid pickup table" }',
        '.if ((2*FISH_COUNT+4*(ITEM_COUNT-FISH_COUNT))*64 > LOOT_BYTES) { .error "Pickup glyph overflow" }',
        'pickupTiles:',
        '.fill FISH_COUNT, <((LOOT>>6)+2*i)',
        '.fill ITEM_COUNT-FISH_COUNT, <((LOOT>>6)+2*FISH_COUNT+4*i)',
    ))
    positions('fishX', [x for x, _ in items])
    positions('fishY', [y for _, y in items])
    # Use the same coordinates for collision and the masked FCM pictures.
    fish = (SRC/'tiles.bin').read_bytes()[31*64:33*64]
    (OUT/'loot.bin').write_bytes(pickups.build(items, world, fish))
    kinds = (0, 2, 1, 0, 0, 0, 1, 0)*2
    enemies = list(patrols())
    if LEVEL == 2:
        # Keep the crows centred on their perches. Shift ground patrols
        # and sleeping dogs within their original collision-free lanes.
        for i, (x, lo, hi, y) in enumerate(enemies):
            if y == GROUND:
                enemies[i] = (x + (16 if kinds[i] == 1 else -16), lo, hi, y)
    if len(enemies) != len(kinds):
        raise ValueError('Expected two enemies per section')
    for i, (x, lo, hi, y) in enumerate(enemies):
        base = i//2*SECTION
        if not (base <= lo <= x <= hi <= base+SECTION-24 and
                (x | lo | hi) % 2 == 0 and y in (GROUND, 696)):
            raise ValueError(f'Invalid patrol {i}')
        if kinds[i] == 1 and not (y == GROUND and 96 <= x-base <= 144):
            raise ValueError(f'Unsafe dog charge {i}')
        if kinds[i] == 2 and (x-base, y) != (416, 696):
            raise ValueError(f'Invalid crow perch {i}')
    field('foeKind', kinds)
    start, lo, hi, floor = zip(*enemies)
    positions('ratStart', start)
    positions('minX', lo)
    positions('maxX', hi)
    field('homeY', (v & 255 for v in floor))
    field('ratYHi', (v >> 8 for v in floor))
    if len(record) != 331:
        raise ValueError('Unexpected CWLV v1 size')
    (OUT/'level.bin').write_bytes(record)
    (OUT/'hud.asm').write_text('\n'.join(lines)+'\n', encoding='ascii')


def support(x, y, w):
    """Hang alley platforms from wall anchors or brace them above the roof."""
    if all(world.getpixel((u, y)) for u in (x+8, x+w//2, x+w-9)):
        return
    for px, direction in ((x+8, -1), (x+w-9, 1)):
        if world.getpixel((px, y)):
            continue
        # Anchor only in masonry, never in festoon bulbs or foliage.
        anchor = next(((u, v) for v in (y-40, y+40)
                       for distance in range(8, 104, 8)
                       for u in (px+direction*distance,)
                       if any(a <= u < a+b for a, b, _, _ in HOUSES)
                       and world.getpixel((u, v))), None)
        if anchor:
            u, v = anchor
            pen.line((u, v, px, y+1), 1, 2)
            pen.line((u, v, px, y+1), 11)
            box(u-2, v-2, 5, 5, 1)
            box(u-1, v-1, 3, 3, 23)
            continue
        foot = next((v for v in range(y+1, GROUND) if world.getpixel((px, v))), GROUND)
        box(px-2, y, 5, foot-y, 1)
        box(px-1, y, 1, foot-y, 17)
        if foot-y >= 24:
            box(px-4, foot-6, 9, 6, 1)
            box(px-3, foot-6, 7, 1, 11)
            pen.line((px, y+20, px-direction*18, y+2), 1, 3)


# The crescent is reserved for the HUD after the first nap in a street.
MOON = (
    '...ww...',
    '..wg....',
    '.wg...g.',
    '.wg.....',
    '.wg....g',
    '..ggggg.',
    '...ogg..',
    '........',
)
MOON_INK = {'.': 1, 'w': 8, 'g': 23, 'o': 22}


def basket(x):
    """Wicker bed with a teal quilt and padded ends."""
    y = GROUND
    box(x+3, y-11, 42, 10, 1)
    box(x+6, y-13, 36, 8, 1)
    box(x+6, y-11, 36, 4, 17)
    box(x+8, y-10, 32, 1, 18)
    for dx in range(8, 41, 5):
        box(x+dx, y-12, 3, 1, 26)
    # A low front lip leaves the sleeping paws visible.
    box(x+4, y-6, 40, 6, 1)
    box(x+6, y-7, 36, 4, 18)
    box(x+8, y-7, 32, 1, 19)
    for dx in range(11, 40, 8):
        box(x+dx, y-5, 2, 1, 17)
    box(x+5, y-3, 38, 1, 7)
    box(x+6, y-2, 36, 1, 25)
    for dx in range(6, 42, 4):
        box(x+dx, y-3, 2, 1, 26)
    for edge, sign in ((x, 1), (x+47, -1)):
        for dy, inset, width in ((-10, 1, 4), (-9, 0, 6), (-8, 0, 7),
                                 (-7, 0, 7), (-6, 0, 7), (-5, 1, 6),
                                 (-4, 1, 6), (-3, 2, 5), (-2, 2, 5)):
            for u in range(width):
                colour = 1 if not u or u+1 == width or dy == -10 else (
                    8 if dy == -9 else (26, 7, 25, 26)[(u+2*dy) % 4])
                world.putpixel((edge+sign*(inset+u), y+dy), colour)


def draw_street():
    for n, (x, w, floors, style) in enumerate(HOUSES):
        facades.paint(world, n, x, w, GROUND, floors, style, home=n == len(HOUSES)-1)
        if n+1 < len(HOUSES):
            alley(x+w, HOUSES[n+1][0], n)
    if LEVEL == 2:
        # Recess the bakery's centre shelf so the gold fish reads against
        # dark wood. Mask and unmasked background use the same pixels.
        box(74, 687, 52, 10, 13)
        box(76, 688, 48, 8, 16)
    for n, (ledges, water) in enumerate(STREET):
        base = n*SECTION
        pavement(base, water)
        trellis(*TRELLISES[n])
        if n in OBSTACLES:
            paint = flower_stand if n == STAND else wheelie_bin
            paint(base+OBSTACLES[n])
        for i, (l, r, row) in enumerate(ledges):
            x, y, w = base+l*8, row*8, (r-l)*8
            support(x, y, w)
            if (i == len(ledges)-1 and n in BALCONIES) or (i >= 3 and i % 3 == 0):
                balcony(x, y, w)
            else:
                shade = [(21, 20, 22), (18, 16, 19), (22, 24, 23)][n % 3]
                canopy(x, y, w, shade)

    for wall in WALLS:
        jump_wall(*wall)
    for left, right, top in LANDINGS:
        canopy(left, top, right-left, (18, 16, 19))
    # Draw once after paving both sides of the old section boundary.
    basket(BED_X-12)


# A seven-pixel gold star with a white glint and an amber lower edge.
# Reuse one guarded font cell. The world still starts at tile 64.
STAR_TILE = 28
STAR = (
    '...w....',
    '...g....',
    'wwggggg.',
    '.wgggo..',
    '..ggg...',
    '.ggooo..',
    '.o...o..',
    '........',
)


def compile_map():
    source = (SRC/'tiles.bin').read_bytes()
    # The first glyph also guards the space against the last street tile.
    if source[:64] != bytes([1])*64:
        raise ValueError('HUD space needs a solid sky predecessor')
    # Row one completes the HUD, followed by solid sky to clear old pixels.
    tiles = []
    for i in range(31):
        tiles.extend((source[i*64:(i+1)*64], bytes([1])*64))
    tiles[STAR_TILE] = bytes(MOON_INK[p] for row in STAR for p in row)
    tiles[30] = bytes(9 if x in (2, 3) and y in (4, 5) else 1
                      for y in range(8) for x in range(8))
    # The fish now comes from LOOT. Reuse its old header slots for a
    # guarded crescent without changing the map's first tile number.
    tiles.extend((bytes(MOON_INK[p] for row in MOON for p in row), bytes([1])*64))
    ids = {}
    cells = []
    for y in range(0, HEIGHT, 8):
        for x in range(0, WIDTH, 8):
            tile = world.crop((x, y, x+8, y+8)).tobytes()
            cells.append(ids.setdefault(tile, 64+len(ids)))
    tiles.extend(ids)
    # Three balanced banks. Each file fits a 16-bit KERNAL transfer,
    # and the logical FCM word selects the bank without a lookup table.
    per_bank = (len(tiles)+2)//3
    if not 64 <= per_bank < 1024:
        raise ValueError(f'{len(tiles)} tiles do not fit in three graphics banks')
    for i, name in enumerate(('tiles.bin', 'tiles2.bin', 'tiles3.bin')):
        (OUT/name).write_bytes(b''.join(tiles[i*per_bank:(i+1)*per_bank]))
    words = bytearray()
    for cell in cells:
        bank, index = divmod(cell, per_bank)
        words.extend(struct.pack('<H', 0x1000+bank*1024+index))
    half = len(words)//2
    (OUT/'maps.bin').write_bytes(words[:half])
    (OUT/'lower.bin').write_bytes(words[half:])
    (OUT/'collision.bin').write_bytes(compact_collision(collision_map()))
    (OUT/'street.bin').write_bytes(world.tobytes())  # independent pixel reference
    print(f'{WIDTH} x {HEIGHT} street, {len(tiles)} FCM tiles, {len(words)} map bytes')


draw_street()
compile_map()
tables()
backdrop.pack(OUT)
