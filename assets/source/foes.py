"""Stage 3j. Native 24x16 enemy cels in the street palette.

The first 8 lines of the 24x24 actor are always transparent. Each pose
starts on a 512-byte boundary in Attic RAM. Fetch only its 384 pixels.
"""
from pathlib import Path
import sys

INK = {'#': 46, 'b': 33, 'r': 24, 'o': 25, 'g': 26, 'h': 7, 'w': 9,
       'y': 23, 'c': 21, 'n': 1, 'p': 2, 'v': 3, 'l': 11, 'a': 14}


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


def pot(warning=0):
    """Geraniums, a glazed terracotta bowl and a flashing warning."""
    p = Cel()
    p.put(4, 1, '...cc.....yy', '..cwcc...ywy', '...cc..c..yy',
          '.aa...ccc....aa', '..aaa..c..aaaa', '....aaaaaaa',
          '.hhhhhhhhhhhhhh', '.gggyggggggggoo', '..oooooooooooo',
          '...ghggggggoo', '...ghggggggoo', '....gggggggo', '....ooooooor', '....rrrrrrrr')
    if warning:
        p.put(18 if warning == 1 else 2, 1, 'yy', 'ww', 'yy', 'yy', '..', 'yy')
    return p.pixels(False)


def shards():
    p = Cel()
    p.put(2, 8, 'hg', '.g', 'o')
    p.put(4, 12, '.gggo', 'orrooo', 'rrr')
    p.put(10, 4, 'aw', 'aa')
    p.put(16, 11, '..ghg', '.goo', 'ooo', 'rr')
    p.put(19, 6, 'hh', 'g')
    return p.pixels(False)


if __name__ == '__main__':
    poses = [draw(i, left) for draw, count in ((dog, 8), (crow, 6))
             for left in (False, True) for i in range(count)]
    poses.extend((bank(), bank(front=True), bank(left=True)))
    # Preserve the first 31 IDs used by the normal encounters and turns.
    poses.extend(dazed(bird, frame, left) for bird in (False, True)
                 for left in (False, True) for frame in range(4))
    assert len(set(poses)) == 47 and all(len(p) == 512 and not any(p[384:]) for p in poses)
    poses.extend(pot(i) for i in range(3))
    poses.append(shards())
    (Path(sys.argv[1])/'foes.bin').write_bytes(b''.join(poses))
