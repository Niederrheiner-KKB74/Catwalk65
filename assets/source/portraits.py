"""Two native FCM miniatures for the end of the journey.

Each row runs from the left edge through the centre pixel. The eyes
share a light source, so add their reflections after building the mask.
The fixed ink indices are common to the room and all four levels.
"""

INK = dict(k=46, d=32, b=33, m=34, t=35, s=38, c=39, w=40, W=41, L=42,
           r=36, p=37, h=28, P=5, u=43, a=44, B=45, g=18, G=19)

# Ami has a narrow blaze, caramel points and a pale collar.
AMI = (
    '....dd...............',
    '...dstd..............',
    '...dcpstb............',
    '...dsrrstb...........',
    '...btPrpcstb.........',
    '...btPrrpsstd.w..w.W.',
    '...bthrppcsttwwcwwcWW',
    '...bthrpppccwcwcwWWWW',
    '...btrhhrppsccwWWWWWW',
    '...bmrpppWWWcwwWWwcww',
    '....mhrppswwwwWwcwwcw',
    '....mhhtcWWwwwccssctW',
    '...cttccwwcccsssttswW',
    '....scwWwcssttttmtcwW',
    '...ccWwcsmbbbbbbbtswW',
    '..wwWwctbbkkkkkkkbmWW',
    '...wwctbkkkuukkkkkbcW',
    '..cwcsmbkkaaukkkkkbsc',
    '.wWwwstmbkaaukkkkukts',
    '...wcsttmkuaBauuBambt',
    '..cwcssttmbBaBBaabmmt',
    '.wWWwccsttmbbbbbmtsss',
    '...wcwwcsssttttscwwcm',
    '..cwWwwwwcscscwwWWWbr',
    '.wwcwwcscsccwwWWWWWbh',
    '....wcsscccwwWwcWcWWb',
    '...cwwcwsccwWcWWWWWwb',
    '....cwwccscwwWWWWwbbm',
    '...cwcsccsscwwWbbbwcW',
    '.....ccwccssccwwwwwWW',
    '....wwccwccsssccwwwww',
    '......wcWWwcscssccccc',
    '.....wWwcwcwwccsccwcw',
    '.......cwWwcwwwccwWwW',
    '.......wwccwWwwWwWWWW',
    '.........wcswWcwWWwWW',
    '..........cwwcwWWwwWw',
    '............ccWwcwWww',
    '.............cwwswcWW',
    '...............c.wccw',
    '...................cc',
)

# Toffi has wider cheeks, the dark seal mask and a big cream ruff.
TOFFI = (
    '....kkk................',
    '...kbmbkk..............',
    '...kbttmbkk............',
    '...kmhPhtmbk...........',
    '...kmhPPhtmbk..........',
    '...kmhhrPhtmbk..s..csc.',
    '...kbhhhrPhtmbcscsscccs',
    '...kbmhhrrstmbsccscssss',
    '...kbthtthrtmscssstsscs',
    '...kbtsssstmmtststtstss',
    '...kbbmtmmtssttmsttmstt',
    '..tmmbtttttttmmtmtmbmtt',
    '...kbbbssttmmmmmbtmbmtm',
    '..mbbtctmmmmmbbmbbmbbmb',
    '.smbtsstmbbbbbbbbbbbdbb',
    '...tstmbbkkkkkkkbbbbdbb',
    '..tctmbkkkggkkkkkkbbdbb',
    '.tsttmbkkgggkkkkkkkdddd',
    'cstttmbbkGGgkkkkkgkdddd',
    '..tttmmmbGGLGgggGGkdddd',
    '.tstmmmbbkGGGLGGGgkdddb',
    'ccttmmmbbbkkGGGgkkbdddb',
    '..sttmmmbbbkkkkkbbbbbmb',
    '.csttmmmmmbbbbbbbbbbbmt',
    'wctstmttmmmmbbbbbbbdkbb',
    '..wsttttmmmmmttmmmtbdkk',
    '.wcstcstttmmmmmtmmstbdk',
    'wwcststsssttmssttssttmd',
    '...cwssttsstttsttttttmd',
    '..cwwcssttsssscsstmbbmw',
    '.cwwccsssttssccmbbmcwww',
    '...wcsccssttsscccccwwWW',
    '..cwwwwcwcsssttscwwwwww',
    '....wccwWwccssttsscccss',
    '...cwwswwwwwccsssscwcwc',
    '.....ccWwwcwwwcscwwWwcW',
    '.....cwwccwwWwwcwWwWWWW',
    '.......cwWwcwwcwwWwwWwW',
    '......cwwccswwWwWcwwWWW',
    '........csscwWwWwwWWWww',
    '..........cwccwwwwcwWww',
    '...........cwwwcwcwWwcw',
    '.............ccwcwwwwcc',
    '................cwcswwc',
    '..................c..wc',
)


def stamp(d, x, y, darker=False):
    rows = TOFFI if darker else AMI
    half = len(rows[0])-1
    for v, line in enumerate(rows):
        assert len(line) == half+1, (v, line)
        for u, ink in enumerate(line):
            if ink != '.':
                d.point((x-half+u, y+v), INK[ink])
                d.point((x+half-u, y+v), INK[ink])
    for sign in (-1, 1):
        iris = x + sign*(9 if darker else 7)
        top = y + (16 if darker else 15)
        d.box(iris, top+1, 2, 2, 42)
        d.point((iris+2, top+2), 41)
        d.point((iris-2, top+4), 41)
        # Sparse, single-pixel whiskers and a pair of muzzle freckles.
        j = y + (27 if darker else 25)
        for u, v in ((6, 0), (5, 1)):
            d.point((x+sign*u, j+v), 35 if darker else 38)
        for dy, end in ((-1, -3), (1, 2), (2, 6)):
            d.line((x+sign*7, j+dy, x+sign*14, j+(dy+end)//2,
                    x+sign*(21 if darker else 19), j+end), 41)
    d.point((x, y+(24 if darker else 23)), 35 if darker else 37)
