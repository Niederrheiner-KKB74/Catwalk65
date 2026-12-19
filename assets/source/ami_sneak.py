"""Ami under a 16px opening. Preserve the eyes, nose and whiskers."""

BACK = (
    '....WWWWCCWWW....',
    '..WWCWWWWWWWWCW..',
    '.WWWCWWWWWWWWWWW.',
    'WCWWWCCWWCWWCWWWW',
    'WWCWWWWCWWWWWWWCC',
    'CWTCTCTCTTTCTCCTS',
    '.TCTTTTSTSSSTSTT.',
    '...TSSSSSMMMMM...',
)
PLUME = (
    '...WWWW....',
    '..WCWWCW...',
    '.WCTCTCWW..',
    'WCT..STCWW.',
    'CT....STCWW',
    'S......STCW',
)
# The outer tips lower to the sides. The facial mask stays at native scale.
EARS = (
    '.D.............D.',
    '.BB...WWWWW...BB.',
    '.BPM.CWWCWWC.MPB.',
    '.MPPWWCTWTTCWPPM.',
    '..BWCCTMTMTCCWB..',
)


def paint(grid, phase, swat, mask):
    def stamp(x, y, rows):
        for j, row in enumerate(rows):
            for i, pixel in enumerate(row):
                if pixel != '.':
                    assert 0 < x+i < 31 and 9 <= y+j < 23
                    grid[y+j][x+i] = pixel

    def stroke(points, brush):
        for (x, y), (u, v) in zip(points, points[1:]):
            n = max(abs(u-x), abs(v-y), 1)
            for i in range(n+1):
                stamp(x-1+round((u-x)*i/n), y-1+round((v-y)*i/n), brush)

    rest = phase == 0
    i = (phase-1) % 8
    back_y = 14 if rest else (12, 12, 13, 13, 12, 12, 13, 13)[i]
    tail_y = 14 if rest else (11, 10, 10, 11, 12, 13, 13, 12)[i]
    # Keep one pair of paws planted as the other pair passes underneath.
    def paw(root, delay, near):
        p = (i+delay) % 8
        travel = (4, 1, -2, -4, -4, -2, 1, 4)
        lift = (0, 0, 0, 0, 1, 2, 2, 1)
        if rest:
            return root+(2 if near else -1), 22 if near else 21
        return root+travel[p], 21+int(near)-lift[p]

    for root, delay in ((11, 7), (22, 4)):
        x, y = paw(root, delay, False)
        stroke([(root, 17), (x, y)], ('SST', 'MSS', 'BMM'))
        stamp(x-1, y-1, ('STC', 'CWW'))
    stamp(1, tail_y, PLUME)
    stroke([(9, tail_y+4), (11, back_y+4)], ('WCC', 'CTC', 'TTS'))
    stamp(6, back_y, BACK)
    heel, sole = paw(9, 3, True)
    stroke([(10, back_y+3), (12, 18), (heel, sole-1)], ('CWW', 'CCT', 'TSS'))
    stamp(heel-1, sole-1, ('STC', 'WLW'))
    toe, foot = (27, 21) if swat else paw(21, 0, True)
    stroke([(18, 17), (17, 20), (toe, foot-1)], ('TCC', 'CWC', 'TSS'))
    stamp(toe-1, foot-1, ('STC', 'WLW'))
    stamp(13 if swat else 14, 9+int(rest), EARS+mask[7:14])
    if swat:
        stamp(24, 20, ('MMSTW', 'CCWWL', '..TCW'))
        stamp(28, 17, ('.gL', 'g..', '.gL', 'g..', '.gL'))
