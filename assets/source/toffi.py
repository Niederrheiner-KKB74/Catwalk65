"""Toffi, the larger, seal-coloured Ragdoll who shows Ami the way.

Transparent row-major frames. The colour numbers refer to the combined
street and Ami palette, including the pale leaf green for his irises.
"""
W, H = 34, 26
INK = dict(K=46, D=33, B=34, M=11, T=39, C=9, W=42,
           P=5, g=18, G=19)

# A broad mask, cream chin and full white ruff distinguish the two cats.
# Both eyes have a narrow dark pupil and the same catchlight.
FACE = (
    '.D...............D.',
    '.BB.............BB.',
    '.BPM...MTTTM...MPB.',
    '.BPPBMTTMMMTTMBPPB.',
    '.DBBMTMMMBMMMTMBBD.',
    '..BMTMMBBBBBMMTMB..',
    '.MMBBBDDDDDDDBBBMM.',
    '.MBDKKKKDDDKKKKDBM.',
    'TMBKGWKKBDBKGWKKBMT',
    '.MBgGKKGDBDgGKKGBM.',
    'MBBDgGGDBBBDgGGDBBM',
    '.TMBBBDMKKKMDBBBMT.',
    '..TMCTMTBKBTMTCMT..',
    '....TCCBMTMBCCT....',
    '......TCCWCCT......',
)
LOOK = (
    '..D................',
    '..BB............D..',
    '..BPM....MTTTM.BB..',
    '..BPPBMTTMMMTTMBP..',
    '..DBBMTMMMBMMMTBB..',
    '..BMTMMBBBBBMMTMB..',
    '.MMTMMBBDDDDDDDDBM.',
    '.MMMBBDKKKKDDDKKKD.',
    'TMMBBDKGWKKGBDKGWK.',
    '.MBBBDKgGKKGBDBGKg.',
    'MBBBBDDDgGGDBBBDgD.',
    '.TMBBBDDDDTMKKKMT..',
    '..TMMMTCTTTTBKBTM..',
    '....TTCCTTBMTBC....',
    '.......TCCCTT......',
)
SIT = (
    '....MTTCCCWCCTTM....',
    '...MTCCWWWWWWCCTM...',
    '..MTCCCWWWCWWCCCTM..',
    '..TCCWCWWWWWWCWCCT..',
    '.MTCTCWWWWWCWCCCTTM.',
    '.MTTTCCWWWWWWCCTTTM.',
    'MTTMMTCCWWCWCCCMMTTM',
    'TTMMBMTCWCWCCCTBMMTT',
    'TMMBBMTTCCCCCTTBBMMT',
    'MMBBBMBBTCCCTBBMBBMM',
    'MBBDBMMBTCTTBMMBDBBM',
    '.BBDDBMBTCTTBMBDDBB.',
    '.MBDDBBBMTTMBBBDDBM.',
    '..BCTCCCBBBBCCCTCB..',
    '.....WWCC..CCWW.....',
)
# The body's lower edge follows the spine from hip to shoulder.
BODY = (
    '.....TMTTTTTMTTT....',
    '...MTTTTMTTTTTTCTT..',
    '..MTTTMMTTTMTTTCWCT.',
    '.MTTMMMTTTTTTTCCWCCC',
    'MTMMMTTTTTMTTCCWWCCT',
    'TMMTTTMTTMMTCCWWWWCC',
    'MMMMTTMMMMMTCCWCWWCT',
    'MBMMMMMBMMMTTCCCWCC.',
    'BBMMBBMMBBMTTCCCTC..',
    '.BBBBBBMBMTTTTCTT...',
    '..DDBBBBTTCCTTT.....',
    '....DDBBBMMMT.......',
)
# Torso seen from the back as Toffi walks through the opening.
BACK = (
    '..D...........D..',
    '..BB...TTT...BB..',
    '..BBMTTMTTTTMBB..',
    '..DBMTMMMTTMTBD..',
    '..BMMTTMMTTTTMB..',
    '.BMMTTTTTTMTTMMB.',
    'MMTTTMTTTTMTTTTMM',
    '.MMMTTMMMMTTMMTM.',
    '..MMBBMMTMMBBMM..',
    '...MTTMTMMTTTM...',
    '...TTTTTTMTTTT...',
    '..TTMTTTTTTTMTT..',
    '.MTTTTTTTTTMMTTM.',
    '.MTTMTTTMTTMTTMM.',
    'MTTTMMMMMMMMTTTMM',
    'TTTMMMBBBBBMMTTTM',
    'TTMMMBBBDDBBMMTMM',
    'MMBMBBBDDDDBBMBMM',
    '.BBMBBBBBBBBMMBB.',
    '..BBMBBDDDDBBBB..',
    '...BBBD...DBBB...',
)


def frame(pose):
    grid = [['.'] * W for _ in range(H)]

    def put(x, y, colour):
        if colour != '.':
            assert 0 < x < W-1 and 0 < y < H-1, (pose, x, y)
            grid[y][x] = colour

    def stamp(x, y, rows):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                put(x+i, y+j, c)

    def fur(points, shades, upright=False):
        for (x, y), (u, v) in zip(points, points[1:]):
            length = max(abs(u-x), abs(v-y), 1)
            for t in range(length+1):
                a, b = x + round((u-x)*t/length), y + round((v-y)*t/length)
                for k, c in enumerate(shades):
                    d = k - len(shades)//2
                    put(a+d*upright, b+d*(not upright), c)

    def tail(points):
        fur(points, 'TMMBBD')
        fur(points[1:], 'MBB')
        x, y = points[0]
        stamp(x-1, y-2, ('.MB', 'MBB', 'BBD', '.DD'))

    if pose <= 5 or pose == 11:
        # Keep the feet fixed and swing only the free end of the plume.
        sweep = pose if pose < 4 else 1
        tail(((5, 20-3*sweep), (3, 21-2*sweep), (4, 21-sweep),
              (7, 22), (12, 21)))
        stamp(9, 10, SIT)
        if pose == 11:
            stamp(7, 1, [row[::-1] for row in LOOK])
        elif pose == 5:
            stamp(12, 1, LOOK)
        else:
            stamp(10, 1, FACE)
            if pose == 4:
                stamp(13, 9, ('DDDDD', 'KDDDK', 'BKKKB'))
                stamp(21, 9, ('DDDDD', 'KDDDK', 'BKKKB'))
    elif pose < 11:
        # Highest shoulder on take-off, highest hips and extended wrists
        # on descent. Fold all four legs under the chest at touchdown.
        hip, shoulder, head, tip, paws = (
            (17, 18, 7, 11, ((13,23),(24,23),(9,24),(27,24))),
            (17, 12, 1, 15, ((10,23),(26,18),(6,24),(30,16))),
            (14, 14, 3,  8, ((10,21),(26,20),(4,19),(30,19))),
            (11, 16, 5,  4, ((9,18),(24,23),(5,16),(28,24))),
            (16, 19, 8,  9, ((13,23),(24,23),(9,24),(28,24))),
        )[pose-6]
        tail(((2,tip), (4,tip+1), (6,(tip+hip)//2), (10,hip)))
        for j, (x, y) in enumerate(paws):
            if j == 2:
                for k, row in enumerate(BODY):
                    for i, c in enumerate(row):
                        rise = round((shoulder-hip)*min(13, max(0, i-3))/13)
                        put(6+i, hip-5+k+rise, c)
            front = j % 2
            origin = (21, shoulder) if front else (11, hip)
            knee = ((origin[0]+x)//2-1, (origin[1]+y)//2)
            fur((origin, knee, (x,y-1)), 'BMMB' if j >= 2 else 'DBBD', True)
            stamp(x-1, y-1, ('BMT', 'CWW') if j >= 2 else ('DBM', 'TCC'))
        stamp(14, head, LOOK)
    elif pose == 12:
        stamp(11, 22, ('BMMB...BMMB','TTCT...TCTT','CWWC...CWWC'))
        stamp(8, 3, BACK)
        tail(((4,17), (6,20), (10,21), (16,19)))
    elif pose == 13:
        stamp(12, 19, ('BMMB...BMMB','CTCT...TCTT','.......CWWC'))
        stamp(9, 1, BACK[:19])
        fur(((16,15), (13,18), (12,21)), 'DBBMMB', True)
        stamp(10,21, ('DBBMM', 'DBBBB', '.DDD.'))
    elif pose == 14:
        stamp(11, 1, (
            '...MTTTTTM...',
            '.MTTTTTTMTTM.',
            '.TTTTTMTTTMM.',
            'TTMTMMMMMTTMM',
            'TTMMMBBBMBBMM',
            '.MBBBDDDDBBM.',
            '..BBDDDDDDB..',
            '...BCB.DBCC..',
            '...CWW...CC..',
        ))
        fur(((17,7), (15,12), (15,16), (16,18)), 'DBMMB', True)
        stamp(15,18, ('MBM','DBB','.D.'))
    else:
        fur(((17,2), (17,5), (19,8)), 'DBMMB', True)
        stamp(18,8, ('MBM','DBB','.D.'))

    out = bytearray()
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c == '.' and any(0 <= i < W and 0 <= j < H and grid[j][i] != '.'
                                for i, j in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                c = 'K'
            out.append(0 if c == '.' else INK[c])
    return bytes(out)


def pack():
    frames = [frame(i) for i in range(16)]
    assert len(set(frames)) == 16 and all(len(f) == W*H for f in frames)
    return b''.join(frames)
