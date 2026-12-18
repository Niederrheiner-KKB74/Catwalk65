"""Run Stage 2h1 from build/ with py65 and an independent pixel reference.

The DMA model checks descriptor ranges and executes copies. The reference
crops a 2,560 x 264 image from the disk, without using the game's page or
actor buffers. Xemu and hardware tests cover the actual VIC-IV and timing.
"""
from pathlib import Path
from struct import pack, unpack
import sys

from PIL import Image, ImageChops
from py65.devices.mpu6502 import MPU
import d81
from verify_loader import assets, boot, symbols
from verify_pace import view

s = symbols()
files = assets()
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'assets/source'))
from street_layout import STREET, RISE, patrols

# Use the level plan for scripted starting points, never read collision
# answers from the engine. verify_collision.py checks the map separately.
platforms = [(n*320+l*8, n*320+r*8, RISE+y*8)
             for n, (ledges, _) in enumerate(STREET) for l, r, y in ledges]
rat_feet = [p[3] for p in patrols()]
previous = (root/'releases/stage2h/CATWALK65.D81').read_bytes()
for name in ('ACTORS', 'AMIRRB', 'L1COL'):
    assert files[name] == d81.read_file(previous, name), name
old_gfx = d81.read_file(previous, 'L1GFX')
old_map = unpack('<10560H', d81.read_file(previous, 'L1MAP'))
rats = [files['ACTORS'][:576], files['ACTORS'][576:]]
raw = Path('gen/ami_frames.bin').read_bytes()
assert len(raw) == 84*32*24 and set(raw) <= {0, *range(32, 48)}
ami_frames = [Image.frombytes('L', (32, 24), raw[i:i+768]) for i in range(0, len(raw), 768)]

# Derive the FCM words from unencoded art, independently of the generated
# lookup tables. A repeated strip must reuse its first physical slot.
strips = {}
pose_words = []
for frame_image in ami_frames:
    words = []
    for x in range(0, 32, 8):
        art = frame_image.crop((x, 0, x+8, 24)).tobytes()
        slot = strips.setdefault(art, len(strips))
        words.append(0x481 + 4*slot)
    pose_words.append(tuple(words))
pose_ids = {words: i for i, words in enumerate(pose_words)}
assert len(pose_ids) == len(ami_frames), 'Two poses have identical artwork'
expected_rrb = b''.join(bytes(64)+art for art in strips) + bytes(64)
assert 0x12000+len(expected_rrb) <= 0x1f800
assert files['AMIRRB'] == expected_rrb, 'Wrong RRB strip order, padding or glyph data'
attacks = {}
for side in range(2):
    attacks.update({side*23+i: 46+side*11+i-12 for i in range(12, 23)})
    attacks.update({side*23+i: 68+side*8+i-1 for i in range(1, 9)})
tiles, world = files['L1GFX'], files['L1MAP']
atlas = range(0x1000, 0x1000 + len(tiles)//64)
cache = range(0x1000, 0x1600)
font = range(0x1600, 0x163e)
fish = range(0x163e, 0x1640)
dynamic = range(0x1b0, 0x1f0)
CACHE_IDS, OWNERS = 0x9700, 0xa300
PROJECTION = 0x59000
SCREEN, PAGE, STRIDE = 0x4000, 0x5600, 192
PAGE_BYTES = 29*STRIDE
HUD = SCREEN + 2
HUD_TAIL = HUD + STRIDE
AMI = SCREEN + 89*2
FG = 45*2
assert len(world) == 33*640 and len(atlas) > 256
map_words = unpack('<10560H', world)
assert all(i in atlas for i in map_words)

# Independent expected bytes for each world column and each projected row.
columns = [map_words[320+x::320] for x in range(320)]
column_pixels = [b''.join(tiles[(n-0x1000)*64:(n-0x1000+1)*64] for n in ids)
                 for ids in columns]
projection = [pack('<96H', *(0x1000 + (x % 48)*32 + y for x in range(96)))
              for y in range(32)]


class Ram(list):
    def __init__(self, startup):
        super().__init__(startup)
        self.attic = startup.attic
        self.map_rows = 0
        self.high_copy = False
        self.colour = bytearray([0xff])*PAGE_BYTES
        self.indexed = []
        self.loaded = []
        self.pinned = []
        self.projected = []
        self.owners = [None]*48
        self.column_count = self.tile_count = 0
        # The cache must initialise even if chip RAM contains stale data.
        self[CACHE_IDS:OWNERS+96] = [0xa5]*(OWNERS+96-CACHE_IDS)
        self[0x40000:0x5a800] = [0x5a]*0x1a800

    def attic_dma(self, j):
        b = self[j:j+17]
        mb = 0x82 if j == s['indexJob'] else 0x80
        assert b[:7] == [10, 128, mb, 129, 0, 0, 0] and b[15:] == [0, 0]
        n = self.word(j+7)
        src = (mb << 20) + self.word(j+9) + (b[11] << 16)
        dst = self.word(j+12) + (b[14] << 16)
        if j == s['indexJob']:
            row, col = divmod(src-0x8200000, 640)
            assert n == 2 and dst == s['sourceWord'] and 1 <= row <= 32 and col % 2 == 0
            self.indexed.append((col//2, row))
        elif j == s['fetchJob']:
            assert n == 64 and 0x40000 <= dst < 0x58000 and dst % 64 == 0
            assert 0x8000000 <= src < 0x8000000+len(tiles) and src % 64 == 0
            self.loaded.append(((dst-0x40000)//64, 0x1000 + (src-0x8000000)//64))
        elif j == s['fontJob']:
            assert (src, dst, n) == (0x8000000, 0x58000, 62*64)
            self.pinned.append(j)
        else:
            assert (src, dst, n) == (0x8000000+len(tiles)-2*64, 0x58f80, 2*64)
            self.pinned.append(j)
        self[dst:dst+n] = [self.attic[src+i] for i in range(n)]

    def word(self, p):
        return self[p] + (self[p+1] << 8)

    def __setitem__(self, k, v):
        super().__setitem__(k, v)
        if k != 0xd705:
            return
        j = self[0xd701]*256 + v
        assert self[0xd702] == self[0xd704] == 0
        if j in (s['indexJob'], s['fetchJob'], s['fontJob'], s['fishJob']):
            self.attic_dma(j)
            return
        if j in (s['clear'], s['hudColorJob'], s['amiColorJob']):
            assert self[j:j+7] == [128, 0, 129, 255, 10, 0, 3]
            assert self[j+14:j+17] == [8, 0, 0]
            dst = self.word(j+12) - 0x2000
            if j == s['amiColorJob']:
                row, offset = divmod(dst, STRIDE)
                assert 1 <= row <= 25 and offset in (0, 44*2, 89*2, 94*2)
            else:
                assert dst == 0
            count, colour = (PAGE_BYTES, 0) if j == s['clear'] else (1, 0x90)
            assert self.word(j+7) == count and self[j+9] == colour
            self.colour[dst:dst+count] = bytes([colour])*count
            return
        assert j in (s['job'], s['mapJob'], s['pageJob'], s['tileJob'], s['projectJob'], s['backJob']), hex(j)
        assert self[j:j+3] == [10, 0, 0] and self[j+11:j+13] == [0, 0]
        n = self.word(j+3)
        src = self.word(j+5) + (self[j+7] << 16)
        dst = self.word(j+8) + (self[j+10] << 16)
        if j == s['projectJob']:
            row, rem = divmod(dst-PROJECTION, 192)
            assert src == 0x7c00 and n == 192 and not rem and 0 <= row < 32
            assert bytes(self[src:src+n]) == projection[row], row
            self.projected.append(row)
        if j == s['backJob']:
            row, slot = divmod(dst-PAGE, STRIDE)
            assert slot == 2 and n == 82 and 2 <= row <= 24
            page, col = divmod(src-0x5a800, 256)
            if row < 7:
                assert (page, col) == (row-2, 0)
            else:
                y = self.word(s['viewY'])
                assert page == row-2+(y//2-y%8+7)//8
                assert col == 2*((self.word(s['viewX'])//16) % 64)
            assert src+n <= 0x5c300
        if j == s['mapJob']:
            self.map_rows += 1
            row, col = divmod(src-PROJECTION, 192)
            top = self[s['viewY']] // 8
            left = self.word(s['viewX']) // 8
            assert top <= row < min(top+25, 32)
            assert col == left % 48 * 2 and col+n <= 192
            assert n == (80 if left == 280 else 82)
            assert dst == PAGE + (row-top+1)*STRIDE + FG
        if j == s['pageJob']:
            assert (n, src, dst) == (PAGE_BYTES, PAGE, SCREEN)
        if j == s['tileJob']:
            assert n == 64 and src % 64 == dst % 64 == 0 and dst//64 in dynamic
            assert src//64 == 0x16a3 or any(src//64 in r for r in (cache, font, fish, dynamic)), hex(src)
            self.high_copy |= 0x50000 <= src < 0x58000
        if j == s['job']:
            assert n == 576 and dst == 0x7c00 and src in (0x8000, 0x8000+576)
        self[dst:dst+n] = self[src:src+n]


m = Ram(boot(files, s))
cpu = MPU(memory=m)


def run_until(pc):
    for _ in range(500000):
        cpu.step()
        if cpu.pc == pc:
            return
    raise RuntimeError(f'timeout at {cpu.pc:04x}')


def call(name):
    cpu.pc = s[name]
    cpu.stPushWord(0xffe)
    run_until(0xfff)
    if name in ('preparePage', 'render'):
        check_cache()


def get(name, i=0):
    return m[s[name]+i]


def value16(name):
    return m.word(s[name])


def set_word(name, value):
    m[s[name]:s[name]+2] = value.to_bytes(2, 'little')


def coord(name, index):
    return get(name, index) + 256*get(name+'Hi', index)


def rat_x(index):
    return get('rats', index) + 256*get('ratHi', index)


def camera():
    return value16('camera')


def displayed():
    return view(get, value16)


def check_cache():
    """Compare the transfer trace, all 1,536 slots and the visible page."""
    x, y, _, _ = displayed()
    left, top = x//8, y//8
    first = max(0, min(left-3, 272))
    expected_index, expected_loads = [], []
    for x in range(first, first+48):
        slot = x % 48
        old = m.owners[slot]
        if old != x:
            for y, logical in enumerate(columns[x]):
                expected_index.append((x, y+1))
                if old is None or columns[old][y] != logical:
                    expected_loads.append((32*slot+y, logical))
            m.owners[slot] = x
        assert m.word(OWNERS+2*slot) == x, (left, slot, x)
        addr = CACHE_IDS+slot*64
        assert bytes(m[addr:addr+64]) == pack('<32H', *columns[x]), x
        addr = 0x40000+slot*2048
        assert bytes(m[addr:addr+2048]) == column_pixels[x], (left, slot, x)

    # Comparing complete traces catches duplicate transfers, cache hits
    # incorrectly fetched again and transient writes to protected slots.
    assert sorted(m.indexed) == sorted(expected_index), (left, len(m.indexed), len(expected_index))
    assert sorted(m.loaded) == sorted(expected_loads), (left, len(m.loaded), len(expected_loads))
    m.column_count += len(m.indexed)//32
    m.tile_count += len(m.loaded)
    m.indexed.clear()
    m.loaded.clear()
    assert m.word(s['columnLoads']) == m.column_count % 65536
    assert m.word(s['tileLoads']) == m.tile_count % 65536
    assert sorted(m.projected) == list(range(32))
    assert sorted(m.pinned) == sorted((s['fontJob'], s['fishJob']))
    assert bytes(m[0x58000:0x58f80]) == tiles[:62*64]
    assert bytes(m[0x58f80:0x59000]) == tiles[-2*64:]
    for row in range(1, 25 if top == 8 else 26):
        addr = PAGE + row*STRIDE + FG
        offset = 2*(left % 48)
        n = 80 if left == 280 else 82
        assert bytes(m[addr:addr+n]) == projection[top+row-1][offset:offset+n], (left, top, row)


def tick(keys):
    before = value16('cameraY')
    old_x = camera()
    m[s['keys']] = keys
    call('sampleInput')
    call('tick')
    top = value16('cameraY')
    limit = 10 if 14 <= get('vy') < 128 and value16('feet')-before >= 176 else 6
    assert 0 <= top <= 64 and abs(top-before) <= limit, (before, top)
    assert 0 <= camera() <= 2240 and abs(camera()-old_x) <= 4
    assert get('room') == value16('worldX')//320 and value16('worldX') % 2 == 0
    # Ami's whole pose must remain below the HUD and above the bottom edge.
    assert 32 <= value16('feet')-top <= 200, (value16('feet'), top)


def frame(joy, pot):
    m[0xdc00], m[0xd419], m[0xd012] = joy, pot, 248
    cpu.step()
    m[0xd012] = 249
    run_until(s['loop'])
    check_cache()


def setup(x=0, scroll=0, scrollY=64):
    call('reset')
    assert camera() == 0 and value16('cameraY') == 64 and value16('feet') == 240
    set_word('cameraY', scrollY)
    m[s['keys']] = m[s['last']] = m[s['edge']] = 0
    m[s['room']] = x//320
    set_word('worldX', x)
    set_word('prevX', value16('worldX'))
    set_word('camera', scroll)


def no_rats():
    for name in ('rats', 'ratHi'):
        m[s[name]:s[name]+16] = [255]*16


pal = Path('gen/palette.bin').read_bytes()
assert len(pal) == 3*48
rgb = bytes(x % 16*16 + x//16 for i in range(48) for x in pal[i::48])
glyphs = [Image.frombytes('L', (8, 8), tiles[i:i+64]) for i in range(0, len(tiles), 64)]
street = Image.new('L', (2560, 264))
for k, word in enumerate(map_words):
    street.paste(glyphs[word-0x1000], (8*(k % 320), 8*(k//320)))

# Transparent foreground pixels now reveal the fixed sky and the
# half-speed city. The walkable surfaces keep their exact artwork.
old_street = Image.new('L', street.size)
for k, word in enumerate(old_map):
    start = (word-0x1000)*64
    old_street.paste(Image.frombytes('L', (8, 8), old_gfx[start:start+64]),
                     (8*(k % 320), 8*(k//320)))
diff = ImageChops.difference(street, old_street)
for left, right, y in platforms:
    assert not diff.crop((left, y, right, y+8)).getbbox()
assert not diff.crop((0, 192, 2560, 264)).getbbox()
assert not street.crop((0, 0, 2560, 71)).getbbox()
assert street.crop((0, 192, 2560, 264)).getextrema()[0] > 0
for i in range(31):
    assert tiles[128*i:128*i+64] == old_gfx[64*i:64*i+64]
    assert tiles[128*i+64:128*i+128] == bytes([1])*64
assert files['L1BACK'][128:256] == bytes(128)
assert files['L1COL'] == bytes(m[0x8500:0x8fa0])
sky = Image.frombytes('L', (320, 56), Path('gen/sky.bin').read_bytes())
skyline = Image.frombytes('L', (512, 232), Path('gen/skyline.bin').read_bytes())
town = Image.new('L', (1024, 232))
for x in (0, 512):
    town.paste(skyline, (x, 0))
alpha = bytes([0]+[255]*255)


def backdrop(left, top):
    # This pixel oracle knows only the desired speeds and the raw art.
    # It never reads GOTOX, FCM rows or the packed L1BACK directory.
    x, y = (left//2) % 512, top//2
    image = town.crop((x, y, x+320, y+200))
    image.paste(sky)
    return image


def backdrop_rows(left, top):
    # Decode the physical RRB words. Check the entire rear span before
    # applying any occlusion from the front layer, including at the seam.
    image = Image.new('L', (320, 200))
    for row in range(2, 25):
        addr = SCREEN + row*STRIDE
        token = m.word(addr)
        x, y = (0, 0) if row < 7 else (left//2, top//2)
        assert token == (0x1000 | (7-x%8) | ((top-y) % 8) << 13), (row, left, top, hex(token))
        for col in range(41):
            word = m.word(addr+2+col*2)
            start = word*64 - 8*(token >> 13)
            assert 0x5c300 <= start and start+64 <= 0x5a800+len(files['L1BACK'])
            glyph = Image.frombytes('L', (8, 8), bytes(m[start:start+64]))
            image.paste(glyph, (col*8+(token & 1023)-7, row*8-top%8))
    # Row 25 is covered by the opaque foreground.
    area = (0, 16-top%8, 320, 200-top%8)
    diff = ImageChops.difference(image, backdrop(left, top)).crop(area).getbbox()
    assert not diff, ('rear span', left, top, diff)
    return image


print('Stage 2h platforms, pavement, actors and collision map preserved')


def rrb(image=None):
    """Decode the four emitted rows, including the leading/trailing guard pixels."""
    left, top, feet, dx = displayed()
    x = max(0, value16('worldX')+dx-4-(left & ~7))
    x += 7-left%8
    y = feet-24-(top & ~7)
    start, offset = divmod(y, 8)
    assert 1 <= start <= 22 and 0 <= x < 320
    active = not (get('hurt') & 4)
    index = None
    for row in range(1, 26):
        addr = AMI + row*STRIDE
        token, *words = unpack('<5H', bytes(m[addr:addr+10]))
        assert m.word(addr+10) == 0x113f and m.word(addr+12) == 0x16a3
        if not active or not start <= row < start+4:
            assert token == 0x113f and words == [0x16a3]*4, ('stale RRB', row, hex(token), words)
            continue
        assert token == 0x1000 | x | offset << 13, (row, hex(token), x, y)
        if row == start:
            index = pose_ids.get(tuple(words))
            assert index is not None, ('unknown combination of Ami strips', words)
        for col, word in enumerate(words):
            assert word == pose_words[index][col]+row-start, (row, col, hex(word))
            if image is not None:
                # FCM with Y offset reads into the preceding glyph in this column.
                src = word*64 - 8*(token >> 13)
                tile = Image.frombytes('L', (8, 8), bytes(m[src:src+64]))
                px = (token & 1023) + col*8 - 7
                py = row*8 - top % 8
                image.paste(tile, (px, py), tile.point(lambda i: 255 if i else 0))
    return index


def snap(render=True):
    if render:
        call('render')
    left, top, _, _ = displayed()
    assert 0 <= left <= 2240 and 0 <= top <= 64
    fx, fy = left % 8, top % 8
    assert m[0xd04c] == 66 and m[0xd05c] == 80
    assert m[0xd04e] == 88-2*fy and m[0xd048] == 88 and m[0xd07b] == 25
    assert m.word(0xd058) == STRIDE and m[0xd05e] == 96
    assert m[0xd05a] == 120 and m[0xd051] & 128 == 0
    assert m.word(0xd060) == SCREEN
    image = backdrop_rows(left, top)
    # The first HUD row starts fy lines above the border. Follow the
    # actual GOTOX offsets to fetch the missing lines from row 1.
    for row, start in enumerate((HUD, HUD_TAIL)):
        token = m.word(start-2)
        assert token == (0x1000 | fy << 13 | 7), (row, hex(token), fx, fy)
        yoff = token >> 13
        for col in range(40):
            word = m.word(start+2*col)
            assert word == m.word(HUD+2*col)+row and word in font and word%2 == row
            addr = word*64 - 8*yoff
            first = 0 if row else fy
            last = 8
            if last > first:
                part = Image.frombytes('L', (8, last-first), bytes(m[addr+8*first:addr+8*last]))
                image.paste(part, (8*col, row*8+first-fy))
    count = 40 if left == 2240 else 41
    for row in range(1, 25 if top == 64 else 26):
        offset = row*STRIDE+FG
        assert m.word(SCREEN+offset-2) == 0x1000 + 7-fx
        for col in range(count):
            word = m.word(SCREEN+offset+col*2)
            assert word in cache or word in dynamic or word in fish, (row, col, hex(word))
            # Read the physical VIC-IV glyph, never the source atlas.
            glyph = Image.frombytes('L', (8, 8), bytes(m[word*64:word*64+64]))
            image.paste(glyph, (col*8-fx, row*8-fy), glyph.point(alpha))

    rrb(image)
    return image


def colour(image):
    result = image.copy()
    result.putpalette(rgb)
    return result.convert('RGB')


def game_start():
    # Reset only the test oracle. The game must initialise its own data
    # when RUN re-enters a copy of the program already in RAM.
    m.owners = [None]*48
    m.column_count = m.tile_count = 0
    m.projected.clear()
    m.pinned.clear()
    cpu.pc = s['game_start']
    run_until(s['loop'])
    assert get('state') == get('room') == value16('worldX') == camera() == 0
    assert get('timer') == get('sound') == get('last') == 0
    check_cache()
    assert (m.column_count, m.tile_count) == (48, 1536)
    for channel, base in enumerate((0xd100, 0xd200, 0xd300)):
        assert bytes(m[base:base+48]) == pal[channel*48:(channel+1)*48]
    attributes = bytearray(PAGE_BYTES)
    attributes[0] = 0x90
    for row in range(1, 26):
        for slot in (0, 44, 89, 94):
            attributes[row*STRIDE+2*slot] = 0x90
    assert m.colour == attributes, 'Wrong GOTOX colours'
    assert get('strideTick') == get('jumping') == get('phase') == get('edge') == 0
    assert rrb() == 0


assert bytes(m[8197:8202]) == b'\x9e8448'
game_start()
print('Cold cache, projection and pinned HUD and fish OK')
frame(239, 255)
assert get('state') == 1
frame(255, 0)
assert value16('feet') == 229
frame(255, 255)
setup()
tick(0)
colour(snap()).resize((960, 600), 0).save('Heimweg.png')
for i in range(1300):
    jump = value16('worldX') in (196, 444, 812, 886, 1108, 1492, 1732, 1846, 2092, 2396)
    tick(8 + 16*(i % 9 == 0) + int(jump))
    if get('state') != 1:
        break
assert get('state') == 2 and get('hp') == 3, (i, get('state'), get('hp'))
tick(0)
# Exercise the actual joystick edge, screen re-enable and page replacement
# when restarting a full level away from the first cache window.
call('render')
assert camera() == 2240
prior = m.column_count
cpu.pc = s['loop']
frame(239, 255)
check_cache()
assert m.column_count == prior+48
assert m[0xd011] == 0x1b and not get('resumeDisplay')
assert get('room') == camera() == 0 and value16('cameraY') == 64
for i in range(700):
    tick(8)
    if get('state') != 1:
        break
assert get('state') == 3
tick(0)
call('render')
cpu.pc = s['loop']
frame(239, 255)
check_cache()
assert m[0xd011] == 0x1b and not get('resumeDisplay')
assert get('state') == 1 and get('hp') == 3 and get('score') == camera() == 0

# Cross the street in both directions. Defeated rats and collected fish
# stay gone on re-entry. Keep all puddles harmless for this movement test.
no_rats()
m[s['got']+1] = 1
m[s['score']] = 1
for key, positions in [(8, range(1, 1256)), (4, range(1254, -1, -1))]:
    for pos in positions:
        old = camera()
        m[s['hurt']] = 2
        # Clear each bin from either side without interrupting the run.
        jump = value16('worldX') in ((886, 1846) if key == 8 else (954, 1914))
        tick(key + int(jump))
        assert value16('worldX') == pos*2 and value16('cameraY') == 64, (key, pos, value16('worldX'))
        centre = 2*pos+12-camera()
        if key == 8:
            assert 0 <= camera()-old <= 4
            if pos <= 90:
                assert camera() == 0
            elif 130 <= pos < 1186:
                assert centre == 144
        else:
            assert 0 <= old-camera() <= 4
            if pos >= 1170:
                assert camera() == 2240
            elif 82 <= pos <= 1120:
                assert centre == 176
        assert get('hurt') == 1 and get('got', 1) and get('score') == 1
        assert all(rat_x(i) == 65535 for i in range(16))
    assert camera() == (2240 if key == 8 else 0)
setup(1274, 1126)
tick(8+32)
for _ in range(3):
    tick(8)
assert get('room') == 4 and value16('worldX') == 1282 and value16('feet') == 202
for _ in range(32):
    tick(0)
assert camera() == 1126 and get('pan') == 0
print('Camera tracking, reverse, limits, persistent state and airborne transition OK')

# Cross all seven boundaries and collect all eight fish without losing a heart.
setup()
jumps = [(16, 58), (14, 36), (14, 40, 80, 123), (16, 40),
         (18, 46, 86), (14, 36, 123), (16, 60), (22, 44, 76)]
views = Image.new('RGB', (640, 800))
for room in range(8):
    assert get('room') == room
    for x in range(160 if room != 7 else 136):
        tick(8 + int(x in jumps[room]) + 16*(x % 9 == 0))
        if x == 46:
            views.paste(colour(snap()), (320*(room % 2), 200*(room//2)))
            assert m[HUD+66] == get('msg4', room+1) and m[HUD+70] == get('msg4', 8)
    print(room, get('score'), get('hp'))
    assert get('score') == room+1 and get('hp') == 3
assert get('state') == 2 and camera() == 2240
views.save('Street.png')
views.resize((1280, 1600), 0).save('Spielbilder.png')
print('Eight fish, full health, goal and restart OK')


# Verify that loading and playing a complete level left every strip intact.
assert bytes(m[0x12000:0x12000+len(expected_rrb)]) == expected_rrb
for right in range(23):
    left = right+23
    assert ami_frames[right].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() == ami_frames[left].tobytes()
    if right in attacks:
        mirrored = ami_frames[attacks[right]].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        assert mirrored.tobytes() == ami_frames[attacks[left]].tobytes()


def pose():
    call('render')
    return rrb()


# Start at the wall. Neither waiting nor pushing into it may cycle the legs.
# Two ticks per pose. A swat lasts 11 ticks, including the first three
# steps after the turn. Changing direction must mirror the active swat.
setup()
no_rats()
for _ in range(18):
    tick(4)
    assert get('strideTick') == 0 and pose() == 23
for key, side in [(8, 0), (4, 1)]:
    for t in range(32):
        tick(key + 16*(t in (16, 24)))
        assert get('strideTick') == 1+t%16
        walk = side*23 + 1 + (t % 16)//2
        swat = t >= 16 or (side == 1 and t < 3)
        expected = attacks[walk] if swat else walk
        assert pose() == expected, (key, t, expected)
assert value16('worldX') == 0
tick(0)
assert get('strideTick') == 0 and pose() == 32
for _ in range(4):
    tick(0)
assert pose() == 23
tick(8)
assert pose() == 1
tick(0)
assert pose() == 0
print('Eight-step gait, wall, reversal, moving swats and stop OK')


# Check all 22 airborne ticks and both landing phases. The jump and landing
# timing is independent of the animation lookup and joystick direction.
for key, left, vertical in [(8, 0, 0), (4, 1, 0), (0, 0, 1), (0, 1, 1)]:
    # Leave space for a moving tick after 22 air and four landing ticks.
    setup(56 if key == 4 else 0)
    no_rats()
    m[s['face']] = left*5
    airborne = [12]*3 + [14]*6 + [16]*4 + [18]*4 + [20]*5
    sequence = [p+vertical for p in airborne] + [10, 10, 11, 11, 0 if vertical else 1]
    for t, p in enumerate(sequence):
        tick(key + (32 if t == 0 else 0))
        assert get('jumping') == int(t < 22), (key, t)
        if t < 26:
            assert get('strideTick') == 0
        actual = pose()
        assert actual == p+23*left, (key, t, actual, p+23*left)
setup()
tick(5)
assert pose() == 13+23
tick(8)
assert pose() == 12
tick(0)
assert pose() == 13
tick(16)
assert get('attack') and pose() == attacks[15]
print('Launch, rise, apex, descent, fall, air attack, landing and recovery OK')

# Step off the end of the first ledge. A low positive vertical speed here
# is the start of a fall, not the apex of a jump.
setup(122)
no_rats()
m[s['feet']] = 208
for key, p in [(8, 18), (0, 19), (0, 19), (0, 19), (0, 19), (8, 18), (8, 20), (0, 21)]:
    tick(key)
    assert not get('grounded') and not get('jumping') and pose() == p
tick(0)
assert get('grounded') and pose() == 10
print('Walk-off without a false jump pose OK')


# Pixel oracle. Paste the raw sprites and icons at their world positions on a
# crop of the original street. Pillow clips each sprite to the visible area.
icons = (Path(__file__).resolve().parents[1]/'src/street/tiles.bin').read_bytes()


def compare(cat=0):
    left, top = camera(), value16('cameraY')
    expected = backdrop(left, top)
    front = street.crop((left, top, left+320, top+200))
    expected.paste(front, (0, 0), front.point(alpha))

    def overlay(actor, x, y):
        expected.paste(actor, (x-left, y-top), actor.point(lambda i: 255 if i else 0))

    for room in range(8):
        if not get('got', room):
            for part in range(2):
                icon = Image.frombytes('L', (8, 8), icons[(31+part)*64:(32+part)*64])
                x = coord('fishX', room) + part*8
                expected.paste(icon, (x-left, coord('fishY', room)-top), icon.point(lambda i: 0 if i == 4 else 255))
        for i in (room*2+1, room*2):
            if rat_x(i) != 65535:
                rat = Image.frombytes('L', (24, 24), rats[int(get('dir', i) == 255)])
                overlay(rat, rat_x(i), rat_feet[i]-24)
    if not get('hurt') & 4:
        x = max(left & ~7, value16('worldX')-4)
        overlay(ami_frames[cat], x, value16('feet')-24)
    actual = snap()
    assert rrb() == (None if get('hurt') & 4 else cat)
    diff = ImageChops.difference(actual, expected).crop((0, 8, 320, 200)).getbbox()
    assert not diff, (left, top, get('room'), value16('worldX'), diff)
    return actual.crop((0, 0, 320, 8)).tobytes()


# Exercise every pose and vertical alignment at a GOTOX beyond x=255.
# The active raster rows must change without leaving stale glyphs behind.
setup(272, scroll=5)
no_rats()
seen = set()
for side in range(2):
    m[s['face']] = side*5
    for dy in range(8):
        m[s['feet']] = 184+dy
        for p in range(23):
            m[s['grounded']] = int(p < 12)
            m[s['strideTick']] = 2*p if 1 <= p <= 8 else 0
            m[s['landing']] = {10: 4, 11: 2}.get(p, 0)
            m[s['jumping']] = int(p >= 12)
            if p >= 12:
                set_word('prevX', value16('worldX') if p % 2 else value16('worldX')-2)
                m[s['vy']] = (-8, -2, 0, 3, 7, 12)[(p-12)//2] & 255
            base = p+side*23
            for which in ([base, attacks[base]] if base in attacks else [base]):
                m[s['attack']] = int(p == 9 or which != base)
                compare(which)
                seen.add((which, dy))
        m[s['hurt']] = 4
        compare()
        m[s['hurt']] = 0
assert len(seen) == 84*8
print(f'84 RRB poses, {len(strips)} strips, eight Y offsets, attack, high X and blink OK')


# All offsets, partial actors and fish at either edge, wrap of the low
# camera byte and the tile index, and the final clipped column.
for left in [0, 8, 255, 256, 511, 512, 2047, 2048, 2239, 2240] + [
        320*room + offset for room in range(7) for offset in (120, 128, 139, 151, 160, 174, 183)]:
    setup((left & ~1)+148, left)
    compare()
setup(1240, 1080)
hud = compare()
for left in range(1081, 1097):
    m[s['camera']:s['camera']+2] = left.to_bytes(2, 'little')
    previous = m.map_rows
    assert compare() == hud
    assert m.map_rows - previous == (24 if left % 8 == 0 else 0)

# Sweep through every fine X/Y combination with the rats partly below
# the screen, then cross all eight vertical tile boundaries. The static
# page must only reload when a tile coordinate changes.
setup(1240, 1080, 16)
m[s['feet']] = 168
hud = compare()
for top in range(16, 24):
    m[s['cameraY']] = top
    for left in range(1080, 1088):
        m[s['camera']:s['camera']+2] = left.to_bytes(2, 'little')
        previous = m.map_rows
        assert compare() == hud
        assert m.map_rows == previous
for top in range(23, -1, -1):
    m[s['cameraY']] = top
    previous = m.map_rows
    assert compare() == hud
    assert m.map_rows-previous == (25 if top % 8 == 7 and top != 23 else 0)
for top in range(1, 65):
    m[s['cameraY']] = top
    previous = m.map_rows
    assert compare() == hud
    assert m.map_rows-previous == (24 if top == 64 else 25 if top % 8 == 0 else 0)
for left in (0, 1, 2239, 2240):
    for top in (0, 1, 63, 64):
        setup(0 if left < 2 else 2510, left, top)
        m[s['feet']] = top+152
        compare()
print('All 64 fine offsets, camera corners, page reuse and fixed HUD OK')

for room in range(8):
    setup(room*320, room*320)
    no_rats()
    compare()
    m[s['got']+room] = 1
    m[s['feet']] = 239
    for offset in (0, 130, 196, 294):
        set_word('worldX', 320*room + offset)
        compare()
    m[s['feet']] = 240
    set_word('worldX', 320*room + STREET[room][1])
    tick(0)
    tick(0)
    assert get('hp') == 2 and get('hurt')
print('Eight fish overlays, removal and puddle damage OK')

setup(2418, 2240)
for i, pos in enumerate((2240+172, 2240+186), 14):
    m[s['rats']+i], m[s['ratHi']+i] = pos & 255, pos >> 8
compare()

# All eight roof ledges are reachable from one of the original awnings.
# Walk toward the fourth ledge, then jump vertically from it.
for room in range(8):
    roof = 4*room+3
    start = roof-1 if room in (1, 6) else roof-2
    right = platforms[roof][0] > platforms[start][0]
    x = platforms[start][1]-26 if right else platforms[start][0]+2
    setup(x, min(2240, max(0, x-148)))
    m[s['feet']] = platforms[start][2]
    for t in range(24):
        tick((8 if right else 4) + (32 if t == 0 else 0))
        if get('grounded'):
            break
    assert get('grounded') and value16('feet') == platforms[roof][2], room
    tick(0)
    facing = 0 if right else 23
    hud = compare((10 if get('landing') else 0) + facing)
    for t in range(12):
        tick(32 if not t else 0)
        if t in (0, 6, 11):
            assert compare({0: 13, 6: 15, 11: 17}[t]+facing) == hud
    assert value16('feet') == platforms[roof][2]-66 and value16('cameraY') == 0
print('All eight rooftop jumps and unclipped vertical apexes OK')


def route_keys(t):
    jump = t in (16, 58, 98, 124, 220, 258, 281)
    swat = t == 236 or ((160 <= t < 214 or t >= 307) and t % 9 == 2)
    return (8 if t < 190 else 4) + int(jump) + 16*int(swat)


def route_state():
    fields = ('state', 'room', 'vy', 'grounded', 'pan', 'landing', 'strideTick',
              'face', 'hp', 'hurt', 'score', 'attack', 'timer')
    return (camera(), value16('cameraY'), value16('worldX'), value16('feet'),
            *(get(f) for f in fields), *(rat_x(i) for i in range(16)))


def round_trip():
    """Climb the first roof, jump off, cross to section two and return."""
    setup()
    m[s['timer']] = 0
    trace = []
    directions = set()
    poses = {108: 16, 124: 12, 135: 16, 150: 22, 154: 22, 155: 10, 290: 39, 302: 43}
    for t in range(380):
        old_x, old_y = camera(), value16('cameraY')
        tick(route_keys(t))
        call('choosePose')
        trace.append((route_state(), cpu.a))
        x, y = camera(), value16('cameraY')
        directions.add(((x > old_x)-(x < old_x), (y > old_y)-(y < old_y)))
        if t in poses:
            compare(poses[t])
        if t == 112:
            assert get('grounded') and value16('feet') == 112
        if t == 135:
            assert y == 0 and value16('feet') == 46
        if t == 154:
            assert value16('feet') == 236 and get('vy') == 20
        if t == 155:  # 236 + 20 crosses the 8-bit limit.
            assert get('grounded') and value16('feet') == 240
        if t == 246:
            assert rat_x(1) == 65535 and get('hp') == 3, 'Balcony swat on the way back'
        if t == 189:
            assert get('room') == 1 and y == 64
    assert get('room') == value16('worldX') == camera() == 0 and value16('cameraY') == 64
    assert get('state') == get('score') == 1 and get('hp') == 3
    # The left stop now arrives before the last descent. Step off the
    # second roof to exercise diagonal down-left motion away from that stop.
    setup(540, 442, 16)
    set_word('feet', platforms[7][2])
    no_rats()
    for _ in range(38):
        old_x, old_y = camera(), value16('cameraY')
        tick(4)
        if camera() < old_x and value16('cameraY') > old_y:
            directions.add((-1, 1))
            call('choosePose')
            compare(cpu.a)
    assert len(directions - {(0, 0)}) == 8
    return trace


def pal_trip(trace, preview):
    """Run the same input route through the actual raster loop, including input and rendering."""
    setup()
    m[s['timer']] = 0
    cpu.pc = s['loop']
    frames = []
    for f in range(1, 476):
        ticks = (4*f+4)//5
        frame(255-route_keys(ticks-1), 255)
        assert get('phase') == f % 5 and route_state() == trace[ticks-1][0], f
        expected = trace[round(4*f/5)-1][1]
        assert rrb() == (None if get('hurt') & 4 else expected), f
        x, y, feet, dx = displayed()
        assert 32 <= feet-y <= 200
        assert value16('worldX')+dx == round(min(f, 475-f)*8/5), f
        # At the reversal the centre moves from 144 to 112. The
        # background must wait while Ami crosses this part of the band.
        if 238 <= f <= 257:
            assert x == 248, (f, x)
        if preview and f % 2:
            image = snap(render=False)
            image.putpalette(rgb)
            frames.append(image)
    if preview:
        frames[0].save('stage2h1.gif', save_all=True, append_images=frames[1:],
                       duration=[40]*(len(frames)-1)+[20], loop=0, optimize=True)
    assert get('timer') == 380 % 256 and get('phase') == 0
    print('475 PAL frames, 380 matching game ticks, 80 px/s, 50 Hz camera and RRB OK')


def balcony_trip(preview):
    """Seven PAL seconds in street three, starting at its western edge."""
    setup(640, 508)
    m[s['timer']] = 0
    cpu.pc = s['loop']
    frames = []
    for f in range(1, 351):
        t = (4*f+4)//5 - 1
        right = t < 136 or 190 <= t < 214 or t >= 238
        left = 160 <= t < 172
        jump = t in (81, 160, 238)
        swat = t in (28, 160)
        frame(255 - (8*right + 4*left + jump + 16*swat), 255)
        x, y = value16('worldX'), value16('feet')
        assert get('hp') == 3 and not get('hurt')
        if 110 <= t < 160:
            assert rat_x(4) == 65535 and rat_x(5) != 65535
            assert y == 240
        if 128 <= t < 160:
            assert x == 896 and get('grounded') and not get('strideTick')
        if t == 162:
            assert rat_x(5) == 65535 and y == 210 and get('attack')
        if 182 <= t < 190:
            assert (x, y) == (872, 200) and get('grounded')
        if 214 <= t < 238:
            assert (x, y) == (920, 216) and get('grounded')
        if preview and f % 2:
            image = snap(render=False)
            image.putpalette(rgb)
            frames.append(image)
    assert (x, y, get('room')) == (1004, 240, 3)
    assert bytes(m[0x8500:0x8fa0]) == files['L1COL']
    print('350 PAL frames, underpass, blocked stride, air swat, balcony and bin landing OK')
    if preview:
        frames[0].save('stage2h.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)


def test_taps():
    # A tap confined to the display-only fifth frame must survive key-up.
    # Check every phase, including held fire, an opposite direction and POTX.
    for phase in range(5):
        for key in (1, 32, 16, 4, 8):
            setup(60)
            no_rats()
            cpu.pc = s['loop']
            for _ in range(phase):
                frame(255, 255)
            frame(255-(key & 31), 0 if key == 32 else 255)
            if phase == 4:
                assert get('edge') == key and value16('worldX') == 60
                frame(255, 255)
            assert get('edge') == 0
            assert value16('feet') == (229 if key in (1, 32) else 240)
            assert get('attack') == (11 if key == 16 else 0)
            assert value16('worldX') == 60 + 2*(key == 8) - 2*(key == 4)
    setup(60)
    no_rats()
    cpu.pc = s['loop']
    for _ in range(4):
        frame(255, 255)
    frame(255-4, 255)
    frame(255-8, 255)
    assert value16('worldX') == 62
    for i in range(20):
        frame(239, 255)
        assert get('sound') == max(0, 6-i)
        assert m[0xd404] == (0x11 if i < 6 else 0x10)
    assert not get('attack')
    print('One-frame inputs in all phases, direction change, held fire and six-frame SID gate OK')


test_taps()
pal_trip(round_trip(), '--preview' in sys.argv)
balcony_trip('--preview-2h' in sys.argv)
assert m.high_copy
print('Eight scrolling directions, partial actors, overlap and long fall OK')


def sweep_cache():
    """Cross every column both ways and reverse around each wrap."""
    setup()
    call('preparePage')
    start_cols, start_tiles = m.column_count, m.tile_count
    positions = [0]
    for x in range(1, 281):
        positions.append(x)
        if x % 48 in (0, 3) or x in (4, 255, 256, 275):
            positions.extend((x-1, x))
    positions += positions[-2::-1]
    peak = 0
    for i, x in enumerate(positions):
        # Both axes change, including the fine offsets. At each step
        # only an offscreen column can be replaced, never a visible one.
        old = camera()//8
        before = m.column_count, m.tile_count
        m[s['camera']:s['camera']+2] = min(2240, x*8+i%8).to_bytes(2, 'little')
        m[s['cameraY']] = i % 65
        call('preparePage')
        col_delta = m.column_count - before[0]
        tile_delta = m.tile_count - before[1]
        assert col_delta <= 1 and tile_delta <= col_delta*32
        if col_delta:
            incoming = x+44 if x > old else x-3
            outgoing = incoming-48 if x > old else incoming+48
            assert not old <= outgoing < old+41 and not x <= incoming < x+41
        peak = max(peak, tile_delta)
    loads, transfers = m.column_count-start_cols, m.tile_count-start_tiles
    assert loads >= 2*(320-48) and 0 < transfers < loads*32
    print(f'Cache sweep: {loads} columns, {transfers} tile DMAs, '
          f'{loads*32-transfers} matching slots reused, peak {peak} transfers per step')


sweep_cache()

# Re-enter without reloading the PRG. This detects counters, self-modifying
# addresses and held inputs that survive a return through BASIC.
setup(92)
tick(8+16)
game_start()
print('Second game initialisation with reused RAM OK')


def preview_ami():
    import ami_preview
    idle = Image.new('L', (320, 200))
    assert rrb(idle) == 0
    reference = (root/'releases/stage2f/CATWALK65.D81').read_bytes()
    ami_preview.comparison(d81.read_file(reference, 'AMIRRB'), idle.crop((0, 152, 32, 176)), rgb)
    scenes = []
    # Isolate the movements in the first street. Keep the real platforms,
    # input, gravity, velocity, camera, pose selection and screen words.
    for title, start, height, keys, jump in (
        ('LAUF', 20, 240, 8, None),
        ('STANDSPRUNG', 12, 240, 0, 3),
        ('MIT ANLAUF', 119, 208, 8, 3),
        ('FALL', 98, 176, 8, None),
    ):
        setup(2*start, scroll=max(0, 2*start-148))
        no_rats()
        m[s['got']] = 1
        m[s['feet']] = height
        clip = []
        poses = []
        for t in range(32):
            tick(keys + int(t == jump))
            image = snap()
            poses.append(rrb())
            x = value16('worldX')+12-camera()-27
            y = 136-value16('cameraY')
            assert 0 <= x <= 265 and 8 <= y <= 89
            clip.append(image.crop((x, y, x+55, y+111)))
        if title == 'LAUF':
            assert poses == [i//2+1 for i in range(16)]*2
        else:
            assert get('grounded') and {10, 11}.issubset(poses)
        if title == 'FALL':
            assert 18 in poses and 16 not in poses
        scenes.append((title, clip))
    ami_preview.motion(scenes, rgb)


if '--preview-2f1' in sys.argv:
    preview_ami()
