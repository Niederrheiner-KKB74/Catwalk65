"""Draw the Stage 4e6 street, bank the FCM tiles and serialize the records."""
from pathlib import Path
import math
import struct
import sys

from PIL import Image, ImageDraw

import backdrop
import facades
import neighbourhood
import cellar
from mousehole import draw_mouseholes
import pickups
from street_props import furniture
from street_layout import (FEATURES, EAST_WIDTH, BED_X, OBSTACLES, STAND, GROUND,
                           HEIGHT, HOUSES, SECTION, SHOPS, STREET, TRELLISES,
                           GRATE_END, ROOF_END,
                           WIDTH, walls, collision_map, compact_collision, patrols)

SRC = Path(__file__).resolve().parents[2] / 'src/street'


def box(x, y, w, h, color):
    pen.rectangle((x, y, x+w-1, y+h-1), color)


def tree(x):
    """Pruned street tree. Repeat the leaf clusters on cell boundaries."""
    y = GROUND-144
    box(x-4, y+48, 8, 85, 13)
    box(x-3, y+48, 4, 84, 25)
    box(x-3, y+48, 1, 84, 26)
    for sign in (-1, 1):
        pen.line((x, y+88, x+sign*20, y+52), 13, 5)
        pen.line((x, y+86, x+sign*20, y+52), 25, 2)
    for u, v in ((-32, 32), (0, 32), (-16, 40), (-24, 16), (-8, 16), (-16, 0)):
        a, b = x+u, y+v
        for dx, dy, size, colour in ((0, 0, 31, 1), (2, 2, 27, 16),
                                      (2, 2, 23, 17), (4, 3, 17, 18)):
            pen.ellipse((a+dx, b+dy, a+dx+size, b+dy+size), colour)
        for dx, dy in ((7, 9), (12, 6), (10, 13), (18, 17), (20, 10)):
            box(a+dx, b+dy, 4, 2, 19)
            box(a+dx+1, b+dy+2, 2, 1, 19)
    box(x-16, GROUND-24, 32, 24, 13)
    box(x-14, GROUND-22, 28, 20, 24)
    box(x-12, GROUND-19, 17, 17, 25)
    box(x-10, GROUND-18, 3, 15, 26)
    box(x-19, GROUND-25, 38, 6, 13)
    box(x-18, GROUND-24, 36, 3, 26)


def alley(x, right, n):
    # Keep the gap clear for the works deck or folding fire escape.
    for u in range(x, right, 16):
        box(u, GROUND-56, 3, 56, 1)
        box(u+1, GROUND-60, 1, 48, 3)
        box(u, GROUND-58, 3, 3, 11)
        box(u, GROUND-48, 16, 5, 1)
        box(u, GROUND-48, 16, 1, 11)
        box(u, GROUND-16, 16, 3, 1)
    if x == right:
        return
    if n % 3 != 1:
        for i in range(right-x):
            v = GROUND-(352 if x % 2048 == 1288 else 264) + 4*i*(right-x-i)*24//((right-x)**2)
            pen.point((x+i, v), 2)
            if i % 16 == 8:
                box(x+i-1, v, 3, 5, 1)
                box(x+i-2, v+4, 5, 5, [22, 8, 19, 21][i//16 % 4])
                box(x+i-1, v+5, 2, 2, 9)



def pavement(x, puddle):
    y = GROUND
    box(x, y, SECTION, 24, 1)
    for u in range(x, x+SECTION, 24):
        width = min(23, x+SECTION-u)
        box(u, y, width, 9, 11)
        box(u, y, width, 2, 10)
        box(u, y, width, 1, 9)
        box(u, y+7, width, 2, 12)
        box(u, y+2, 1, 4, 10)
        box(u+width-2, y+5, 2, 2, 12)
        box(u+width-1, y+2, 1, 3, 12)
        box(u+5, y+2, 5, 1, 10)
        box(u+width-6, y+6, 2, 1, 12)
    for u in range(x, x+SECTION, 32):
        box(u, y+12, 31, 5, 2)
        box(u+2, y+12, 24, 1, 30)
        box(u, y+18, 14, 5, 2)
        box(u+15, y+18, 17, 5, 30)
        box(u+16, y+18, 11, 1, 3)
    if puddle is None:
        return
    u = x+puddle
    # A drain in the gutter next to the reflected sliver of sky.
    drain = u+24 if puddle == 16 else u+4
    box(drain, y+10, 16, 8, 1)
    box(drain+1, y+10, 14, 1, 11)
    for dx in range(2, 15, 3):
        box(drain+dx, y+11, 1, 5, 12)
    box(u, y, 24, 10, 16)
    box(u, y+1, 24, 5, 15)
    for dx, dy, w, c in [(0, 0, 24, 14), (4, 1, 6, 9), (15, 3, 8, 14),
                         (3, 4, 8, 14), (6, 4, 2, 9), (12, 6, 7, 15)]:
        box(u+dx, y+dy, w, 1, c)


def canopy(x, y, width, shade):
    # The cream edge marks the exact landing line. A scalloped valance
    # and braces keep the shape distinct from the decorative stone sills.
    # All fixings remain inside the two outer piers of the bay.
    for u in (x, x+width-8):
        box(u+1, y+5, 6, 14, 1)
        box(u+2, y+7, 4, 10, 25)
        box(u+3, y+13, 2, 2, 8)
    box(x, y, width, 10, 1)
    for i, u in enumerate(range(x, x+width, 8)):
        body, edge, lip = (9, 10, 8) if i % 2 == 0 else shade
        box(u, y, 8, 6, body)
        box(u, y, 8, 1, 9)
        box(u, y+1, 8, 1, lip)
        box(u, y+6, 8, 2, edge)
        box(u+1, y+8, 6, 2, edge)
        box(u, y+2, 1, 4, edge)
        box(u+1, y+2, 1, 3, lip)
        box(u+6, y+3, 1, 2, lip)
        box(u+1, y+6, 6, 1, lip)
        box(u+2, y+8, 4, 1, body)
        box(u+1, y+9, 1, 1, 1)
        box(u+6, y+9, 1, 1, 1)
        box(u+2, y+10, 4, 1, 1)


def balcony(x, y, width):
    # Wrought iron against the lit windows. The brass lip is the walking line.
    box(x, y-11, width, 2, 1)
    box(x+1, y-11, width-2, 1, 25)
    for dx in range(0, width, 8):
        box(x+dx, y-12, 2, 12, 1)
        box(x+dx, y-12, 1, 2, 23)
        u = x+dx
        box(u+4, y-9, 1, 9, 2)
        for d in (-1, 1):
            box(u+4+d, y-8, 1, 1, 1)
            box(u+4+d*2, y-7, 1, 3, 1)
            box(u+4+d, y-4, 1, 1, 1)
        box(u+4, y-6, 1, 1, 26)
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


def tables(out, level):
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
        'msg0':     '   AMI HEIMWEG    *    FEUER START      ',
        'msg1':     ' ax3           Lvl.1  *00000     5:00   ',
        'msg2':     ' ZU HAUSE!  *00000 FEUER ZUM TITEL      ',
        'msg3':     ' OH NEIN!   *00000 FEUER ZUM TITEL      ',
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
    (out/'hud.bin').write_bytes(text.ljust(256, b'\0'))
    # Keep one indexed layout for both levels' records. Only offsets
    # are assembled into the PRG. The loader replaces every byte, including
    # the current vertical positions of any diving crows.
    records = bytearray()

    def field(name, values):
        origin = 'levelRecords' if len(records) < 171 else 'patrolData'
        offset = len(records) if origin == 'levelRecords' else len(records)-171
        lines.append(f'.label {name} = {origin}+{2*offset}')
        records.extend(values)

    # Split absolute pixel coordinates for indexed 6502 loads.
    def positions(name, values):
        assert all(0 <= v < 65536 for v in values)
        for suffix, shift in (('', 0), ('Hi', 8)):
            field(name + suffix, ((v >> shift) & 255 for v in values))

    lines.append(f'.label CHECKPOINT_X = {BED_X+12}')
    assert len(TRELLISES) == len(STREET)
    for n, (x, top, bottom) in enumerate(TRELLISES):
        assert x//SECTION == n and x % 8 == top % 8 == bottom % 8 == 0
        assert top < bottom and all(
            h == GROUND or any(l*8 <= x % SECTION and x % SECTION+24 <= r*8
                               and row*8 == h for l, r, row in STREET[n][0])
            for h in (top, bottom))
    for label, coords in zip(('vineX', 'vineTop', 'vineBottom'), zip(*TRELLISES)):
        positions(label, coords)
    # Traverse only the local items for both collection and rendering.
    items = pickups.layout(STREET, SECTION, level)
    # Reward the high dismount above the passage to each alley.
    items[1] = (672,480)
    if level == 1:
        items[5] = (2048+672,480)
    first, following = [255]*len(STREET), [255]*len(items)
    for slot in reversed(range(len(items))):
        n = items[slot][0]//SECTION
        following[slot], first[n] = first[n], slot
    lines.append(f'.label FISH_COUNT = {2*pickups.FISH_COUNT}')
    lines.append(f'.label BISCUIT_COUNT = {2*pickups.BISCUIT_COUNT}')
    lines.append(f'.label ITEM_COUNT = {2*len(items)}')
    field('pickupFirst', first)
    field('pickupNext', following)
    lines.extend((
        '.if (ITEM_COUNT > PICKUPS || ITEM_COUNT > 127) { .error "Invalid pickup table" }',
        '.if ((2*FISH_COUNT+4*(ITEM_COUNT-FISH_COUNT))*64 > LOOT_BYTES) { .error "Pickup glyph overflow" }',
        'pickupTiles:',
        '.fill FISH_COUNT, <((LOOT>>6)+2*i)',
        '.fill ITEM_COUNT-FISH_COUNT, <((LOOT>>6)+2*FISH_COUNT+4*i)',
    ))
    # Eleven angles of an 80px iron ladder, snapped to character cells.
    # Measure from the fixed hinge and use the same end angles as collision.
    for label, fn in [('ladderX', math.sin), ('ladderY', math.cos)]:
        offsets = [round((i+1)*fn(step*math.pi/20))*8
                   for step in range(11) for i in range(10)]
        if label == 'ladderX':
            offsets = [max(8, x) for x in offsets]
        lines.append(label + ': .byte ' + ','.join(map(str, offsets)))
    positions('fishX', [x for x, _ in items])
    positions('fishY', [y for _, y in items])
    # Use the same coordinates for collision and the masked FCM pictures.
    (out/'loot.bin').write_bytes(pickups.build(items, world))
    (out/'loot_motion.bin').write_bytes(b''.join(
        pickups.masked(items, world, phase) for phase in (1,2,3)))
    start, lo, hi, floor, kinds = zip(*patrols(level))
    # Charges and dives stay within one horizontal page.
    for i, kind in enumerate(kinds):
        if kind == 1:
            assert (start[i], floor[i]) == ((i//2)*SECTION+120, 744)
        if kind == 2:
            assert 68 <= start[i] % 256 <= 255-68
    positions('ratStart', start)
    positions('minX', lo)
    positions('maxX', hi)

    positions('ratY', floor)
    field('homeY', (v & 255 for v in floor))
    field('foeKind', kinds)
    assert len(records) == 331
    (out/'records.bin').write_bytes(records)
    (out/'hud.asm').write_text('\n'.join(lines)+'\n', encoding='ascii')


def deck(x, y, width):
    box(x, y, width, 8, 1)
    for u in range(x, x+width, 8):
        box(u, y, 8, 1, 9)
        box(u, y+1, 8, 2, 11)
        box(u+1, y+4, 6, 2, 17)
        box(u+2, y+4, 1, 1, 10)


def pergola(x, y, width, blossom):
    """Fixed cedar lintel with knee braces in the masonry bay above the vine."""
    for u, sign in ((x+6, 1), (x+width-7, -1)):
        box(u-2, y+6, 5, 25, 1)
        box(u-1, y+6, 3, 24, 24)
        box(u, y+6, 1, 23, 26)
        box(u-1, y+26, 2, 2, 1)
        box(u-1, y+26, 1, 1, 8)
        for stroke, ink in ((5,1), (3,24), (1,26)):
            pen.line((u, y+22, u+sign*16, y+6), ink, stroke)
    box(x, y, width, 8, 1)
    box(x, y, width, 1, 9)
    box(x+1, y+1, width-2, 5, 25)
    box(x+1, y+1, width-2, 1, 8)
    for u in range(x+4, x+width, 8):
        box(u-1, y+2, 3, 4, 13)
        box(u, y+3, 1, 1, 26)
    # The vine grows along the underside, leaving the full rim visible.
    for u in range(x+2, x+width-4, 8):
        v = y+6+(u//8%2)*2
        box(u-1, y+6, 8, 2, 16)
        box(u, v, 6, 4, 16)
        box(u, v, 4, 2, 18)
        box(u+1, v, 2, 1, 19)
        box(u+2, v+3, 2, 2, 17)
        if u//8%3 == 2:
            box(u+2, v+1, 5, 3, blossom)
            box(u+3, v, 3, 5, blossom)
            box(u+4, v+2, 1, 1, 9)


def iron_flight(x, y, end, bottom):
    """A continuous banister and open treads between two landings."""
    steps = (bottom-y)//8
    for dy in (0, -18):
        pen.line((x, y+dy, end, bottom+dy), 1, 4)
        pen.line((x, y+dy-1, end, bottom+dy-1), 11)
    for i in range(steps):
        u, v = x+(end-x)*i//steps, y+i*8
        if not i % 2:
            box(u, v-18, 2, 19, 1)
        box(u-3, v, 11, 4, 1)
        box(u-3, v, 11, 1, 10)


def roof_hatch(x, y, w):
    # Slotted iron under the railing. The descending arrow lines up
    # with the first flight and is visible above a standing cat.
    balcony(x, y, w)
    deck(x, y, w)
    for dx in range(0, w, 8):
        box(x+dx+2, y+1, 4, 2, 23)
    u = x+w//2
    box(u-2, y-35, 4, 35, 1)
    box(u-1, y-28, 1, 26, 11)
    box(u-10, y-46, 20, 20, 1)
    box(u-9, y-45, 18, 18, 23)
    box(u-8, y-44, 16, 16, 16)
    box(u-2, y-42, 4, 9, 9)
    for i in range(6):
        box(u-6+i, y-36+i, 12-2*i, 1, 9)


def escape_stairs(base):
    # The fire exits are on the two real floors. The intermediate
    # platforms are supported by the stringers, without extra doors.
    flights = (((856, 472, 880, 528), (908, 528, 964, 584)) if base == 0 else
               ((856, 336, 868, 392), (876, 392, 904, 448),
                (908, 448, 922, 512), (936, 512, 966, 584)))
    for x, y, r, bottom in flights:
        iron_flight(base+x, y, base+r, bottom)
    if base:
        for u in (base+810, base+870):
            box(u, 448, 3, 136, 1)
            box(u, 448, 1, 136, 11)


def works(x, y, w):
    """Excavation, braced scaffold and two reflective barrier planks."""
    foot = GROUND
    # Deep cut in the kerb, broken masonry and a recessed utility pipe.
    box(x, foot, w, 24, 1)
    for dx in (0, w-7):
        box(x+dx, foot, 7, 7, 24)
        box(x+dx+2, foot+7, 4, 5, 13)
        box(x+dx, foot+15, 7, 4, 13)
    for dx in range(8, w-7, 8):
        box(x+dx, foot+3, 5, 2, 13)
    box(x, foot+10, w, 5, 16)
    box(x, foot+10, w, 1, 17)
    for u in (x+5, x+w-9):
        box(u, foot+9, 4, 7, 16)
        box(u, foot+9, 3, 2, 18)

    def stripes(v):
        box(x, v, w, 12, 1)
        for i in range(10):
            for j in range(1, w-1):
                red = ((j+i//2)//7) % 2
                ink = (20 if red else 10) if i >= 8 else (21 if red else 9)
                pen.point((x+j, v+i+1), ink)
        for u in (x+3, x+w-5):
            box(u, v+5, 2, 2, 12)
            box(u, v+5, 1, 1, 1)

    if y < foot-48:
        # Keep the space between uprights open to the alley behind it.
        for v in range(y+8, foot-76, 32):
            for a, end in ((x+4, x+w-5), (x+w-5, x+4)):
                pen.line((a, v, end, v+31), 1, 4)
                pen.line((a, v, end, v+31), 11, 2)
            box(x+w//2-2, v+14, 4, 4, 1)
            box(x+w//2-1, v+15, 2, 2, 10)
        for u in (x+1, x+w-6):
            box(u, y, 5, foot-y, 1)
            box(u+1, y+5, 3, foot-y-6, 12)
            box(u+1, y+5, 1, foot-y-6, 10)
        deck(x, y, w)
        stripes(y+8)

    # The low alley barrier itself is a step. Keep its top at y=696.
    v = foot-48
    for u in (x+5, x+w-10):
        box(u, v+4, 5, 44, 1)
        box(u+1, v+5, 3, 40, 11)
        box(u+1, v+5, 1, 40, 9)
        box(u-4, foot-6, 13, 6, 1)
        box(u-3, foot-5, 11, 2, 12)
        box(u-1, v-4, 7, 5, 1)
        pen.ellipse((u-3, v-13, u+7, v-3), fill=22, outline=1)
        pen.ellipse((u-1, v-11, u+5, v-5), fill=23)
        box(u, v-10, 3, 3, 9)
    stripes(v)
    stripes(v+19)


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


def pier(x, y, w):
    """The scaffold between the new display windows supports the hoist."""
    assert w == 24 and y == 552
    box(x, y, w, GROUND-y, 1)
    for v in range(y, GROUND, 16):
        for u in (x, x+w-5):
            box(u+1, v, 3, 16, 11)
            box(u+1, v, 1, 16, 9)
            box(u, v+1, 5, 3, 12)
            box(u+1, v+1, 2, 1, 10)
        for i in range(14):
            box(x+5+i, v+1+i, 1, 1, 11)
            box(x+18-i, v+1+i, 1, 1, 10)
    for v in (y, GROUND-48):
        for i in range(w):
            for j in range(8):
                box(x+i, v+j, 1, 1, 23 if ((i+j)//4)%2 else 1)
    for v in (y+8, GROUND-50):
        box(x, v, w, 2, 11)
        box(x+1, v, w-2, 1, 10)


def dock(x, y, w):
    """Fixed plank decks with wall anchors, iron stays and a way marker."""
    for u, sign in ((x+2,1), (x+w-5,-1)):
        if y == 584:
            pen.line((u+1, y+21, u+1+sign*15, y+6), 1, 3)
            pen.line((u+1, y+21, u+1+sign*15, y+6), 11)
        elif y == 488:
            # One pair of stays hangs both landings from the upper sill.
            box(u, 448, 3, 104, 1)
            box(u+1, 448, 1, 104, 11)
            for v in (451, 496, 544):
                box(u-1, v, 5, 4, 1)
                box(u, v+1, 3, 2, 10)
            pen.line((u+1, 455, u+1+sign*18, y), 1, 3)
            pen.line((u+1, 455, u+1+sign*18, y), 11)
    deck(x, y, w)
    for u in range(x+2, x+w-2, 8):
        box(u, y+1, 4, 2, 23)
    if y == 584:
        u = x+w-14
        for sign in (-1,1):
            pen.line((u, y-15+sign*5, u+5, y-15), 1, 5)
            pen.line((u, y-15+sign*5, u+5, y-15), 9, 2)


def portico(x, y, w):
    """Stone lintel and two corbels over a doorway next to a fabric awning."""
    box(x, y, w, 12, 1)
    box(x, y, w, 1, 9)
    box(x+1, y+1, w-2, 3, 10)
    box(x+2, y+4, w-4, 6, 12)
    box(x+2, y+5, w-4, 1, 11)
    box(x+2, y+9, w-4, 1, 26)
    for u in (x+1, x+w-7):
        box(u, y+6, 6, 12, 1)
        box(u+1, y+7, 4, 10, 11)
        box(u+1, y+7, 1, 6, 10)
        box(u+2, y+13, 2, 2, 8)


def town_clock(cx):
    """A clock framed in stone, with a ledge for a resting pigeon."""
    box(cx-32, 504, 64, 80, 1)
    box(cx-30, 506, 60, 76, 11)
    box(cx-28, 508, 56, 70, 16)
    box(cx-27, 509, 54, 68, 17)
    for u in (cx-29, cx+24):
        box(u, 507, 5, 76, 12)
        box(u+1, 508, 2, 75, 10)
        box(u-1, 578, 7, 6, 11)
        box(u-1, 578, 7, 1, 9)
    box(cx-32, 584, 64, 7, 12)
    box(cx-32, 584, 64, 3, 10)
    box(cx-32, 587, 64, 2, 11)
    for i in range(-2,3):
        x = cx+8*i
        box(x-1,568,3,3,23)
        box(x,569,1,1,9)
    y = 536
    for radius, ink in ((24,1),(23,11),(22,16),(21,17),(19,1),(18,26),(17,23),(16,8)):
        pen.ellipse((cx-radius,y-radius,cx+radius-1,y+radius-1),ink)
    for h in range(12):
        a = h*math.pi/6
        u,v = math.sin(a), -math.cos(a)
        length = 11 if h%3 == 0 else 13
        pen.line((cx+round(u*15),y+round(v*15),cx+round(u*length),y+round(v*length)),13,2)
    for end in ((cx-8,y-5),(cx+5,y-11)):
        pen.line((cx,y,*end),1,2)
    pen.ellipse((cx-2,y-2,cx+2,y+2),20)
    box(cx-1,y-1,2,2,9)


def draw_street(level):
    for n, (x, w, floors, style) in enumerate(HOUSES):
        if level == 2:
            # Reuse the slate and lilac gables across districts, leaving
            # room for the clock and worksite in five tile banks.
            style = (6,4,0,5,7,6,1,2,7,6,5,1)[n]
        facades.paint(world, n, x, w, GROUND, floors, style, SHOPS[level][n],
                      garden_exit=x+w == (WIDTH if level == 1 else EAST_WIDTH),
                      works=n%6 == 1, clock=n == (10 if level == 1 else 4))
        if n+1 < len(HOUSES):
            alley(x+w, HOUSES[n+1][0], n)
    neighbourhood.houses(world, level)
    for n, (_, water) in enumerate(STREET):
        base = n*SECTION
        pavement(base, water)

        if n % 4 == 2:
            tree(base+288)
        if n in OBSTACLES:
            paint = flower_stand if n == STAND else wheelie_bin
            paint(base+OBSTACLES[n])
        if n % 4 == 1:
            escape_stairs(base-SECTION)
        for l, r, y, kind in FEATURES[n]:
            x, w = base+l, r-l
            if kind == 'sill':
                box(x, y, w, 7, 1)
                box(x, y, w, 2, 9)
                box(x+1, y+2, w-2, 3, 10)
                for u in (x+4, x+w-10):
                    box(u, y+6, 6, 5, 13)
                    box(u+1, y+6, 4, 3, 23)
            elif kind == 'dock':
                dock(x, y, w)
            elif kind == 'shelter':
                # The left display window straddles the collision bank seam.
                if x % 2048 == 440:
                    canopy(x, y, 104, (18, 16, 19))
            elif kind == 'balcony':
                balcony(x, y, w)
            elif kind == 'terrace':
                roof_hatch(x, y, w)
            elif kind == 'awning':
                if x % 2048 in (352, 648, 808, 1712):
                    portico(x, y, w)
                    continue
                shade = [(21, 20, 22), (18, 16, 19), (22, 24, 23)][(n+level-1) % 3]
                canopy(x, y, w, shade)
            elif kind == 'furniture':
                furniture(world, x, y, w, level)
            elif kind in ('line', 'carton'):
                # Painted by neighbourhood.houses and the live stamp renderer.
                pass
            elif kind == 'pergola':
                pergola(x, y, w, 21 if level == 2 else 23 if base else 29)
            elif kind in ('rest', 'landing'):
                deck(x, y, w)
                if kind == 'landing':
                    for u in range(x, x+w, 8):
                        box(u, y-13, 2, 13, 1)
                        box(u, y-14, 8, 2, 1)
                        box(u, y-14, 8, 1, 11)
            elif kind == 'deck':
                for u, step in ((x+1, 1), (x+w-2, -1)):
                    pen.line((u, y+24, u+step*min(w//2, 18), y+5), 1, 3)
                    pen.line((u, y+22, u+step*min(w//2, 18), y+5), 11)
                deck(x, y, w)
            else:
                raise ValueError(f'No artwork for {kind}')
        trellis(*TRELLISES[n])
    for x, y, end, bottom in walls(level):
        if x % 2048 == GRATE_END:
            # Solid stone coping runs flush to the taller neighbour.
            box(x, y, end-x, 2, 9)
            for u in range(x, end, 16):
                box(u, y, 1, 7, 11)
        elif x % 2048 == ROOF_END:
            # A rainwater pipe picks out the projecting edge of the gable.
            box(x, y, 8, bottom-y, 1)
            box(x+1, y, 5, bottom-y, 12)
            box(x+2, y, 2, bottom-y, 10)
            for v in range(y, bottom, 32):
                box(x, v, 8, 4, 1)
                box(x+1, v, 6, 2, 11)
        elif x % 2048 == 544:
            pier(x, y, end-x)
        elif x % 2048 in (288, 736, 1824):
            works(x, y, end-x)
        else:
            jump_wall(x, y, end, bottom)
    for base in (0, 2048):
        for i in range(4 if base else 2):
            x = base+(720 if i % 2 else 788)
            y = 566-i*64
            for sign in (-1, 1):
                pen.line((x+4, y-4, x+4+sign*5, y+1), 1, 5)
                pen.line((x+4, y-4, x+4+sign*5, y+1), 9, 2)
    # Draw once after paving both sides of the old section boundary.
    neighbourhood.street(world, level)
    draw_mouseholes(world, level)
    if level == 1:
        cellar.draw_window(world, 1032)
    # Toffi slips through a raised sash or the open half of the balcony
    # doors. Retain the stone sill and the rail in front of the recess.
    for u, bottom in ((216, 582), (2048+1776, 572)):
        box(u, 536, 24, bottom-536, 1)
        box(u+2, 538, 20, bottom-538, 2)
        box(u+2, bottom-6, 20, 6, 13)
        box(u, 535, 24, 2, 12)
        box(u+2, 536, 20, 1, 26)
        box(u+2, 538, 2, bottom-538, 12)
        for k in range(5):
            box(u+4, 538+k*3, 10-2*k, 3, 25)
            box(u+4, 538+k*3, 9-2*k, 2, 22)
    for base in (0, 2048):
        # Rain pipe on the outside of the wall, terminating at the
        # laundry anchor. Brass straps signal the climbable section.
        u = base+1288
        box(u, 464, 8, 280, 1)
        box(u+1, 465, 6, 277, 16)
        box(u+2, 465, 4, 277, 17)
        box(u+2, 465, 2, 277, 10)
        for v in range(464, 744, 32):
            box(u-2, v, 12, 6, 1)
            box(u-1, v+1, 10, 4, 26)
            box(u, v+1, 8, 2, 23)
        for v in (704, 711):
            for j in range(5):
                box(u+3-j, v+j, 2+2*j, 2, 1)
                box(u+3-j, v+j, 2, 1, 23)
                box(u+3+j, v+j, 2, 1, 23)
    import floats
    town_clock(1552+(2048 if level == 1 else 0))
    floats.pack(world,3,520,648,544)
    if level == 1:
        basket(BED_X)
        floats.pack(world,3,2048+520,2048+648,544)
        # Both rides use the same precomposited 80 PAL poses.
        assert world.crop((488,504,680,552)).tobytes() == world.crop(
            (2048+488,504,2048+680,552)).tobytes()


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


def compile_map(out, level):
    source = (SRC/'tiles.bin').read_bytes()
    # The first glyph also guards the space against the last street tile.
    if source[:64] != bytes([1])*64:
        raise ValueError('HUD space needs a solid sky predecessor')
    # Row one completes the HUD, followed by solid sky to clear old pixels.
    tiles = []
    for i in range(31):
        tiles.extend((source[i*64:(i+1)*64], bytes([1])*64))
    # Symmetric 6-pixel heart. Leave a sky pixel on each edge even
    # at the widest point, plus the usual vertical guards.
    tiles[60] = bytes(21 if mask & (128 >> x) else 1
                      for mask in (0x00, 0x24, 0x7e, 0x7e, 0x7e, 0x3c, 0x18, 0x00)
                      for x in range(8))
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
    (out/'collision.bin').write_bytes(compact_collision(collision_map(level)))
    (out/'street.bin').write_bytes(world.tobytes())  # independent pixel reference
    return tiles, list(ids), cells


def pack_streets(base, streets):
    # Keep the 64 guarded font cells at the start of bank zero. The
    # maps use direct bank numbers so no extra lookup runs during play.
    font, first, _ = streets[0][1]
    common = set(first).intersection(*(art for _, (_, art, _) in streets[1:]))
    shared = [tile for tile in first if tile in common]
    # All five banks have the same 1023-cell WZ limit. Promote only as
    # many district-only cells as needed to minimise the fullest bank.
    # Preserve encounter order for stable IDs. No duplicate art or runtime
    # indirection, even if one district has much more detail than the other.
    groups = [[tile for tile in art if tile not in common] for _, (_, art, _) in streets]
    fixed = len(font) + len(shared)
    limit = (fixed+2)//3
    while fixed + sum(max(0, len(group)-limit) for group in groups) > 3*limit:
        limit += 1
    for group in groups:
        shared.extend(group[limit:])
    cells = font + shared
    stride = (len(cells)+2)//3
    if not 64 <= stride < 1024:
        raise ValueError('Shared FCM library exceeds three banks')
    for i, name in enumerate(('tiles.bin', 'tiles2.bin', 'tiles3.bin')):
        (base/name).write_bytes(b''.join(cells[i*stride:(i+1)*stride]))
    ids = {tile: 0x1000 + (i//stride)*1024 + i%stride
           for i, tile in enumerate(shared, 64)}
    for folder, (glyphs, art, indices) in streets:
        if glyphs != font:
            raise ValueError('Levels must use the shared HUD font')
        local = [tile for tile in art if tile not in ids]
        if len(local) >= 1024:
            raise ValueError(f'{folder} needs more than one local FCM bank')
        # Even a level using only shared art needs a nonempty WZ member.
        (folder/'local.bin').write_bytes(b''.join(local) or bytes(64))
        lookup = ids | {tile: 0x1c00+i for i, tile in enumerate(local)}
        words = [lookup[art[i-64]] for i in indices]
        data = struct.pack(f'<{len(words)}H', *words)
        half = len(data)//2
        (folder/'maps.bin').write_bytes(data[:half])
        (folder/'lower.bin').write_bytes(data[half:])
        print(f'{folder.name}: {len(shared)} shared and {len(local)} local street tiles')


if __name__ == '__main__':
    base = Path(sys.argv[1])
    streets = []
    for level, out in ((1, base), (2, base/'level2')):
        out.mkdir(parents=True, exist_ok=True)
        world = Image.new('L', (WIDTH, HEIGHT))
        pen = ImageDraw.Draw(world)
        draw_street(level)
        if level == 2:
            # The CWLV directory has a fixed map stride. Empty cells beyond
            # the camera clamp keep the unused quarter out of the tile banks.
            world.paste(0, (EAST_WIDTH, 0, WIDTH, HEIGHT))
        streets.append((out, compile_map(out, level)))
        tables(out, level)
        for origin in range(0, WIDTH if level == 1 else EAST_WIDTH, 2048):
            for x, y, ink in ((1056,584,9), (1352,464,1), (1544,584,10)):
                assert all(world.getpixel((origin+x+u, y)) == ink for u in (6,7,9,10))
    pack_streets(base, streets)
    (base/'cellar.bin').write_bytes(cellar.pack())
    backdrop.pack(base)
