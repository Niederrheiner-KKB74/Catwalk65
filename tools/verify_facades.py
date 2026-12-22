"""Check visible architectural details and matching terrain in the built D81."""
from pathlib import Path
import sys

from verify_loader import assets, expand_collision
from verify_storage import street_tiles

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
from street_layout import COLUMNS, GROUND, HOUSES, LEDGE, SOLID, STOREFRONTS, TOWERS, WATER, AIR


def check(level):
    files = assets()
    tiles = list(street_tiles([files[k] for k in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL','EAST')],
                              files['L1MAP']+files['L1LOW']+files['L1E']+files['L1SE']))
    terrain = expand_collision(files['L1COL'])

    def colour(x, y, expected):
        value = tiles[y//8*1024+512*(level-1)+x//8][y%8*8+x%8]
        assert value == expected, (level, x, y, value, expected)

    def support(x, y, expected=LEDGE):
        if level == 2 and 1824 <= x%2048 < 1856 and 592 <= y < GROUND:
            assert expected == SOLID
            return
        packed = terrain[y//16*256+x//16]
        offset = 4*((y//8)%2)+2*((x//8)%2)
        assert (packed >> offset) & 3 == expected, (level, x, y, packed)

    awnings = balconies = exits = 0
    for i, (start, width, floors, _) in enumerate(HOUSES):
        half, house = divmod(i, len(STOREFRONTS))
        origin = 2048*half
        for left, right, kind, covered in STOREFRONTS[house]:
            l, r = origin+left, origin+right
            assert start <= l < r <= start+width
            if kind == 'door':
                cx = (l+r)//2
                assert l+8 <= cx-32 and cx+32 <= r-8
                if level == 2 and i == len(HOUSES)-1:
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
                awnings += 1
                for x in range(l, r, 8):
                    colour(x, 640, 9)
                    support(x, 640)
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
            for v in range(GROUND-136*height, roof, 8):
                support(neighbour, v, SOLID)
    for origin in (0, 2048):
        # Every street crow rests on the metal rail of a bicycle rack.
        for u in range(origin+416, origin+440):
            colour(u, 696, 9)
            support(u, 696)
        for left in (320, 528, 1344, 1856):
            for u in range(origin+left, origin+left+24):
                colour(u, GROUND, 14)
                support(u, GROUND, WATER)
        for left in (288, 736) + ((1824,) if level == 2 else ()):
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
    assert (awnings, balconies, exits) == (22, 6, 3)
    print(f'Level {level} OK - {awnings} awnings, {balconies} balconies, {exits} fire exits, 2 roofs')


if __name__ == '__main__':
    for level in (1, 2):
        check(level)
