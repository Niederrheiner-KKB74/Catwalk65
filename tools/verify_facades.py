"""Check visible architectural details and matching terrain in the built D81."""
from pathlib import Path
import sys

from verify_loader import assets, expand_collision
from verify_storage import street_tiles

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
from street_layout import COLUMNS, GROUND, HOUSES, LEDGE, SOLID, STOREFRONTS, TOWERS


def check(level):
    files = assets(level)
    tiles = list(street_tiles([files[k] for k in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL')],
                              files['L1MAP']+files['L1LOW']))
    terrain = expand_collision(files['L1COL'])

    def colour(x, y, expected):
        value = tiles[y//8*512+x//8][y%8*8+x%8]
        assert value == expected, (level, x, y, value, expected)

    def support(x, y, expected=LEDGE):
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
                colour(cx+13, 693, 23)  # brass handle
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
            neighbour, _, height, _ = HOUSES[i+1]
            assert neighbour == start+width and height > floors
            for v in range(GROUND-136*height, roof, 8):
                support(neighbour, v, SOLID)
    assert (awnings, balconies, exits) == (22, 6, 3)
    print(f'Level {level} OK - {awnings} awnings, {balconies} balconies, {exits} fire exits, 2 roofs')


if __name__ == '__main__':
    for level in (1, 2):
        check(level)
