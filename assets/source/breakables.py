"""Loose objects along the trails. Zero is transparent in each 16x16 cel."""
from PIL import Image


_INK = {
    'b': 33, 'd': 24, 'o': 25, 't': 26, 'h': 7, 's': 8, 'w': 9,
    'r': 20, 'R': 21, 'p': 6, 'y': 23,
    'l': 50, 'g': 51, 'm': 52, 'L': 53, 'v': 54, 'V': 55,
}

# Upright and diagonal drawings alternate as the object tumbles. The last
# two poses show the fragments bouncing up and settling on the lower ledge.
_CHESTNUT = (
    (
        '......V',
        '...V..v...v',
        '...v.Vvv.vL',
        '...VvVsssvv.L',
        '.vvVshbbbhsvL',
        '..Vshotttohsm',
        '..vsohwhtodsL',
        'vVvsohhtoddsLv',
        '..VsotooddbsL',
        '..vshodddbhvL',
        '.vVvshbbhsvvLm',
        '...LvVssvVLm',
        '..v..Lm.vL..m',
        '......m..m',
    ), (
        '......v',
        '..v...LV..V',
        '...V.VvLvVv',
        '...vVvVvssvL.v',
        '.vvVvsshbbhsvL',
        '..vVshtoooodsv',
        '..vVstwhhtodsv',
        'vVvVsowhtodbsL',
        '..Vvstttoddbs',
        '..vLshooddbhLv',
        '.vVvLshbbhsvLm',
        '...LvVssvvLm',
        '..v..mm.vL..m',
        '......m..m',
    ), (
        '...v',
        '...L......V',
        '......h',
        '.V....ot....v',
        '.vL...dd...vL',
        '..Vs......sV',
        '...L..t...L..v',
        'V....hod....vL',
        'vLs..todb..sLm',
        '.vLs.dddb.sLm',
        '..Lm.bbb..mm',
    ), (
        'v....to......v',
        'LvLs.ddb.svLLm',
    ),
)

_POT = (
    (
        '.....RpR',
        '....pRyyR',
        '.Lm.RRyyR..Lm',
        '.gmLlRRr.lLmg',
        '..lgglglgmgl',
        '.htobblbbdot',
        'hsshhhhhttttoo',
        'httttttooooodd',
        '.dooooooodddd',
        '.ohhttttooodb',
        '..tshhhhhttd',
        '..ohttttoodd',
        '...ttoooood',
        '...oddddddb',
    ), (
        '........L',
        '......htmg.Rp',
        '.....hstglRyyR',
        '....htttblRyyR',
        '...htttobb.RR',
        '..htttoddgl',
        '..tttodtobgmmL',
        '..otodhttoo.gl',
        '.htodthottoo',
        'htohhtoodoto',
        'htthtoodddo',
        '.ttooodddb',
        '..ooooddb',
        '...dddb',
    ), (
        '..........pR',
        '..ht......RyR',
        '..od......rR',
        '.....L..g',
        'h....g..l...t',
        'tt.........ohd',
        '.oh...tt...ot',
        '..d..othd..d',
        '....dhto...ht',
        '.hto.ttd..otod',
        '.ood.dd..oddd',
    ), (
        '.ht...ot....ht',
        'tood.hodd.oodd',
    ),
)

_APPLE = (
    (
        '........o.LLmm',
        '.......o.Lmmg',
        '.......bmggl',
        '...pp..b..pp',
        '.ppRRRrbrRRRR',
        'pRRRRRRRRRRRRr',
        'pRwwpRRRRRRRRr',
        'RRwpRRRRRRRRrr',
        'RRpRRRRRRRRRrr',
        'RRRRRRRRRRRrrr',
        '.RRRRRRRRRrrr',
        '.rRRRRRRRrrrr',
        '..rRRRrrrrrr',
        '...rrr..rrr',
    ), (
        '.....ppp',
        '...ppRRRR',
        '..pRRRRRr..o',
        '..RRRwpRrbo',
        '.pRRwwRRr.gmL',
        'pRRRpRRRRlmgL',
        'pRRRRRRRRRgmL',
        'RRRRRRRRRRRgl',
        'rRRRRRRRRRRRr',
        '.rRRRRRRRRRrr',
        '..rRRRRRRRrrr',
        '..rRRRRrrrrr',
        '...rRrrrrrr',
        '....rrrr',
    ), (
        '.........Lm',
        '..s.....mg',
        '..h.....g',
        '......s.....p',
        'p.....h....sR',
        'Rs........sRr',
        '.Rs....b..hr',
        '.Rhs..o....s',
        '..rr....bs.sR',
        'ss...wssh..RRr',
        'Rrr..Rrr..rrr',
    ), (
        'ps....s.....sp',
        'RRrs.Rhr..sRrr',
    ),
)


_POSES = {1: _CHESTNUT, 2: _POT, 4: _APPLE}


def pose(n, site, frame):
    """Frames 0..10 for a chestnut, a flowerpot or an apple, in world inks."""
    assert 0 <= site < 3 and 0 <= frame <= 10
    rows = _POSES[n][frame % 2 if frame < 9 else frame-7]
    im = Image.new('L', (16, 16))
    for y, row in enumerate(rows, 15-len(rows)):
        for x, ink in enumerate(row, 1):
            if ink == '.':
                continue
            for dx, dy in ((0,-1), (-1,0), (1,0), (0,1)):
                if not im.getpixel((x+dx, y+dy)):
                    im.putpixel((x+dx, y+dy), 32)
            im.putpixel((x, y), _INK[ink])
    if frame == 0 and site < 2:
        # A tiny gold glint gives away the two hidden biscuits.
        for x, y in ((2,1), (1,2), (3,2), (2,3)):
            im.putpixel((x, y), 23)
        im.putpixel((2, 2), 42)
    if frame < 9:
        return im.rotate(-90*(frame//2))
    return im
