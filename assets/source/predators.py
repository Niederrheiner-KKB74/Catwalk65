"""24x16 fox and stone marten, using the dog's sleep, alarm and charge timing."""
from foes import Cel, INK


# Coat, shade, highlights, brush tip, socks. The fox has a white-tipped
# brush. The marten's dark tail contrasts with its white forked bib.
_COAT = {
    n: bytes.maketrans(bytes(INK[c] for c in 'gohdb'), bytes(colours))
    for n, colours in ((1, (22, 25, 7, 9, 32)), (4, (34, 33, 38, 13, 32)))
}
_SLEEP = ('#aaaa#', '...a#', '..a#', '.a#', '#aaaa#', '.####')
_ALERT = ('.##.', '#yy#', '#yy#', '#yy#', '.##.', '#ww#', '.##.')


def _rest(p, n, breath, dazed):
    p.put(3, 7-breath, '...hhhhh', '.hhggggghh', 'hgggggggggo', 'ggggooggggoo')
    p.put(2, 10, 'hgggoooogggggg', 'gggoobbbboggggg', 'gggooooooooggooooo',
          'ogggggggoggwwwwgggb', '.oooggggoogbbb..bbb')
    # Curl the tail over the paws. Only the shoulder rises with a breath.
    p.put(1, 10, 'go', 'hgo', 'ghhhgggggdddd', '.oggggggddddd', '...oooooodd')
    if n == 1:
        p.put(12, 7, '.b....b', '.bg..ob', '.osgggg', 'ogghgggh',
              'gggggghgg', 'owwwggwww##', '.bwwwwwww')
    else:
        p.put(12, 7, '..hh', '.hssh.hhh', '.hboggggo', '.gghhhhh',
              'ogggggghg', 'owwhggghh##', '.wwwwwwww')
    p.put(16, 11, '###')
    if dazed:
        p.put(16, 10, '#w#', 'w#w', '#w#')


def _head(p, n, y, snap=False):
    if n == 1:
        # High black-tipped ears and a slender, pale muzzle.
        p.put(13, y, 'b....b', 'bg..ob', 'osgggg', 'goghhhg', 'ogggw#go',
              'owggy#ggg', 'wwwwgghww#', '.wwwwwww', '.wwhw')
    else:
        # Rounded ears, pale rims, eye stripe and a shorter snout.
        p.put(13, y+1, '.hh..hh', 'hsshghho', 'hbohgggg', 'gggo#woh',
              'ggoo#yohh#', 'wwhhgghhh#', 'wwwwwwww', 'wgwow')
    if snap:
        p.put(18, y+7, '####', '.ss')


def _ready(p, n, snap):
    p.put(1, 4+snap, 'dd', 'ddh', 'dggg', 'oggh', '.oggghhh', '..oggggggh',
          '...oogggggo', '....ooogggo')
    p.put(5, 8, '..hhgggghh', '.hggggggggh', 'hggggoooogww',
          'gggggoooogww', 'oggggggoowww', 'oggoo...ggwo', 'bbbb...bbb.bb')
    _head(p, n, 1+snap, snap)
    if n == 4:
        p.put(13, 10, 'wwww', 'wgww', 'wggo')


def _bound(p, n, k):
    # The four beats gather, push off, stretch in mid-air and land.
    # Dark far legs pass behind the lit shoulder and nearer legs.
    x, y, far = (
        (8, 11, ('oo...oo', '.oo.oo', '..obbb', '..bbb')),
        (6, 11, ('oo......oo', 'oo......oo', '.bb......bb', '.bbb')),
        (4, 10, ('...oo....oo', '..oo......oo', 'bb.........bbb')),
        (8, 11, ('oo.....oo', '.oo....oo', '..bb....bb', '........bbb')),
    )[k]
    p.put(x, y, *far)
    x, y, tail = (
        (1, 4, ('dd', 'ddh', 'dggg', 'ohgg', '.ohggg', '..ogggg', '...ooo')),
        (1, 6, ('d', 'ddhhh', 'ddggggg', '.ooggggo', '...oooo')),
        (1, 6, ('ddhhgg', 'ddgggggg', '.ooooooo')),
        (1, 4, ('dd', 'ddhh', '.dgggh', '.ogggggh', '..oooogg')),
    )[k]
    if n == 4:
        # A long dark plume trails the marten's lower, sinuous back.
        y, tail = (
            (6, ('d', 'dgo', 'dogggo', '.dogggo', '..ooooog')),
            (8, ('ddgggo', 'doggggo', 'doooooo', '.dddo')),
            (6, ('..gggo', 'dggggggo', 'dooooogo', '.dd')),
            (4, ('..d', '.dgg', 'doggggo', 'dooooogo', '...ddoo')),
        )[k]
    p.put(x, y, *tail)
    lift = (0, 1, 2, 1)[k]
    p.put(6, 7-lift, '..hhhhh', '.hggggghhhh', 'hggggggggggg', 'ggggooogggww',
          'oggggoooowww', '.oooo..oogg')
    x, y, near = (
        (8, 10, ('gg......gg', '.gg....gg', '..go..go', '...bbbbb')),
        (3, 10, ('...gg......gg', '..gg......gg', '.og......og', 'bb.......bbb', 'bbb')),
        (2, 9, ('....og......gg', '..oog........ggg', 'bbbo...........ggbb', 'bb................bb')),
        (6, 10, ('ogg.......gg', '.ogg.......gg', '..oo.......og', '...bbb......bb', '............bbb')),
    )[k]
    p.put(x, y, *near)
    if n == 4:
        p.put(13, 10-lift, 'www', 'wwww', 'wgw')
    _head(p, n, 4-lift)


def _pose(n, frame, left):
    p = Cel()
    signal = []
    if frame < 2:
        _rest(p, n, frame, False)
        signal = [(3 if left else 16, 1-frame, _SLEEP)]
    elif frame < 4:
        _ready(p, n, frame-2)
        signal = [(13 if left else 8, 0, _ALERT)]
    elif frame < 8:
        _bound(p, n, frame-4)
    else:
        _rest(p, n, 0, True)
        star = ('.#y#.', '#yyy#', 'yywyy', '#yyy#', '.#y#.')
        spark = ('.#.', '#y#', '.#.')
        x, u, v = ((5, 13, 20), (8, 16, 4), (12, 19, 7), (16, 4, 11))[frame-8]
        signal = [(24-i-len(mark[0]) if left else i, y, mark)
                  for i, y, mark in ((x, 0, star), (u, 1, spark), (v, 3, spark))]
    return p.pixels(left, signal).translate(_COAT[n])


def pack(n):
    """16 dog-compatible poses followed by the eight stunned frames."""
    return b''.join(_pose(n, i, left) for frames in (range(8), range(8, 12))
                    for left in (False, True) for i in frames)
