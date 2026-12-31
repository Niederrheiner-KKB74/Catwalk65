"""Ami sitting to wash her paw. Six facing-right poses, then their mirrors."""

# The near hind leg folds under the flank. The same far forepaw supports
# Ami throughout, including when the near paw goes over her face.
SIT = (
    '...........WWWWW.....',
    '.........WWWCCWWW....',
    '.......WWWCCWWWWWW...',
    '.....WWCCWWWWWWWCWW..',
    '...WWWCTWWWWWWWWWCW..',
    '..WWWCCWWWWCWWCWWCC..',
    '.WCWWWWWWCWWWCCWWCT..',
    '.CWWWWWCWWWWCCWWCCTS.',
    'TWWWCCTCWWWCCWWCTTSS.',
    'CWWCWWWCTCCTCWCTMSTS.',
    'CWCWWWWWTCTMCTTS.MSS.',
    '.CWCWWCCTSMSSSM..MSTC',
    '.TTCWCTTTSTSS....SCWW',
    '..SSTTTWCWWC.....CWLW',
)

LEG = (
    'CWWC.',
    'CTWC.',
    'STCT.',
    'STCT.',
    'MTCW.',
    'BTCWT',
    'BWLWC',
)

LICK = (
    '..DDD.',
    '..DPD.',
    'DPpPD.',
    '.PPD..',
)

CLOSED = (
    '.WCTMMTCTCTMMTCW.',
    '.MSnnnTMBMTnnnSM.',
    '.TnTTTnBMBnTTTnT.',
    '.WCTMMTMSMTMMTCW.',
)
DROWSY = (
    '.WCTMMTCTCTMMTCW.',
    '.MnnnnnMBMnnnnnM.',
    '.SncnnbBMBbnncnS.',
    '.TMbccbMSMbccbMT.',
)

PAW = (
    '....DDD.',
    '...DLWWD',
    '..DWLWLD',
    '.BWCWCTD',
    'BSCTTSD.',
    'MCTSSD..',
    '.SMMB...',
)
ELBOW = (
    'CWWCTB',
    'TCWCTB',
    'STCCTB',
    '.STTMB',
    '..MMB.',
)
WIPE = (
    '..DDD.',
    '.DLWLD',
    'DLWCLD',
    'DWWCTD',
    'DTCCTD',
    '.STTSD',
    '.BTCCD',
    '.BSTCD',
    '..BTSD',
    '..BSM.',
)


def paint(grid, phase, mask, tail):
    def stamp(x, y, patch):
        for j, row in enumerate(patch):
            for i, pixel in enumerate(row):
                if pixel != '.':
                    assert 0 < x+i < 31 and 0 < y+j < 23
                    grid[y+j][x+i] = pixel

    stamp(1, 6 if phase in (1, 2, 3) else 5, tail)
    stamp(6, 9, SIT)

    # Tilt into the lick and lean into the raised paw. Only the lids
    # change within the mask, keeping the ears and muzzle on whole pixels.
    if phase:
        mask = mask[:7] + (DROWSY if phase == 1 else CLOSED) + mask[11:]
    stamp(13 if phase >= 4 else 14, 2 if phase == 2 else 1, mask)

    if phase == 0:
        stamp(17, 16, LEG)
    elif phase in (1, 2):
        stamp(15, 15, ELBOW)
        stamp(14, 15, PAW)
        if phase == 2:
            stamp(19, 15, LICK)
    elif phase == 3:
        stamp(15, 14, ELBOW)
        stamp(14, 12, PAW)
    else:
        stamp(14, 14, ELBOW)
        stamp(14, 9 if phase == 4 else 6, WIPE)


def frames():
    """Sit, raise paw, lick, then brush the muzzle, cheek and ear."""
    from ami_rrb import H, W, MASK, TAIL, mirror, outline

    right = []
    for phase in range(6):
        grid = [['.'] * W for _ in range(H)]
        paint(grid, phase, MASK, TAIL)
        right.append(outline(grid))
    return right + [mirror(frame) for frame in right]
