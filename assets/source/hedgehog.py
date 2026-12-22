"""Woodland hedgehog. Drop-in 24 x 16 ground patrol at two pixels per pose."""
from foes import Cel


# With 0 reserved for transparency the woodland foreground uses inks 1..31.
# Cel normally outlines actors in Ami's extra ink 46.
WOODLAND = bytes.maketrans(bytes([46]), bytes([1]))


def trot(frame, left):
    p = Cel()
    lift = int(frame % 4 in (1, 2))
    # Warm tips on overlapping rows of rearward-pointing quills.
    p.put(1, 2-lift,
          '.....h...h..g',
          '..g..oh..og.oh.',
          '..og.rgogogorgoo',
          '...ogoorrorrroorr',
          'h..rorgorrgorror',
          '.ogrroghrrgorro',
          '.rogrroogrrror',
          'gorroorrgorrorr',
          '.orrgorroorroh',
          '.rrroororrrggh',
          '..rroogggghhh',
          '....rrroooooo')
    # A round ear, one glossy eye and the taper from cheek to nose.
    p.put(12, 4-lift,
          '.go',
          'hssrhh',
          'osnrghhh',
          'rnrghyyhg',
          '.roghynwyg',
          '...ghhnnhgn',
          '..ghhsghhnn',
          '.ghhhwwww',
          'ghhwwwww',
          'oohhh')
    # Each diagonal pair retracts two pixels on every grounded pose.
    # Lift before swinging forward so the planted feet stay still.
    stride = ((10, 14), (8, 14), (6, 14), (4, 14),
              (4, 13), (6, 12), (9, 12), (11, 13))
    for far in (True, False):
        for fore in (False, True):
            x, y = stride[(frame+4*(far != fore)) % 8]
            x += 9*fore
            knee = ((15 if fore else 8)+x+1)//2
            for j in range(12-lift, y):
                u = knee if j < y-1 else x+1
                p.put(u-1, j, 'rr' if far else 'gg')
            p.put(x, y, 'ooo' if far else 'sss')
    return p.pixels(left).translate(WOODLAND)


def pack():
    frames = [trot(phase, left) for left in (False, True) for phase in range(8)]
    assert len(set(frames)) == 16
    assert all(len(f) == 512 and max(f) <= 31 and not any(f[384:]) for f in frames)
    return b''.join(frames)
