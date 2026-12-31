"""Small background events tied to the actual windows, gutters and alleys.

The two street blocks share their geometry but never their phases.
0 in the drawing buffer means that the underlying scenery stays visible.
"""

GUST = (0, 0, 1, 2, 2, 1, 0, -1, -2, -2, -1, 0, 1, 1, 0, 0)


def stockings(d, t):
    """Two socks pegged between the heart T-shirt and the jeans in yards.wash."""
    for i, x in enumerate((4, 11)):
        for y in range(2, 15):
            # The cuff stays anchored. The foot trails the gust by two frames.
            wind = GUST[(t-i-(y-2)//5) % 16]
            u = x + round(wind*(y-2)/12)
            toe = u - (y >= 12) - (y in (12, 13))
            colour = 20 if y in (2, 5, 8, 14) else 7
            d.line((toe, y, u+2, y), colour)
            d.line((toe, y, u, y), 21 if colour == 20 else 8)
        d.line((x+1, 0, x+1, 3), 24)
        d.point((x+1, 1), 8)


def towel(d, t):
    """Keep both pegs fixed as a fold travels towards the striped hem."""
    for y in range(2, 16):
        wind = GUST[(t-y//4) % 16]
        x = 4 + round(wind*(y-2)/13)
        edge = y in (2, 11, 13, 15)
        d.line((x, y, x+9, y), 17 if edge else 18)
        d.line((x+1, y, x+3+wind, y), 18 if edge else 19)
        d.point((x+4+wind, y), 17)
    for x in (5, 12):
        d.line((x, 0, x, 3), 24)
        d.point((x, 1), 8)


def leak(d, t):
    """Leaking elbow, a slow bead, accelerating fall and splash on the brick cap."""
    d.rectangle((0, 0, 5, 3), 1)
    d.rectangle((2, 2, 5, 5), 1)
    d.line((0, 1, 4, 1, 4, 4), 17)
    d.line((0, 1, 3, 1), 11)
    d.line((2, 4, 5, 4), 58)
    # A shorter second drop follows the first one.
    a = t-17 if t < 30 else t-36
    if -12 <= a < 0:
        height = 1 + (a >= -7) + (a >= -2)
        d.line((3, 6, 3, 5+height), 45)
        d.line((4, 6, 4, 5+height), 15)
    elif 0 <= a < 7:
        y = 8 + (0, 2, 5, 11, 19, 30, 43)[a]
        d.line((4, y, 4, y+3), 14)
        d.line((3, y+1, 3, y+3), 45)
        d.point((3, y+2), 9)
        d.line((3, y+4, 4, y+4), 15)
    elif 7 <= a < 11:
        spread = a-7
        y = (55, 53, 52, 54)[spread]
        d.point((3-spread, y), 45)
        d.point((4+spread, min(55, y+1)), 14)
        if spread < 3:
            d.line((2, 55, 5, 55), 45 if not spread else 17)


def casement(d, t):
    """The centre sash tilts out, revealing the warm room and a moving curtain."""
    k = min(t, 31-t)
    if k < 4:
        return
    gap = (1, 3, 6, 8, 9)[min(4, k-4)]
    d.rectangle((3, 2, 12, 12), 25)
    d.rectangle((4, 3, 12, 10), 7)
    d.line((4, 3, 12, 3), 8)
    d.line((4, 12, 12, 12), 24)
    for y in range(3, 12):
        edge = 11 + (y < 7) - (y >= 7 and (t+y//3) % 8 < 4)
        d.line((edge, y, 12, y), 20)
        d.point((edge, y), 29)
    # Preserve the left hinge as the right edge comes forward.
    edge = 13-gap
    lip = gap//4
    d.polygon(((2, 1), (edge, 1-lip//2), (edge, 13+lip), (2, 13)), 1)
    d.rectangle((3, 2, edge-1, 12), 17)
    d.line((edge-1, 2, edge-1, 12+lip), 58)
    d.line((edge, 2, edge, 12+lip), 11)
    if gap <= 6:
        d.line((4, 8, edge-2, 5), 18)


def chimney(d, t):
    """Narrow wisps curl downwind and disperse into the skyline."""
    drift = (0, 1, 2, 2, 1, 0, -1, -2, -2, -1, 0, 1, 1, 0, 0, 0)
    for h in range(24):
        phase = (t-h) % 16
        x = 5 if h == 0 else 4 + drift[phase]
        if h >= 16 and (phase % 3 == 0 or h-16 > phase):
            continue
        colour = 58 if h > 16 else 59 if h > 8 else 11
        d.point((x, 24-h), colour)
        if phase < 12:
            d.point((x+1, 24-h), colour)
        if h < 12 and phase < 9 and x < 6:
            d.point((x+2, 24-h), 10 if h < 6 else 11)


def traffic(d, t):
    """A small three-lens light over a fence upright in the side street."""
    d.rectangle((0, 0, 7, 14), 1)
    d.line((1, 0, 6, 0), 11)
    d.line((1, 1, 1, 13), 3)
    d.line((1, 15, 4, 15), 1)
    # Red, red/amber, green, amber. The car follows the same clock.
    for y, on, shade, centre in ((3, t <= 6, 21, 6),
                                 (7, t in (6, 14, 15), 22, 23),
                                 (11, 7 <= t < 14, 18, 19)):
        d.rectangle((3, y-1, 5, y+1), shade if on else 2)
        if on:
            d.point((3, y-1), 8)
            d.point((4, y), centre)
            d.point(((2, y), (6, y)), shade)


def car(d, t):
    """The kerb is at y=728. Leave the existing railings in front of the car."""
    if not 28 <= t < 56:
        return
    origin = (t-28)*2-20
    paint = {'#': 1, 'b': 17, 'm': 18, 'l': 19, 'w': 10, 'r': 21, 'y': 8, 's': 11}
    for y, row in enumerate((
        '.....#mmmmmm#',
        '....#blw#blwb#',
        '...#bbll#bblwb#',
        '.#mmmmmmmmmmmmmmm#',
        'brmbbbbbmbbbmbbbmmy',
        'brb###bbbbbbb###bby',
        'ss##s##sssss##s##ss',
        '...###.......###',
    )):
        for u, key in enumerate(row):
            x = origin+u
            if key != '.' and 0 <= x < 32 and x % 16 >= 3:
                d.point((x, y), paint[key])
    for ahead, shade in enumerate((7, 26, 4, 4)):
        x = origin+19+ahead
        if 0 <= x < 32 and x % 16 >= 3:
            d.point((x, 5+ahead//2), shade)


def passer(d, t, west=False):
    """A shopper behind the railings, hidden by the planter and the tree."""
    x = 60-t if west else t-2
    direction = -1 if west else 1

    def dot(dx, y, colour):
        u = x+direction*dx
        if not (4 <= u < 56) or (u+8) % 16 < 3:
            return
        if y >= 7 and u < 19:
            return
        d.point((u, y), colour)

    # Keep one foot planted for six frames while the other one swings past.
    for leg in range(2):
        k = (t+6*leg) % 12
        foot = (3, 2, 1, 0, -1, -2, -3, -2, -1, 1, 2, 3)[k]
        rise = (0, 0, 0, 0, 0, 0, 1, 2, 2, 1, 1, 0)[k]
        for y in range(10, 16-rise):
            u = round(foot*(y-10)/(5-rise))
            dot(u, y, 1)
            dot(u-1, y, 16 if leg else 1)
        dot(foot+1, 15-rise, 1)
    y0 = int(t % 6 in (0, 1, 5))
    coat = (17, 18) if west else (20, 29)
    for j in range(5, 11):
        for i in range(-2, 2):
            dot(i, y0+j, coat[i >= 0])
    swing = (1, 1, 1, 0, 0, -1, -1, -1, -1, 0, 0, 1)[t % 12]
    for j in range(5, 9):
        dot(-1+round((j-5)*swing/3), y0+j, coat[0])
    dot(-1+swing, y0+9, 7)
    for j in range(10, 13):
        for i in range(-3, 0):
            dot(i+swing, y0+j, 25 if i == -3 else 26)
    for j in range(4):
        for i in range(-2, 2):
            dot(i, y0+j, 1 if i < 0 or j == 0 else 7)
    dot(0, y0+4, 26)
    dot(2, y0+2, 7)
    if west:
        for i in range(-3, 3):
            dot(i, y0+1, 13)
    else:
        dot(-3, y0+2, 1)
        dot(-3, y0+3, 1)


def westbound(d, t):
    passer(d, t, True)


def neon(d, t, x=4):
    """Warm-up, brief dimming, steady light. Only touch the existing diamond."""
    if t >= 12:
        return
    rim, body, bulb = ((24, 25, 26) if t in (0, 2) else
                       (21, 6, 8) if t in (1, 3, 11) else
                       (21, 23, 9))
    for j in range(-3, 4):
        for i in range(-3+abs(j), 4-abs(j)):
            r = abs(i)+abs(j)
            d.point((x+i, 3+j), rim if r == 3 else body if r >= 2 else bulb)


def neon_right(d, t):
    neon(d, t, 3)


def sites(world):
    if world == 2:
        for i, (x, y) in enumerate(((200, 584), (544, 544), (1400, 576),
                                     (1744, 528), (2104, 576), (2432, 504),
                                     (3080, 544), (3448, 576), (3776, 608))):
            if i in (1, 4, 6, 8):
                yield 'towel', x, y, towel, 16, 3, i*5 % 16
            else:
                yield 'stockings', x, y, stockings, 16, 3, i*5 % 16
        for i, x in enumerate((144, 1344, 3024, 3392)):
            yield 'leak', x, 616, leak, 64, 2, (i*23+8) % 64
        for i, (x, y) in enumerate(((96, 592), (432, 592), (1096, 592),
                                     (1632, 504), (1912, 592), (2600, 592),
                                     (2856, 504), (4008, 592))):
            yield 'casement', x, y, casement, 32, 4, (i*13+3) % 32
        for i, (x, y) in enumerate(((824, 496), (2208, 408),
                                     (3192, 408), (3872, 408))):
            yield 'chimney', x, y, chimney, 16, 2, i*7 % 16
    if world == 3:
        for half in (0, 1):
            # Green starts at light step 7, corresponding to car step 28.
            base = 2048*half
            phase = 3+half*8
            yield 'traffic', base+336, 672, traffic, 16, 4, phase
            yield 'car', base+320, 720, car, 64, 2, phase*4
            if half:
                yield 'westbound', base+1312, 712, westbound, 64, 2, 43
            else:
                yield 'passer', base+1312, 712, passer, 64, 2, 7
        for i, (a, b) in enumerate(((24, 128), (976, 904), (1616, 1680),
                                     (2160, 2088), (3024, 2952), (3664, 3728))):
            yield 'neon', a, 624, neon, 16, 3, i*7 % 16
            yield 'neon_right', b, 624, neon_right, 16, 3, (i*7+2) % 16
