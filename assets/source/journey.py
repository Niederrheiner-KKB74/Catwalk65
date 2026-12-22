"""Compile the three outdoor worlds and the two visits to Ami's home."""
import struct

import breakables
import predators
import swing
import floats
from PIL import Image
import fliers
import forest
import hideouts
import hedgehog
import home
import pickups
import trail_props
import yards
from street_layout import compact_collision
from trail_layout import TRAILS, WIDTH

# Pickup positions are the left edge and the foot line of the supporting ledge.
# Each ground patrol needs space for a 24px body at both ends of its lane.
PLACES = {
    1: (
        [(112,584),(480,696),(752,640),(936,648),(1120,696),
         (1448,584),(1984,584),(2256,584),(2576,696),(2808,640)],
        [(464,696),(2344,640)],
        [(592,584),(832,528),(1928,640),(2088,528),(2720,528)],
        [(72,104,744), None, (544,616,744), (840,912,744),
         None, (1400,1440,584), None, (1976,2008,744),
         (2072,2120,528), None, (2592,2640,744), None]),
    2: (
        [(128,696),(224,640),(608,640),(752,640),(1080,696),
         (1480,528),(1784,640),(2136,640),(2424,528),(2816,584)],
        [(200,744),(1864,640)],
        [(264,640),(840,472),(1432,472),(2312,472),(2704,640)],
        [None, None, (600,640,744), (832,912,744), None, (1376,1400,472),
         None, (1936,1992,744), None, (2456,2480,584),
         (2584,2624,696), (2896,2952,744)]),
    4: (
        [(112,696),(224,576),(352,480),(528,592),(1152,696),
         (1552,528),(1800,696),(2160,528),(2416,696),(2824,640)],
        [(208,744),(2096,696)],
        [(448,536),(968,672),(1392,528),(1928,696),(2664,528)],
        [(80,136,744),(256,304,528),(520,544,592), None,
         (1136,1192,744),(1368,1392,528), None, (1856,1944,744),
         (2160,2192,528), None, (2592,2640,584), None]),
}


# Up to one flier per 512px section. Leave the boarding and
# disembarkation zones, the entrance to the den and the basket quiet.
# Both directions of a 76px dive must stay in the same 8-bit X page.
PERCHES = {
    1: [None, (668,696), (1152,696), None, (2136,696), (2904,696)],
    2: [(96,696), (664,696), (1128,696), (1648,696), (2128,696), None],
    4: [None, (592,600), None, (1680,592), (2456,696), (2896,696)],
}


# Per-page hunter centre, in world pixels. Runs follow the dog's 48px limits.
HUNTERS = {1:{2:600,10:2624}, 2:{2:632,7:1968}, 4:{0:160,7:1888}}
# Left edge, ledge, first supporting surface below the ledge.
SITES = {1:[(464,640,696),(2344,584,640),(960,648,744)],
         2:[(200,640,744),(1864,584,640),(960,592,744)],
         4:[(208,576,744),(2096,584,696),(1184,640,744)]}


def terrain(layout):
    grid = bytearray(48*256)
    def mark(left, right, y, kind):
        assert (left | right | y) % 8 == 0
        for x in range(left, right, 8):
            pos = y//16*256 + x//16
            shift = (y//8%2)*4 + (x//8%2)*2
            grid[pos] = grid[pos] & ~(3 << shift) | (kind << shift)
    mark(0, WIDTH, 744, 2)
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
    assert (len(fish), len(biscuits), len(coils), len(patrol)) == (10,2,5,12)
    def supported(x, y, w):
        if y == 744:
            return all(x+w <= l or x >= r for l,r in layout['water'])
        return any(l <= x and x+w <= r and v == y for l,r,v in layout['platforms'])
    for j,(x,upper,lower) in enumerate(SITES[n]):
        assert 32 <= x%256 <= 232 and upper>=528
        assert supported(x,upper,16) and supported(x,lower,16), (n,x)
        assert not any(supported(x,y,16) for y in range(upper+8,lower,8)), (n,x)
        assert j == 2 or biscuits[j] == (x,lower)
    raw = bytearray()
    for field in zip(*layout['vines']):
        vals = list(field)+[0]*10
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
    ranges = []
    vacant = (255,255,0,0,0,0,0,2,0,0)
    for i,area in enumerate(patrol):
        if area is None:
            actors.append(vacant)
            continue
        l,r,y = area
        hunter = HUNTERS[n].get(i)
        if hunter:
            l,r,y = hunter-48,hunter+48,744
        ranges.append((l,r))
        assert i == l//256 == r//256 and l < r and not ((l|r)&1)
        assert supported(l,y,r-l+24), (n,i,l,r,y)
        x = (l+r)//2 & ~1
        actors.append((x&255,i,l&255,i,r&255,i,y&255,y>>8,y&255,int(bool(hunter))))
    for section,perch in enumerate(PERCHES[n]):
        if perch is None:
            actors.append(vacant)
            continue
        x,y = perch
        ranges.append((x-76,x+76))
        page, off = divmod(x,256)
        assert page//2 == section and 76 <= off <= 179 and not x%2
        assert supported(x,y,24) and supported(x,y+48,24)
        assert all(v != y or u+16 <= x or x+24 <= u for u,v in fish+biscuits+coils)
        actors.append((off,page,off-76,page,off+76,page,y&255,y>>8,y&255,2))
    # Keep moving crossings useful and leave room to watch each cycle.
    # No solid wall, branch or trellis runs through the central channel.
    quiet = [(WIDTH//2-32, WIDTH//2+32)]
    for left,right in {1:((240,424),(1648,1856)), 2:((368,528),), 4:((728,952),)}[n]:
        assert (left,right) in layout['water'] and right-left >= 160
        for l,r,*_ in layout['platforms'] + layout['walls']:
            assert r <= left+16 or l >= right-16, (n,l,r,'blocked crossing')
        quiet.append((left-32,right+32))
    for l,r in ranges:
        assert all(r+24 <= x or l >= u for x,u in quiet), (n,l,r,'unsafe bank')
    for x,top,bottom in layout['vines']:
        assert all(supported(x+12,y,1) for y in (top,bottom)), (n,x,'unsupported vine')
    # The renderer clips left edges in a 352px padded viewport. Allow
    # every patrol and both directions of every dive before sharing its
    # four buffers. Test even the combinations never seen on the replay.
    for left in range(-24, WIDTH-320, 8):
        assert sum(r >= left and l < left+352 for l,r in ranges) <= 4, (n,left)
    assert len(actors) == 18
    actors.extend([vacant]*14)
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


def pack_swing(gen, image):
    poses = swing.pack(image)
    assert len(poses) == 64
    for i, suffix in enumerate('abcd'):
        bank = bytearray()
        for cx,top,cells in poses[16*i:16*i+16]:
            assert len(cells)<=61 and all(728<=x<960 and 512<=y<744 for x,y,_ in cells)
            # One indexed list and its characters fit a 4KB block. Leave
            # the last character free so a bank length still fits 16 bits.
            header = bytes(x&255 for x,y,_ in cells).ljust(64,bytes([0]))
            header += bytes(y&255 for x,y,_ in cells).ljust(64,bytes([255]))
            bank.extend((header+b''.join(c for _,_,c in cells)).ljust(4096,bytes([0])))
        (gen/('swing'+suffix+'.bin')).write_bytes(bank[:-64])
    return bytes(row[k]&255 for k in (0,1) for row in poses)


def pack_objects(image, n, tricks):
    base = 0x7000 + (1,2,4).index(n)*0x3000
    headers, positions, debris = [], bytearray(), []
    for site,(x,upper,lower) in enumerate(SITES[n]):
        off = base+site*4096
        headers.append((x&255,x>>8,upper&255,off>>8))
        for f in range(11):
            y = upper-16+8*round((lower-upper)/8*(min(f,9)/9)**2)
            assert 512<=y<=728 and not (x|y)&7
            positions.append(y&255)
            bg = image.crop((x,y,x+16,y+16))
            obj = breakables.pose(n,site,f)
            bg.paste(obj,mask=obj.point(lambda p: 255 if p else 0))
            tiles = trail_props.cells(bg)
            tricks[off:off+256] = tiles
            off += 256
        positions.extend(bytes(5))
        debris.append(tiles)
    header = b''.join(map(bytes,zip(*headers)))+positions
    assert len(header) == 60
    return header.ljust(76,bytes([0])),debris


def pack_trail(gen, n, prefix, name, image, colors, tricks):
    ids = {}
    hideouts.exterior(image,n,1088)
    props = trail_props.decorate(image,n)
    assert len(props) == 44*64
    seat = pack_swing(gen,image) if n==4 else b''
    off = 0x6000+(n-1)*1024
    web = trail_props.web(image,n)
    assert len(web)==1024
    tricks[off:off+1024] = web
    header,debris = pack_objects(image,n,tricks)
    # The upper sky is a solid colour, so the first stored row
    # supplies the sky above it. Keep the 48 KiB map bank unchanged.
    low, high = image.crop((0,0,WIDTH,264)).getextrema()
    assert low == high
    words = art_cells(image.crop((0,256,WIDTH,768)),ids)
    bank = {1:5,2:7,4:9}[n]
    cells = list(ids)
    half = (len(cells)+1)//2
    assert 0 < half < 1024 and len(words)==384*64
    for suffix,data in [('a',cells[:half]),('b',cells[half:])]:
        (gen/(prefix+suffix+'.bin')).write_bytes(b''.join(data))
    raw = bytearray()
    for index in words:
        logical = 0x1000 + (bank+index//half)*1024 + index%half
        raw.extend(struct.pack('<H',logical))
    data, foes, items = records(n)
    raw.extend(terrain(TRAILS[n]))
    raw.extend(header+data)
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
                if i in (20,21):
                    bg = debris[i-20][j:j+64]
                raw.extend(a or b for a,b in zip(frame[j:j+64],bg))
    assert len(raw)==0xfc00
    (gen/(name+'.bin')).write_bytes(raw)
    (gen/(name+'.pixels')).write_bytes(image.tobytes())
    print(f'{name}: {len(ids)} unique cells, 17 items, {sum(map(bool,PLACES[n][3]))} patrols, {sum(map(bool,PERCHES[n]))} perches')
    return props,seat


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
            # Ami stops at the flap on sample 101. Toffi first lifts
            # his head two samples later, then watches her disappear.
            if t >= 103:
                light = 6 if t < 108 else 7
            if t >= 107:
                pose = 132
        elif t >= 114:
            x, y, pose = 236, 164, 132 if t < 117 else 255
            light = 4 if t < 123 else 7
        positions.append((x,y+64,pose,light))
    return b''.join(map(bytes,zip(*positions)))


TRACKS = ((1,272,392,736), (1,1680,1824,736), (2,400,496,696), (3,520,648,544))
CARRIERS = ('pond', 'reeds', 'rail', 'cradle')


def pack_tracks(gen, n, image, pages):
    floats.pack_tracks(gen,n,image,pages,TRACKS,CARRIERS)


def build(gen):
    (gen/'prologue.bin').write_bytes(prologue())
    ids, pages = {},bytearray()
    for phase in range(8):
        words = art_cells(home.scene(phase),ids)
        pages.extend(struct.pack('<960H', *(0x1000+i for i in words)))
    assert len(ids)<=895
    blob = hedgehog.pack() + b''.join(ids).ljust(895*64,b'\0')
    assert len(blob)==0xffc0
    (gen/'home.bin').write_bytes(blob)
    print(f'Home: eight scenes, {len(ids)} unique cells')
    east = Image.frombytes('L',(4096,768),(gen/'level2'/'street.bin').read_bytes())
    original = east.tobytes()
    pack_tracks(gen,3,east,pages)
    assert east.tobytes() == original, 'Paint the fixed rail before compiling the street'
    dens, extras = bytearray(), bytearray(0xcc00)
    tricks = bytearray(predators.pack(1)+predators.pack(4))
    assert len(tricks)==0x6000
    tricks.extend(bytes(0xa000-64))
    for i, (n, prefix, name, image, colors) in enumerate((
        (1,'forest','wood',forest.draw(TRAILS[1]),forest.RGB),
        (2,'yard','court',yards.draw(TRAILS[2]),yards.RGB_YARD),
        (4,'garden','grove',yards.draw(TRAILS[4],garden=True),yards.RGB_GARDEN),
    )):
        pack_tracks(gen,n,image,pages)
        props,seat = pack_trail(gen,n,prefix,name,image,colors,tricks)
        room = hideouts.pack(n)
        assert len(room) == 288*64+1920
        dens.extend(room.ljust(0x5000,b'\0'))
        poses = fliers.pack(n) + fliers.stunned(n)
        assert len(poses) == 23*512
        off = i*0x3000
        extras[off:off+len(poses)] = poses
        off = 0x9000+(n-1)*0x1000
        extras[off:off+len(props)] = props
    dens.extend(prologue().ljust(512,bytes([0])))
    dens.extend((gen/'sites.bin').read_bytes())
    dens.extend(seat)
    assert len(dens)==0xf700 and len(tricks)==0xffc0
    (gen/'tricks.bin').write_bytes(tricks)
    (gen/'dens.bin').write_bytes(dens)
    (gen/'extras.bin').write_bytes(extras)
