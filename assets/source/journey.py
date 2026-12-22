"""Compile the three short worlds and the two visits to Ami's home."""
import struct

import fliers
import forest
import hideouts
import hedgehog
import home
import pickups
import trail_props
import yards
from street_layout import compact_collision
from trail_layout import TRAILS

# Pickup positions are the left edge and the foot line of the supporting ledge.
# Each ground patrol needs space for a 24px body at both ends of its lane.
PLACES = {
    1: (
        [(192,696),(280,648),(480,696),(592,584),(752,640),
         (952,648),(1120,696),(1448,584),(1544,696),(1808,632)],
        [(304,584),(1400,584)],
        [(360,648),(544,640),(832,528),(1616,528),(1888,688)],
        [(84,196,744),(336,388,648),(544,616,744),(832,888,744),
         (1112,1192,744),(1376,1432,584),(1544,1600,744),(1872,1952,744)]),
    2: (
        [(128,696),(200,640),(464,592),(584,696),(752,640),
         (944,592),(1080,696),(1216,640),(1480,528),(1768,640)],
        [(376,536),(1864,584)],
        [(272,584),(840,472),(1432,472),(1536,584),(1632,696)],
        [(112,204,744),(360,388,536),(552,616,744),(832,912,744),
         (1104,1192,744),(1376,1400,472),(1576,1664,744),(1896,1960,744)]),
    4: (
        [(112,696),(200,576),(352,480),(528,592),(760,640),
         (912,640),(1152,696),(1240,584),(1552,528),(1800,696)],
        [(296,528),(1440,472)],
        [(448,536),(600,648),(856,584),(1392,528),(1928,696)],
        [(80,136,744),(256,304,528),(520,544,592),(816,872,584),
         (1104,1184,744),(1368,1392,528),(1584,1648,584),(1856,1944,744)]),
}


# Each 512px section gets one additional flier. A 76px turn on
# either side of the perch must stay in the same 8-bit X page.
PERCHES = {
    1: [(432,696), (668,696), (1144,696), (1904,640)],
    2: [(96,696), (664,696), (1128,696), (1648,696)],
    4: [(80,696), (686,696), (1112,696), (1680,592)],
}


def terrain(layout):
    grid = bytearray(48*256)
    def mark(left, right, y, kind):
        assert (left | right | y) % 8 == 0
        for x in range(left, right, 8):
            pos = y//16*256 + x//16
            shift = (y//8%2)*4 + (x//8%2)*2
            grid[pos] = grid[pos] & ~(3 << shift) | (kind << shift)
    mark(0, 2048, 744, 2)
    for left, right in layout['water']:
        mark(left, right, 744, 3)
    for left, right, y in layout['platforms']:
        mark(left, right, y, 1)
    for left, right, top, bottom in layout['walls']:
        for y in range(top, bottom, 8):
            mark(left, right, y, 2)
    mark(616, 648, 672, 1)  # temporary, cleared by cartonFrame at runtime
    data = compact_collision(grid)
    assert len(data) <= 0x700
    return data[:-384].ljust(44*32, b'\0') + data[-384:]


def records(n):
    layout = TRAILS[n]
    fish, biscuits, coils, patrol = PLACES[n]
    assert (len(fish), len(biscuits), len(coils), len(patrol)) == (10,2,5,8)
    def supported(x, y, w):
        if y == 744:
            return all(x+w <= l or x >= r for l,r in layout['water'])
        return any(l <= x and x+w <= r and v == y for l,r,v in layout['platforms'])
    raw = bytearray()
    for field in zip(*layout['vines']):
        vals = list(field)+[0]*12
        raw.extend(v & 255 for v in vals)
        raw.extend(v >> 8 for v in vals)
    assert all(x//512 == i for i,(x,_,_) in enumerate(layout['vines']))
    anchors = fish + [None]*10 + biscuits + [None]*8 + coils + [None]*11
    first, link, items = [255]*16, [255]*46, []
    for i, site in enumerate(anchors):
        if site is None:
            items.append((0,0))
            continue
        x,y = site
        assert supported(x,y,16) and not ((x | y) & 7), (n,i,x,y)
        room = x//512
        link[i], first[room] = first[room], i
        items.append((x,y-(8 if i<20 else 16)))
    raw.extend(first+link)
    for field in zip(*items):
        raw.extend(v & 255 for v in field)
        raw.extend(v >> 8 for v in field)
    assert len(raw) == 342
    actors = []
    for i,(l,r,y) in enumerate(patrol):
        assert i == l//256 == r//256 and l < r and not ((l|r)&1)
        assert supported(l,y,r-l+24), (n,i,l,r,y)
        x = (l+r)//2 & ~1
        actors.append((x&255,i,l&255,i,r&255,i,y&255,y>>8,y&255,0))
    for section, (x,y) in enumerate(PERCHES[n]):
        page, off = divmod(x,256)
        assert page//2 == section and 76 <= off <= 179 and not x%2
        assert supported(x,y,24) and supported(x,y+48,24)
        assert all(v != y or u+16 <= x or x+24 <= u for u,v in fish+biscuits+coils)
        actors.append((off,page,off-76,page,off+76,page,y&255,y>>8,y&255,2))
    # The renderer clips left edges in a 352px padded viewport. Allow
    # every patrol and both directions of every dive before sharing its
    # four buffers. Test even the combinations never seen on the replay.
    ranges = [(l,r) for l,r,_ in patrol] + [(x-76,x+76) for x,_ in PERCHES[n]]
    for left in range(-24,2048-320,8):
        assert sum(r >= left and l < left+352 for l,r in ranges) <= 4, (n,left)
    actors.extend([(255,255,0,0,0,0,0,2,0,0)]*20)
    # A retry looks up the high byte of homeY in the shared street profiles.
    raw.extend(0 if a[7]==2 else 3 for a in actors)
    foes = b''.join(map(bytes,zip(*actors)))
    return raw, foes, items


def art_cells(image, ids):
    assert image.mode == 'L' and image.getextrema()[1] < 60
    words = []
    for y in range(0,image.height,8):
        for x in range(0,image.width,8):
            tile = image.crop((x,y,x+8,y+8)).tobytes()
            words.append(ids.setdefault(tile,len(ids)))
    return words


def pack_trail(gen, n, prefix, name, image, colors):
    ids = {}
    hideouts.exterior(image,n,1088)
    props = trail_props.decorate(image,n)
    assert len(props) == 44*64
    words = art_cells(image,ids)
    bank = {1:5,2:7,4:9}[n]
    cells = list(ids)
    half = (len(cells)+1)//2
    assert 0 < half < 1024 and len(words)==256*96
    for suffix,data in [('a',cells[:half]),('b',cells[half:])]:
        (gen/(prefix+suffix+'.bin')).write_bytes(b''.join(data))
    raw = bytearray()
    for index in words:
        logical = 0x1000 + (bank+index//half)*1024 + index%half
        raw.extend(struct.pack('<H',logical))
    data, foes, items = records(n)
    raw.extend(terrain(TRAILS[n]))
    raw.extend(bytes(76)+data)
    raw = raw.ljust(0xc900,b'\0') + foes
    assert len(raw)==0xca40 and len(colors)==12
    raw.extend(((v&15)<<4)|(v>>4) for component in zip(*colors) for v in component)
    raw = raw.ljust(0xcc00,b'\0')
    # Compact visible pickup cels into 12 pages per phase. Preserve the
    # established slot numbers in chip RAM for hit tests and animation.
    for phase in range(4):
        shapes = pickups.shapes(phase)
        for i in [*range(10),20,21,*range(30,35)]:
            x,y = items[i]
            frame = shapes[(i>=20)+(i>=30)]
            for j in range(0,len(frame),64):
                u,v = x+(j//64%2)*8,y+(j//128)*8
                bg = image.crop((u,v,u+8,v+8)).tobytes()
                raw.extend(a or b for a,b in zip(frame[j:j+64],bg))
    assert len(raw)==0xfc00
    (gen/(name+'.bin')).write_bytes(raw)
    (gen/(name+'.pixels')).write_bytes(image.tobytes())
    print(f'{name}: {len(ids)} unique cells, 17 items, 8 patrols, 4 perches')
    return props


def prologue():
    """125 samples at 25 Hz. RRB pose indices and playfield coordinates."""
    positions = []
    for t in range(125):
        x, y, pose = 68, 131, 168 + (t//9 % 4)
        light = 0 if t < 12 else (1, 2, 1, 3)[(t//5) % 4]
        if 28 <= t < 34:
            y, pose = 128, 132
        elif 34 <= t < 49:
            y, pose = 128, 0
        elif 49 <= t < 62:
            # Small leap from the chair down to the rug.
            u = t-49
            x, y = 68+4*u, 128+round(u*u*0.68-4.9*u)
            pose = 14 if u < 3 else 16 if u < 6 else 18 if u < 9 else 20
        elif 62 <= t < 114:
            x, y = min(236,120+(t-62)*3), 168
            pose = 10 if t < 64 else 1+(x//4 % 8) if t < 100 else 0
            if t >= 107:
                pose = 132
                light = 3
        elif t >= 114:
            x, y, pose = 236, 164, 132 if t < 117 else 255
            light = 4 if t < 123 else 3
        positions.append((x,y+64,pose,light))
    return b''.join(map(bytes,zip(*positions)))


def build(gen):
    (gen/'prologue.bin').write_bytes(prologue())
    ids, pages = {},bytearray()
    for phase in range(6):
        words = art_cells(home.scene(phase),ids)
        pages.extend(struct.pack('<960H', *(0x1000+i for i in words)))
    assert len(ids)<=715
    blob = hedgehog.pack() + b''.join(ids).ljust(715*64,b'\0') + pages
    assert len(blob)==0xffc0
    (gen/'home.bin').write_bytes(blob)
    print(f'Home: six scenes, {len(ids)} unique cells')
    dens, extras = bytearray(), bytearray(0xcc00)
    for i, (n, prefix, name, image, colors) in enumerate((
        (1,'forest','wood',forest.draw(TRAILS[1]),forest.RGB),
        (2,'yard','court',yards.draw(TRAILS[2]),yards.RGB_YARD),
        (4,'garden','grove',yards.draw(TRAILS[4],garden=True),yards.RGB_GARDEN),
    )):
        props = pack_trail(gen,n,prefix,name,image,colors)
        room = hideouts.pack(n)
        assert len(room) == 288*64+1920
        dens.extend(room.ljust(0x5000,b'\0'))
        poses = fliers.pack(n) + fliers.stunned(n)
        assert len(poses) == 23*512
        off = i*0x3000
        extras[off:off+len(poses)] = poses
        off = 0x9000+(n-1)*0x1000
        extras[off:off+len(props)] = props
    (gen/'dens.bin').write_bytes(dens)
    (gen/'extras.bin').write_bytes(extras)
