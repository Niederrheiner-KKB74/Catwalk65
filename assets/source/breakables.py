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


# The lower ledge catches the fall. Each approach has at least 46px
# on either side of the trigger within the same X page.
AUTO = {
    1: [(128,640,696), (1104,624,696), (1464,536,584), (2400,592,640),
        (2672,536,584), (3512,536,584), (3976,592,640)],
    2: [(568,640,696), (1600,584,640), (3744,640,696)],
    4: [(672,608,696), (1600,584,696), (3744,592,696)],
}


def slots(n):
    """Sites in the same 352px padded viewport need distinct chip slots."""
    return (0,1,2,3,4,5) + ((5,0,2,3,2,4,0) if n == 1 else ())


def pose(n, site, frame, tilt=0):
    """Falling objects lean during the warning, then tumble and shatter."""
    assert 0 <= site < len(slots(n)) and 0 <= frame <= (10 if site < 3 else 9)
    if site >= 3 and frame >= 8:
        frame += 1
    rows = _POSES[n][frame % 2 if frame < 9 else frame-7]
    im = Image.new('L', (16, 16))
    for v, row in enumerate(rows, 15-len(rows)):
        for u, ink in enumerate(row, 1):
            if ink == '.':
                continue
            # The courtyard warning tips only the rim and flowers. Keep
            # the foot level and all four outline neighbours in the cel.
            x = u + tilt*(v < 5)
            y = v + tilt*(1 < v < 14)*((u >= 11)-(u <= 4))
            for dx, dy in ((0,-1), (-1,0), (1,0), (0,1)):
                if not im.getpixel((x+dx, y+dy)):
                    im.putpixel((x+dx, y+dy), 32)
            im.putpixel((x, y), _INK[ink])
    if frame == 0 and site < 2:
        # A tiny gold glint gives away the two hidden biscuits.
        for x, y in ((2,1), (1,2), (3,2), (2,3)):
            im.putpixel((x, y), 23)
        im.putpixel((2, 2), 42)
    if frame == 1 and site >= (6 if n == 1 else 3):
        # Two flashes at the lip of the ledge reinforce the leaning pose.
        for x,y in ((1,1),(2,2),(3,3),(15,0),(14,1),(13,2)):
            im.putpixel((x,y), 23)
    if frame < 9:
        return im.rotate(-90*(frame//2))
    return im


def address(n, site):
    """Return Attic bank and first 256-byte sprite page.

    Preserve the original eighteen sites in TRICKS and EXTRAS. The seven
    canopy falls follow the four pickup phases in TREE.
    """
    level = (1, 2, 4).index(n)
    if site < 3:
        return 14, 0x70 + 11*(3*level+site)
    if n == 1 and site >= 6:
        return 0x2a, 0x84 + 10*(site-6)
    k = 3*level + site-3
    if k < 4:
        return 14, 0xd3 + 10*k
    return 13, 0xcb + 10*(k-4)


def height(site, upper, lower, frame):
    impact = 9 if site < 3 else 8
    return upper-16 + 8*round((lower-upper)*min(frame, impact)**2/(8*impact**2))


def composite(target, image, n, site, coords):
    x, upper, lower = coords
    _, page = address(n,site)
    for frame in range(11 if site < 3 else 10):
        y = height(site,upper,lower,frame)
        assert 512 <= y <= 728 and not (x|y)&7
        bg = image.crop((x,y,x+16,y+16))
        obj = pose(n,site,frame)
        bg.paste(obj,mask=obj.point(lambda p: 255 if p else 0))
        tiles = b''.join(bg.crop((u,v,u+8,v+8)).tobytes() for v in (0,8) for u in (0,8))
        offset = (page+frame)*256
        assert offset+256 <= len(target) and not any(target[offset:offset+256])
        target[offset:offset+256] = tiles
    return tiles


def add_drops(extras, n, image):
    if n == 2:
        # The street has its own props. Use the corresponding gap here
        # for the courtyard pot's three transparent, guarded RRB poses.
        assert not any(extras[0xb000:0xb600])
        for i, tilt in enumerate((0, -1, 1)):
            cel = pose(2, 3, 0, tilt)
            offset = 0xb000 + i*512
            for x in (0, 8):
                extras[offset+64:offset+192] = cel.crop((x, 0, x+8, 16)).tobytes()
                offset += 256
    for site,coords in enumerate(AUTO[n],6 if n == 1 else 3):
        if address(n,site)[0] == 13:
            composite(extras,image,n,site,coords)
