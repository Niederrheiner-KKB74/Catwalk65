"""Stage 8c. Ami and Toffi greet cheek to cheek, then Toffi noses a vent."""

import toffi


def ami_frame():
    """Lean into the greeting, keeping the outline, paws and raised tail."""
    import ami_rrb

    # At the left screen edge Ami's right cheek already reaches x=31.
    # Turn her face by moving just the features towards Toffi.
    data = bytearray(ami_rrb.sprite(0))
    for y, row in enumerate((
        'WCTMMTCTCTMMTCW',
        'MSCTnnnTMMTnnnM',
        'TCTnTTTnBMnTTTn',
        'WCCCTMMMSMTMMCW',
        '.LLMMSCnnnCSML.',
        '..TLLTDCnCDLT..',
        '....CTTDTDTC...',
    ), 8):
        for x, c in enumerate(row, 16):
            if c != '.':
                data[y*ami_rrb.W+x] = ami_rrb.INK[c]
    return bytes(data)


# The near ear stays upright as the other ear tips towards Ami. The
# eyelids arch up over the two cheeks, with the narrow eye furthest left.
LEFT = tuple(row[::-1] for row in toffi.LOOK)
RUB = LEFT[:7] + (
    '.DBBBBDDBBBBDBBMMM.',
    '.DBKKBDDBKKKBDDBMMT',
    '.BKBBKDBKBBBKDBBBM.',
    '.DBBBBBDBBBBDDBBBBM',
) + LEFT[11:]

# A low forward stretch. His paws stay on the pavement, the plume
# counterbalances the lowered head. The nose sits at local x=5.
SNIFF = (
    '....................MTTTCCTM.....',
    '...................MTMBBMMCTM....',
    '..................TMB...BMMTTM...',
    '..................MB......BMTTM..',
    '........................MMBMTTB..',
    '.......................MBMTTMB...',
    '.................TTTMMBBMTTMB....',
    '..............TMTTTTTTMMBBBMD....',
    '...........MMTTTCTTTTMMMMMMB.....',
    '............TMTTTTTTCTMMMBBD.....',
    '.....D.....TCTTTTDDTMMMMMBBBD....',
    '....BBD...CTTTTMBBBDTMMMBMBBD....',
    '....BPBMTTTTMTMBPPBDTMMBBMBBD....',
    '...MBPBBMTTMTMBPPBDTBBBBBBBD.....',
    '..MBBTTMMMMMBMMBBDMBBBDDDDBD.....',
    '..MBMMBDDDDBBBMMBMMBBBDDBMB......',
    '.MBDDDDDDDDDBBBMMTTMBDDMTMB......',
    '.DBKKDDDKKKKDBBMMTTCBDMTMBD......',
    '.DKWgKBGKWGgKDBBMTTCBDMTCBD......',
    '.BgKGBBgGKKGDBBBMTTCBDBTTCB......',
    '.MDgDBBDgGGDBBMTTCTB..DBTMB......',
    '..TMKKKMTDTTTBBMMMTB.DDBTMB......',
    '...TBKBCTTCCCTCTMTCC..BCTCC......',
    '....MCCCTBWWW..DWWW...DWWW.......',
)


def _encode(grid):
    # Apply the same four-connected dark stroke as Toffi's original art.
    out = bytearray(toffi.W * toffi.H)
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c != '.':
                assert 0 < x < toffi.W-1 and 0 < y < toffi.H-1
                out[y*toffi.W+x] = toffi.INK[c]
            elif any(0 <= u < toffi.W and 0 <= v < toffi.H and grid[v][u] != '.'
                     for u, v in ((x-1, y), (x+1, y), (x, y-1), (x, y+1))):
                out[y*toffi.W+x] = toffi.INK['K']
    return bytes(out)


def _rub(deep):
    # Keep the seated body and tail from pose 11. Use a lowered tail
    # tip in the second pose to leave room for the dipped chin.
    grid = [['.'] * toffi.W for _ in range(toffi.H)]
    colours = {v: k for k, v in toffi.INK.items() if k != 'K'}
    source = toffi.frame(0 if deep else 11)
    for y in range(13, 25):
        for x in range(toffi.W if y >= 17 else 9):
            grid[y][x] = colours.get(source[y*toffi.W+x], '.')
    for y, row in enumerate(toffi.SIT, 10):
        for x, c in enumerate(row, 9):
            if c != '.':
                grid[y][x] = c
    # Tip the head one more pixel at the ear, keeping each eye intact.
    for y, row in enumerate(RUB, 4 if deep else 2):
        for x, c in enumerate(row, 3 if deep else 5):
            if c != '.':
                grid[y - int(deep and x >= 17)][x] = c
    return _encode(grid)


def toffi_frames():
    """IDs 21, 22 and 23, in that order. Each frame is 34 by 26 pixels."""
    grid = [['.'] * toffi.W for _ in range(toffi.H)]
    assert len(SNIFF) == toffi.H-2
    for y, row in enumerate(SNIFF, 1):
        assert len(row) == toffi.W-1
        grid[y][:len(row)] = row
    return [_rub(False), _rub(True), toffi.mirror(_encode(grid))]
