"""Stage 3a1. Wall poses in Ami's native 32 by 24 pixel grid.

Face right while gripping a wall on the right, and when pushing off a
wall on the left. The other side mirrors the complete silhouette.
"""
# Rows use the existing fur shades. The paws meet the wall at column
# 27, just inside the 24-pixel collision box that starts at column 4.
RUMP = (
    '......CCCCWW...',
    '....TCCWWWWWC..',
    '..TCCWWWWWWWWC.',
    '.TCWWWWWWCWWWWC',
    '.CWWWCCWWWWWWCC',
    'CWWWCWWWWWWWCTT',
    'CWWWWWWWCWWCCT.',
    'TCCWWWWCCCCTT..',
    '.TCCTCCTCTTS...',
    '..SSTTTSSS.....',
)
HAUNCH = (
    '..WWWCC.',
    '.WWWWWWC',
    'CWWWWWWT',
    'TCWWWWCT',
    'STCWCCT.',
    '.STTTS..',
)
# Tail raised behind her, out of the way of the rear paws.
PLUME = (
    '..CCC..',
    '.CWWWC.',
    'CWWCCT.',
    'WWCTT..',
    'CWWWC..',
    'TCCWWC.',
    '.TCWWWC',
    '..TTCWC',
    '...STTC',
)
# Relative head, hip and tail positions, high and low front contacts,
# then rear contact heights. Shift the paws in pairs as her grip slips.
GRIP = (
    (8, 1,  8, 11, 1,  7,  7, 12, 17, 21),
    (8, 2, 10, 12, 2,  6,  5, 11, 16, 20),
    (8, 2,  9, 12, 1,  5,  6, 12, 17, 21),
    (8, 1,  9, 12, 1,  4,  7, 12, 17, 21),
    (8, 1,  9, 11, 1,  5,  6, 13, 17, 22),
)
# Head, hip, tail, rear foot and reaching front foot during the
# turn, extension of the hind legs, and release into ordinary flight.
PUSH = (
    (10,1, 10,16, 1, 5,  3,21, 25,16),
    (12,1, 11,15, 1, 5,  2,22, 27,15),
    (14,1, 12,14, 1, 6,  3,21, 28,14),
)


def paint(phase, attack, stamp, mask, body):
    """Build the silhouette back to front before the shared outline pass."""
    def limb(points, colours):
        for (x, y), (u, v) in zip(points, points[1:]):
            n = max(abs(u-x), abs(v-y), 1)
            for i in range(n+1):
                a, b = x+round((u-x)*i/n), y+round((v-y)*i/n)
                stamp(a-1, b-1, colours)

    far = ('TTS', 'SSM', 'MBB')
    near = ('WWW', 'CWC', 'TTS')
    if phase < 5:
        hx, hy, x, y, tx, ty, high, low, toe, foot = GRIP[phase]
        # The plume rises as weight transfers from the forelegs to
        # the hind legs. A dark far leg separates each pair of paws.
        limb([(tx+5, ty+6), (x-2, y+6), (x+4, y+7)], near)
        stamp(tx, ty, PLUME)
        limb([(19, 13), (24, high+4), (26, high)], far)
        stamp(25, high-2, ('.CW', 'CWW', 'TCC', '.TS'))
        # Lift the far hind paw briefly before placing it again.
        pad = (26, 24, 25, 26, 26)[phase]
        limb([(x+7, y+6), (22, toe+1), (pad, toe)], far)
        stamp(pad-1, toe-1, ('TCW', 'CWW', '.SM'))
        stamp(x, y, RUMP)
        stamp(x+2, y+5, HAUNCH)
        limb([(x+7, y+8), (20, 21), (25, foot-1)], ('MBB', 'TTS', 'SSM'))
        stamp(24, foot-2, ('..DC', 'STWW', 'CWLW'))
        limb([(17, 16), (21, 16), (26, low)], ('CWW', 'TCW', 'SMB'))
        stamp(25, low-2, ('.CW', 'WLW', 'CWW', '.TS'))
        stamp(23, hy+7, ('.D', '.D', '.B', '.M'))
        stamp(hx, hy, mask)
        if attack:
            stamp(28, low-3, ('.gL', 'g..', '.gL', 'g..', '.gL'))
    else:
        hx, hy, hip, back, tx, ty, heel, sole, u, v = PUSH[phase-5]
        limb([(tx+5, ty+6), (7, back+1), (hip, back)], near)
        stamp(tx, ty, PLUME)
        lift = phase-5
        limb([(hip+2, back), (hip+1, 18), (heel+6, 21-lift)], far)
        stamp(heel+5, 21-lift, ('STC', 'CWW'))
        limb([(18, 12), (20, 17), (21, 18)], far)
        stamp(20, 18, ('STC','CWW'))
        for dy, row in enumerate(body):
            for dx, c in enumerate(row):
                slope = round((back-10)*min(12, max(0, dx-3))/12)
                stamp(hip-4+dx, back-4+dy-slope, (c,))
        stamp(hip-2, back-1, HAUNCH)
        limb([(hip+1, back+3), (hip-3, sole-3), (heel, sole-1)], near)
        stamp(heel-1, sole-1, ('WCT', 'WLW'))
        limb([(18, 15), (22, 16), (u, v)], near)
        stamp(u-1, v-1, ('WLW', 'TCW'))
        stamp(hx, hy, mask)
        if attack:
            stamp(28, v+1, ('.gL', 'g..', '.gL', 'g..', '.gL'))


def encode(frames):
    """The next frame's leading guard also protects the final column."""
    assert 0 < len(frames) < 64 and all(len(f) == 768 for f in frames)
    data = bytearray()
    for frame in frames:
        for x in range(0, 32, 8):
            data += bytes(64)
            for i in range(x, 768, 32):
                data += frame[i:i+8]
    return bytes(data)+bytes(64)
