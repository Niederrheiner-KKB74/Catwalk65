"""Run Stage 2d from build/ with py65 and an independent pixel reference.

The DMA model checks descriptor ranges and executes copies. The reference
crops a 2,560 x 264 image from the disk, without using the game's page or
actor buffers. Xemu and hardware tests cover the actual VIC-IV and timing.
"""
from pathlib import Path
from struct import unpack
import sys

from PIL import Image, ImageChops
from py65.devices.mpu6502 import MPU
from verify_loader import assets, boot, symbols

s = symbols()
files = assets()
tiles, world = files['L1GFX'], files['L1MAP']
atlas = range(0x1000, 0x1000 + len(tiles)//64)
dynamic = range(0x1b0, 0x200)
SCREEN, PAGE, STRIDE = 0x4000, 0x5500, 180
PAGE_BYTES = 29*STRIDE
HUD = SCREEN + 8
HUD_TAIL = HUD + STRIDE + 90
assert len(world) == 33*640 and len(atlas) > 256
map_words = unpack('<10560H', world)
assert all(i in atlas for i in map_words)


class Ram(list):
    map_rows = 0
    high_copy = False
    mask = None

    def word(self, p):
        return self[p] + (self[p+1] << 8)

    def __setitem__(self, k, v):
        super().__setitem__(k, v)
        if k != 0xd705:
            return
        j = self[0xd701]*256 + v
        if j in (s['clear'], s['hudColorJob']):
            assert self[j:j+7] == [128, 0, 129, 255, 10, 0, 3]
            assert self[j+12:j+17] == [0, 32, 8, 0, 0]
            count, colour = (PAGE_BYTES, 0) if j == s['clear'] else (1, 0x90)
            assert self.word(j+7) == count and self[j+9] == colour
            return
        if j == s['hudMaskJob']:
            assert self[j:j+7] == [128, 0, 129, 255, 10, 0, 0]
            assert self.word(j+7) == 2 and self.word(j+9) == s['hudMask']
            assert self[j+11:j+17] == [0, 14, 33, 8, 0, 0]
            attr, self.mask = self[s['hudMask']:s['hudMask']+2]
            assert attr == 0x98
            return
        assert j in (s['job'], s['mapJob'], s['pageJob'], s['tileJob']), hex(j)
        assert self[j:j+3] == [10, 0, 0] and self[j+11:j+13] == [0, 0]
        n = self.word(j+3)
        src = self.word(j+5) + (self[j+7] << 16)
        dst = self.word(j+8) + (self[j+10] << 16)
        if j == s['mapJob']:
            self.map_rows += 1
            row, col = divmod(src-0x50000, 640)
            top = self[s['cameraY']] // 8
            assert 1 <= row-top <= 25 and row < 33
            assert col == self.word(s['camera'])//8*2 and col+n <= 640
            assert n == (80 if col == 560 else 82)
            assert dst == PAGE + (row-top)*STRIDE + 6
        if j == s['pageJob']:
            assert (n, src, dst) == (PAGE_BYTES, PAGE, SCREEN)
        if j == s['tileJob']:
            assert n == 64 and src % 64 == dst % 64 == 0 and dst//64 in dynamic
            assert src//64 in atlas or src//64 in dynamic, hex(src)
            self.high_copy |= src//64 >= 0x1100
        if j == s['job']:
            assert n == 576 and dst == 0x3c00
        self[dst:dst+n] = self[src:src+n]


m = Ram(boot(files, s))
cpu = MPU(memory=m)


def run_until(pc):
    for _ in range(150000):
        cpu.step()
        if cpu.pc == pc:
            return
    raise RuntimeError(f'timeout at {cpu.pc:04x}')


def call(name):
    cpu.pc = s[name]
    cpu.stPushWord(0xffe)
    run_until(0xfff)


def get(name, i=0):
    return m[s[name]+i]


def camera():
    return m.word(s['camera'])


def tick(keys):
    before = get('cameraY')
    m[s['keys']] = keys
    call('tick')
    top = get('cameraY')
    assert 0 <= top <= 64 and abs(top-before) <= 6, (before, top)
    # Ami's whole pose must remain below the HUD and above the bottom edge.
    assert 32 <= get('feet')-top <= 200, (get('feet'), top)


def frame(joy, pot):
    m[0xdc00], m[0xd419], m[0xd012] = joy, pot, 248
    cpu.step()
    m[0xd012] = 249
    run_until(s['loop'])


def setup(room=0, rx=0, scroll=0, scrollY=64):
    call('reset')
    assert camera() == 0 and get('cameraY') == 64 and get('feet') == 240
    m[s['cameraY']] = scrollY
    m[s['keys']] = m[s['last']] = 0
    m[s['room']], m[s['rx']] = room, rx
    m[s['camera']:s['camera']+2] = scroll.to_bytes(2, 'little')


def no_rats():
    m[s['rats']:s['rats']+16] = [255]*16


pal = Path('gen/palette.bin').read_bytes()
rgb = bytes(x % 16*16 + x//16 for i in range(32) for x in pal[i::32])
glyphs = [Image.frombytes('L', (8, 8), tiles[i:i+64]) for i in range(0, len(tiles), 64)]
street = Image.new('L', (2560, 264))
for k, word in enumerate(map_words):
    street.paste(glyphs[word-0x1000], (8*(k % 320), 8*(k//320)))


def snap():
    call('render')
    left, top = camera(), get('cameraY')
    assert 0 <= left <= 2240 and 0 <= top <= 64
    fx, fy = left % 8, top % 8
    assert m[0xd04c] == 80-2*fx and m[0xd05c] == 80
    assert m[0xd04e] == 88-2*fy and m[0xd048] == 88 and m[0xd07b] == 25
    assert m.word(0xd058) == STRIDE and m[0xd05e] == 86
    assert m.word(0xd060) == SCREEN+6
    image = Image.new('L', (320, 200))
    count = 40 if left == 2240 else 41
    for row in range(1, 25 if top == 64 else 26):
        offset = row*STRIDE+6
        src = (row+top//8)*640 + 2*(left//8)
        assert bytes(m[PAGE+offset:PAGE+offset+2*count]) == world[src:src+2*count]
        for col in range(count):
            word = m.word(SCREEN+offset+col*2)
            if word in dynamic:
                glyph = Image.frombytes('L', (8, 8), bytes(m[word*64:word*64+64]))
            else:
                assert word in atlas, (row, col, hex(word))
                glyph = glyphs[word-0x1000]
            image.paste(glyph, (col*8-fx, row*8-fy))

    # The first HUD row starts fy lines above the border. Follow the
    # actual GOTOX offsets to fetch the missing lines from row 1.
    assert m.mask == (1 << fy)-1
    for row, start in enumerate((HUD, HUD_TAIL)):
        token = m.word(start-2)
        assert token == (0x1000 | fy << 13 | fx), (row, hex(token), fx, fy)
        yoff = token >> 13
        for col in range(40):
            word = m.word(start+2*col)
            assert word == m.word(HUD+2*col)+row and word in atlas
            addr = (word-0x1000)*64 - 8*yoff
            first = 0 if row else fy
            last = m.mask.bit_count() if row else 8
            if last > first:
                part = Image.frombytes('L', (8, last-first), tiles[addr+8*first:addr+8*last])
                image.paste(part, (8*col, row*8+first-fy))
    return image


def colour(image):
    result = image.copy()
    result.putpalette(rgb)
    return result.convert('RGB')


assert bytes(m[8197:8202]) == b'\x9e8448'
cpu.pc = s['game_start']
run_until(s['loop'])
assert get('state') == 0
frame(239, 255)
assert get('state') == 1
frame(255, 0)
assert get('feet') == 229
frame(255, 255)
setup()
tick(0)
colour(snap()).resize((960, 600), 0).save('Heimweg.png')
for i in range(1300):
    jump = get('rx') == [98, 62, 86, 74, 106, 66, 86, 78][get('room')]
    tick(8 + 16*(i % 9 == 0) + int(jump))
    if get('state') != 1:
        break
assert get('state') == 2 and get('hp') == 3, (i, get('state'), get('hp'))
tick(0)
tick(16)
assert get('room') == camera() == 0 and get('cameraY') == 64
for i in range(700):
    tick(8)
    if get('state') != 1:
        break
assert get('state') == 3
tick(0)
tick(16)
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
        tick(key)
        assert get('room')*160 + get('rx') == pos and get('cameraY') == 64
        distance = min(2240, max(0, 2*pos-148))-old
        step = 2 if abs(distance) > 4 else min(1, abs(distance))
        assert camera() == old + (step if key == 8 else -step)
        assert get('hurt') == 1 and get('got', 1) and get('score') == 1
        assert all(get('rats', i) == 255 for i in range(16))
    assert camera() == (2240 if key == 8 else 0)
setup(3, 157, 1126)
tick(8+32)
for _ in range(3):
    tick(8)
assert get('room') == 4 and get('rx') == 1 and get('feet') == 202
for _ in range(32):
    tick(0)
assert camera() == 4*320 + 2 - 148
print('Camera tracking, reverse, limits, persistent state and airborne transition OK')

# Cross all seven boundaries and collect all eight fish without losing a heart.
setup()
jumps = [(16, 58), (14, 36), (14, 40, 80), (16, 40),
         (18, 46, 86), (14, 36), (16, 60), (22, 44, 76)]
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


# Inspect every actual DMA pose across four jumps, including the landing.
def pose():
    call('render')
    ptr = m.word(s['src'])
    assert bytes(m[0x3c00:0x3e40]) == bytes(m[ptr:ptr+576])
    return ptr


def address(i):
    if i < 10:
        return 0x8000+i*576
    if i < 20:
        return 0xa800+(i-10)*576
    return s['tuck']+(i-20)*576


for i in [2, 10, 11, 12, 13, 14, 20]:
    a, b = address(i), address(i+1 if i == 20 else i+5)
    assert all(m[a+y*24+x] == m[b+y*24+23-x] for x in range(24) for y in range(24))
for key, left, vertical in [(8, 0, 0), (4, 1, 0), (0, 0, 1), (0, 1, 1)]:
    setup(rx=26 if key == 4 else 0)
    m[s['face']] = left*5
    for t in range(27):
        tick(key + (32 if t == 0 else 0))
        if t < 9:
            i = 10 + vertical + 5*left
        elif t < 14:
            i = 20 + left if vertical else 2 + 5*left
        elif t < 22:
            i = 12 + vertical + 5*left
        elif t < 26:
            i = 14 + 5*left
        else:
            i = 5*left
        if t < 26:
            assert pose() == address(i), (key, t, i)
        else:
            assert pose() in [address(i), address(i+1)]
setup()
tick(5)
assert pose() == address(16)
tick(8)
assert pose() == address(10)
tick(0)
assert pose() == address(11)
tick(16)
call('render')
assert m[0x3c00+10*24+21] == 8 and get('attack')
print('Jump, turn, wall, air attack, mirror and landing OK')

setup(rx=61)
m[s['feet']] = 208
tick(8)
assert not get('grounded')
for _ in range(4):
    tick(0)
assert pose() == address(13)
tick(8)
assert pose() == address(12)
print('Walk-off and fall OK')


# Pixel oracle. Paste the raw sprites and icons at their world positions on a
# crop of the original street. Pillow clips each sprite to the visible area.
icons = (Path(__file__).resolve().parents[1]/'src/street/tiles.bin').read_bytes()


def compare(cat=0):
    left, top = camera(), get('cameraY')
    expected = street.crop((left, top, left+320, top+200))

    def overlay(frame, x, y):
        p = address(frame)
        actor = Image.frombytes('L', (24, 24), bytes(m[p:p+576]))
        expected.paste(actor, (x-left, y-top), actor.point(lambda i: 255 if i else 0))

    for room in range(8):
        if not get('got', room):
            for part in range(2):
                icon = Image.frombytes('L', (8, 8), icons[(31+part)*64:(32+part)*64])
                x = room*320 + get('fishX', room)*2 + part*8
                expected.paste(icon, (x-left, get('fishY', room)-top), icon.point(lambda i: 0 if i == 4 else 255))
        for i in (room*2+1, room*2):
            if get('rats', i) != 255:
                overlay(9 if get('dir', i) == 255 else 4, room*320+get('rats', i)*2, 216)
    if not get('hurt') & 4:
        overlay(cat, get('room')*320+get('rx')*2, get('feet')-24)
    actual = snap()
    diff = ImageChops.difference(actual, expected).crop((0, 8, 320, 200)).getbbox()
    assert not diff, (left, top, get('room'), get('rx'), diff)
    return actual.crop((0, 0, 320, 8)).tobytes()


# All offsets, partial actors and fish at either edge, wrap of the low
# camera byte and the tile index, and the final clipped column.
for left in [0, 8, 255, 256, 511, 512, 2047, 2048, 2239, 2240] + [
        320*room + offset for room in range(7) for offset in (120, 128, 139, 151, 160, 174, 183)]:
    x = left//2 + 74
    setup(x//160, x % 160, left)
    compare()
setup(3, 140, 1080)
hud = compare()
for left in range(1081, 1097):
    m[s['camera']:s['camera']+2] = left.to_bytes(2, 'little')
    previous = m.map_rows
    assert compare() == hud
    assert m.map_rows - previous == (24 if left % 8 == 0 else 0)

# Sweep through every fine X/Y combination with the rats partly below
# the screen, then cross all eight vertical tile boundaries. The static
# page must only reload when a tile coordinate changes.
setup(3, 140, 1080, 16)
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
        setup(0 if left < 2 else 7, 0 if left < 2 else 135, left, top)
        m[s['feet']] = top+152
        compare()
print('All 64 fine offsets, camera corners, page reuse and fixed HUD OK')

for room in range(8):
    setup(room, 0, room*320)
    no_rats()
    compare()
    m[s['got']+room] = 1
    m[s['feet']] = 239
    for rx in (0, 65, 98, 147):
        m[s['rx']] = rx
        compare()
    m[s['feet']] = 240
    m[s['rx']] = get('water', room)+6
    tick(0)
    tick(0)
    assert get('hp') == 2 and get('hurt')
print('Eight fish overlays, removal and puddle damage OK')

setup(7, 89, 2240)
m[s['rats']+14:s['rats']+16] = [86, 93]
compare()

# All eight roof ledges are reachable from one of the original awnings.
# Walk toward the fourth ledge, then jump vertically from it.
for room in range(8):
    roof = 4*room+3
    start = roof-1 if room in (1, 6) else roof-2
    right = get('lefts', roof) > get('lefts', start)
    rx = get('rights', start)-13 if right else get('lefts', start)+1
    setup(room, rx, min(2240, max(0, room*320+2*rx-148)))
    m[s['feet']] = get('tops', start)
    for t in range(24):
        tick((8 if right else 4) + (32 if t == 0 else 0))
        if get('grounded'):
            break
    assert get('grounded') and get('feet') == get('tops', roof), room
    tick(0)
    hud = compare(14 + get('face') if get('landing') else get('face'))
    for t in range(12):
        tick(32 if not t else 0)
        if t in (0, 6, 11):
            assert compare((11+get('face')) if t < 9 else (20+int(not right))) == hud
    assert get('feet') == get('tops', roof)-66 and get('cameraY') == 0
print('All eight rooftop jumps and unclipped vertical apexes OK')


def round_trip(preview=False):
    """Climb the first roof, jump off, cross to section two and return."""
    setup()
    m[s['timer']] = 0
    frames = []
    directions = set()
    poses = {108: 2, 124: 10, 135: 2, 150: 12, 154: 12, 155: 14, 290: 7, 302: 17}
    for t in range(380):
        jump = t in (16, 58, 98, 124, 220, 258, 281)
        swat = (160 <= t < 214 or t >= 307) and t % 9 == 2
        old_x, old_y = camera(), get('cameraY')
        tick((8 if t < 190 else 4) + int(jump) + 16*int(swat))
        x, y = camera(), get('cameraY')
        directions.add(((x > old_x)-(x < old_x), (y > old_y)-(y < old_y)))
        if t in poses:
            compare(poses[t])
        if t == 112:
            assert get('grounded') and get('feet') == 112
        if t == 135:
            assert y == 0 and get('feet') == 46
        if t == 154:
            assert get('feet') == 236 and get('vy') == 20
        if t == 155:  # 236 + 20 crosses the 8-bit limit.
            assert get('grounded') and get('feet') == 240
        if t == 189:
            assert get('room') == 1 and y == 64
        if preview and t % 2:
            frame = snap()
            frame.putpalette(rgb)
            frames.append(frame)
    assert len(directions - {(0, 0)}) == 8
    assert get('room') == get('rx') == camera() == 0 and get('cameraY') == 64
    assert get('state') == get('score') == 1 and get('hp') == 3
    if preview:
        frames[0].save('stage2d.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
        print('Preview written, frames:', len(frames))


round_trip('--preview' in sys.argv)
assert m.high_copy
assert bytes(m[0x40000:0x40000+len(tiles)]) == tiles
assert bytes(m[0x50000:0x50000+len(world)]) == world
print('Eight scrolling directions, partial actors, overlap and long fall OK')
