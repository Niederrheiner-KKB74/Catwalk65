"""Check visible architectural details and matching terrain in the built D81."""
from pathlib import Path
import sys

from verify_loader import assets, expand_collision
from verify_route import LEFT, RIGHT, UP, Street
from verify_storage import street_tiles

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
from street_layout import (AIR, BED_X, BOOKSHOP, COLUMNS, EAST_WIDTH, GROUND,
                           HOUSES, LEDGE, SOLID, STOREFRONTS, TOWERS, WATER, WIDTH)


def check(level):
    files = assets()
    tiles = list(street_tiles([files[k] for k in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL','EAST')],
                              files['L1MAP']+files['L1LOW']+files['L1E']+files['L1SE']))
    terrain = expand_collision(files['L1COL'] if level == 1 else files['REEDS'][0xc000:0xc700])
    length = WIDTH if level == 1 else EAST_WIDTH

    def colour(x, y, expected):
        value = tiles[y//8*1024+512*(level-1)+x//8][y%8*8+x%8]
        assert value == expected, (level, x, y, value, expected)

    def support(x, y, expected=LEDGE):
        packed = terrain[y//16*256+x//16]
        offset = 4*((y//8)%2)+2*((x//8)%2)
        assert (packed >> offset) & 3 == expected, (level, x, y, packed)

    awnings = porticos = balconies = exits = 0
    for i, (start, width, floors, _) in enumerate(HOUSES):
        if start >= length:
            break
        half, house = divmod(i, len(STOREFRONTS))
        origin = 2048*half
        bays = BOOKSHOP if house == 1 else STOREFRONTS[house]
        for left, right, kind, covered in bays:
            l, r = origin+left, origin+right
            assert start <= l < r <= start+width
            if kind == 'door':
                cx = (l+r)//2
                assert l+8 <= cx-32 and cx+32 <= r-8
                if r == length:
                    colour(cx, 645, 9)       # sun through the arch
                    colour(cx-16, 675, 17)   # hedge
                    colour(cx, 703, 8)       # open path between the posts
                    colour(cx, GROUND-3, 26)
                else:
                    colour(cx+13, 693, 23)   # brass handle
                for u in range(l, r, 8):
                    support(u, GROUND, SOLID)
                    support(u, 696, AIR)
                    support(u, 720, AIR)
            if covered:
                stone = left in (352,648,808,1712)
                awnings += not stone
                porticos += stone
                for x in range(l, r, 8):
                    colour(x, 640, 9)
                    support(x, 640)
                if stone:
                    colour(l+8,642,10)
                    colour(l+8,645,11)
                for x in (l+3, r-5):
                    colour(x, 653, 8)  # studs on both outer piers
        for axis, column in COLUMNS[house]:
            if set(column) & set('be'):
                assert not set(column) & set('ws')
            for floor, kind in enumerate(column[:floors-1]):
                if kind not in 'be':
                    continue
                balconies += kind == 'b'
                exits += kind == 'e'
                cx, y = origin+axis, GROUND-160-136*floor
                colour(cx-5, y-32, 23)
                colour(cx-16, y-60, 18 if kind == 'e' else 7)
                support(cx, y)
        if house == 2:
            l, r, roof, kind = TOWERS[half][0]
            assert kind == 'terrace' and roof == GROUND-136*floors
            assert start <= origin+l < origin+r <= start+width
            for u in range(origin+l, origin+r, 8):
                support(u, roof)
                colour(u+2, roof+1, 23)
            colour(origin+(l+r)//2, roof-40, 9)
            for u in range(origin+r, start+width, 8):
                support(u, roof, SOLID)
            # The aerial carries a perched crow. Ami still walks on
            # the roof below and can jump straight through its top.
            for u in range(origin+912, origin+936):
                colour(u, roof-48, 11)
                support(u, roof-48, AIR)
                support(u, roof, SOLID)
            neighbour, _, height, _ = HOUSES[i+1]
            assert neighbour == start+width and height > floors
            outlet = 0 if half else 8
            for v in range(GROUND-136*height, roof-outlet, 8):
                support(neighbour, v, SOLID)
    for origin in range(0,length,2048):
        # The entrance between the ice cream parlour and the tea shop
        # must stay clear of both awnings across the old section seam.
        for u in range(origin+1504,origin+1592,8):
            support(u,640,AIR)
        # Every street crow rests on the metal rail of a bicycle rack.
        for u in range(origin+416, origin+440):
            colour(u, 696, 9)
            support(u, 696)
        for left in (320, 1344, 1856):
            for u in range(origin+left, origin+left+24):
                colour(u, GROUND, 14)
                support(u, GROUND, WATER)
        for left in (288, 736, 1824):
            for top in (696, 715):
                colour(origin+left+2, top+1, 9)
                colour(origin+left+9, top+1, 21)
                support(origin+left+9, top, SOLID)
            colour(origin+left+6, 686, 9)
        for left, right in ((64, 152), (392, 464), (576, 648), (888, 960),
                            (984, 1024), (1088, 1184), (1400, 1472),
                            (1600, 1696), (1880, 1952)):
            for x in range(origin+left+4, origin+right, 8):
                support(x, 696)
            support(origin+left-1, 696, SOLID if left == 1400 else AIR)
            support(origin+right, 696, AIR)
    if level == 1:
        assert BED_X == 2048 and (awnings,porticos,balconies,exits) == (18,8,6,3)
        colour(BED_X+24,GROUND-7,19)
    else:
        assert (awnings,porticos,balconies,exits) == (9,4,3,1)
    for base in range(0,length,2048):
        for x in range(base+368,base+480,8):
            support(x,584)
            colour(x,584,9)
        for x in range(base+648,base+712,8):
            for y in (488,552):
                support(x,y)
                colour(x,y,9)
        for x in range(base+544,base+568,8):
            for y in range(552,744,8):
                support(x,y,SOLID)
        for x in range(base+480,base+544,8):
            support(x,GROUND,SOLID)
            support(x,640)
        for x in range(base+480,base+648,8):
            support(x,544,AIR)
    print(f'District {level} OK - awnings {awnings}, stone lintels {porticos}, '
          f'balconies {balconies}, fire exits {exits}, roofs {length//2048}')


def scaffold(base):
    """Miss the moving stage, turn around on the canopy and retry."""
    a = Street(1, campaign=True)

    def approach(centre, feet):
        a.reset()
        a.cpu.a = 3
        a.call('startWorld')
        a.place(base+centre-12,feet)
        a.put('camera',base+centre-144)
        a.call('selectRide')
        assert a.get('rideId') == (6 if base else 3)
        # Park the cradle beyond the scaffold to isolate static geometry.
        a.ram[a.s['seatX']:a.s['seatX']+64] = [648 & 255]*64

    def position():
        return a.word('worldX')+12-base, a.word('feet')

    # Full run-off from both last pixels of the dock. The cat clears
    # neither the 64px gap nor the barrier and lands above the pavement.
    for edge in (478,479):
        approach(edge,584)
        a.tick(UP | RIGHT)
        a.tick(RIGHT,32)
        assert position() == (532,640) and a.get('grounded') and a.get('hp') == 9
        a.tick(LEFT,16)
        a.tick(LEFT | UP)
        a.tick(LEFT,20)
        assert position() == (458,584) and a.get('grounded') and a.get('hp') == 9

    # A kick at the scaffold turns Ami away from it. Check the highest
    # possible kick as well as late and early taps from the canopy.
    for kick in range(7,16):
        approach(532,640)
        for t in range(45):
            a.tick(RIGHT | UP*(t in (0,kick)))
            x,y = position()
            assert x <= 532 and (not a.get('grounded') or y >= 584)
    print(f'Scaffold at {base+544} blocks a running leap and wall kicks. Safe retry via canopy OK')


if __name__ == '__main__':
    for level in (1, 2):
        check(level)
    for base in (0,2048):
        scaffold(base)
