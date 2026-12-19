"""Stage 3b. Ami seen from behind on the 24-pixel-wide trellis."""

# Chocolate ear tips, a cream ruff and a darker stripe down the back.
HEAD = (
    '.D...........D.',
    '.BB.........BB.',
    '.BMB..CCC..BMB.',
    '.BMPMCWWWCMPMB.',
    '.SMMWWWWWWWMMS.',
    '..CWWWWWWWWWC..',
    '..WWCWWWWWCWW..',
    '.CWWWTCCCTWWWC.',
    'WCWWWCWTWCWWWCW',
    '..TWWWCWCWWWT..',
    '....TWWCWWT....',
)
BACK = (
    '..TCCCCCT..',
    '.TWWWCWWWC.',
    '.CWWWCWWWT.',
    '.CWCTCCTWC.',
    '.WWCTTTCCW.',
    'CWWTSTTTCWC',
    'WWCTSTTTWWC',
    'CWCTSMSTCWT',
    'TCCTSSSTTCS',
    '.STSMMMSST.',
)
TAIL = (
    '..STTCC..',
    '.TCWWWWT.',
    'SCWCTTCWT',
    'TCWS..STC',
    'TCS....ST',
    '.S.......',
)


def paint(grid, phase, attack):
    def stamp(x, y, rows):
        for j, row in enumerate(rows):
            for i, pixel in enumerate(row):
                if pixel != '.':
                    assert 0 < x+i < 31 and 0 < y+j < 23
                    grid[y+j][x+i] = pixel

    def stroke(points, brush):
        for (x, y), (u, v) in zip(points, points[1:]):
            n = max(abs(u-x), abs(v-y), 1)
            for i in range(n+1):
                stamp(x-1+round((u-x)*i/n), y-1+round((v-y)*i/n), brush)

    # The other forepaw takes the load half a cycle later. Tuck each
    # hind paw under the haunch before reaching for the next rung.
    sway = (0, 1, 1, 1, 0, -1, -1, -1)[phase]
    bob = (0, 0, 1, 1)[phase % 4]
    for side in (-1, 1):
        p = (phase + (4 if side > 0 else 0)) % 8
        paw_y = (8, 6, 3, 2, 3, 5, 7, 9)[p]
        paw_x = 16 + side*(10, 10, 9, 9, 9, 9, 9, 10)[p]
        if attack and side == 1:
            paw_x = 27
            stamp(28, paw_y-1, ('.gL', 'g..', '.gL', 'g..', '.gL'))
        stroke([(16+4*side, 11), (16+8*side, 10+bob), (paw_x, paw_y+1)],
               ('TCW', 'TCC', 'MST'))
        stamp(paw_x-1, paw_y-1, ('WLW', 'CWW', 'STC'))
        foot_y = (17, 18, 20, 21, 21, 20, 19, 17)[p]
        foot_x = 16 + side*(6, 7, 8, 8, 8, 8, 7, 6)[p]
        if side < 0:
            foot_left, heel_left = foot_x, foot_y
        stroke([(16+3*side, 15), (16+6*side, 14+bob), (foot_x, foot_y)],
               ('CWT', 'TCS', 'SMM'))
        stamp(foot_x-1, foot_y-1, ('TCW', 'WLW', 'MST'))
    stamp(11-sway, 8+bob, BACK)
    stamp(9+sway, 1+bob, HEAD)
    # The plume lags the hips. Its lighter tip curls up alongside Ami.
    tx = (2, 2, 1, 1, 1, 1, 2, 2)[phase]
    ty = (14, 13, 12, 12, 13, 14, 15, 15)[phase]
    stroke([(16-sway, 16+bob), (14-sway, 18+bob), (11, 17+bob), (tx+6, ty+2)],
           ('CTT', 'TTS', 'SSM'))
    stamp(tx, ty, TAIL)
    # The left hind paw is visible beneath the lifted plume.
    stamp(foot_left-1, heel_left-1, ('MSS', 'CWW', 'WLW'))
