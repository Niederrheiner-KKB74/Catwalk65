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
import title
import postcards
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
         (1448,584),(1984,584),(2256,584),(2576,696),(2808,640),
         (704,696),(1552,696),(3144,696),(3488,584),(3696,696),(3952,640)],
        [(464,696),(2344,640)],
        [(592,584),(832,528),(1928,640),(2088,528),(2720,528),
         (3280,640),(3904,584)],
        [(72,104,744), None, (544,616,744), (840,912,744),
         None, (1400,1440,584), None, (1952,1992,744),
         None, None, (2592,2640,744), (2944,3040,744),
         None, (3424,3456,584), (3592,3632,744), None]),
    2: (
        [(128,696),(224,640),(608,640),(752,640),(1080,696),
         (1480,528),(1784,640),(2136,640),(2352,640),(2840,584),
         (1024,656),(2608,696),(3128,696),(3440,472),(3680,696),(3968,640)],
        [(200,744),(1864,640)],
        [(264,640),(840,472),(1432,472),(2256,528),(2704,584),
         (3296,528),(3896,584)],
        [None, None, (600,640,744), (832,912,744), None, (1376,1400,472),
         None, (1896,1992,744), None, None, (2696,2736,584), (2944,3040,744),
         (3112,3152,744), (3464,3480,472), (3624,3656,640), None]),
    4: (
        [(112,696),(224,576),(352,480),(528,592),(1152,696),
         (1552,528),(1800,696),(2160,528),(2336,640),(2824,640),
         (1208,640),(2600,696),(3136,696),(3472,472),(3664,584),(3912,696)],
        [(208,744),(2096,696)],
        [(448,536),(968,672),(1392,528),(1928,696),(2664,584),
         (3312,584),(3832,640)],
        [(80,136,744),(256,304,528),(520,544,592), None,
         (1136,1192,744),(1368,1392,528), None, (1856,1944,744),
         (2160,2192,528), None, (2744,2784,584), (2944,3040,744),
         None,(3472,3504,472),(3608,3640,744), None]),
}


# Up to one flier per 512px section. Leave the boarding and
# disembarkation zones, the entrance to the den and the basket quiet.
# Both directions of a 76px dive must stay in the same 8-bit X page.
PERCHES = {
    1: [None, (668,696), (1152,696), None, (2160,696), (2904,696), (3192,696), None],
    2: [(96,696), (664,696), (1128,696), (1648,696), (2160,696), None, (3176,696), None],
    4: [None, (592,600), None, (1680,592), None, (2896,696), (3176,696), None],
}


# Per-page hunter centre, in world pixels. Runs follow the dog's 48px limits.
HUNTERS = {1:{2:600,10:2624,11:2992}, 2:{2:648,7:1944,11:2992}, 4:{0:160,7:1888,11:2992}}
# Left edge, ledge, first supporting surface below the ledge.
SITES = {1:[(464,640,696),(2344,584,640),(960,648,744),
            (184,696,744),(2208,584,640),(3744,592,696)],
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
    return compact_collision(grid)


def records(n):
    layout = TRAILS[n]
    fish, biscuits, coils, patrol = PLACES[n]
    assert (len(fish), len(biscuits), len(coils), len(patrol)) == (16,2,7,16)
    def supported(x, y, w):
        if y == 744:
            return all(x+w <= l or x >= r for l,r in layout['water'])
        return any(l <= x and x+w <= r and v == y for l,r,v in layout['platforms'])
    for j,(x,upper,lower) in enumerate(SITES[n]):
        assert 32 <= x%256 <= 232 and upper>=528
        assert supported(x,upper,16) and supported(x,lower,16), (n,x)
        assert not any(supported(x,y,16) for y in range(upper+8,lower,8)), (n,x)
        assert j >= 2 or biscuits[j] == (x,lower)
    if n == 1:
        for x,upper,lower in breakables.AUTO[n]:
            assert upper-16 >= min(lower-86,568)+8, (x, 'warning under HUD')
            assert supported(x,lower,16)
            for u in (x,x+8):
                assert not any(supported(u,y,8) for y in range(upper-16,lower,8))
    raw = bytearray()
    for field in zip(*layout['vines']):
        vals = list(field)+[0]*8
        raw.extend(v & 255 for v in vals)
        raw.extend(v >> 8 for v in vals)
    assert all(x//512 == i for i,(x,_,_) in enumerate(layout['vines']))
    anchors = fish + [None]*4 + biscuits + [None]*8 + coils + [None]*9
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
    for left,right in {1:((240,424),(1648,1856)), 2:((368,528),(2416,2576)), 4:((728,952),(2416,2576))}[n]:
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
    assert len(actors) == 24
    actors.extend([vacant]*8)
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
    headers, positions, debris = [], bytearray(), []
    sites = SITES[n]+breakables.AUTO[n]
    slots = breakables.slots(n)
    assert len(sites) == len(slots) <= 13
    for site,(x,upper,lower) in enumerate(sites):
        bank,page = breakables.address(n,site)
        # A slot's page number doubles as a cache key. Neither visible
        # regions nor possible source page numbers may alias that key.
        for i in range(site):
            if slots[i] == slots[site]:
                assert abs(x-sites[i][0]) >= 352
                assert abs(page-headers[i][3]) >= 11
        headers.append((x&255,x>>8,upper&255,page,bank&15,0x80+(bank>>4),
                        slots[site],8*site,10 if site < 3 else 9))
        # Frames 0 and 1 sit on the upper ledge, while frame 10 shares
        # its landing with frame 9. Eight heights per site suffice.
        positions.extend(breakables.height(site,upper,lower,f)&255 for f in range(2,10))
        if site >= 3:
            assert 56 <= x%256 <= 200 and 528 <= upper < lower <= 744
        if bank == 14:
            tiles = breakables.composite(tricks,image,n,site,(x,upper,lower))
            if site < 3:
                debris.append(tiles)
    header = b''.join(bytes(field).ljust(13,b'\0') for field in zip(*headers))
    header += positions.ljust(13*8,b'\0') + bytes([len(sites)-1,len(SITES[n])])
    assert len(header) == 223
    return header,debris


def store_tiles(gen, n, prefix, cells, forest_tail):
    """Keep 64-byte cells within the loader's 16-bit lengths.

    The forest may borrow the beginning of YARDA. Both worlds are resident
    and map words already address the physical bank, including during DMA.
    """
    bank = {1:5,2:7,4:9}[n]
    half = min(1023, (len(cells)+1)//2)
    if n == 1:
        forest_tail.extend(cells[2*half:])
        cells = cells[:2*half]
    prefix_cells = forest_tail if n == 2 else []
    first = len(prefix_cells)
    if n == 2:
        half = min(half, 1023-first)
    if not 0 < half < len(cells) or len(cells)-half > 1023:
        raise ValueError(f'{prefix} artwork exceeds the two available banks')
    (gen/(prefix+'a.bin')).write_bytes(b''.join(prefix_cells+cells[:half]))
    (gen/(prefix+'b.bin')).write_bytes(b''.join(cells[half:]))
    base = 0x1000 + bank*1024
    indices = list(range(base+first,base+first+half))
    indices.extend(range(base+1024,base+1024+len(cells)-half))
    if n == 1:
        indices.extend(range(base+2048,base+2048+len(forest_tail)))
    return indices


def pack_trail(gen, n, prefix, name, image, colors, tricks, forest_tail):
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
    # Each 512-column row occupies 1 KiB. Store rows 32..47 with the
    # pickups and rows 48..95 with collision and gameplay records.
    low, high = image.crop((0,0,WIDTH,264)).getextrema()
    assert low == high
    words = art_cells(image.crop((0,256,WIDTH,768)),ids)
    indices = store_tiles(gen,n,prefix,list(ids),forest_tail)
    assert len(indices) == len(ids) and len(words)==512*64
    raw = bytearray(struct.pack('<32768H', *(indices[k] for k in words)))
    upper, raw = raw[:0x4000], raw[0x4000:]
    assert len(raw) == 0xc000
    data, foes, items = records(n)
    # Keep object and patrol offsets stable. DMA starts at $C300 so
    # the saved pages are never copied over the end of resident code.
    raw.extend(bytes(0x300))
    raw.extend(terrain(TRAILS[n]))
    assert len(raw) == 0xc700
    raw.extend(bytes(76)+data)
    raw = raw.ljust(0xc900,b'\0') + foes
    assert len(raw)==0xca40 and len(colors)==12
    raw.extend(((v&15)<<4)|(v>>4) for component in zip(*colors) for v in component)
    raw.extend(header)
    raw = raw.ljust(0xcc00,b'\0')
    # Compact visible pickup cels into 17 pages per phase. Preserve the
    # established slot numbers in chip RAM for hit tests and animation.
    for phase in range(4):
        shapes = pickups.shapes(phase)
        for i in [*range(16),20,21,*range(30,37)]:
            x,y = items[i]
            frame = shapes[(i>=20)+(i>=30)]
            for j in range(0,len(frame),64):
                u,v = x+(j//64%2)*8,y+(j//128)*8
                bg = image.crop((u,v,u+8,v+8)).tobytes()
                if i in (20,21):
                    bg = debris[i-20][j:j+64]
                upper.extend(a or b for a,b in zip(frame[j:j+64],bg))
    assert len(raw)==0xcc00 and len(upper)==0x8400
    if n == 1:
        upper.extend(bytes(len(breakables.AUTO[n])*10*256))
        for site,coords in enumerate(breakables.AUTO[n], len(SITES[n])):
            breakables.composite(upper,image,n,site,coords)
    (gen/({1:'tree',2:'loft',4:'rose'}[n]+'.bin')).write_bytes(upper)
    (gen/(name+'.bin')).write_bytes(raw)
    (gen/(name+'.pixels')).write_bytes(image.tobytes())
    print(f'{name}: {len(ids)} unique cells, 25 items, {sum(map(bool,PLACES[n][3]))} patrols, {sum(map(bool,PERCHES[n]))} perches')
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


TRACKS = ((1,272,392,736), (1,1680,1824,736), (2,400,496,696), (3,520,648,544), (4,2448,2544,696))
CARRIERS = ('pond', 'reeds', 'rail', 'cradle', 'ferry')


def pack_tracks(gen, n, image, pages):
    floats.pack_tracks(gen,n,image,pages,TRACKS,CARRIERS)


def build(gen):
    (gen/'prologue.bin').write_bytes(prologue())
    ids, pages = {},bytearray()
    for phase in range(8):
        words = art_cells(home.scene(phase),ids)
        pages.extend(struct.pack('<960H', *(0x1000+i for i in words)))
    room_count = len(ids)
    assert room_count <= 895
    title_maps = bytearray()
    for page in range(7):
        words = art_cells(title.scene(page), ids)
        title_maps.extend(struct.pack('<960H', *(0x1000+i for i in words)))
    for mode in (1, 2):
        image = title.scene(0)
        title.mode_bar(title.Painter(image), mode)
        words = art_cells(image, ids)[800:840]
        title_maps.extend(struct.pack('<40H', *(0x1000+i for i in words)))
    # Keep every existing room index stable. Continue in the unused
    # part of HOME, then across the two title-only DMA regions.
    assert len(ids) <= 895+129+240, f'Title overflow: {len(ids)} cells'
    cells = b''.join(ids)
    blob = hedgehog.pack() + cells[:895*64].ljust(895*64,b'\0')
    assert len(blob)==0xffc0
    (gen/'home.bin').write_bytes(blob)
    print(f'Home: {room_count} room cells, {len(ids)-room_count} title cells, {1264-len(ids)} spare')
    street = Image.frombytes('L',(4096,768),(gen/'street.bin').read_bytes())
    original = street.tobytes()
    pack_tracks(gen,3,street,pages)
    assert street.tobytes() == original, 'Paint the fixed rail before compiling the street'
    assert street.crop((488,504,680,552)).tobytes() == street.crop((2536,504,2728,552)).tobytes()
    dens, extras = bytearray(), bytearray(0xfd00)
    tricks = bytearray(predators.pack(1)+predators.pack(4))
    assert len(tricks)==0x6000
    tricks.extend(bytes(0xa000-64))
    forest_tail = []
    for i, (n, prefix, name, image, colors) in enumerate((
        (1,'forest','wood',forest.draw(TRAILS[1]),forest.RGB),
        (2,'yard','court',yards.draw(TRAILS[2]),yards.RGB_YARD),
        (4,'garden','grove',yards.draw(TRAILS[4],garden=True),yards.RGB_GARDEN),
    )):
        pack_tracks(gen,n,image,pages)
        if n == 2:
            floats.pack(image,2,2448,2544,696)
            assert image.crop((368,656,528,704)).tobytes() == image.crop((2416,656,2576,704)).tobytes()
        props,seat = pack_trail(gen,n,prefix,name,image,colors,tricks,forest_tail)
        breakables.add_drops(extras,n,image)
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
    dens.extend((gen/'cue_tables.bin').read_bytes())
    assert len(dens) == 0xf680
    dens.extend(seat)
    assert len(dens)==0xf700 and len(tricks)==0xffc0
    (gen/'tricks.bin').write_bytes(tricks)
    (gen/'dens.bin').write_bytes(dens)
    (gen/'extras.bin').write_bytes(extras)
    card_data = postcards.pack(gen, art_cells)
    # Ride poses end before $c000. Position tables begin at $fc00.
    for name, data in (('rail', cells[895*64:1024*64]),
                       ('cradle', title_maps), ('ferry', cells[1024*64:]),
                       ('reeds', card_data)):
        path = gen/(name+'.bin')
        bank = bytearray(path.read_bytes())
        assert len(bank) == 0xfc80 and not any(bank[0xc000:0xfc00])
        assert len(data) <= 0x3c00
        bank[0xc000:0xc000+len(data)] = data
        path.write_bytes(bank)
