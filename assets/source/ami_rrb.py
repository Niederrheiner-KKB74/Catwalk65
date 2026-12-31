"""Stage 2f1. Native 32x24 Ami artwork and VIC-IV FCM column encoder.

The same hand-pixelled mask is used at every angle. Poses move the whole
head by integral pixels so the eyes and muzzle never lose a pixel to rotation.
Only the game palette is extended, leaving the original 32 colours intact.
"""
from pathlib import Path
import sys

import ami_climb
import ami_sleep
import ami_sneak
import ami_wall

W, H = 32, 24
COLOURS = {
    'K': '21141c', 'D': '483037', 'B': '71504c', 'M': '987064',
    'P': 'dc9384', 'p': 'ffc3aa', 'S': 'b79780', 'T': 'd7bfa7',
    'C': 'eedfcc', 'W': 'fff7e9', 'L': 'ffffff', 'a': '2565b5',
    'b': '27b4f8', 'c': '8deaff', 'n': '130f19', 'g': 'ffcf65',
}
INK = {name: index for index, name in enumerate(COLOURS, 32)}
# A raised outer corner and a level, three-pixel lower rim on both eyes.
# Place each catchlight inside the iris. The cheeks frame a small W mouth.
MASK = (
    '.D.............D.',
    '.BM...........MB.',
    '.BPM.........MPB.',
    '.BPpM.WWWWW.MpPB.',
    '.BMPPCWWCWWCPPMB.',
    '..BMCWCTWTTCWMB..',
    '..WWCCTMTMTCCWW..',
    '.WCnnnMCTCMnnnCW.',
    '.MnbLnnMBMnnLbnM.',
    '.SncnnbBMBbnncnS.',
    '.TMbccbMSMbccbMT.',
    '..LLMSCnnnCSMLL..',
    '...TLLDCnCDLLT...',
    '.....CTDTDTC.....',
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

# Hip, shoulder, head, tail tip, then far hind/fore and near hind/fore
# paws. Use distinct silhouettes for a travelling and a standing jump.
# IDs 0..22 face right, 23..45 face left.
POSES = {
    0: ((10,13),(20,13),(15,1),(1,2), (13,21),(23,21),(8,22),(19,22)),
    9: ((9,13),(18,13),(13,1),(1,3), (12,21),(21,21),(6,22),(27,16)),
    # Ground contact and rebound
    10: ((10,16),(20,16),(15,5),(1,5), (11,21),(22,21),(6,22),(25,22)),
    11: ((10,14),(20,14),(15,3),(1,4), (12,21),(23,21),(7,22),(22,22)),
    # Push off, rear paws extended
    12: ((10,15),(19,11),(14,1),(1,7), (9,21),(22,17),(4,22),(27,14)),
    13: ((12,15),(17,11),(11,1),(2,6), (15,21),(21,17),(9,22),(27,12)),
    # Rise, forelegs reaching, hind legs folding
    14: ((10,14),(19,10),(14,1),(1,8), (12,19),(23,16),(6,20),(28,12)),
    15: ((12,14),(16,10),(10,1),(2,8), (16,19),(23,14),(10,20),(28,8)),
    # Apex, stretch or tuck
    16: ((10,12),(20,12),(15,2),(1,5), (9,18),(22,18),(3,17),(28,16)),
    17: ((11,14),(17,12),(11,2),(1,7), (15,18),(20,17),(12,19),(21,18)),
    # Unfold as gravity takes over. A walk off a ledge enters here.
    18: ((10,11),(20,13),(15,3),(1,3), (8,18),(22,19),(4,16),(28,18)),
    19: ((11,12),(17,13),(12,3),(1,4), (15,18),(17,19),(9,18),(23,19)),
    # Front paws drop below the chest
    20: ((10,9),(20,14),(15,5),(1,1), (7,16),(21,21),(3,13),(27,22)),
    21: ((11,10),(18,14),(13,4),(1,2), (14,17),(17,21),(7,15),(23,22)),
    # Long falls only. Lift the tail and brace both front paws.
    22: ((12,9),(17,14),(11,5),(2,1), (16,15),(15,22),(6,14),(24,22)),
}


def walk(phase):
    # Diagonal leg pairs trade support half a stride apart. The hind
    # feet follow the forefeet one beat later to clear the passing paws.
    def paw(root, offset, baseline):
        i = (phase+offset) % 8
        travel = (5, 1, -2, -5, -5, -2, 1, 5)
        lift = (0, 0, 0, 0, 2, 3, 3, 2)
        return root+travel[i], baseline-lift[i]

    bob = (0, 0, 1, 1, 0, 0, 1, 1)[phase]
    tip = (2, 2, 3, 4, 4, 3, 2, 1)[phase]
    return ((10,13-bob), (20,13-bob), (15,2-bob), (1,tip),
            paw(10,7,21), paw(20,4,21), paw(9,3,22), paw(20,0,22))


def sprite(pose, swat=False):
    hip, shoulder, head, tail, *paws = walk(pose-1) if 1 <= pose <= 8 else POSES[pose]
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
        # Bend the wrist on the swing and draw the hock behind the knee.
        swing = 1 <= pose <= 8 and v < 21
        bend = (1 if swing else -1) if front else (-2 if swing else -1)
        knee = ((x+u)//2 + bend, (y+v)//2)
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
    if pose == 15:
        # Keep the reaching paw outside the silhouette of the right ear.
        stroke((23,13),(27,11),'TCW')
        stroke((27,11),(28,8),'CWW')
        stamp(27,7,('WLW','WCT'))
    if pose == 9 or swat:
        # Keep the arcs outside the eyes. Mirror the whole pose afterwards.
        for i in range(3):
            y = min(16, head[1]+12) + 2*i
            stamp(28, y, ('.gL','g..'))
    return outline(grid)


def outline(grid):
    out = bytearray()
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c == '.' and any(0 <= u < W and 0 <= v < H and grid[v][u] != '.'
                                for u,v in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                c = 'K'
            out.append(INK.get(c, 0))
    return bytes(out)


def wall_sprite(phase, swat):
    grid = [['.'] * W for _ in range(H)]

    def stamp(x, y, rows):
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != '.':
                    assert 0 < x+dx < W-1 and 0 < y+dy < H-1, (phase, x+dx, y+dy)
                    grid[y+dy][x+dx] = c

    ami_wall.paint(phase, swat, stamp, MASK, BODY)
    return outline(grid)


def mirror(frame):
    return b''.join(frame[i:i+W][::-1] for i in range(0,len(frame),W))


def encode(frames):
    # Store every distinct 8x24 strip just once, including mirrored art.
    # A strip is one page. Its first 64 bytes are the vertical RRB guard.
    # Each record in the index gives the strip number for one screen column.
    strips = {}
    indices = [bytearray() for _ in range(4)]
    for frame in frames:
        for col in range(4):
            strip = b''.join(frame[i:i+8] for i in range(col*8, W*H, W))
            index = strips.setdefault(strip, len(strips))
            indices[col].append(index)
    data = b''.join(bytes(64) + strip for strip in strips) + bytes(64)
    if len(data) > 0xd800:
        raise ValueError(f'{len(strips)} strips extend into colour RAM')
    print(f'Ami: {len(frames)} poses, {len(strips)} unique strips, {len(data)} bytes')
    return data, b''.join(indices)


def generate(out):
    assert all(len(row) == 17 for row in MASK)
    base = Path(__file__).resolve().parents[2] / 'src/street'
    rats = (base/'actors.bin').read_bytes()
    rats = b''.join(rats[i*576:(i+1)*576] for i in (4,9))
    palette = (base/'palette.bin').read_bytes()
    colors = [bytes.fromhex(code) for code in COLOURS.values()]
    planes = bytearray()
    for channel in range(3):
        planes.extend(palette[32*channel:32*(channel+1)])
        for rgb in colors:
            v = rgb[channel]
            planes.append((v >> 4) | ((v & 15) << 4))
    (out/'palette.bin').write_bytes(planes)
    frames = []
    # Regular poses, airborne swats and running swats. A swat can last
    # eleven ticks, so the legs must keep cycling underneath the action.
    for poses, attack in ((range(23), False), (range(12, 23), True), (range(1, 9), True)):
        right = [sprite(i, attack) for i in poses]
        frames.extend(right)
        frames.extend(mirror(frame) for frame in right)
    assert len(set(frames)) == len(frames) == 84
    data, columns = encode(frames)
    walls = []
    for attack in (False, True):
        right = [wall_sprite(i, attack) for i in range(8)]
        walls.extend(right)
        walls.extend(mirror(frame) for frame in right)
    for attack in (False, True):
        for phase in range(8):
            grid = [['.'] * W for _ in range(H)]
            ami_climb.paint(grid, phase, attack)
            walls.append(outline(grid))
    low = []
    for attack in (False, True):
        right = []
        for phase in range(9):
            grid = [['.'] * W for _ in range(H)]
            ami_sneak.paint(grid, phase, attack, MASK)
            right.append(outline(grid))
        low.extend(right)
        low.extend(mirror(frame) for frame in right)
    assert len(set(low)) == 36 and len(set(walls)) == 48
    # Append both sleeping directions to the streamed crouch bank.
    for left in (False, True):
        for phase in range(4):
            grid = [['.'] * W for _ in range(H)]
            ami_sleep.paint(grid, phase, left, MASK)
            low.append(outline(grid))
    assert len(set(low)) == 44
    # The new page at $7d00 holds HUD text. The strip tables and rats
    # stay at their Stage 3b addresses after the decoder releases RAM.
    assert len(columns) == 336 and len(planes) == 144
    (out/'actors.bin').write_bytes((out/'hud.bin').read_bytes()+columns+bytes(planes)+bytes(32)+rats)
    # Physical WALL slots 48..59 follow the original bank. Logical IDs
    # 132..175 stay in SNEAK to preserve crouching and basket poses.
    import ami_wash
    grooming = ami_wash.frames()
    assert len(grooming) == len(set(grooming)) == 12
    assert grooming[6:] == [mirror(f) for f in grooming[:6]]
    # One more Ami frame followed by three full-size Toffi frames.
    # Preserve the shared zero guard between the last two Ami poses.
    import toffi_hello
    extra = grooming+[toffi_hello.ami_frame()]
    friends = toffi_hello.toffi_frames()
    assert len(set(extra)) == 13 and len(set(friends)) == 3
    assert all(len(f) == 34*26 for f in friends)
    (out/'ami_wall.bin').write_bytes(ami_wall.encode(walls+extra)+b''.join(friends))
    (out/'ami_sneak.bin').write_bytes(ami_wall.encode(low))
    (out/'ami_frames.bin').write_bytes(b''.join(frames+walls+low+extra))
    (out/'ami_rrb.bin').write_bytes(data)
    (out/'ami_columns.bin').write_bytes(columns)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
