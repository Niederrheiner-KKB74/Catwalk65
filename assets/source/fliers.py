"""The owl, magpie and jay fit the street crow's 24x16 animation slots."""
from foes import Cel

# A dark flight feather, bright bar and patch of coverts are different on
# each species. Keep the same wing joints through the four beats of a dive.
_PLUMAGE = {
    # Tips, flight feathers, bar, shoulder, back, belly, toes, tail glint
    1: 'brhgowyo',
    2: 'npdwpwyd',
    4: 'npanghyp',
}


def _feathers(p, n, x, y, *rows):
    table = str.maketrans('FAMCDBYT', _PLUMAGE[n])
    p.put(x, y, *(row.translate(table) for row in rows))


def _face(p, n, cx, y, front=False, sleepy=False):
    """Two golden disks, a white cheek or a striped crest."""
    if n == 1:
        p.put(cx-5, y, 'o..ggggg..o', 'rbohgoghobr', 'rwwwwowwwwr',
              'owy#wow#ywo', 'owy#yry#ywo', '.owwoyowwo', '..oggyggo')
        if sleepy:
            p.put(cx-4, y+3, '#w#www#w#', 'w#whghw#w', '#w#oyo#w#')
    elif n == 2:
        if front:
            p.put(cx-4, y, '..pppp', '.pnnnnp', 'pnwnnwnp', 'pnnvvnnp', 'nw#pp#wn', '.ww##ww')
        else:
            p.put(cx-4, y, '..vvpp', '.ppnnnn', 'pnnnwyn', 'pnnn#nnpv', 'nnnnnn###', '.wnnpn')
        if sleepy:
            p.put(cx-1, y+2, 'w#w', '#w#', 'w#w')
    else:
        if front:
            p.put(cx-4, y, '..hghg', '.whghgh', 'hwawwahg', 'ho#oo#oh', 'w#nvvn#w', '.wn##nw')
        else:
            p.put(cx-4, y, 'hg.hg', '.whgwgh', 'ghwwann', 'ghww#apvv', 'ghw#wwnn#', '.w##ww')
        if sleepy:
            p.put(cx-1, y+2, 'w#w', '#w#', 'w#w')


def _perched(p, n, alert):
    if n == 1:
        p.put(6, 6, '...googggo', '..ohhwhwhho', '.rogwhwwgwh', '.rogwwgwwwh',
              'rrogwhwhwhg', 'brogwwwwwhg', 'brroghhhgo', '...y...y', '..gyy.gyy')
        x = 13
    else:
        # Long graduated tail, white rump, rounded flank.
        _feathers(p, n, 1, 5, '..........DDDD', '........DDDDDDD',
                  '.......DDDDDDDDD', '......DDDDBBBBBB', '.....CCCDDBBBBBB',
                  '...ATTFFCBBBBBB', '.TTTFFF.FBBBBB', 'FFFF....FFBBB', '.........Y.Y',
                  '........YY.YYY')
        x = 15
    if alert:
        _feathers(p, n, 4, 2, 'A..AA', 'FA.AMA', 'FFAFAMA', '.FFFAAMM',
                  '.FAAMAMCC', '..FAMAMMMC', '...FFAMCCC', '....FFFCC')
    else:
        _feathers(p, n, 5, 6, '.....CCC', '...MMMMCC', '..AMAMAMC',
                  '.FAMAMAM', 'AFFAMM', 'FFFA', 'FF')
    _face(p, n, x, 3-alert)


_WING = (
    (4, 1, ('A...A..A', 'FA..FA.FA', 'FFA.FFAFA', '.FFAFFFFFA', '.FFAAAAAMA',
            '..FFAMAMAMC', '..FFAMAMAMC', '...FFAMMMCC', '....FFCCCC')),
    (1, 3, ('..AAAAAAA', 'FAFFFFFFFAA', '.FFFAAMAAMCC', 'FAFFAAMAMACCC',
            '.FFFFFAAACC', '...FFFFFFFF')),
    (4, 8, ('......CCCCC', '....AACCCCC', '..AAMAMAMCC', '.AFFAMAMAC',
            'AFFFFAAAFF', 'FF.FFFF.F', '...FF')),
    (2, 7, ('....AAACCCCC', '..AAMAMAMACC', 'AFFAMAMAACF', '.FFFFFAAFF',
            '..FFFFF.F', '..FFF')),
)


def _dive(p, n, beat):
    y = (7, 6, 5, 6)[beat]
    if n == 1:
        p.put(3, y+2, '..oooogggggg', 'rroroghhhhhh', 'broorwwwhwww',
              'bbbrghwhwhwh', '.....ohhhhg')
    else:
        _feathers(p, n, 1, y+2, '......DDDDDDD', 'ATTTACCDDDDDDDD',
                  'FFFFFFFCDBBBBBBBB', 'FFFF..FFBBBBBBBB', '........FBBBBB')
    p.put(8, y+7, 'oy.oy')
    x, wy, rows = _WING[beat]
    _feathers(p, n, x, wy, *rows)
    _face(p, n, 17 if n == 1 else 18, y)


def _turn(p, n, front):
    if front:
        _feathers(p, n, 8, 8, 'DDDDDDDD', 'DBBBBBBD', '.BBBBBB', '..BBBB',
                  '.YY..YY', '...FF')
        wing = Cel()
        _feathers(wing, n, 1, 2, 'A..AA', 'FA.FAAA', 'FFAFFFFA', 'AFFAAMAMA',
                  '.FAAMAMAMC', '..FFAAMMCC', '.....FFCCC')
        p.p.update(wing.p)
        for (x, y), ink in wing.p.items():
            p.p[23-x, y] = ink
        _face(p, n, 12, 3, front=True)
    else:
        _feathers(p, n, 4, 9, '....DDDDDDD', '..DDDBBBBBBB', 'FTTFDDBBBBB',
                  'FFFF..BBYYY', 'FF')
        _feathers(p, n, 15, 5, '...AA', '..AFFA', '.AFFFAA', 'AAMACA', 'BBCCC', 'CCC')
        _feathers(p, n, 1, 1, 'A..AA', 'FA.FAAA', 'FFAFFFFA', '.FFFAAMAA',
                  '..AAMAMACC', '..FFFAAAMCC', '....FFAACCCC', '......FFCCCC', '........FFF')
        _face(p, n, 15, 4)


def _pose(n, frame, left):
    p = Cel()
    if frame < 2:
        _perched(p, n, frame)
    elif frame < 6:
        _dive(p, n, frame-2)
    else:
        _turn(p, n, frame == 7)
    if frame == 1:
        return p.pixels(left, [(20 if left else 0, 0,
                               ('.##.', '#yy#', '#yy#', '.##.', '#ww#', '.##.'))])
    return p.pixels(left)


def pack(n):
    """Replace slots 16..30, including the three views at the apex."""
    poses = [_pose(n, frame, left) for left in (False, True) for frame in range(6)]
    poses.extend((_pose(n, 6, False), _pose(n, 7, False), _pose(n, 6, True)))
    return b''.join(poses)


def stunned(n):
    """Slots 39..46. The face droops while the stars orbit overhead."""
    p = Cel()
    _feathers(p, n, 2, 8, '.....DDDDDDDDD', '....DDDDDDDBBBB', '...AMAMMCCBBBBB',
              '.AFAMAMAMCCBBBB', 'FTT..FFAMMBBBB', '....FFFF.Y..Y', '....FF..YY.YYY')
    _face(p, n, 16, 7, sleepy=True)
    star = ('.#y#.', '#yyy#', 'yywyy', '#yyy#', '.#y#.')
    spark = ('.#.', '#y#', '.#.')
    frames = []
    for left in (False, True):
        for x, u, v in ((5, 13, 20), (8, 16, 4), (12, 19, 7), (16, 4, 11)):
            stamps = [(24-i-len(mark[0]) if left else i, y, mark)
                      for i, y, mark in ((x, 0, star), (u, 1, spark), (v, 3, spark))]
            frames.append(p.pixels(left, stamps))
    return b''.join(frames)
