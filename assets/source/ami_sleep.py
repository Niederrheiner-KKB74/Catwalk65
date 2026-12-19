"""Ami curled up on a cushion. Keep the nose and paws still as she breathes."""

# Her flank expands behind the head. The tail curls over the near side
# and ends in front of the folded paws.
FLANK = (
    '......WWWWWWW......',
    '....WWWCCWWWWW.....',
    '...WWCWWWWWCCWWW...',
    '..WWCWWWWWWWWWCWW..',
    '.WWWWWWCWWWWCWWCWW.',
    '.WCWWWCCWWWCWWCCTC.',
    'WCTWWCWWWWCTWCTTCCT',
    'CTCWWCTCWCTCCTSCCTS',
    'TCTTCCTTCCSTTSTSSSM',
    '.SSTTSSSTSSSSSMMSM.',
    '..MSSMSSMSSMSMMMB..',
)

PLUME = (
    '.TC................',
    'WWCS............WW.',
    'WWWCTS.......WWWWWC',
    'CWWWWCTSSSSWWWWCWWC',
    '.TWWCWWWWWWCCWWWTCT',
    '..TCWWCCWWWWWCCTTS.',
    '....STTCCCCCCTSS...',
    '.......SSSSSS......',
)

# Replace just the open eyes in the established mask.
LIDS = (
    '.WCTMMTCTCTMMTCW.',
    '.MnMMMnMBMnMMMnM.',
    '.TMnnnBMTMBnnnMT.',
    '.WCTMMTMSMTMMTCW.',
)

PAWS = (
    '..STTCCTSTTCC...',
    '.STWWWWCSWWWWC..',
    '.SWWLWCTSWLWTC..',
    '..TCTCTMSTCTT...',
)


def paint(grid, phase, left, mask):
    def stamp(x, y, rows):
        for j, row in enumerate(rows):
            for i, pixel in enumerate(row):
                if pixel != '.':
                    assert 0 < x+i < 31 and 0 < y+j < 23
                    grid[y+j][x+i] = pixel

    # Leave three rows below the outline for the side of the cushion.
    lift = (0, 0, 1, 1)[phase]
    stamp(2, 7-lift, FLANK)
    stamp(14, 16, PAWS)
    stamp(1, 12, PLUME)
    stamp(13, 4, mask[:7] + LIDS + mask[11:14])
    if left:
        for row in grid:
            row.reverse()

    # Float a single Z above the back. Draw it after the turn
    # so it reads the same way in both directions.
    if phase:
        sign = ('gggg', '..g.', '.g..', 'gggg') if phase < 3 else (
            'LLLLL', '...L.', '..L..', '.L...', 'LLLLL')
        x = 4 - phase
        stamp(32-x-len(sign[0]) if left else x, 4-phase, sign)
