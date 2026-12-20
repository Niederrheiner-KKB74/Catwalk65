"""Stage 4d7. Native 24x16 actors and a two-column RRB pot.

The first 8 lines of the 24x24 actor are always transparent. Each pose
starts on a 512-byte boundary in Attic RAM. Fetch 384 bytes for the CPU
compositor or 512 bytes including guards for the RRB pot.
"""
from pathlib import Path
import sys
import ambience

INK = {'#': 46, 'b': 33, 'r': 24, 'o': 25, 'g': 26, 'h': 7, 'w': 9,
       'y': 23, 'c': 21, 'n': 1, 'p': 2, 'v': 3, 'l': 11, 'a': 14,
       'd': 18, 'm': 19, 's': 6, 'f': 5}


class Cel:
    def __init__(self):
        self.p = {}

    def put(self, x, y, *rows):
        for j, row in enumerate(rows, y):
            for i, char in enumerate(row, x):
                if char != '.':
                    assert 0 < i < 23 and 0 < j < 15, (i, j, row)
                    self.p[i, j] = INK[char]

    def pixels(self, left, signal=''):
        out = bytearray(512)
        for x, y in self.p:
            k = 24*y+(23-x if left else x)
            for d in (-24, -1, 1, 24):
                out[k+d] = INK['#']
        for (x, y), colour in self.p.items():
            out[24*y+(23-x if left else x)] = colour
        # The sleep mark reads the same way after a horizontal flip.
        for x, y, stamp in signal:
            for j, row in enumerate(stamp, y):
                for i, char in enumerate(row, x):
                    if char != '.':
                        out[24*j+i] = INK[char]
        return bytes(out)


def dog(frame, left):
    p = Cel()
    if frame < 2:
        # Curled up, chin on paws. The back rises while the head stays still.
        p.put(3, 7-frame, '...hhhhh', '.hhggggggh', 'hgggggggggo', 'gggooogggoo')
        p.put(1, 10, '..ggoooooooog', '..goobbbbbooo', 'hgggoogggoorr',
              '.hhhhhgggorrwww..www', '...gggggoorhhhhhhhhhh')
        p.put(11, 7, '..bbgghhh', '.brbgggggh', 'brrogggggg', 'brrog###gh',
              'bbbogggwww##', '.bogghwwww#', '...gggwww')
        z = ('#aaaa#', '...a#', '..a#', '.a#', '#aaaa#', '.####')
        return p.pixels(left, [(3 if left else 16, 1-frame, z)])
    alert = frame < 4
    k = frame % 4
    if alert:
        p.put(1, 8, 'h...hh', 'gg.hhgggg', '.ggggggggg', '..oogggggggo',
              '..oggoooogooo', '..oggggooo.oh', '...rroowww.hhwww')
    else:
        # Far legs first, then the back, tail and near legs.
        x, y, legs = [
            (5, 11, ('rr...rr', '.rr.rr', '..rrr', '...rrh')),
            (6, 11, ('rr....rr', '.rr....rr', '.rr.....rr', '.rrh....rrh')),
            (3, 11, ('..rr.......rr', '.rr.........rr', 'rr...........rrr', 'r..............hh')),
            (5, 11, ('rr......rr', 'rr.....rr', 'rr.....rr', 'rrh....rrh')),
        ][k]
        p.put(x, y, *legs)
        p.put(1, 5+(k % 2), 'h', 'gg....hhhhh', '.gghhhggggghhh',
              '..ggggggggggggg', '...ogggggoooggg', '...oooooorrooog')
        p.put(3, 10, '.gggggoooogghh', '.ogoogrrrrogh')
        legs = [
            (1, ('.oggg........gg', 'ooo...........ggg', 'gh..............hww')),
            (3, ('.ogg........gg', '.oo.........gg', 'oo...........gg', 'ohh..........hww')),
            (5, ('.ogg......gg', '..gg.....gg', '...go...gg', '...ohw..hww')),
            (4, ('.ggg.......gg', '..gg......gg', '..og......gg', '..ohh.....hww')),
        ]
        x, rows = legs[k]
        p.put(x, 15-len(rows), *rows)
    # Russet floppy ears, cream muzzle and a red collar with a brass tag.
    y = (2 if alert else 4) + (frame & 1)
    p.put(12, y, '...bbghhh', '..brbggggg', '.brroggg#g', 'brrogggg#h',
          'brbogghhww#', 'bbooggwwww#', '.booggwww', '.cccccc', '.gggcy')
    if alert:
        p.put(13, 10, 'gggcy', 'gghh', 'ggh', 'ogh', 'ogwww')
        if frame == 3:
            p.put(18, y+5, 'w###', '.cc')
        return p.pixels(left, [(13 if left else 8, 0,
                               ('.##.', '#yy#', '#yy#', '#yy#', '.##.', '#ww#', '.##.'))])
    return p.pixels(left)


def crow(frame, left):
    p = Cel()
    if frame < 2:
        p.put(5, 5, '......vvpp', '.....vpppnn', '....ppppnnn', '...ppppnnnn',
              '...pppnnnnn', '..pnnnnnnn', '.pnnnnnnn', 'nnn..nnn', '.....o.o', '....gy.gyy')
        p.put(4, 6, '......vvv', '....vppppp', '...vppppp', '..vpppnp',
              '.ppnnpn', 'ppnnp', 'nnn')
        if frame:
            p.put(4, 2, 'v..vv', 'pv.vpv', 'ppvpppv', '.ppppppv', '.nppppppp',
                  '..nnpnppp', '...nnnnp')
        x, y = 12, 3-frame
    else:
        k = frame-2
        y = (7, 6, 5, 6)[k]
        x = 14
        p.put(1, y+2, '....vppppppp', 'vvvvpppppppppppp', 'ppppppnnnnnnnnnnn',
              'nnnn..nnnnnnnnnn', '........nnnnnn')
        p.put(8, y+7, 'yy.oy')
        wings = [
            (4, 1, ('l...v..v', 'pv..pv.pv', 'ppv.ppvpv', '.ppvpppppv', '.npppppppv',
                    '..npppppppv', '..nnppppppp', '...nnpnnppp', '....nnnppp')),
            (1, 3, ('..vllvvvv', 'vppppppppvv', '.npppvpppppv', 'vppppnppppppv',
                    '.nnppnnnnpppp', '...nnnnnnnppp')),
            (4, 8, ('......ppppp', '....ppppppn', '..vvpvpnnpn', '.vpppnnppn',
                    'vppnnppnpn', 'nn.nppn.n', '...nn')),
            (2, 7, ('....vlvvpppp', '..vppppppppn', 'vpppppnnppn', '.nnnnppnnn',
                    '..pppnn.n', '..nnn')),
        ]
        wx, wy, rows = wings[k]
        p.put(wx, wy, *rows)
    p.put(x, y, '.vvpp', 'vppppn', 'ppnwyn', 'pnnn#nyy', 'nnnnnogyy', 'nnnnn')
    if frame == 1:
        return p.pixels(left, [(20 if left else 0, 0,
                                ('.##.', '#yy#', '#yy#', '.##.', '#ww#', '.##.'))])
    return p.pixels(left)


def bank(front=False, left=False):
    """Fold the inside wing, show the chest, then spread both wings."""
    p = Cel()
    if front:
        # Foreshortened tail behind a symmetrical pair of bent wings.
        p.put(8, 8, 'pppppppp', 'pnnnnnnp', '.nnnnnn', '..nnnn',
              '.oy..yo', '...nn')
        for side in (False, True):
            wing = Cel()
            wing.put(1, 2, 'v..vv', 'pv.pvlvv', 'ppvpppppv', 'npppnnpppv',
                     '.npppnnppp', '..nnppnnnp', '.....nnnnn')
            for (x, y), ink in wing.p.items():
                p.p[23-x if side else x, y] = ink
        p.put(8, 3, '..vvvv', '.vppppv', 'vpnnnnpv', 'pnwnnnwn', 'pnnyynnp',
              'nnyggynn', '.pnoonp', '.ppnnp', '..nnnn')
    else:
        p.put(4, 9, '....ppppppp', '..pppnnnnnnn', 'ppnnnnnnnnn',
              'nnnn..nnyoy', 'nn')
        p.put(15, 5, '...vv', '..vppp', '.vpppnn', 'ppnnpn', 'nnnnn', 'nnn')
        p.put(1, 1, 'l..vv', 'pv.vplv', 'ppvppppv', '.nppnpppv', '..pppnpppv',
              '..nnppnnppv', '....nnppnppp', '......nnnppp', '........nnn')
        p.put(10, 4, '...vvvp', '..vppppn', '.pppnnnpn', 'pppnwynnn', 'ppnnnnygyy',
              'pppnnnogg', '.ppnnnno', '..nnnn')
    return p.pixels(left)


def dazed(bird, frame, left):
    """Three gold stars circle a drooping head inside the existing 24x16 crop."""
    p = Cel()
    if bird:
        # Feet tucked in, wing hanging low and beak pressed down.
        p.put(3, 8, '....vvvppppppp', '...vppppppppnn', '..vpppnnnnnnnn',
              '.pppnnnnnnnnnn', 'pnnn..nnnnnnn', 'nn....nnonno', '.......gy.gyy')
        p.put(4, 9, '....vllvpp', '...vpppppp', '..vpppnpn', '.ppnnpn', 'ppnnp', 'nn')
        p.put(13, 7, '.vvpp', 'vppppn', 'ppw#wn', 'pn#wnnyy', 'nnw#wnogy', 'nnnnn')
    else:
        # Dog slumps on his paws. Keep the muzzle and brass tag visible.
        p.put(3, 7, '...hhhhh', '.hhggggggh', 'hgggggggggo', 'gggooogggoo')
        p.put(1, 10, '..ggoooooooog', '..goobbbbbooo', 'hgggoogggoorr',
              '.hhhhhgggorrwww..www', '...gggggoorhhhhhhhhhh')
        p.put(11, 7, '..bbgghhh', '.brbgggggh', 'brrogg#g#g', 'brroggg#gh',
              'bbbogg#g#h##', '.bogghwwww#', '.cccygwww')
    # Solid outlines keep the stars legible against bright shop windows.
    star = ('...#...', '..#y#..', '##ywy##', '.#yyy#.', '.#y#y#.', '.#.#.#.')
    glint = ('..#..', '.#y#.', '#ywy#', '.#y#.', '..#..')
    spark = ('.#.', '#y#', '.#.')
    orbit = (
        ((5, 1, star), (13, 0, glint), (20, 2, spark)),
        ((8, 0, star), (16, 1, glint), (4, 3, spark)),
        ((12, 0, star), (19, 2, glint), (7, 3, spark)),
        ((16, 1, star), (4, 1, glint), (11, 3, spark)),
    )
    stamps = [(24-x-len(stamp[0]) if left else x, y, stamp)
              for x, y, stamp in orbit[frame]]
    return p.pixels(left, stamps)


def rat(frame, left):
    """A 16-pixel trot. Diagonal pairs alternate support every eight pixels."""
    p = Cel()
    beat = frame % 4
    lift = int(beat in (1, 2))
    tail = (('..ss', '.s', 's', 's', '.ss', '...ss'),
            ('..ss', '.s', '.s', '..s', '...ss'),
            ('...s', '..s', '.s', 's', 'ss', '..sss'),
            ('..ss', '..s', '.s', 's', 's', '.ssss'))[beat]
    p.put(1, 12-len(tail)-lift, *tail)
    p.put(5, 5-lift, '....vvv', '..vvvvvvv', '.vvllvvvvvv', 'vvllvvvvvvvnn',
          'vvvvvvvvvvvnn', 'vvvvvvvvvvnn', '.vvvvvvvvnn', '...nnnnnnn')
    p.put(12, 7-lift, '..vvvvn', '...vvnyyn', '..vvnywyn', '...vnnnnnn',
          '...nnnnnnss', '...nnnnn')
    p.put(11+int(beat == 3), 3-lift, '..fff', '.fsfff', 'fsfffr', 'fffffr', '.fffr', '..rr')
    # The first four poses retract a planted paw by exactly the distance
    # advanced by the body. It swings forward only while off the ground.
    stride = ((10, 14), (8, 14), (6, 14), (4, 14),
              (4, 13), (6, 12), (9, 12), (11, 13))
    for far in (True, False):
        for fore in (False, True):
            x, y = stride[(frame+4*(far != fore)) % 8]
            x += 9*fore
            hip = 15 if fore else 8
            knee = (hip+x+1)//2
            ink = 'n' if far else 'v'
            for j in range(11-lift, y):
                u = knee if j < y-1 else x+1
                p.put(u-1, j, ink*2)
            p.put(x, y, 'ooo' if far else 'sss')
    return p.pixels(left)


def pot(tilt=0):
    """A low pivot at the foot of the bowl. Tip the rim and flowers together."""
    p = Cel()
    p.put(5, 1, '...cc.....yy', '..cwcc...ywy', '...cc..m..yy',
          'mm..d.mmm.d.mm', '.mmdm.d.dmmm', '...dddddddd',
          'hhhhggggggggoo', 'ggggggggggggoo', '.oooooooooooo',
          '..ghggggggoo', '..ghggggggoo', '...ggggggoo', '...ooooooor', '...rrrrrrrr')
    if tilt:
        p.p = {(x+tilt*(y < 4), y+tilt*(1 < y < 14)*((x >= 15)-(x <= 8))): ink
               for (x, y), ink in p.p.items()}
    return p.pixels(False)


def shards(settled, wide=False):
    p = Cel()
    if settled:
        p.put(5 if not wide else 1, 12, 'hg', 'hgo', 'oooo')
        p.put(15 if not wide else 19, 11, '..g', '.gg', 'hoo', 'orr')
        p.put(10, 13, 'g..m', 'oordm')
        p.put(8, 12, 'cc', 'dc')
    else:
        p.put(5, 7, 'hg', '.g', 'o')
        p.put(6, 12, '.gggo', 'orrooo', 'rrr')
        p.put(10, 3, 'cw', 'cc', '.d')
        p.put(14, 11, '..ghg', '.goo', 'ooo', 'rr')
        p.put(17, 5, 'hh', 'g')
        p.put(12, 9, '.m', 'mm')
    return p.pixels(False)


def strips(pixels):
    """Crop the central 16 pixels and guard both ends of each RRB column."""
    for y in range(16):
        row = pixels[24*y:24*y+24]
        assert not any(row[:4]+row[20:])
    return b''.join(bytes(64)+b''.join(pixels[i:i+8] for i in range(x, 384, 24))+bytes(64)
                    for x in (4, 12))


if __name__ == '__main__':
    poses = [draw(i, left) for draw, count in ((dog, 8), (crow, 6))
             for left in (False, True) for i in range(count)]
    poses.extend((bank(), bank(front=True), bank(left=True)))
    # Preserve the first 31 IDs used by the normal encounters and turns.
    poses.extend(dazed(bird, frame, left) for bird in (False, True)
                 for left in (False, True) for frame in range(4))
    assert len(set(poses)) == 47 and all(len(p) == 512 and not any(p[384:]) for p in poses)
    poses.extend((pot(), shards(False), shards(True, wide=True)))  # 47..49
    poses.extend(rat(i, left) for left in (False, True) for i in range(8))
    poses.extend(strips(cel) for cel in (pot(), pot(-1), pot(1), shards(False), shards(True)))
    assert len(set(poses)) == 71 and all(len(p) == 512 for p in poses)
    ambience.generate(Path(sys.argv[1]), b''.join(poses))
