"""Stage 2f. Native 32x24 Ami artwork and VIC-IV FCM column encoder.

The same hand-pixelled mask is used at every angle. Poses move the whole
head by integral pixels so the eyes and muzzle never lose a pixel to rotation.
Only the game palette is extended, leaving the original 32 colours intact.
"""
from pathlib import Path
import sys

W, H = 32, 24
COLOURS = {
    'K': '21141c', 'D': '483037', 'B': '71504c', 'M': '987064',
    'P': 'dc9384', 'p': 'ffc3aa', 'S': 'b79780', 'T': 'd7bfa7',
    'C': 'eedfcc', 'W': 'fff7e9', 'L': 'ffffff', 'a': '2565b5',
    'b': '27b4f8', 'c': '8deaff', 'n': '130f19', 'g': 'ffcf65',
}
INK = {name: index for index, name in enumerate(COLOURS, 32)}
# The seal points meet at the nose. Keep whisker highlights horizontal
# and a tan chin with a dark edge between the face and the white bib.
MASK = (
    '.D.............D.',
    '.BM...........MB.',
    '.BPM.........MPB.',
    '.BPpM.WWWWW.MpPB.',
    '.BMPPCWWCWWCPPMB.',
    '..BMCWCTWTTCWMB..',
    '..CWCTMBTBMTCWC..',
    '.WCMnnnBBBnnnMCW.',
    '.TMnbnLBMBLnbnMT.',
    '.SMbcnnBMBnncbMS.',
    '.MBBcbBDMDBbcBBM.',
    '..LLMMTnnnTMMLL..',
    '...MLLCMnMCLLM...',
    '.....SCnTnCS.....',
    '.......DDD.......',
)
# Tail and body contours are independent of the face. The dark external
# stroke is applied once to the complete silhouette, including the paws.
TAIL = (
    '...WWWW....',
    '..WWCCWW...',
    '.WWTWWWWW..',
    'WCTWWCWWW..',
    'WT.TTTCCWW.',
    'T....STCWW.',
    '......STCWW',
    '.......STCW',
    '........STC',
)
BODY = (
    '....WWWWWWWWW....',
    '..WWWCCWWWWWWWW..',
    '.WWCCTCWWWWWCWWW.',
    '.WCWWWWWWWWWWCWWW',
    'WWWWWWCWWWWWWWCWW',
    'WCWWWCWWWWWWCWWWC',
    'CTWWCCWWCWWCTCWCC',
    '.TCCCTCCTCCTTCCT.',
    '..TCTTTTSTTSSCT..',
    '....SSSSSSSS.....',
)

# rump, chest, head, tail tip, then far rear/front and near rear/front
# paws. The two endpoints of the torso allow a sloping spine in flight.
POSES = {
    0: ((10,13),(20,13),(15,2),(1,3), (12,21),(18,21),(6,22),(25,22)),
    1: ((10,12),(20,12),(15,1),(1,1), (6,21),(24,21),(12,22),(18,22)),
    2: ((10,12),(20,12),(15,2),(1,4), (9,18),(22,18),(3,17),(28,16)),
    3: ((9,13),(18,13),(13,1),(1,3), (12,21),(21,21),(6,22),(27,16)),
    4: ((10,13),(20,13),(15,1),(1,2), (13,21),(23,21),(8,22),(19,22)),
    10: ((10,16),(19,10),(14,1),(1,9), (12,21),(23,17),(5,22),(28,13)),
    11: ((12,15),(16,10),(10,1),(2,7), (16,21),(24,15),(10,22),(28,8)),
    12: ((10,9),(20,14),(15,5),(1,1), (7,16),(21,21),(3,13),(27,22)),
    13: ((12,9),(17,14),(11,4),(2,1), (17,9),(16,22),(6,13),(23,22)),
    14: ((10,16),(20,16),(15,5),(1,5), (11,21),(22,21),(6,22),(25,22)),
    20: ((11,14),(17,12),(11,2),(1,7), (15,18),(20,17),(12,19),(21,18)),
}
MIRRORS = {i: i+5 for i in (*range(5), *range(10,15))}
MIRRORS[20] = 21
AIR = (2,7,10,11,12,13,15,16,17,18,20,21)


def sprite(pose, swat=False):
    (hip, shoulder, head, tail, *paws) = POSES[pose]
    grid = [['.'] * W for _ in range(H)]

    def put(x, y, colour):
        if colour != '.':
            assert 0 < x < W-1 and 0 < y < H-1, (pose, x, y)
            grid[y][x] = colour

    def stamp(x, y, rows):
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                put(x+dx, y+dy, c)

    def stroke(start, end, shades):
        x, y = start
        dx, dy = end[0]-x, end[1]-y
        count = max(abs(dx), abs(dy), 1)
        for t in range(count+1):
            u, v = x + round(dx*t/count), y + round(dy*t/count)
            for i, c in enumerate(shades):
                put(u+i-1, v, c)

    def leg(which):
        front, near = which % 2, which >= 2
        x, y = shoulder if front else hip
        u, v = paws[which]
        knee = ((x+u)//2 + (0 if front else -1), (y+v)//2)
        stroke((x+1-int(near),y), knee, 'CWW' if near else 'STS')
        stroke(knee, (u,v), 'STC' if near else 'MSS')
        stamp(u-1, v-1, ('TCW','WLW') if near else ('STC','CWW'))

    stamp(*tail, TAIL)
    stroke((tail[0]+9,tail[1]+7), hip,'STC')
    leg(0)
    leg(1)
    for dy, row in enumerate(BODY):
        for dx, c in enumerate(row):
            h = hip[1] + round((shoulder[1]-hip[1])*min(12, max(0, dx-3))/12)
            put(hip[0]-4+dx, h-4+dy, c)
    leg(2)
    leg(3)
    stamp(*head, MASK)
    if pose == 11:
        # Keep the reaching paw outside the silhouette of the right ear.
        stroke((23,13),(27,11),'TCW')
        stroke((27,11),(28,8),'CWW')
        stamp(27,7,('WLW','WCT'))
    if pose == 3 or swat:
        # Keep the arcs outside the eyes. Mirror the whole pose afterwards.
        for i in range(3):
            y = min(16, head[1]+12) + 2*i
            stamp(28, y, ('.gL','g..'))
    out = bytearray()
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c == '.' and any(0 <= u < W and 0 <= v < H and grid[v][u] != '.'
                                for u,v in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                c = 'K'
            out.append(INK.get(c, 0))
    return bytes(out)


def mirror(frame):
    return b''.join(frame[i:i+W][::-1] for i in range(0,len(frame),W))


def encode(frames):
    # Four columns per frame. Offset k starts the VIC read k*8 bytes
    # before the glyph. The next guard doubles as the fourth output row.
    result = bytearray()
    for frame in frames:
        for x in range(0, W, 8):
            result.extend(bytes(64))
            for y in range(H):
                start = y*W+x
                result.extend(frame[start:start+8])
    result.extend(bytes(64))
    return result


def generate(out):
    assert all(len(row) == 17 for row in MASK)
    base = Path(__file__).resolve().parents[2] / 'src/street'
    rats = (base/'actors.bin').read_bytes()
    (out/'actors.bin').write_bytes(b''.join(rats[i*576:(i+1)*576] for i in (4,9)))
    palette = (base/'palette.bin').read_bytes()
    colors = [bytes.fromhex(code) for code in COLOURS.values()]
    planes = bytearray()
    for channel in range(3):
        planes.extend(palette[32*channel:32*(channel+1)])
        for rgb in colors:
            v = rgb[channel]
            planes.append((v >> 4) | ((v & 15) << 4))
    (out/'palette.bin').write_bytes(planes)
    frames = [None]*34
    for right, left in MIRRORS.items():
        frames[right] = sprite(right)
        frames[left] = mirror(frames[right])
        if right in AIR:
            attack = sprite(right, True)
            frames[22+AIR.index(right)] = attack
            frames[22+AIR.index(left)] = mirror(attack)
    (out/'ami_frames.bin').write_bytes(b''.join(frames))
    (out/'ami_rrb.bin').write_bytes(encode(frames))


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
