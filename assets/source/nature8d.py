"""Small woodland and garden vignettes for the transparent FCM layer.

A site is aligned to the map, never to the camera. Each drawing uses the
active chapter palette. Zero is transparent, including the gaps in the spray.
"""

from math import cos, pi, sin, tau

# Common ink and the six foliage colours shared by the forest and garden.
INK = {
    '#': 1, 'b': 24, 'o': 25, 'a': 26, 'h': 7, 'c': 8, 'w': 9, 'y': 23,
    'm': 49, 'G': 50, 'L': 51, 'T': 52, 'Y': 53,
    'd': 17, 'l': 18, 'B': 43, 'v': 45,
}


def paint(d, x, y, *rows, flip=False):
    for j, row in enumerate(rows):
        for i, key in enumerate(row[::-1] if flip else row):
            if key != '.':
                d.point((x+i, y+j), INK[key])


def leaf(d, t):
    # A slow turn presents alternating edges. The blade catches a little
    # air at each reversal, so it loses more height on the broad sweeps.
    if t >= 51:
        return
    a = tau*t/23
    x = 14 + round(10*sin(a) + 4*sin(t/8))
    y = round(t*1.6 + 2*sin(2*a))
    rows = (('..LLTY', '.LTTT.', 'GTLG..', 'm.....'),
            ('...LYL', '..TLL.', 'GG....'),
            ('..GLLG', 'mG....'),
            ('m.....', 'LGGT..', '.GTLL.', '..LTLG'))[t//3 % 4]
    # A corner can otherwise consume four glyphs for just four pixels.
    if x % 8 > 2 and y % 8 > 8-len(rows):
        y += 8-y % 8 if y % 8 >= 7 else 8-len(rows)-y % 8
    paint(d, x, y, *rows, flip=cos(a) < 0)


def fireflies(d, t):
    # Small arcs of pale green light, with two distinct pulse envelopes.
    for u, v, k in ((0, 8, t), (24, 0, (t+13) % 32)):
        a = tau*k/32
        x = u+round(3.5+1.5*cos(a))
        y = v+round(3.5+1.5*sin(2*a))
        if k < 23:
            if 5 <= k < 17:
                d.line((x-1, y, x+1, y), 53)
                d.line((x, y-1, x, y+1), 53)
            if 8 <= k < 14:
                d.point(((x-1, y-1), (x+1, y+1)), 52)
                d.point(((x-1, y), (x+1, y)), 54)
            d.point((x, y), 9 if 7 <= k < 15 else 55 if 3 <= k < 19 else 53)


def butterfly(d, t):
    # A tiny orange tip. A lazy figure eight, then settle and fold the wings.
    a = tau*min(t, 48)/48
    x = 20 + round(20*sin(a))
    y = 12 + round(8*cos(2*a) - 4*sin(a))
    wings = t % 4 if t < 48 else (0, 1, 2, 1)[(t-48)//4]
    if wings == 0:
        paint(d, x, y, '#w#...#w#', '#yh#.#hy#', '.ha#.#ah.', '.cyy#yyc.',
              '..h#.#h..', '..#...#..')
    elif wings == 2:
        paint(d, x+3, y, '#.#', 'wy#', '.h#', '.a#', '.##', '.#.')
    else:
        paint(d, x+1, y, '.#...#.', '#w#.#w#', '#yh#hy#', '.ah#ha.', '..y#y..', '..#.#..')


def squirrel(d, t):
    # Clings to the left edge of the trunk (local x=8). Only the high
    # plume, ears, forepaws and muzzle move. Both back feet stay put.
    flex = (0, 1, 2, 2, 1)[t-14] if 14 <= t < 19 else int(t in (4, 5, 28))
    paint(d, 9-flex, 0, '..###..', '.#cha#.', '#chhaa#', '#haoao#', '#a##oo#',
          '.#.#ao#', '...#ao#', '..#aa#.', '..#ao#.')
    paint(d, 3, 7, '...###..#ao#', '..#yaa##ao#.', '.#wcho#ao#..', '.#choooao#..',
          '.#caaooo#...', '..#aooo#....', '.#hb###.....', '####........')
    nibble = int(t in (6, 8, 10, 21, 23, 25, 27))
    paint(d, 1, 1+nibble, '....#.#.', '...#a#a#', '..#hha#.', '.#chaao#',
          '#ah#hao#', '#ccchho#', '.#whha#.', '..####..')
    if t in (12, 29):
        d.line((3, 5, 5, 5), INK['o'])
    # Hazelnut and the two little paws around it.
    paint(d, 0, 8-nibble, '.bbb.', '#yyab', '.aohh', '..##.')


def sun(d, t):
    # Diagonal slivers between distant branches. A broken edge lets the
    # teal forest palette carry most of the light, with dust motes drifting.
    strength = min(5, t, 26-t)
    if strength <= 0:
        return
    for v in range(24):
        u = 11-v//2
        if (v*7) % 5 < strength:
            d.point((u, v), 59)
            if v % 2:
                d.point((u+2, v), 59)
            if 4 < v < 21 and v % 3:
                d.point((u+5, v), 59)
    for k in (t, t+10):
        y = k % 16 + 4
        if strength >= 4:
            d.point((14-y//2, y), 19)


def bee(d, t):
    # Forage at two rose heads. Hover before dropping onto each blossom.
    a = tau*t/64
    x = 12-round(11*cos(a)+cos(3*a))
    y = 11 + round(8*cos(2*a) + 2*sin(5*a))
    flip = t >= 32
    wings = ('..ww.v.', '.vwvv..', '...v...') if t % 2 else ('.......', '.......', '.wwv...')
    paint(d, x, y, *wings, '.#####.', '#y#y#y#', '.a#y###', '..#.#..', flip=flip)


def dragonfly(d, t):
    # Hover, dart and hover again. Slow the last pixels before each turn.
    dx = (0, 0, 1, 1, 2, 4, 9, 17, 26, 34, 39, 42, 44, 44, 45, 45)
    x = dx[t % 16]
    if t >= 16:
        x = 45-x
    y = round(6+3*sin(tau*t/16)+2*cos(tau*t/8))
    wings = ('..vv..ww.', '....vvw..') if t % 2 else ('.........', 'wwvv..vww')
    paint(d, x, y, *wings, '.....#..##', 'BddddBBv#l', '.....#..##',
          '....vwv...' if t % 2 else '..ww..vv..', flip=t >= 16)


def blue_tit(d, t):
    # Return to the hole in the fence's nesting box, then peer out. The
    # feet touch its wooden peg at x=12 and y=16 relative to the site.
    if t >= 52:
        return
    if t < 5 or t >= 47:
        k = min(t, 51-t)
        paint(d, 10, 7, '.BBB.', 'BvvvB', '.w##.', '.yy#.', '.yy..' if k >= 3 else '.....')
        return
    fly = max(0, 12-abs(t-26))
    x = (7, 8, 9, 10, 12, 14, 16, 18, 20, 22, 24, 25, 26)[fly]
    y = 5-round(4*sin(pi*fly/12))
    flip = t >= 27
    paint(d, x, y, '.....###..', '....#BBB#.', '....BvvBB.', '....#ww#yy', '....#wcc#.',
          '..#BBBB#..', '.#BvvByy#.', '#ddBByyy#.', 'BB#..cy#..', '.....##...', flip=flip)
    if fly:
        if t % 4 == 1:
            wing = ('BB....', 'BvB...', 'BvvB..', '.BvvB.', '..BBd.', '...BB.')
            dy = 0
        elif t % 4 == 3:
            wing = ('..BBB.', '.BvvB.', 'BvvB..', 'BvB...', 'BB....')
            dy = 6
        else:
            wing = ('BBBBB.', 'Bvvvd.', '..BBB.')
            dy = 5
        paint(d, x+(4 if flip else 0), y+dy, *wing, flip=flip)
    else:
        d.point(((11, 15), (13, 15)), 33)


def frog(d, t):
    # A puff of the throat and a quick blink on an existing lily. Keep
    # the tiny outline strictly below the top edge of the water.
    puff = t in (9, 10, 11, 15, 16, 17)
    y = 2 if puff else 3
    paint(d, 0, y, '.mm..mm.', 'mTTYYTTm', 'm#mYYm#m', 'GTTYYTTG', '.GmmmmG.',
          'mGYccYGm', 'LGYwwYGL', 'TmGGGGmT', 'T.m..m.T')
    if t in (4, 27):
        for x in (1, 5):
            d.line((x, y+2, x+1, y+2), INK['G'])
    if puff:
        paint(d, 2, 7, 'YccY', 'cwwc', 'cccc', '.YY.')
        d.point(((1, 11), (6, 11)), INK['T'])


def sprinkler(d, t):
    # The jet sweeps across a bed of roses. Each drop keeps the direction
    # at launch, giving the spray a slight lag as it changes direction.
    paint(d, 16, 17, 'dddddd', 'lvvvvl', '.#dd#.', '..dl..', '..dl..', '.#dd#.', 'dddddd')
    for age in range(t % 2, 15, 2):
        speed = cos(tau*(t-age)/32)
        x = 18 + round(speed*age*1.14)
        y = round(16-3.5*age+.27*age*age)
        d.point((x, y), 9)
        if age % 3:
            d.point((x, y+(1 if age < 7 else -1)), 45)


def sites(world):
    """Emit clip names, anchors, drawings, frame counts, clock shifts and phases."""
    if world == 1:
        groups = (
            (butterfly, 64, 2, [(8, 696), (616, 704), (1120, 704),
                                (2536, 704), (3168, 704), (3928, 696)]),
            (squirrel, 32, 3, [(256, 624), (1080, 592), (2232, 520), (3128, 600)]),
            (leaf, 64, 2, [(184, 584), (656, 544), (984, 544),
                           (1496, 544), (1648, 592), (1888, 464), (2424, 528),
                           (2824, 496), (3608, 592), (3824, 448)]),
            (fireflies, 32, 3, [(64, 640), (336, 624), (832, 656), (1344, 632),
                                 (1800, 672), (2144, 488), (2776, 688), (3448, 624)]),
            (sun, 32, 3, [(496, 552), (1520, 488), (2080, 608), (3296, 560)]),
        )
    else:
        assert world == 4
        groups = (
            (bee, 64, 2, [(24, 672), (528, 672), (1344, 672),
                          (2416, 608), (3632, 672)]),
            (dragonfly, 32, 2, [(432, 640), (816, 704),
                                (2160, 624), (2536, 576), (3384, 568), (3808, 584)]),
            (frog, 32, 3, [(256, 744), (840, 744), (1376, 744), (1632, 744),
                           (2136, 744), (2776, 744), (3328, 744), (3824, 744)]),
            (blue_tit, 64, 2, [(112, 624), (1112, 624), (3096, 624)]),
            (sprinkler, 32, 2, [(1816, 712), (2912, 712)]),
        )
    for draw, frames, shift, anchors in groups:
        for i, (x, y) in enumerate(anchors):
            phase = (i*23 + x//32 + y//32) % frames
            yield draw.__name__, x, y, draw, frames, shift, phase
