"""Run Stage 8g from build/ with py65 and an independent pixel reference.

The DMA model checks descriptor ranges and executes copies. The reference
crops the 4096 x 768 raw artwork, without using the game's page or
actor buffers. Xemu and hardware tests cover the actual VIC-IV and timing.
"""
from pathlib import Path
from struct import pack, unpack, unpack_from
import sys

from PIL import Image, ImageChops
from verify_cw6 import MPU
import d81
from lzpack import unpack as decode_wz
from verify_loader import PROJECTION, TERRAIN as COLLISION, assets, boot, expand_collision, symbols
from verify_storage import AudioDMA
from verify_pace import awning_keys, view, ride_pose, ride_tile, cradle_pairs
from verify_pickups import LEVEL1, LEVEL2
import verify_perf

s = symbols()
# The street retains CWLV id 1. Story ids drive the HUD.
STREET_WORLD = 3
files = assets(1)
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'assets/source'))
from street_layout import STREET, SECTION, WIDTH, HEIGHT, GROUND

PLAY_WIDTH = WIDTH
assert PLAY_WIDTH == 4096

RIGHT, BOTTOM = PLAY_WIDTH-320, HEIGHT-200
BASKET = PLAY_WIDTH//2+12
FISH, BISCUITS, COILS = range(20), range(20, 30), range(30, 46)
ITEMS = (*FISH, *BISCUITS, *COILS)
FOE_POSES = 71
previous = (root/'releases/stage2h1/CATWALK65.D81').read_bytes()
stable = (root/'releases/stage3b/CATWALK65.D81').read_bytes()
assert files['AMIWALL'][:48*1024+64] == decode_wz(d81.read_file(stable, 'AMIWALL'))
assert files['ACTORS'][256:] == decode_wz(d81.read_file(stable, 'ACTORS'))
terrain = expand_collision(files['L1COL'])
assert len(terrain) == 256*48
# Tile numbers can change when a basket moves. Compare decoded pixels below.
approved = (root/'releases/stage3i/CATWALK65.D81').read_bytes()
streets = ('L1GFX', 'L1GFX2', 'L1GFX3', 'L1MAP', 'L1LOW')
for name in ('L1BACK', 'AMIRRB', 'AMIWALL', 'AMISNEAK'):
    original = decode_wz(d81.read_file(approved, name))
    if name == 'AMIWALL':
        assert files[name][:48*1024+64] == original
    elif name == 'AMISNEAK':
        assert files[name][:44*1024+64] == original
    else:
        assert files[name] == original, name
assert files['ACTORS'][768:] == d81.read_file(previous, 'ACTORS')
for name in ('AMIRRB', 'L1BACK'):
    assert files[name] == d81.read_file(previous, name), name
prior_actors = decode_wz(d81.read_file(approved, 'ACTORS'))
for start, stop in ((160, 170), (256, len(prior_actors))):
    assert files['ACTORS'][start:stop] == prior_actors[start:stop]
prior_tiles = decode_wz(d81.read_file(approved, 'L1GFX'))
assert files['FOES'][:31*512] == decode_wz(d81.read_file(approved, 'FOES'))
assert FOE_POSES*512 < len(files['FOES']) < 65536
# Stage 3e has the original unmasked shapes.
baseline = (root/'releases/stage3e/CATWALK65.D81').read_bytes()
old_loot = decode_wz(d81.read_file(baseline, 'LOOT'))
rats = [files['ACTORS'][768:1344], files['ACTORS'][1344:]]
raw = Path('gen/ami_frames.bin').read_bytes()
assert len(raw) == 189*32*24 and set(raw) <= {0, *range(32, 48)}
ami_frames = [Image.frombytes('L', (32, 24), raw[i:i+768]) for i in range(0, len(raw), 768)]

# Derive the FCM words from unencoded art, independently of the generated
# lookup tables. A repeated strip must reuse its first physical slot.
strips = {}
pose_words = []
for frame_image in ami_frames[:84]:
    words = []
    for x in range(0, 32, 8):
        art = frame_image.crop((x, 0, x+8, 24)).tobytes()
        slot = strips.setdefault(art, len(strips))
        words.append(0x481 + 4*slot)
    pose_words.append(tuple(words))
pose_ids = {words: i for i, words in enumerate(pose_words)}
assert len(pose_ids) == 84, 'Two poses have identical artwork'
expected_rrb = b''.join(bytes(64)+art for art in strips) + bytes(64)
assert 0x12000+len(expected_rrb) <= 0x1f800
assert files['AMIRRB'] == expected_rrb, 'Wrong RRB strip order, padding or glyph data'
# All streamed poses share one display slot. Reconstruct both banks from
# the unencoded images and identify each frame by all 1,088 bytes.
WALL_BUFFER = 0x59c00
wall_words = (0x1671, 0x1675, 0x1679, 0x167d)
wall_data = b''.join(bytes(64)+im.crop((x, 0, x+8, 24)).tobytes()
                     for im in ami_frames[84:] for x in range(0, 32, 8)) + bytes(64)
wall = files['AMIWALL']
assert wall_data == wall[:48*1024]+files['AMISNEAK'][:44*1024]+wall[48*1024:61*1024+64]
for i, im in enumerate(ami_frames[176:182]):
    assert im.getbbox()[3] == 24
    assert im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() == ami_frames[182+i].tobytes()
for first in (132, 150):
    for i in range(9):
        im = ami_frames[first+i]
        assert im.getbbox()[1] >= 8 and im.getbbox()[3] == 24
        assert im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() == ami_frames[first+i+9].tobytes()
wall_ids = {wall_data[i*1024:i*1024+1088]: 84+i for i in range(105)}
assert len(wall_ids) == 105
card_ids = {b''.join(expected_rrb[(w-0x481)*64:(w-0x481)*64+256] for w in words)
            + bytes(64): i for words, i in pose_ids.items()}
assert len(card_ids) == 84
pose_words.extend([wall_words]*105)
# The wicker front remains visible under the sleeping cat.
assert all(im.getbbox()[3] == 21 for im in ami_frames[168:176])
for first in (84, 100):
    for i in range(8):
        im = ami_frames[first+i]
        assert im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() == ami_frames[first+i+8].tobytes()
        if first == 84 and i < 5:
            # The rightmost ink is a one-pixel outline over the wall.
            assert im.getbbox()[2] == 29
            assert sum(im.getpixel((27, y)) in (41, 42) for y in range(24)) >= 3
attacks = {}
for side in range(2):
    attacks.update({side*23+i: 46+side*11+i-12 for i in range(12, 23)})
    attacks.update({side*23+i: 68+side*8+i-1 for i in range(1, 9)})
CACHE_COLS = 41
ROW_BYTES = CACHE_COLS*4
cache = range(0x1000, 0x1520)
font = range(0x1600, 0x1640)
pickups = range(0x1568, 0x1600)
# Independent 40-cell reference. The second bank holds the two
# lowercase letters of Lvl., the timer separator and two life icons.
hud_words = {c: 0x1600+(2*i or 1) for i, c in enumerate(' AMIHEWGFURZST*.4!NOL')}
hud_words.update({str(i): 0x1600+code for i, code in enumerate(prior_actors[160:170])})
hud_words.update(a=0x17fc, x=0x17fe, v=0x17f6, l=0x17f8, h=0x163c, m=0x163e)
hud_words[':'] = 0x17fa
guide_words = list(range(0x1692,0x16a0)) + list(range(0x7d9,0x7df))
ACTOR_WORK, ACTOR_TILES = 0xb700, 0x59000
dynamic = set(guide_words) | set(range(0x1640, 0x1670)) | set(range(0x1520, 0x1568))
SCREEN, PAGE, STRIDE = 0x8500, 0x9f00, 192
PAGE_BYTES = 29*STRIDE
HUD = SCREEN + 2
HUD_TAIL = HUD + STRIDE
AMI = SCREEN + 89*2
FG = 45*2
projection = [pack(f'<{2*CACHE_COLS}H', *(0x1000 + (x % CACHE_COLS)*32 + y for x in range(2*CACHE_COLS)))
              for y in range(32)]


def street_reference(data, folder):
    """Reconstruct all 96 rows from the four live banks and both map bands."""
    words = unpack('<49152H', data['L1MAP'] + data['L1LOW'])
    banks = [data[name] for name in (*streets[:3], 'LOCAL')]
    atlas = {0x1000+i*1024+j//64: bank[j:j+64]
             for i, bank in enumerate(banks) for j in range(0, len(bank), 64)}
    assert set(words) <= atlas.keys()
    raw = Image.frombytes('L', (WIDTH, HEIGHT), (folder/'street.bin').read_bytes())
    decoded = Image.new('L', raw.size)
    glyphs = {n: Image.frombytes('L', (8, 8), b) for n, b in atlas.items()}
    for k, word in enumerate(words):
        decoded.paste(glyphs[word], (8*(k % 512), 8*(k//512)))
    assert ImageChops.difference(raw, decoded).getbbox() is None
    return banks[0], words, atlas, raw


tiles, map_words, pixels, street = street_reference(files, Path('gen'))


class Ram(list):
    def __init__(self, startup, cold=True):
        super().__init__(startup)
        self.attic = startup.attic
        self.audio = AudioDMA(s, self.attic)
        self.map_rows = 0
        self.high_copy = False
        self.colour = bytearray([0xff])*PAGE_BYTES
        self.indexed = []
        self.loaded = []
        self.pinned = []
        self.motion = []
        self.projected = []
        self.last_rect = None
        self.tile_count = 0
        self.wall_loads = []
        self.title_loads = []
        self.title_rows = 0
        # The cache must initialise even if chip RAM contains stale data.
        if cold:
            self[0x40000:0x5a800] = [0x5a]*0x1a800

    def world_dma(self, j):
        # The 4e loader leaves the original street in chip RAM. The first
        # two transfers preserve it for subsequent visits through the title.
        world = self[s['worldId']]
        ride = self[s['rideId']]
        f = ride_pose(self[s['swingClock']], self[s['phase']], ride == 4)
        track = (0,1,2,3,0,2,3,4)[ride] if ride < 8 else 0
        bank = 0x8130000+track*65536
        pose = 0x80f0000+f*4096 if ride==4 else bank+f*128
        base = 0x825c000 + world*65536
        jobs = {
            s['streetTerrain']: (COLLISION.start, 0x828c300, 0x600),
            s['streetActors']: (0x9ac0, 0x828c900, 320),
            s['trailTerrain']: (base+0x300, COLLISION.start, 0x600),
            s['trailActors']: (base+0x900, 0x9ac0, 320),
            s['trailColors']: (base+0xa40, 0x9c00, 260),
            s['trailTiles']: (0x80d9000 + (world-1)*4096, 0x57500, 44*64),
            s['tablesJob']: (0x80cf200, 0x8000, 0x500),
            s['lifeJob']: (0x8340000+world*65536, 0x8000, 632),
            s['titleJob']: (0x836d000, 0x7900, 0x300),
            s['timesJob']: (0x836db00, 0x7300, 0x400),
            s['progressJob']: (0x836b700, 0x7900, 0x300),
            s['goalIOJob']: (0x836b200, 0x7300, 0x400),
            s['bookIOJob']: (0x836b200, 0x7300, 0x400),
            s['bookJob']: (0x836ba00, 0xb700, 0x700),
            s['bookArtA']: (0x835c600, 0x40000, 0x3800),
            s['bookArtB']: (0x837ca00, 0x43800, 0x3400),
            s['bookArtC']: (0x838c600, 0x46c00, len(files['POLLEN'])-0xc600),
            s['albumJob']: (0x8390000, 0xb700, 1792),
            s['albumTiles']: (0x8392500, 0x40000, len(files['ALBUM'])-0x2500),
            s['flightJob']: (0x80cf000, 0x9c00, 500),
            s['webJob']: (0x80e6000+(world-1)*1024, 0x56200, 512),
            s['webEnd']: (0x80e6200+(world-1)*1024, 0x56c00, 512),
            s['homeTiles']: (0x80b2000, 0x40000, 895*64),
            s['titleArtA']: (0x815c000, 0x4dfc0, 129*64),
            s['titleArtB']: (0x817c000, 0x50000, 240*64),
            s['cardArtA']: (0x82b8400, 0x12000, 0x7bc0),
            s['cardArtB']: (0x82d8400, 0x19bc0, len(files['ROSE'])-0x8400),
            s['cardUndo']: (0x8302000, 0x12000, 0x7bc0+len(files['ROSE'])-0x8400),
            s['cardPaws']: (0x814e000+self[s['cardStep']]*256, 0x12000, 256),
            s['seatJob']: (0x80cf680 if ride == 4 else bank+0xfc00,0x8480,128),
            s['swingList']: (pose,0x9e00,128),
            s['swingArt']: (pose+128,0x54800,61*64),
        }
        if j == s['modeJob']:
            mode = self[s['gameMode']]
            assert self[s['homeMode']] == 1 and not self[s['titleHelp']] and mode in (1, 2)
            jobs[j] = (0x816c000+7*1920+(mode-1)*80, PAGE+21*STRIDE+FG, 80)
        elif j in (s['titleArtA'], s['titleArtB']):
            assert self[s['homeMode']] == 1
            self.title_loads.append(j)
        elif j == s['warningJob']:
            site = self[s['trailWarning']]
            assert world in (2, 4) and 3 <= site <= 5
            phase = self[s['fruitState']+site] - 226
            assert 0 <= phase < 30
            shake = (0,1,2,3,2,1,0,-1,-2,-3,-2,-1)[phase%12]
            angle = 1 if shake < 0 else 2 if shake else 0
            source = 0x80db600 if world == 4 else 0x80db000+angle*512
            jobs[j] = (source, 0x7900, 512)
        elif j == s['cardStrip']:
            col = self[j+13]-0x9c
            assert 0 <= col < 4 and cpu.x < 84
            jobs[j] = (0x8302000+(pose_words[cpu.x][col]-0x481)*64, WALL_BUFFER+col*256, 320)
        elif j == s['cardRow']:
            top, card = self[s['cardTop']], self[s['cardShown']]
            assert top in (2, 16) and top <= cpu.x < top+8 and 1 <= card <= 9
            jobs[j] = (0x814c000+(card-1)*640+(cpu.x-top)*80, SCREEN+cpu.x*STRIDE+FG, 80)
        elif j == s['projectJob']:
            row = self[s['ringRow']]
            assert row < 32 and bytes(self[0x7c00:0x7c00+ROW_BYTES]) == projection[row], row
            jobs[j] = (0x7c00, PROJECTION+row*ROW_BYTES, ROW_BYTES)
            self.projected.append(row)
        elif j == s['mapJob']:
            self.map_rows += 1
            top = self.word(s['viewY']) // 8
            left = self.word(s['viewX']) // 8
            screen_row, offset = divmod(self.word(j+12)-PAGE, STRIDE)
            assert 1 <= screen_row <= 25 and offset == FG and top+screen_row < 96
            row = (top+screen_row) % 32
            col = left % CACHE_COLS * 2
            n = 80 if left == RIGHT//8 else 82
            assert col+n <= ROW_BYTES
            jobs[j] = (PROJECTION+row*ROW_BYTES+col, PAGE+screen_row*STRIDE+FG, n)
        elif j == s['swingArt'] and ride != 4:
            data = files[('POND','REEDS','RAIL','CRADLE','FERRY')[track]]
            index = cpu.x
            assert index < 20
            dst = (0x55f00 if track == 3 else 0x54800) + 64*index
            jobs[j] = (bank+ride_tile(data,f,index),dst,64)
        src, dst, size = jobs[j]
        b = self[j:j+17]
        assert b[:7] == [10,128,src>>20,129,dst>>20,0,0] and b[15:] == [0,0]
        assert (self.word(j+9), b[11]) == (src & 65535, src >> 16 & 15)
        assert (self.word(j+12), b[14]) == (dst & 65535, dst >> 16 & 15)
        assert self.word(j+7) == size
        if dst >= 0x8000000:
            self.attic.update(enumerate(self[src:src+size], dst))
        else:
            self[dst:dst+size] = [self.attic[src+k] for k in range(size)]
            if j == s['mapJob']:
                assert bytes(self[dst:dst+size]) == projection[row][col:col+size]
            elif j not in (s['swingList'],s['swingArt'],s['seatJob'],s['warningJob'],s['cardArtA'],
                           s['cardArtB'],s['cardUndo'],s['cardPaws'],s['cardStrip'],s['cardRow']):
                self.last_rect = None

    def attic_dma(self, j):
        b = self[j:j+17]
        mb = 0x82 if j == s['indexJob'] else 0x83 if j in (s['cellarTiles'], s['cellarRows'], s['wallJob'], s['guideJob'], s['alleyJob'], s['listJob'], s['stampJob'], s['potJob'], s['foeJob'], s['lootJob'], s['iconJob'], s['motionJob']) else 0x80
        if j == s['cellarRows'] and 0 < self[s['homeMode']] < 4:
            mb = 0x81
        hedge = (j == s['foeJob'] and self[s['worldId']] in (1, 4)
                 and self[s['foeFrame']+self[s['index']]] >= 50)
        if hedge:
            mb = 0x80
        assert b[:7] == [10, 128, mb, 129, 0, 0, 0] and b[15:] == [0, 0]
        n = self.word(j+7)
        src = (mb << 20) + self.word(j+9) + (b[11] << 16)
        dst = self.word(j+12) + (b[14] << 16)
        if j == s['indexJob']:
            bank, offset = divmod(src-0x8200000,65536)
            row, col = divmod(offset, 1024)
            assert bank in (0, 1) and row < 48
            row += bank*48
            assert n in (2, 80, 82) and dst == 0x7c00
            assert 1 <= row <= 95 and col % 2 == 0 and col+n <= 1024
            self.indexed.extend((x, row) for x in range(col//2, (col+n)//2))
        elif j in (s['listJob'], s['stampJob']):
            pose, off = divmod(src-0x8330000, 512)
            padding = j == s['stampJob'] and 31 <= pose < 66 and off in (384, 448)
            if self[s['sceneSite']] >= 58:
                world = self[s['worldId']]
                data = files[('MOTES','BREEZE','LIGHTS','POLLEN')[world-1]]
                address = src-(0x8340000+world*65536)
                assert 0x300 <= address <= len(data)-64
                assert (j == s['listJob']) == (0x8e00 <= address < 0xce00)
            else:
                assert padding or 0x8338e00 <= src <= 0x8330000+len(files['FOES'])-64
            assert src % 64 == 0
            assert n == 64 and dst == (0x9e00 if j == s['listJob'] else 0x9e40)
        elif j == s['alleyJob']:
            hello = self[s['helloTicks']]
            if 20 <= hello < 80:
                expected = 0x832fd28+(hello-20)*5
            elif src >= 0x832fd28:
                assert 768 <= self.word(s['worldX']) < 1536
                age = self[s['ventTicks']]
                assert age <= 32
                frame = age+15 if age else (self[s['timer']] >> 2) & 15
                expected = 0x832fe54+frame*5
            else:
                site = self.word(s['worldX'])//2048
                tick = self[s['alleyTime']+site]
                assert tick < (128 if site else 96)
                expected = 0x832f8c4+(tick+(96 if site else 0))*5
            assert (src, dst, n) == (expected, s['guidePose'], 5)
        elif j == s['guideJob']:
            pose = self[s['guidePose']]
            assert 0 <= pose < 24
            expected = 0x832b040+pose*884 if pose < 21 else 0x831f440+(pose-21)*884
            assert (src, dst, n) == (expected, 0x7900, 884)
        elif j == s['potJob']:
            pose, off = divmod(src-0x8330000, 512)
            assert 66 <= pose < FOE_POSES and not off and n == 512 and dst == 0x9c00
        elif j == s['foeJob']:
            if hedge:
                pose, off = divmod(src-0x80b0000, 512)
                assert 0 <= pose < 16
                pose += 50
            else:
                pose, off = divmod(src-0x8330000, 512)
            assert 0 <= pose < FOE_POSES and off == 0 and n == 384 and dst == 0xbc00
            if 47 <= pose < 50:
                assert pose == self[s['actionPose']]
            else:
                assert pose == self[s['foeFrame']+self[s['index']]]
        elif j == s['wallJob']:
            pose = self[s['wallCache']]
            assert 84 <= pose < 189
            if pose < 132:
                assert src == 0x8310000+(pose-84)*1024
            elif pose >= 176:
                assert src == 0x831c000+(pose-176)*1024
            else:
                assert src == 0x8320000+(pose-132)*1024
            assert dst == WALL_BUFFER and n == 1088
            self.wall_loads.append(pose)
        elif j == s['fetchJob']:
            assert n == 64 and 0x40000 <= dst < 0x54800 and src % 64 == dst % 64 == 0
            logical = 0x1000 + (src-0x8000000)//64
            assert logical in pixels
            self.loaded.append(((dst-0x40000)//64, logical))
        elif j in (s['lootJob'], s['iconJob']):
            hud = j == s['iconJob']
            assert n == (768 if hud else 152*64) and src == 0x8340000+152*64*hud
            assert dst == (0x5fd00 if hud else 0x55a00)
            self.pinned.append(j)
        elif j == s['motionJob']:
            slot = self[s['index']]
            assert 0 <= slot < 46
            phase = self[s['timer']]//8 % 4
            offset = 128*slot if slot < 20 else 256*(slot-10)
            assert self[s['lootPhase']+slot] == phase
            assert n == (128 if slot < 20 else 256)
            assert src == 0x8340000+LOOT_FRAMES[phase]+offset and dst == 0x55a00+offset
            self.motion.append((slot, phase))
        elif j == s['cellarTiles']:
            assert (src, dst, n) == (0x8340000+164*64, 0x40000, 288*64)
            self.last_rect = None
        elif j == s['cellarRows']:
            row, off = divmod(dst-PAGE, STRIDE)
            assert 1 <= row <= 24 and off == FG and n == 80
            if self[s['homeMode']] == 1:
                page = self[s['titleHelp']] or self[s['titleChoice']]
                assert page < 7 and src == 0x816c000+page*1920+(row-1)*80
                self.title_rows += 1
            elif self[s['homeMode']] == 5:
                page = self[s['bookPage']]
                assert page in (0, 1, 2)
                base = 0x836d300 if page == 2 else 0x836c100+page*1920
                assert src == base+(row-1)*80
            elif self[s['homeMode']] == 4:
                assert src == 0x8390700+(self[s['worldId']]-1)*1920+(row-1)*80
            elif self[s['homeMode']]:
                light = self[s['homeLight']]
                assert light < 8 and src == 0x813c000+light*1920+(row-1)*80
            else:
                assert src == 0x8340000+(164+288)*64+(row-1)*80
        elif j == s['fontJob']:
            assert (src, dst, n) == (0x8000000, 0x58000, 64*64)
            self.pinned.append(j)
        else:
            raise AssertionError(f'Unexpected DMA at {j:04x}')
        self[dst:dst+n] = [self.attic[src+i] for i in range(n)]

    def word(self, p):
        return self[p] + (self[p+1] << 8)

    def key(self, char):
        """Queue a single key. The program acknowledges it by writing $D610."""
        assert not self[0xd610]
        super().__setitem__(0xd610, ord(char))

    def __setitem__(self, k, v):
        if k == 0xd610:
            v = 0
        super().__setitem__(k, v)
        if k != 0xd705:
            return
        j = self[0xd701]*256 + v
        assert self[0xd702] == self[0xd704] == 0
        if self.audio.transfer(self, j):
            return
        if j in (s['streetTerrain'], s['streetActors'], s['trailTerrain'],
                  s['trailActors'], s['trailColors'], s['trailTiles'], s['homeTiles'],
                  s['titleJob'], s['titleArtA'], s['titleArtB'], s['modeJob'], s['timesJob'],
                  s['cardArtA'], s['cardArtB'], s['cardUndo'], s['cardPaws'], s['cardStrip'], s['cardRow'],
                  s['tablesJob'], s['lifeJob'], s['progressJob'], s['goalIOJob'], s['bookJob'],
                  s['bookIOJob'], s['bookArtA'], s['bookArtB'], s['bookArtC'], s['albumJob'], s['albumTiles'], s['flightJob'], s['webJob'], s['seatJob'], s['webEnd'],
                  s['swingList'], s['swingArt'], s['warningJob'], s['projectJob'], s['mapJob']):
            self.world_dma(j)
            return
        if j in (s['indexJob'], s['fetchJob'], s['fontJob'], s['lootJob'], s['iconJob'], s['motionJob'], s['cellarTiles'], s['cellarRows'], s['wallJob'], s['guideJob'], s['alleyJob'], s['listJob'], s['stampJob'], s['potJob'], s['foeJob']):
            self.attic_dma(j)
            return
        if j == s['maskJob']:
            assert self[j:j+7] == [128, 0, 129, 255, 10, 0, 0]
            assert self.word(j+7) == 2 and self.word(j+9) == s['maskData']
            assert self[j+11] == 0 and self[j+14:j+17] == [8, 0, 0]
            dst = self.word(j+12)-0x2000
            assert dst == STRIDE+FG-2
            self.colour[dst:dst+2] = bytes(self[s['maskData']:s['maskData']+2])
            return
        if j in (s['clear'], s['hudColorJob'], s['amiColorJob']):
            assert self[j:j+7] == [128, 0, 129, 255, 10, 0, 3]
            assert self[j+14:j+17] == [8, 0, 0]
            dst = self.word(j+12) - 0x2000
            if j == s['amiColorJob']:
                row, offset = divmod(dst, STRIDE)
                assert 1 <= row <= 25 and offset in (0, 44*2, 86*2, 89*2, 94*2)
            else:
                assert dst == 0
            count, colour = (PAGE_BYTES, 0) if j == s['clear'] else (1, 0x90)
            assert self.word(j+7) == count and self[j+9] == colour
            self.colour[dst:dst+count] = bytes([colour])*count
            return
        assert j in (s['pageJob'], s['tileJob'], s['actorJob'], s['backJob'], s['underJob'], s['sceneJob'], s['guideHead'], s['guideTail']), hex(j)
        assert self[j:j+3] == [10, 0, 0] and self[j+11:j+13] == [0, 0]
        n = self.word(j+3)
        src = self.word(j+5) + (self[j+7] << 16)
        dst = self.word(j+8) + (self[j+10] << 16)
        if j == s['backJob']:
            row, slot = divmod(dst-PAGE, STRIDE)
            assert slot == 2 and n == 82 and 2 <= row <= 25
            page, col = divmod(src-0x5a800, 256)
            if row < 7:
                assert (page, col) == (row-2, 0)
            else:
                y = self.word(s['viewY'])
                assert page == max(7, min(28, row+(y//2-252-y%8+7)//8))-2
                assert col == 2*((self.word(s['viewX'])//16) % 64)
            assert src+n <= 0x5c300
        if j == s['pageJob']:
            assert (n, src, dst) == (PAGE_BYTES, PAGE, SCREEN)
        if j == s['guideHead']:
            assert (src, dst, n) == (ACTOR_WORK, 0x5a480, 14*64)
        if j == s['guideTail']:
            assert (src, dst, n) == (ACTOR_WORK+14*64, 0x1f640, 6*64)
        if j == s['actorJob']:
            slot = self[s['drawnFoes']]-1 if self[s['trailBank']] else self[s['index']] % 4
            assert 0 <= slot < 4 and (src, dst, n) == (ACTOR_WORK, ACTOR_TILES+768*slot, 768)
            # The next actor or Toffi can reuse the work area immediately.
            # Check every painted pixel before committing the twelve glyphs.
            dx = (self[s['xx']] & 3)*2
            actor = self[s['index']]
            origin = coord('ratY', actor)-24-self.word(s['coarseY'])
            dy = origin if origin < 0 else origin % 8
            for i, ink in enumerate(self[0xbc00:0xbd80]):
                if ink and dy+i//24 >= 0:
                    u, v = dx+i%24, dy+i//24
                    assert self[src+64*(v//8*4+u//8)+8*(v%8)+u%8] == ink
        if j == s['underJob']:
            assert n == 64 and dst == 0x9e80 and 0x40000 <= src < 0x55a00 and src % 64 == 0
        if j == s['sceneJob']:
            assert n == 64 and src == 0x9e80 and dst == 0x54800+64*self[s['sceneSlot']]
            assert dst < 0x55a00
        if j == s['tileJob']:
            assert n == 64 and src % 64 == dst % 64 == 0 and ACTOR_WORK <= dst < ACTOR_WORK+20*64
            assert src//64 == 0x16a3 or any(src//64 in r for r in (cache, font, pickups, dynamic)), hex(src)
            self.high_copy |= 0x50000 <= src < 0x55a00
        self[dst:dst+n] = self[src:src+n]


def quick_start():
    from verify_loader import StartupRam, SLOTS, install_level
    ram = StartupRam()
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    for name,(attic,chip,_) in SLOTS.items():
        raw = files[name]
        ram.attic.update(enumerate(raw,attic))
        if chip:
            ram[chip:chip+len(raw)] = raw
    install_level(ram,files,s)
    return ram

startup = quick_start() if '--quick' in sys.argv else boot(files, s)
m = Ram(startup)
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
    """Only newly exposed cells may trigger DMA during normal scrolling."""
    if get('homeMode'):
        assert not m.indexed and not m.loaded and displayed()[:2] == (0, BOTTOM)
        if get('homeMode') == 1:
            assert get('homeLight') == 0 and get('titleChoice') < 5
            assert get('titleHelp') in (0, 5, 6)
            assert get('gameMode') in (0, 1, 2)
            bank, page = 'CRADLE', get('titleHelp') or get('titleChoice')
        else:
            bank, page = 'POND', get('homeLight')
        base = 0xc000+page*1920
        for row in range(24):
            off = SCREEN+(row+1)*STRIDE+FG
            expected = files[bank][base+80*row:base+80*(row+1)]
            if bank == 'CRADLE' and page < 5 and row == 20 and get('gameMode'):
                pos = 0xc000+7*1920+80*(get('gameMode')-1)
                expected = files[bank][pos:pos+80]
            assert bytes(m[off+PAGE-SCREEN:off+PAGE-SCREEN+80]) == expected
            if get('cardShown') and get('cardTop') <= row+1 < get('cardTop')+8:
                pos = 0xc000 + 640*8 + 80*(row+1-get('cardTop'))
                expected = files['REEDS'][pos:pos+80]
            assert bytes(m[off:off+80]) == expected
        return
    if get('inCellar'):
        assert not m.indexed and not m.loaded and displayed()[:2] == (0, BOTTOM)
        return
    x, y, _, _ = displayed()
    left, top = x//8, y//8
    width, height = min(41, PLAY_WIDTH//8-left), min(25, 95-top)
    previous = m.last_rect
    if previous != (left, top) or m.indexed:
        visible = {(u, v) for u in range(left, left+width)
                   for v in range(top+1, top+1+height)}
        new = visible
        if previous is not None and abs(previous[0]-left) <= 1:
            a, b = previous
            new = {(u, v) for u, v in visible if not (a <= u < a+41 and b < v <= b+25)}
        assert set(m.indexed) == new and len(m.indexed) == len(new), (
            previous, left, top, len(m.indexed), len(new))
        # Verify the exact FCM fetch order and compare the chip copy
        # before retiring each incoming cell.
        assert len(m.loaded) == len(m.indexed)
        for (u, v), (slot, word) in zip(m.indexed, m.loaded):
            assert (slot, word) == (32*(u % CACHE_COLS)+v % 32, map_words[v*512+u]), (
                u, v, slot, hex(word))
            addr = 0x40000+64*slot
            assert bytes(m[addr:addr+64]) == pixels[word]
        for v in range(1, height+1):
            addr = PAGE + v*STRIDE + FG
            offset = 2*(left % CACHE_COLS)
            assert bytes(m[addr:addr+2*width]) == projection[(top+v) % 32][offset:offset+2*width]
        m.last_rect = (left, top)
    else:
        assert not m.loaded
    m.tile_count += len(m.loaded)
    m.indexed.clear()
    m.loaded.clear()
    assert m.word(s['tileLoads']) == m.tile_count % 65536
    assert sorted(m.projected) == list(range(32))
    # initCache pins all three. Street entry restores its eight bridge
    # tiles along with the pickup bank after the trail overrides.
    assert m.pinned.count(s['fontJob']) == m.pinned.count(s['iconJob']) == 1
    assert m.pinned.count(s['lootJob']) >= 2
    assert set(m.pinned) == {s['fontJob'], s['lootJob'], s['iconJob']}
    assert bytes(m[0x57e00:0x58000]+m[0x5fd00:0x60000]) == files['LOOT'][144*64:164*64]
    for slot in ITEMS:
        off = 128*slot if slot < 20 else 256*(slot-10)
        length = 128 if slot < 20 else 256
        phase = get('lootPhase', slot)
        if 10 <= slot < 20:
            # The cradle only occupies unused fish slots in this world.
            buf = bytes(m[0x55a00+off:0x55a00+off+128])
            if buf in cradle_pairs(files['CRADLE'],slot-10):
                assert coord('fishX',slot) >= PLAY_WIDTH
                continue
        if phase == 255:
            assert not get('trailBank')
            phase = 0
        src = LOOT_FRAMES[phase] + off
        dst = 0x55a00 + off
        assert bytes(m[dst:dst+length]) == files['LOOT'][src:src+length], slot
    assert bytes(m[0x58000:0x59000]) == tiles[:64*64]


def tick(keys):
    old_state = get('state')
    if old_state in (2, 3, 4) and keys & 16 and not get('last') & 16:
        m.last_rect = None
    before = value16('cameraY')
    old_x = camera()
    m[s['keys']] = keys
    call('sampleInput')
    call('tick')
    top = value16('cameraY')
    limit = 10 if 14 <= get('vy') < 128 and value16('feet')-before >= 176 else 6
    limit = max(limit, value16('feet')-before-188)
    if old_state in (2, 3, 4) and get('state') in (0, 1):
        assert top == BOTTOM and camera() == max(0, value16('worldX')-128)
    else:
        assert 0 <= top <= BOTTOM and abs(top-before) <= limit, (before, top)
        assert 0 <= camera() <= RIGHT and abs(camera()-old_x) <= 4
    assert get('room') == value16('worldX')//SECTION and 0 <= value16('worldX') <= PLAY_WIDTH-48
    # Ami's whole pose must remain below the HUD and above the bottom edge.
    assert 32 <= value16('feet')-top <= 200, (value16('feet'), top)


def expected_hud():
    """Derive every displayed word without using the game's HUD templates."""
    assert get('currentLevel') == 1
    state = get('state')
    if state == 0:
        return (hud_words[' '],)*40
    points = value16('points')
    if state in (2, 3):
        result = 'ZU HAUSE!' if state == 2 else 'OH NEIN!'
        line = f' {result:10} *{points:05d} FEUER ZUM TITEL      '
    else:
        assert state in (1, 4)
        assert 0 <= get('hp') <= 9 and 1 <= get('lives') <= 3
        assert value16('timeLeft') <= 390 and get('subSecond') < 40
        minutes, seconds = divmod(value16('timeLeft'), 60)
        lives = get('lives')
        moon = 'm' if get('rested') else ' '
        if state == 1:
            hearts = 'h'*get('hp')
            row = f' ax{lives} {hearts:9} Lvl.{get("worldId")}  *{points:05d}  '
        else:
            row = f' ax{lives}   WEITER MIT FEUER *{points:05d}'
        line = f'{row} {moon} {minutes}:{seconds:02d}   '
        if get('gameMode') == 1:
            line = line[:33] + 'FREI' + line[37:]
        elif get('gameMode') == 2:
            elapsed = f'{get("raceElapsed"):02d}:{get("raceElapsed", 1):02d}'
            prefix = line[:21] + 'ZEIT ' if state == 1 else line[:24] + ' '
            line = prefix + elapsed + (' ' if state == 4 else '') + line[31:]
    assert len(line) == 40, line
    return tuple(hud_words[c] for c in line)


def check_hud():
    """Check all VIC reads, including the prefix usually hidden by the border."""
    fy = get('fineY')
    expected_text = expected_hud()
    for start in (HUD, HUD_TAIL):
        assert m.word(start-2) == (0x1007 | fy << 13)
    for col in range(40):
        text = m.word(HUD+2*col)
        tail = m.word(HUD_TAIL+2*col)
        assert text == expected_text[col], ('stale HUD', get('state'), col, hex(text), hex(expected_text[col]))
        icon = text >= 0x17f6
        assert tail == (text | 1)
        # GOTOX subtracts fy from the absolute glyph-line address. A
        # single early raster can sample the last line of the predecessor.
        start = text*64 - 8*fy
        lo, hi = (0x5fd00, 0x60000) if icon else (0x58000, 0x59000)
        assert lo <= start and (tail+1)*64 <= hi
        assert bytes(m[start:text*64]) == bytes([1])*(8*fy), ('HUD prefix', col, fy)
        # The two spans must join to restore the complete original glyph,
        # then cover the old line buffer with solid sky below the text.
        second = tail*64 - 8*fy
        actual = bytes(m[text*64:start+64] + m[second:second+64])
        source = files['LOOT'][152*64:164*64] if icon else tiles
        index = 0 if text == 0x1601 else text-lo//64
        expected = source[index*64:(index+1)*64] + bytes([1])*(64-8*fy)
        assert actual == expected, ('HUD seam', col, fy)
    assert m.colour[STRIDE+FG-2:STRIDE+FG] == bytes([0x98, (255 << fy) & 255])


def frame(joy, pot):
    if get('state') in (2, 3, 4) and not (joy | get('last')) & 16:
        m.last_rect = None
    m[0xdc00], m[0xd419], m[0xd012] = joy, pot, 248
    cpu.step()
    m[0xd012] = 249
    run_until(s['loop'])
    check_cache()
    check_hud()


def setup(x=0, scroll=0, scrollY=BOTTOM):
    call('reset')
    assert camera() == 0 and value16('cameraY') == BOTTOM and value16('feet') == GROUND
    set_word('cameraY', scrollY)
    m[s['keys']] = m[s['last']] = m[s['edge']] = 0
    m.last_rect = None
    m[s['room']] = x//SECTION
    set_word('worldX', x)
    set_word('prevX', value16('worldX'))
    set_word('camera', scroll)


def no_rats():
    for name in ('rats', 'ratHi'):
        m[s[name]:s[name]+16] = [255]*16


pal = Path('gen/palette.bin').read_bytes()
assert len(pal) == 3*48
rgb = bytes(x % 16*16 + x//16 for i in range(48) for x in pal[i::48])


import pickups as loot_art

alpha = bytes([0]+[255]*255)
LOOT_FRAMES = (0, 0x7880, 0x9c80, 0xc080)
ITEM_FRAMES = [tuple(zip((FISH, BISCUITS, COILS), loot_art.shapes(phase), (0,0,0)))
               for phase in range(4)]
assert ITEM_FRAMES[0][1][1] == old_loot[:256].replace(b'\1',b'\0')
for kind in range(3):
    assert len({frame[kind][1] for frame in ITEM_FRAMES}) == 4


def released_street(disk):
    """Tile IDs move between banks. Read each revision's own map and tiles."""
    old = {name: decode_wz(d81.read_file(disk, name)) for name in streets}
    art = {0x1000+b*1024+j//64: Image.frombytes('L', (8, 8), bank[j:j+64])
           for b, bank in enumerate(old[n] for n in streets[:3])
           for j in range(0, len(bank), 64)}
    prior = Image.new('L', street.size)
    for i, word in enumerate(unpack('<49152H', old['L1MAP']+old['L1LOW'])):
        prior.paste(art[word], (8*(i % 512), 8*(i//512)))
    return prior


def check_cutouts():
    # Compare against the street before any beds were introduced. Check
    # every old bed at once and require the approved wickerwork at centre.
    pavement = released_street((root/'releases/stage3f/CATWALK65.D81').read_bytes())
    beds = released_street((root/'releases/stage3h/CATWALK65.D81').read_bytes())
    x, y = BASKET-12, GROUND-13
    area = (x, y, x+48, GROUND)
    # The 4d1 facades differ under the baskets. Compare only the
    # original opaque pixels and reject copies at each former location.
    ink = Image.new('L', (48, 13))
    # Recover the ink mask independently of the current level generator.
    # Combine the eight old sites to cover same-colour pavement pixels.
    expected = pavement.crop(area)
    for old in range(244, WIDTH, SECTION):
        rect = (old, y, old+48, GROUND)
        wicker = beds.crop(rect)
        mask = ImageChops.difference(pavement.crop(rect), wicker).point(alpha)
        expected.paste(wicker, (0, 0), mask)
        ink = ImageChops.lighter(ink, mask)

    def differs(rect):
        return ImageChops.multiply(ImageChops.difference(
            expected, street.crop(rect)), ink).getbbox()

    assert ink.getbbox() and not differs(area)
    assert all(differs((u, y, u+48, GROUND)) for u in range(244, WIDTH, SECTION))
    print('Single centre basket with approved wickerwork and old beds removed OK')

    # Compare every phase against the unmasked source at its actual
    # position. A moving edge may reveal the sky as well as shop art.
    # Reserved pickup indices still have cutouts, even though their source
    # district is only an editor reference and has no tile bank on disk.
    reserved = Image.frombytes('L', street.size, Path('gen/level2/street.bin').read_bytes())
    masked = sky_pixels = 0
    placed = [(n+side*8,x,y) for a,b in ((0,10),(10,15),(15,23))
              for side,items in enumerate((LEVEL1,LEVEL2)) for n,x,y in items[a:b]]
    for phase, frames in enumerate(ITEM_FRAMES):
        offset = LOOT_FRAMES[phase]
        for slots, art, key in frames:
            for slot in slots:
                x, y = coord('fishX', slot), coord('fishY', slot)
                assert (*divmod(x, SECTION), y) == placed[slot], slot
                floor = y+len(art)//16
                assert any(row*8 == floor and left*8 <= x%SECTION <= right*8-16
                           for left, right, row in STREET[(x//SECTION)%8][0]), (slot, x, y)
                if x < PLAY_WIDTH and slot not in BISCUITS:
                    contacts = [u for u in range(16)
                                if art[len(art)-128+64*(u//8)+56+u%8] != key]
                    assert contacts and all(street.getpixel((x+u, floor)) in (8,9)
                                            for u in contacts), (slot, phase, contacts)
                source = street if x < WIDTH else reserved
                for i, pixel in enumerate(art):
                    tile, p = divmod(i, 64)
                    bg = source.getpixel((x%WIDTH+8*(tile % 2)+p % 8, y+8*(tile//2)+p//8))
                    expected = bg if pixel == key else pixel
                    assert files['LOOT'][offset] == expected, (phase, slot, i)
                    offset += 1
                    masked += pixel == key
                    sky_pixels += pixel == key and bg == 0
        assert offset == LOOT_FRAMES[phase]+144*64
    assert 0 < sky_pixels < masked
    assert all(any(files['LOOT'][i:i+64]) for i in range(144*64, 152*64, 64))
    print(f'Playable fish and coils, 184 stored cutouts, {masked} transparent pixels including {sky_pixels} skyline pixels OK')


check_cutouts()
for i in range(32):
    if i not in (15, 30):  # Period and symmetric heart.
        assert tiles[128*i:128*i+64] == prior_tiles[128*i:128*i+64]
    assert tiles[128*i+64:128*i+128] == bytes([1])*64
assert tiles[30*64:31*64] != prior_tiles[30*64:31*64]
assert files['L1BACK'][128:256] == bytes(128)
assert files['L1COL'] == bytes(m[COLLISION])
sky = Image.frombytes('L', (320, 56), Path('gen/sky.bin').read_bytes())
skyline = Image.frombytes('L', (512, 232), Path('gen/skyline.bin').read_bytes())
town = Image.new('L', (1024, 484), 6)
for x in (0, 512):
    town.paste(skyline, (x, 252))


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
    for row in range(2, 26):
        addr = SCREEN + row*STRIDE
        token = m.word(addr)
        x, y = (0, 0) if row < 7 else (left//2, top//2-252)
        assert token == (0x1000 | (7-x%8) | ((top-y) % 8) << 13), (row, left, top, hex(token))
        for col in range(41):
            word = m.word(addr+2+col*2)
            start = word*64 - 8*(token >> 13)
            assert 0x5c300 <= start and start+64 <= 0x5a800+len(files['L1BACK'])
            glyph = Image.frombytes('L', (8, 8), bytes(m[start:start+64]))
            image.paste(glyph, (col*8+(token & 1023)-7, row*8-top%8))
    area = (0, 16-top%8, 320, 200)
    diff = ImageChops.difference(image, backdrop(left, top)).crop(area).getbbox()
    assert not diff, ('rear span', left, top, diff)
    return image


print('49,152 street cells decoded, 2h1 art for Ami, rats, sky and town preserved')


def pot_rrb(image=None):
    """Check all three words, including clipped rows and the wrapped HUD."""
    left, top, _, _ = displayed()
    centres = [x+o for x in (240, 680, 1448, 1912) for o in (0, 2048)]
    site = min(range(len(centres)), key=lambda i: abs(centres[i]-left-160))
    phase = get('potPhase') if get('dangerIndex') == site else 0
    broken = phase == 48 or (not phase and get('spent', site))
    shake = (0, 1, 2, 3, 2, 1, 0, -1, -2, -3, -2, -1)[(phase-1) % 12] if 1 <= phase <= 36 else 0
    x = centres[site]-8-left+7+shake
    drop = (0, 1, 2, 4, 7, 11, 16, 22, 29, 37, 46)
    y = 568 + (56 if broken else drop[max(0, phase-37)]) - (top & ~7)
    pose = (69 if phase and get('scatter') else 70) if broken else 67 if shake < 0 else 68 if shake else 66
    start, fine = divmod(y, 8)
    for row in range(1, 26):
        addr = SCREEN + row*STRIDE + 2*86
        words = unpack('<3H', bytes(m[addr:addr+6]))
        part = row-start
        covered = get('cardShown') and get('cardTop') <= row < get('cardTop')+8
        if covered or not (-8 <= x < 327 and 0 <= part <= 2):
            assert words == (0x113f, 0x16a3, 0x16a3), (row, words, x, y)
            continue
        clipped = x < 0
        token = 0x1000 | fine << 13 | (x+8*clipped)
        pair = (0x275+part, 0x16a3) if clipped else (0x271+part, 0x275+part)
        assert words == (token, *pair), (phase, words, x, y)
        for i, word in enumerate(pair, int(clipped)):
            if word == 0x16a3:
                continue
            src = word*64-8*fine
            ref = pose*512+src-0x9c00
            expected = files['FOES'][ref:ref+64]
            if row == 1:
                cut = (top % 8)*8
                expected = bytes(cut)+expected[cut:]
            assert bytes(m[src:src+64]) == expected, (phase, pose, row, top)
            if image is not None:
                tile = Image.frombytes('L', (8, 8), expected)
                image.paste(tile, (x-7+8*i, row*8-top%8), tile.point(alpha))


def rrb(image=None):
    """Decode the four emitted rows, including the leading/trailing guard pixels."""
    left, top, feet, dx = displayed()
    x = max(0, value16('worldX')+dx-4-(left & ~7))
    x += 7-left%8
    y = feet-24-(top & ~7)
    start, offset = divmod(y, 8)
    active = not (get('hurt') & 4) and feet-top >= 32
    if get('homeMode') and get('homePose') == 255:
        active = False
    assert (not active or 1 <= start <= 22) and 0 <= x < 320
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
            if tuple(words) == wall_words:
                data = bytes(m[WALL_BUFFER:WALL_BUFFER+1088])
                if get('cardShown') and not get('wallCache'):
                    index = card_ids.get(data)
                else:
                    index = wall_ids.get(data)
                    assert index == get('wallCache'), 'Stale or corrupt wall image'
            else:
                index = pose_ids.get(tuple(words))
            assert index is not None, ('unknown combination of Ami strips', words)
        for col, word in enumerate(words):
            base = wall_words if get('cardShown') else pose_words[index]
            assert word == base[col]+row-start, (row, col, hex(word))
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
        check_hud()
    left, top, _, _ = displayed()
    assert 0 <= left <= RIGHT and 0 <= top <= BOTTOM
    fx, fy = left % 8, top % 8
    assert m[0xd04c] == 66 and m[0xd05c] == 80
    assert m.word(0xd04e) == 87-2*fy and m.word(0xd048) == 88 and m[0xd07b] == 25
    assert m.word(0xd058) == STRIDE and m[0xd05e] == 96
    assert m[0xd05a] == 120 and m[0xd051] & 0xc0 == 0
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
            assert word in font or 0x17f6 <= word <= 0x17ff
            addr = word*64 - 8*yoff
            first = 0 if row else fy
            last = 8
            if last > first:
                part = Image.frombytes('L', (8, last-first), bytes(m[addr+8*first:addr+8*last]))
                image.paste(part, (8*col, row*8+first-fy))
    count = 40 if left == RIGHT or get('inCellar') or get('homeMode') else 41
    for row in range(1, 25 if top == BOTTOM else 26):
        offset = row*STRIDE+FG
        card = get('cardShown') and get('cardTop') <= row < get('cardTop')+8
        dx = 0 if card else fx
        assert m.word(SCREEN+offset-2) == 0x1000 + 7-dx
        for col in range(40 if card else count):
            word = m.word(SCREEN+offset+col*2)
            if card:
                assert 0x480 <= word < 0x480+len(expected_rrb)//64
            else:
                assert word in cache or word in dynamic or word in pickups, (row, col, hex(word))
            # Read the physical VIC-IV glyph, never the source atlas.
            glyph = Image.frombytes('L', (8, 8), bytes(m[word*64:word*64+64]))
            if row == 1:
                assert m.colour[offset-2:offset] == bytes([0x98, (255 << fy) & 255])
                glyph = glyph.crop((0, fy, 8, 8))
            image.paste(glyph, (col*8-dx, row*8-(fy if row != 1 else 0)), glyph.point(alpha))

    if not get('homeMode'):
        pot_rrb(image)
    rrb(image)
    return image


def colour(image):
    result = image.copy()
    result.putpalette(rgb)
    return result.convert('RGB')


def game_start(street_start=True):
    # Reset only the test oracle. The game must initialise its own data
    # when RUN re-enters a copy of the program already in RAM.
    m.last_rect = None
    m.tile_count = 0
    m.projected.clear()
    m.pinned.clear()
    m.title_loads.clear()
    m.title_rows = 0
    before = bytes(m.audio.ram)
    cpu.pc = s['game_start']
    run_until(s['loop'])
    assert m.audio.saved and m.audio.ram == before
    assert get('state') == get('room') == camera() == 0
    assert get('homeMode') == 1 and (value16('worldX'), value16('feet')) == (68, 707)
    assert get('titleChoice') == get('titleHelp') == get('gameMode') == 0
    assert sorted(m.title_loads) == sorted((s['titleArtA'], s['titleArtB']))
    assert m.title_rows == 24
    assert get('timer') == get('sound') == 0 and get('last') == 31
    assert value16('timeLeft') == 390 and value16('points') == get('rested') == 0
    check_cache()
    assert not m.tile_count
    assert value16('peakLines') == 0
    check_hud()
    for channel, base in enumerate((0xd100, 0xd200, 0xd300)):
        assert bytes(m[base:base+48]) == pal[channel*48:(channel+1)*48]
    attributes = bytearray(PAGE_BYTES)
    attributes[0] = 0x90
    for row in range(1, 26):
        for slot in (0, 44, 86, 89, 94):
            attributes[row*STRIDE+2*slot] = 0x90
    attributes[STRIDE+FG-2:STRIDE+FG] = bytes([0x98, 255])
    assert m.colour == attributes, 'Wrong GOTOX colours'
    assert get('strideTick') == get('jumping') == get('phase') == get('edge') == 0
    assert rrb() == get('homePose') and 168 <= get('homePose') <= 171
    frame(239, 255)  # Fire already down while the disk was loading.
    assert get('state') == 0
    frame(255, 255)
    if street_start:
        select_street(255)


def select_street(idle):
    # This is the request produced by the title's 3 key. The PAL loop
    # calls homeTick, restores the street and draws its first viewport.
    assert get('homeMode') == 1 and not get('state')
    m[s['selectWorld']] = STREET_WORLD
    frame(239, idle)
    assert get('state') == 1 and get('worldId') == STREET_WORLD
    assert not get('homeMode') and not get('trailBank') and not value16('worldX')
    assert rrb() == 0


def home_trip():
    """Compare menu, departure and homecoming with the original indexed art."""
    import home
    import title
    import postcards

    rooms = [home.scene(k) for k in range(8)]
    pages = [title.scene(k) for k in range(7)]
    assert len({page.tobytes() for page in pages}) == 7
    observed = set()
    seen = set()

    def compare(choice=None, help_page=0, mode=0):
        pose = get('homePose')
        if choice is not None:
            assert get('state') == 0 and get('homeMode') == 1
            assert get('titleChoice') == choice and get('titleHelp') == help_page
            assert get('gameMode') == mode
            assert get('homeClock') == get('homeLight') == get('edge') == 0
            assert value16('timeLeft') == 390 and get('subSecond') == 0
            assert value16('points') == 0 and get('hp') == 9 and get('lives') == 3
            assert (value16('worldX'), value16('feet')) == (68, 707)
            assert 168 <= pose <= 171
            phase = help_page or choice
            seen.add(phase)
            expected = pages[phase].copy()
            if mode and not help_page:
                title.mode_bar(title.Painter(expected), mode)
        else:
            phase = get('homeLight')
            observed.add(phase)
            expected = rooms[phase].copy()
            if get('homeMode') == 3:
                assert get('cardShown') == 9 and get('cardTop') == 2
                expected.paste(postcards.scene(9, get('cardStep')), (0, 8))
        if pose != 255:
            ink = ami_frames[pose]
            pos = value16('worldX')-4, value16('feet')-576-24
            expected.paste(ink, pos, ink.point(alpha))
        actual = snap(False).crop((0, 8, 320, 200))
        diff = ImageChops.difference(actual, expected).getbbox()
        assert diff is None, (phase, pose, diff)

    def press(button, choice, help_page=0, mode=0):
        # A long hold and release are still one edge. The room map
        # changes once, while Ami's breathing continues on the RRB.
        rows, loads = m.title_rows, len(m.title_loads)
        for keys in (button, button, button, 0):
            frame(255-keys, 255)
            compare(choice, help_page, mode)
            assert m.title_rows == rows+24 and len(m.title_loads) == loads

    def back_to_title(held, mode=0):
        # M resets the destination. A deflected stick held across the
        # transition must not immediately select a chapter or open help.
        loads, rows = len(m.title_loads), m.title_rows
        m.key('M')
        cpu.pc = s['loop']
        for keys in (held, held, 0):
            frame(255-keys, 255)
            compare(0, mode=mode)
        assert sorted(m.title_loads[loads:]) == sorted((s['titleArtA'], s['titleArtB']))
        assert m.title_rows == rows+24

    def start_chapter(world, digit=False):
        # Use the actual keyboard filter, then deliver fire on the same
        # tick. Outside the street this model checks world setup only.
        if digit:
            m.key(str(world))
            call('poll_exit')
            assert get('selectWorld') == world
        m[s['keys']] = 16
        call('palFrame')
        assert get('state') == 1 and not get('homeMode') and get('worldId') == world
        assert not get('selectWorld') and value16('worldX') == 0
        assert value16('timeLeft') == 390 and not get('subSecond')
        assert get('hp') == 9 and get('lives') == 3 and not value16('points')
        # Exercise the real M path before the first gameplay render.
        back_to_title((up, down, left, right)[world-1])

    up, down, left, right, fire = 1, 2, 4, 8, 16
    game_start(street_start=False)
    compare(0)
    press(left, 4)
    press(right, 0)
    for choice in range(1, 5):
        press(right, choice)
    press(right, 0)
    press(right, 1)
    press(up, 1, 5)
    press(right, 1, 6)
    press(right, 1, 5)
    press(left, 1, 6)
    press(fire, 1)
    # DOWN cycles only on the main page and only once per stick edge.
    # Changing the destination or reading the guide preserves the mode.
    press(down, 1, mode=1)
    press(right, 2, mode=1)
    press(up, 2, 5, mode=1)
    if 'auditionKey' not in s:
        rows = m.title_rows
        m.key('T')
        frame(255, 255)
        compare(2, 5, mode=1)
        assert m.title_rows == rows
    press(down, 2, mode=1)
    press(down, 2, mode=2)
    press(left, 1, mode=2)
    press(down, 1)
    if 'auditionKey' not in s:
        for key, mode in zip('TtT', (1, 2, 0)):
            rows = m.title_rows
            m.key(key)
            frame(255, 255)
            compare(1, mode=mode)
            assert m.title_rows == rows+24
    press(up, 1, 5)
    press(up, 1)
    rows = m.title_rows
    for key in ('h', 'H', 'H'):
        m.key(key)
        frame(255, 255)
        compare(1, 5)
        assert m.title_rows == rows+24
    press(down, 1)
    assert seen == set(range(7))
    press(up, 1, 5)
    press(right, 1, 6)
    back_to_title(down)
    # Follow the numeric shortcut into actual play. Check both HUD spans
    # for the first second, then return with DOWN held across the switch.
    for mode in (1, 2):
        press(down, 0, mode=mode)
        m.key('3')
        frame(255, 255)
        assert get('state') == 1 and get('worldId') == 3 and get('gameMode') == mode
        for _ in range(50):
            frame(255, 255)
        assert value16('timeLeft') == (390 if mode == 1 else 389)
        assert tuple(get('raceElapsed', i) for i in range(3)) == (0, mode-1, 0)
        back_to_title(down, mode)
    press(down, 0)
    for world in range(1, 5):
        for choice in range(1, world+1):
            press(right, choice)
        start_chapter(world)
        press(left, 4)
        press(up, 4, 5)
        start_chapter(world, digit=True)
    print('Seven title pages, three modes, held inputs, H, selection wrap, four direct starts, numeric overrides and M OK')

    # Fire dismisses help without launching the story until released
    # and pressed again. Holding fire on departure must not skip it.
    press(up, 0, 5)
    press(fire, 0)
    loads = len(m.title_loads)
    for clock in range(1, 250):
        frame(239 if clock <= 5 else 255, 255)
        assert get('homeMode') == 2 and get('homeClock') == clock
        assert value16('timeLeft') == 390
        compare()
    # Follow the automatic departure up to the world swap, then exercise
    # the palette changes for the two other outdoor settings directly.
    call('palFrame')
    for world, bank in ((1, 'WOOD'), (2, 'COURT'), (4, 'GROVE')):
        if world != 1:
            cpu.a = world
            call('startWorld')
        assert get('worldId') == world and not get('homeMode')
        # The same DMA replaces the intro's flight path with the trail
        # palette and site tables. Check the latter after the world reset.
        assert bytes(m[0x9c24:0x9d04]) == files[bank][0xca64:0xcb44]
        for c, base in enumerate((0xd100, 0xd200, 0xd300)):
            assert bytes(m[base:base+48]) == pal[c*48:(c+1)*48]
            start = 0xca40+12*c
            assert bytes(m[base+48:base+60]) == files[bank][start:start+12]
    call('nextWorld')
    call('palFrame')
    call('presentFrame')
    check_hud()
    assert get('homeMode') == 3 and get('state') == 2
    compare()
    cpu.pc = s['loop']
    for _ in range(20):
        frame(255, 255)
        compare()
    assert observed == set(range(8)), observed
    assert len(m.title_loads) == loads
    cpu.pc = s['loop']
    frame(239, 255)
    compare(0)
    frame(239, 255)
    compare(0)
    print('Home: all eight room frames, 249 departure frames, RRB and three trail palettes OK')


if '--home' in sys.argv:
    home_trip()
    sys.exit(0)


def card_trip():
    """Keep Ami's real pose and the clean page across all retry states."""
    import postcards
    game_start()
    for card in range(4, 9):
        # A non-aligned camera checks the foreground token and all fine
        # offsets. At 111 pixels the sign must move below the player.
        for fine in range(8):
            setup(318, 181, 480+fine)
            high = fine % 2 == 0
            set_word('feet', 480+fine+(111 if high else 112))
            m[s['face']] = fine % 2
            m[s['attack']] = 4 if fine in (0, 1) else 0
            m[s['climbing']] = int(fine in (2, 3))
            m[s['ducked']] = int(fine in (4, 5))
            m[s['rested']] = int(card in (5, 7))
            set_word('timeLeft', 0 if card in (6, 7) else 123)
            m[s['lives']] = 1 if card == 8 else 2
            m[s['hp']] = 0
            call('loseLife')
            call('choosePose')
            pose = cpu.a
            call('presentFrame')
            check_cache()
            check_hud()
            assert get('cardShown') == card and rrb() == pose
            row = 16 if high else 2
            y = row*8-fine
            assert get('cardTop') == row
            image = snap(False).crop((0, y, 320, y+64))
            assert image.tobytes() == postcards.scene(card).tobytes()
            cpu.pc = s['loop']
            frame(239, 255)
            assert not get('cardShown') and bytes(m[0x12000:0x12000+len(expected_rrb)]) == expected_rrb
            if card == 8:
                assert get('homeMode') == 1
                frame(255, 255)
                select_street(255)
            else:
                assert value16('worldX') == (BASKET if card in (5, 7) else 0)
                assert value16('timeLeft') == (390 if card in (6, 7) else 123)
    print('All retry and game-over cards, both heights, eight fine offsets, '
          'Ami poses, clock, basket and restored actor RAM OK')


if '--cards' in sys.argv:
    card_trip()
    sys.exit(0)


def cradle_trip():
    """Decode every RRB row while moving across the street scaffold."""
    from journey import TRACKS
    game_start()
    _,left,_,top = TRACKS[3]
    x = left-12
    setup(x,x-144,top-116)
    set_word('feet',top)
    m[s['swingClock']] = m[s['swingFrame']] = 0
    call('selectRide')
    largest = 0
    for t in range(160):
        # Walk west briefly on the return to exercise the signed RRB
        # offset even when Ami and the ride move in the same direction.
        m[s['keys']] = 4 if 116<=t<124 else 0
        call('palFrame')
        call('render')
        vx,vy,feet,dx = displayed()
        largest = max(largest,dx)
        assert rrb() is not None
        assert get('grounded') and get('surface') == 1
        if t < 116:
            assert value16('worldX')+dx-vx == 144
        assert feet-vy == 116
    assert largest >= 4
    print('Cradle: PAL projection, RRB strips and tile DMA on all 160 frames OK')


if '--cradle' in sys.argv:
    cradle_trip()
    sys.exit(0)


def check_pal_rasters(fy):
    """Model the buffered VIC-IV in V200. Xemu copies odd rasters."""
    top, bottom = m.word(0xd048), m.word(0xd04a)
    assert (top, bottom) == (88, 488)
    assert m[0xd051] & 0xc0 == 0 and m[0xd05b] == 1
    # The first fetch is at TEXTYPOS - 1. The alternating raster
    # buffers put the result on screen two physical lines later.
    first_fetch = m.word(0xd04e) - 1
    for raster in range(top, bottom):
        fetch = raster - 2
        line = max(0, (fetch - first_fetch) // 2)
        expected = fy + (raster - top) // 2
        assert line == expected, ('PAL glyph line', fy, raster, line, expected)


def test_hud_edge():
    # The taller neighbour puts a window in cache cell (132,31).
    # The last ladder cell now directly precedes the guarded font.
    slot = 0x40000 + ((132 % CACHE_COLS)*32 + 31)*64
    pane = street.crop((1056, 248, 1064, 256)).tobytes()
    assert pane[-8:] == bytes([18])*7 + bytes([1])
    m[0xd051] = 0xc0  # Inherit both NORRDEL and DBLRR set before RUN.
    game_start()
    for state in range(5):
        setup(1168, 1024, 56)
        set_word('feet', 192)
        m[s['state']] = state
        m[s['rested']] = 1
        set_word('points', (0, 12350, 65535, 4300, 4050, 12345)[state])
        set_word('timeLeft', (390, 389, 128, 0, 59, 250)[state])
        if state in (3, 4):
            m[s['lives']], m[s['hp']] = (0 if state == 3 else 2), 0
        for fy in range(8):
            set_word('cameraY', 56+fy)
            call('render')
            assert bytes(m[slot:slot+64]) == pane
            assert get('fineY') == fy
            check_pal_rasters(fy)
            check_hud()

    # Changing a single field must refresh the cached row. Include the
    # low-byte wrap in the clock, the high score byte and the saved moon.
    setup()
    for seconds in (390, 389, 360, 359, 300, 299, 256, 255, 240, 239, 60, 59, 10, 9, 1, 0):
        set_word('timeLeft', seconds)
        call('render')
        check_hud()
    for points in (0, 50, 300, 4100, 10000, 22800, 65535):
        set_word('points', points)
        call('render')
        check_hud()
    for hp in range(9, 0, -1):
        m[s['hp']] = hp
        call('render')
        check_hud()
    # A completed hold invalidates the HUD even when the clock and
    # every cached field are unchanged during that tick.
    setup(BASKET, BASKET-132)
    call('render')
    check_hud()
    m[s['keys']], m[s['ducked']], m[s['napTicks']] = 2, 1, 31
    call('updateNap')
    assert get('rested') == 1
    call('render')
    check_hud()

    # Re-enter the title without changing state, then exercise the warm start.
    game_start()
    game_start()
    assert m.tile_count == 41*24, 'Title-to-play reloaded the viewport'
    print('Five HUDs, scores through 65535, eight offsets and warm starts OK')


def test_fire2():
    # Raw POTX, not a pre-computed key bit. The release bug only shows
    # up if the button starts low, goes high and stays down until landing.
    for idle, pressed in ((0, 255), (255, 0)):
        game_start(street_start=False)  # RUN must forget the previous controller polarity.
        frame(255, idle)
        assert get('state') == 0 and not get('keys')
        select_street(idle)
        assert get('state') == 1 and get('keys') == 16
        frame(255, pressed)
        assert get('keys') == 32 and value16('feet') == GROUND-11
        landed = False
        for _ in range(40):
            frame(255, pressed)
            assert get('keys') == 32 and get('edge') == 0
            if landed:
                assert get('grounded') and value16('feet') == GROUND
            landed |= bool(get('grounded'))
        assert landed
        for _ in range(2):
            frame(255, idle)
            assert not get('keys') and not get('edge') and get('grounded')
        frame(255, pressed)
        assert value16('feet') == GROUND-11, 'Second press missed'

        # A tap lasting only the fifth PAL frame must survive key-up.
        for phase in range(5):
            setup()
            cpu.pc = s['loop']
            for _ in range(phase):
                frame(255, idle)
            frame(255, pressed)
            if phase == 4:
                assert get('edge') == 32 and get('grounded')
                frame(255, idle)
            assert not get('edge') and value16('feet') == GROUND-11

        # A restart with fire 2 still held must not learn a new idle
        # level or turn the release into another jump.
        setup()
        m[s['state']] = 3
        cpu.pc = s['loop']
        frame(239, pressed)
        assert get('state') == 0 and get('keys') == 48
        frame(255, idle)
        select_street(idle)
        assert get('state') == 1
        frame(255, idle)
        assert get('grounded') and not get('keys')
        frame(255, pressed)
        assert value16('feet') == GROUND-11
    print('Both POTX levels, press, hold through landing, release, re-press, five PAL phases and restart OK')


def nap_trip(preview):
    """Reach the midpoint with four seconds left, nap and retry on timeout."""
    game_start()
    setup(BASKET-32, BASKET-164)
    set_word('timeLeft', 4)
    call('render')
    cpu.pc = s['loop']
    frames, poses = [], set()

    def step(keys=0):
        frame(255-keys, 255)
        if preview and step.number % 2 == 0:
            image = snap(render=False).resize((640, 400), Image.Resampling.NEAREST)
            image.putpalette(rgb)
            frames.append(image)
        step.number += 1

    step.number = 0
    for _ in range(20):
        step(8)
    assert value16('worldX') == BASKET
    assert get('grounded') and not get('rested')
    for f in range(1, 136):
        step(2)
        assert get('rested') == int(f >= 39)
        if f == 39:
            assert m[0xd401] == 80 and get('sound') == 6
        if f > 40:
            poses.add(rrb())
    assert poses == set(range(168, 172)), poses
    for _ in range(45):
        step(4)
        if get('state') != 1:
            break
    assert get('state') == 4 and get('lives') == 2
    assert value16('worldX') < BASKET and not value16('timeLeft')
    for _ in range(48):
        step()
    step(16)
    assert displayed()[:3] == (BASKET-128, BOTTOM, GROUND)
    assert value16('worldX') == value16('prevX') == BASKET
    assert get('rested') == 1 and value16('timeLeft') == 390
    assert get('hp') == 9 and get('hurt') == 64
    assert m[0xd011] == 0x1b and not get('resumeDisplay')
    for _ in range(88):
        step()
    assert not get('hurt') and rrb() == 0
    if preview:
        frames[0].save('stage4c-nap.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    print(f'{step.number} PAL frames through midpoint, four sleeping poses, timeout and checkpoint OK')


def life_trip(preview):
    """Run into the first puddle, wait through all cooldowns and resume."""
    game_start()
    frames, hits = [], []

    def capture(f):
        if preview and f % 2:
            image = snap(render=False).resize((640, 400), Image.Resampling.NEAREST)
            image.putpalette(rgb)
            frames.append(image)

    for f in range(1, 1201):
        hp = get('hp')
        frame(247 if f <= 200 else 255, 255)
        capture(f)
        if get('hp') != hp:
            assert get('hp') == hp-1 and get('hurt') == 90
            hits.append(f)
        if get('state') == 4:
            break
    assert len(hits) == 9 and get('lives') == 2 and get('hp') == 0, hits
    assert get('state') == 4 and value16('worldX') == 320
    frozen = snap(render=False).tobytes()
    time_left = value16('timeLeft')
    for f in range(60):
        frame(255, 255)
        assert snap(render=False).tobytes() == frozen
        capture(f)
    frame(239, 255)
    assert get('state') == 1 and get('lives') == 2 and get('hp') == 9
    assert value16('timeLeft') == time_left
    assert value16('worldX') == camera() == get('room') == 0
    assert value16('feet') == GROUND and value16('cameraY') == BOTTOM
    assert m[0xd011] == 0x1b and not get('resumeDisplay')
    assert get('hurt') == 64 and not get('attack')
    for f in range(1, 91):
        frame(255, 255)
        capture(f)
    assert not get('hurt') and get('hp') == 9
    if preview:
        frames[0].save('stage4c-retry.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    print(f'PAL damage at frames {hits}, frozen retry, two lives and nine fresh hearts OK')


def pickup_trip(preview):
    """Three real jumps in street 1. Include the HUD in the entire replay."""
    game_start()
    frames, changes = [], []
    previous = (0, 0, 0)
    for f in range(1, 236):
        t = (4*f+4)//5 - 1
        keys = 8*(t < 157) + int(t in (24, 73, 125))
        frame(255-keys, 255)
        assert get('hp') == 9 and not get('hurt')
        current = tuple(get(field) for field in ('score', 'treats', 'coils'))
        if current != previous:
            changes.append(current)
            previous = current
        assert get('got', 8) == int(current[0] >= 1)
        assert get('got', 0) == int(current[0] == 2)
        assert get('got', 15) == current[2]
        assert value16('points') == 100*current[0] + 200*current[2]
        if preview and f % 2:
            image = snap(render=False).resize((640, 400), Image.Resampling.NEAREST)
            image.putpalette(rgb)
            frames.append(image)
    assert changes == [(1, 0, 0), (2, 0, 0), (2, 0, 1)], changes
    assert value16('points') == 400
    assert get('grounded') and value16('feet') == 584
    if preview:
        frames[0].save('stage4c.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    print('235 PAL frames through two fish and coils with all hearts and 00100, 00200, 00400 points OK')


def enemy_trip(preview):
    """Three short PAL runs. Start near each encounter, then use port 2."""
    frames = []
    for mode, start, slot, count in (('quiet', 546, 2, 200),
                                      ('jump', 546, 2, 105),
                                      ('duck', 340, 1, 100)):
        game_start()
        setup(start, start-132)
        call('render')
        cpu.pc = s['loop']
        shown = set()
        for f in range(1, count+1):
            t = (4*f+4)//5 - 1
            if mode == 'quiet':
                keys = 8 if t < 10 or t >= 138 else 10
            elif mode == 'jump':
                keys = 8 + int(t == 25)
            else:
                keys = 8 if t < 23 or t >= 46 else 2
            frame(255-keys, 255)
            assert get('hp') == 9, (mode, t)
            shown.add(get('foeFrame', slot))
            if mode == 'quiet':
                assert not get('foePhase', slot)
            if preview and f % 2:
                image = snap(render=False).crop((56, 72, 264, 200))
                image = image.resize((624, 384), Image.Resampling.NEAREST)
                image.putpalette(rgb)
                frames.append(image)
        assert value16('worldX') > coord('ratStart', slot) + 32
        if mode == 'quiet':
            assert shown == {8, 9}, shown
        elif mode == 'jump':
            assert {10, 11, *range(4, 8), *range(12, 16)} <= shown, shown
        else:
            assert {16, 23, *range(18, 22), *range(24, 28)} <= shown, shown
    if preview:
        frames[0].save('stage3d.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    print('405 PAL frames sneaking past and jumping over a dog and ducking a crow OK')


def crow_trip(preview):
    """Frame both sides of the arc, from the warning to the landing."""
    frames = []
    for slot, direction in ((1, 8), (9, 4)):
        game_start()
        home = coord('ratStart', slot)
        sign = -1 if direction == 8 else 1
        setup(home+76*sign, home-148)
        call('render')
        cpu.pc = s['loop']
        shown = set()
        for f in range(1, 141):
            t = (4*f+4)//5 - 1
            if t < 23 or 43 <= t < 71:
                keys = direction
            elif t < 43:
                keys = 2 if slot == 1 else 2 | direction
            else:
                keys = 0
            frame(255-keys, 255)
            assert get('hp') == 9 and camera() == home-148
            phase = get('foePhase', slot)
            pose = get('foeFrame', slot)
            if 44 <= phase < 54:
                expected = 29 if 47 <= phase <= 50 else 29+sign*(1 if phase > 50 else -1)
                assert pose == expected, (slot, phase, pose, expected)
            if 21 <= phase <= 33:
                assert get('ducked') and coord('ratY', slot) <= GROUND-18
            if phase == 27:
                assert rat_x(slot) == home+30*sign and coord('ratY', slot) == GROUND-18
            shown.add(pose)
            if preview and f % 2:
                image = snap(render=False).crop((48, 44, 272, 196))
                image = image.resize((672, 456), Image.Resampling.NEAREST)
                image.putpalette(rgb)
                frames.append(image)
        warning, landed = (23, 16) if sign < 0 else (17, 22)
        assert {warning, *range(18, 22), *range(24, 31)} <= shown, shown
        assert pose == landed
        assert 84 <= phase < 116 and rat_x(slot) == home and coord('ratY', slot) == 696
    if preview:
        frames[0].save('stage3d1.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    print('280 PAL frames through both dives, turns and landings OK')


def sneak_trip(preview):
    """Approach the planter in street 3. Use only real inputs after setup."""
    game_start()
    setup(1416, 1284)
    call('render')
    cpu.pc = s['loop']
    frames, shown = [], set()
    for f in range(1, 211):
        t = (4*f+4)//5 - 1
        right = t < 26 or 38 <= t < 62 or 86 <= t < 118
        left = 128 <= t < 144
        down = 26 <= t < 62 or 86 <= t < 118
        keys = 8*right + 4*left + 2*down + 16*(t == 67)
        frame(255-keys, 0 if t in (78, 128) else 255)
        pose = rrb()
        assert pose is not None and get('hp') == 9
        shown.add(pose)
        if 16 <= t < 26:
            assert value16('worldX') == 1448 and not get('ducked')
        if 62 <= t < 86:
            assert get('ducked') and get('grounded') and value16('worldX') == 1472
            assert value16('feet') == GROUND
        if 86 <= t < 118:
            assert get('ducked') and value16('worldX') == 1472+(t-85)
        if 118 <= t < 128:
            assert not get('ducked') and value16('worldX') == 1504
        if preview and f % 2:
            image = snap(render=False).crop((64, 72, 256, 200))
            image = image.resize((576, 384), Image.Resampling.NEAREST)
            image.putpalette(rgb)
            frames.append(image)
    assert {132, 150, *range(133, 141)} <= shown, shown
    assert get('grounded') and value16('feet') == 720 and value16('worldX') == 1472
    if preview:
        frames[0].save('stage3c.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    print('210 PAL frames through stand, crouch, swat, jump lock and landing OK')


def trellis_trip(preview):
    """Use physical port 2 samples for the jump from the table to the sill and subsequent drop."""
    from xemu_smoke import street_keys
    game_start()
    frames, poses = [], set()
    for f in range(280):
        t = 4*(f//5)+min(3, f % 5)
        frame(255-street_keys(t, 'drop'), 255)
        pose = rrb()
        assert get('hp') == 9 and pose is not None
        if 116 <= pose < 124:
            poses.add(pose)
        y = value16('feet')
        if 78 <= t < 139:
            assert get('climbing') and value16('worldX') == 152
        elif 139 <= t < 143:
            assert get('climbing') and y == 500
        elif 143 <= t < 158:
            assert not get('climbing') and not get('grounded') and y < 500
        elif 168 <= t < 190:
            assert get('grounded') and y == 448
        elif 190 <= t < 200:
            assert not get('grounded') and not get('attack') and 448 < y < 496
        elif t >= 202:
            assert get('grounded') and y == 496 and value16('worldX') == 122
        if preview and t >= 45 and f % 2:
            image = snap(render=False).resize((640, 400), Image.Resampling.NEAREST)
            image.putpalette(rgb)
            frames.append(image)
    assert poses == set(range(116, 124))
    if preview:
        frames[0].save('stage4e-trellis.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    print('280 PAL frames through a jump, vine catch, climb, jump-off and drop OK')


def wall_trip(preview, delay=0):
    """Use real PAL input samples, including active-low fire 2."""
    game_start()
    setup(2808, 2676, 560)
    cpu.pc = s['loop']
    set_word('feet', 640)
    set_word('old', 640)
    frames, shown = [], set()
    for f in range(150):
        t = 4*(f//5)+min(3, f % 5)
        press = any(0 <= t-start < 4 for start in
                    (0, 10+delay, 27+delay, 44+delay, 61+delay))
        frame(255-8 if t < 99+delay else 255, 0 if press else 255)
        shown.add(rrb())
        if t == 9:
            assert get('wallTime') and value16('worldX') == 2808
        if t in (10+delay, 27+delay, 44+delay, 61+delay):
            assert get('lastWall') == (4 if t-delay in (10, 44) else 8)
            assert get('vy') == 246
        if preview and f % 2:
            frames.append(colour(snap(False)))
    assert get('grounded') and value16('feet') == 336 and get('hp') == 9
    assert 2832 <= value16('worldX') < 2892
    assert {84, 89, 90, 91, 92, 97, 98, 99} <= shown, shown
    if preview:
        frames[0].save('stage4e-alley.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    print(f'150 PAL frames through both wall grips and four kicks, delay {delay} OK')


assert bytes(m[8197:8202]) == b'\x9e8448'
def test_animation(preview):
    game_start()
    seen, reel = set(), []
    previous = None
    contacts = {False: 0, True: 0}
    for f in range(180):
        frame(255, 255)
        left = get('dir') == 255
        pos = rat_x(0)
        pose = get('foeFrame')
        assert not get('foeKind') and 50+8*left <= pose < 58+8*left
        seen.add(pose)
        screen = snap(False)
        x, y = rat_x(0)-value16('viewX'), coord('ratY', 0)-value16('viewY')-16
        crop = screen.crop((x, y, x+24, y+16)).tobytes()
        cel = files['FOES'][pose*512:pose*512+384]
        assert all(not ink or ink == pixel for ink, pixel in zip(cel, crop)), (pose, x, y)
        # Test the physical contact points, independently of the phase
        # calculation. The near and far feet swap support together.
        assert (cel.index(23) % 24 < 12) == left  # eye faces travel
        feet = crop[14*24:15*24]
        near, far = feet.index(6), feet.index(25)
        assert feet.count(6) == feet.count(25) == 3
        fore = (near < far) == left
        anchors = (pos+near, pos+far)
        if previous is not None:
            old_pos, old_left, old_fore, old_anchors, old_pose = previous
            if pos == old_pos:
                assert pose == old_pose
            elif left == old_left:
                assert pos-old_pos == (-2 if left else 2)
                assert pose != old_pose
                if fore == old_fore:
                    assert anchors == old_anchors, (pose, anchors, old_anchors)
                    contacts[left] += 1
        previous = pos, left, fore, anchors, pose
        if preview:
            reel.append(colour(screen).resize((640, 400), Image.Resampling.NEAREST))
    assert seen == set(range(50, 66)) and min(contacts.values()) >= 6, (seen, contacts)
    print('Stationary paw contacts across consecutive steps', contacts)
    if preview:
        reel[0].save('stage4e-rats.gif', save_all=True, append_images=reel[1:], duration=20, loop=0)
    # Force both clipped columns and the high-byte GOTOX at all sites.
    from verify_pots import DANGER
    for i, cx in enumerate(DANGER):
        for spent in (0, 1):
            m[s['spent']+i] = spent
            call('resetFalls')
            for offset in (*range(-12, 10), -280):
                left = cx+offset
                if not 0 <= left <= RIGHT:
                    continue
                top = 560+offset%8
                for field in ('viewX', 'camera'):
                    set_word(field, left)
                for field in ('viewY', 'cameraY'):
                    set_word(field, top)
                m[s['phase']] = 0
                set_word('coarseY', top & ~7)
                m[s['fineY']] = top%8
                call('streetTokens')
                call('drawDangerRRB')
                pot_rrb()
    print('Sixteen rat poses, actual FCM pixels, hazard slots and padding and clipped guards OK')


def street_trip(preview):
    """Check moving pot composites, the entire fold and the look-down return."""
    from xemu_smoke import projected_objects, street_keys
    from verify_route import route_keys
    verify_perf.check_raster(sys.modules[__name__])
    test_hud_edge()
    test_fire2()
    test_animation(preview)
    trellis_trip(preview)
    wall_trip(False)
    wall_trip(False, delay=11)
    frames = []
    motion = []
    roof = []
    for mode, duration in (('miss', 155), ('pot', 155), ('biscuit', 430), ('gate', 1011)):
        game_start()
        phases = set()
        dust = set()
        for f in range((duration*5)//4):
            t = 4*(f//5)+min(3, f % 5)
            if mode == 'gate':
                keys = route_keys(t)
            elif mode == 'miss':
                keys = street_keys(t, 'pot') if t < 96 else 0
            elif mode == 'biscuit' and t >= 340:
                keys = 2 if t < 395 else 0
            else:
                keys = street_keys(t, mode)
            frame(255-keys, 255)
            left, top, paws, _ = displayed()
            rrb()
            pot_rrb()
            if mode == 'gate':
                phases.add(get('escapeStep'))
                if preview and 627 <= t < 726 and f % 2 == 0:
                    roof.append(colour(snap(False)).resize((640, 400), Image.Resampling.NEAREST))
            elif mode == 'biscuit':
                phases.add(get('rewardPhase'))
                dust.add(get('rewardDust'))
            else:
                phases.add(get('potPhase'))
            if preview and mode == 'miss' and 65 <= t and f % 5 != 4:
                motion.append(colour(snap(False)).resize((640, 400), Image.Resampling.NEAREST))
            if t % 8 and not (120 <= t <= 134 or 875 <= t <= 891 or 305 <= t <= 325):
                continue
            overlays = projected_objects(m, s, left, top, files)
            for row in range(1, 25 if top == BOTTOM else 26):
                addr = row*STRIDE+FG
                for col in range(41):
                    pos = (left//8+col, top//8+row)
                    word = m.word(SCREEN+addr+2*col)
                    assert word == overlays.get(pos, m.word(PAGE+addr+2*col)), (mode, t, pos, hex(word))
            if preview and f % 5 == 0:
                frames.append(colour(snap(False)))
        if mode == 'miss':
            assert phases == set(range(49)) and get('hp') == 9, phases
        elif mode == 'pot':
            assert set(range(38)) <= phases and 48 in phases and get('hp') == 8, phases
        elif mode == 'biscuit':
            assert phases == set(range(12)) and dust == set(range(7)), (phases, dust)
            assert not get('covered') and not get('got', 20)
            assert not get('looking') and value16('feet') == 448
        else:
            assert phases == set(range(11)) and value16('worldX') > 1400
        assert bytes(m[COLLISION]) == files['L1COL']
        print(mode, 'all animation steps, PAL display, cache and HUD OK')
    if preview:
        roof[0].save('stage4e-roof.gif', save_all=True, append_images=roof[1:],
                     duration=[40]*(len(roof)-1)+[700], loop=0)
        motion[0].save('stage4e-pot.gif', save_all=True, append_images=motion[1:],
                       duration=[30]*(len(motion)-1)+[850], loop=0)
        frames[0].save('stage4e.gif', save_all=True, append_images=frames[1:], duration=175, loop=0)


def pot_trip():
    """Compare every rooftop and window stamp against the older actor cels."""
    from verify_pots import SITES
    from xemu_smoke import projected_objects

    game_start()
    playable = [site for site in SITES if site[0] < PLAY_WIDTH]
    assert len(playable) == 12 and playable == SITES[:12]
    for i, (cx, top, floor) in enumerate(playable):
        left = min(RIGHT, max(0, cx-160))
        # Follow the drop, including the 248-pixel fall from the higher roof.
        setup(cx-16, left, top-64)
        set_word('feet', top)
        m[s['phase']] = 0
        m[s['face']] = 0
        for t in range(32):
            if t:
                m[s['attack']] = int(t == 1)
                call('streetActions')
            phase = get('rewardPhase')
            airborne = get('covered', i)
            y = top if airborne else floor
            if phase and airborne:
                assert get('rewardIndex') == i
                y += 4*get('clayFall', phase)
            set_word('cameraY', min(BOTTOM, y-64))
            call('render')
            x0, y0, _, _ = displayed()
            overlays = projected_objects(m, s, x0, y0, files)
            for row in range(1, 25 if y0 == BOTTOM else 26):
                for col in range(41):
                    pos = (x0//8+col, y0//8+row)
                    off = row*STRIDE+FG+2*col
                    word = m.word(SCREEN+off)
                    assert word == overlays.get(pos, m.word(PAGE+off)), (i, phase, pos)
            # Sample opaque pixels in the final character cells, except
            # where the freshly revealed biscuit takes priority.
            pose = 47 if airborne else 48 if phase else 49
            cel = files['FOES'][pose*512:pose*512+384]
            for j, ink in enumerate(cel):
                if not ink:
                    continue
                x = cx-12+j%24+(4 if airborne and phase else 0)
                v = y-16+j//24
                off = (v//8-y0//8)*STRIDE+FG+2*(x//8-x0//8)
                word = m.word(SCREEN+off)
                if 0x1568 <= word < 0x15f8:
                    assert not airborne
                    continue
                assert m[word*64+v%8*8+x%8] == ink, (i, t, x, v, word)
            if t and not phase:
                break
        assert not get('covered', i) and not phase
    print('All 12 playable pots, falling pixels, landing heights, shards and screen words OK')


if '--pots' in sys.argv:
    pot_trip()
    sys.exit(0)


def cellar_trip():
    from xemu_smoke import street_keys
    sys.path.insert(0, str(root/'assets/source'))
    import cellar

    game_start()
    setup(1042, 910)
    call('render')
    source = cellar.room()
    assert files['LOOT'][164*64:LOOT_FRAMES[1]] == cellar.pack()
    old = bytes(m[s['rats']:s['rats']+32])
    m[s['keys']] = 2
    call('sampleInput')
    call('tick')
    assert get('inCellar') and value16('worldX') == 268 and value16('feet') == 608
    assert (value16('outsideX'), value16('outsideCamera')) == (1042, 910)

    def verify_room():
        call('render')
        check_hud()
        expected = source.copy()
        for i, pos in enumerate(((104,112), (192,64), (64,160))):
            if not get('goldTaken', i):
                expected.paste(cellar.fish(get('timer')//8 % 4), pos)
        # Reconstruct from the actual output words and the DMA-filled atlas.
        actual = Image.new('L', (320, 192))
        for row in range(24):
            for col in range(40):
                word = m.word(SCREEN+(row+1)*STRIDE+FG+col*2)
                assert 0x1000 <= word < 0x1120
                actual.paste(Image.frombytes('L',(8,8),bytes(m[64*word:64*word+64])), (8*col,8*row))
        assert actual.tobytes() == expected.tobytes()
        assert rrb() is not None and bytes(m[s['rats']:s['rats']+32]) == old

    verify_room()
    stops = {604: (608, 0), 653: (648, 250), 693: (696, 500),
             730: (GROUND, 750), 890: (608, 750)}
    for t in range(597, 893):
        tick(street_keys(t,'cellar-back'))
        if t in stops:
            assert get('inCellar') and get('grounded')
            assert (value16('feet'), value16('points')) == stops[t]
            verify_room()
    assert value16('points') == 750 and value16('timeLeft') == 383
    assert [get('goldTaken', i) for i in range(3)] == [1,1,1]
    m[s['keys']] = 2
    call('sampleInput')
    call('tick')
    assert not get('inCellar') and value16('worldX') == 1042 and camera() == 910
    assert value16('feet') == GROUND and get('grounded')
    call('render')
    check_hud()
    assert get('hurt') and m.last_rect == (910//8, BOTTOM//8)
    for k in (0,2):
        m[s['keys']] = k
        call('sampleInput')
        call('tick')
    assert get('inCellar')
    old = bytes(m[s['rats']:s['rats']+32])
    verify_room()
    assert value16('points') == 750
    set_word('timeLeft', 1)
    m[s['subSecond']] = 39
    tick(0)
    assert get('state') == 4 and get('lives') == 2
    tick(16)
    call('render')
    assert not get('inCellar') and get('goldTaken') and value16('points') == 750
    call('reset')
    assert not any(get('goldTaken', i) for i in range(3))
    print('Cellar room pixels, jumps, three golden fish, return, re-entry and timeout OK')


if '--cellar' in sys.argv:
    cellar_trip()
    sys.exit(0)


def guide_trip():
    """Exercise all encounters and reconstruct Toffi from physical FCM words."""
    game_start()
    raw = files['AMISNEAK'][44*1024+64:44*1024+64+16*34*26]
    art = [raw[i:i+884] for i in range(0, len(raw), 884)]
    assert len(set(art)) == 16 and all(len(a) == 884 for a in art)
    seen = set()
    for site, (start, mid, end) in enumerate(((64,120,208), (3712,3768,3824))):
        left = max(0, start-48)
        setup(start-55, left, 528)
        call('stepGuide')
        assert not any(get('guideTime', i) for i in range(4))
        set_word('worldX', start-54)
        if not site:
            for timer in range(0, 64, 8):
                m[s['timer']] = timer
                call('render')
                seen.add(get('guidePose'))
        previous = start, 696
        # Reconstruct the cat from screen words, including fifth column
        # and bank transition. Other layers can later obscure those tiles.
        for t in range(177):
            if t == 116:
                set_word('cameraY', 568)
                call('stepGuide')
                assert get('guideTime', site) == 116
                set_word('cameraY', 528)
            if t == 60:
                for _ in range(24):
                    call('stepGuide')
                assert get('guideTime', site) == 60
                set_word('worldX', mid-30+256)
                set_word('feet', 640)
                call('stepGuide')
                assert get('guideTime', site) == 60
                set_word('worldX', mid-30)
            if site == 0 or t in (0, 16, 23, 30, 39, 44, 60, 75, 90, 101, 108, 114, 115, 117, 150, 158, 166, 173, 176):
                call('render')
                assert bool(get('guideShown')) == (t < 176), (site, t)
                if t < 176:
                    pose = get('guidePose')
                    seen.add(pose)
                    x, y = value16('guideX'), value16('guideFeet')
                    if site == 0:
                        assert 0 <= x-previous[0] <= 4 and abs(y-previous[1]) <= 6, (t, x, y)
                        previous = x, y
                    if t <= 16 or 44 <= t <= 80 or t >= 108:
                        assert (x, y) == ((start,696) if t <= 16 else
                                          (mid,640) if t < 108 else (end,584)), (site,t,x,y)
                    for i, pixel in enumerate(art[pose]):
                        if not pixel:
                            continue
                        u, v = (x % 8)+i%34, (y-26)%8+i//34
                        glyph = guide_words[(v//8)*5+u//8]
                        actual = m[64*glyph+(v%8)*8+u%8]
                        assert pixel == actual, (site,t,i,x,y,pose,actual,pixel)
            assert get('guideTime', site) == t
            call('stepGuide')
        assert sum(get('guideTime', i) for i in range(4)) == 176
        assert get('hp') == 9 and value16('points') == 0
    call('spawn')
    assert all(get('guideTime',i) == 0 for i in range(4))
    print('Two Toffi routes, two landings per visit, waiting, exit and retry OK')

    # Scroll past the tea stall at both edges. Compare every visible
    # opaque pixel and check the boundary tokens after clipping.
    for offset in (-33, -32, -27, -24, -16, -5, 0, 290, 300, 312, 315, 319, 320):
        left = 3712-offset
        setup(left+100, left, BOTTOM)
        m[s['timer']] = 16
        image = snap()
        for i, pixel in enumerate(art[2]):
            x = offset+i%34
            if pixel and 0 <= x < 320:
                assert image.getpixel((x, 670-BOTTOM+i//34)) == pixel, (offset, x, i)
    print('Toffi at both edges and adjacent RRB tokens OK')

    # Play a real approach using PAL controls. Pause once at the table.
    game_start()
    reel = []
    for f in range(340):
        t = 4*(f//5)+min(3, f%5)
        step = t-40
        keys = 8 if 0 <= step < 39 or 75 <= step < 104 else 0
        if step in (20, 75, 123):
            keys |= 1
        if 16 <= step <= 40 and step%10 < 4:
            keys |= 16
        frame(255-keys, 255)
        if get('guideShown'):
            seen.add(get('guidePose'))
        if f%4 == 0:
            reel.append(colour(snap(False)).resize((640,400), Image.Resampling.NEAREST))
        if 0 < get('guideTime') < 176:
            assert get('guideShown'), (t, get('guideTime'), value16('viewY'))
    reel[0].save('stage4e-toffi.gif', save_all=True, append_images=reel[1:],
                 duration=80, loop=0)
    # The first second at rest now includes the leftward hop and contact.
    assert seen == {*range(18), 21, 22}, sorted(seen)
    assert get('guideTime') == 176 and get('hp') == 9, (get('guideTime'), get('hp'))
    print('All 16 shop poses plus the greeting, PAL approach and return to the window OK')


if '--toffi' in sys.argv:
    guide_trip()
    sys.exit(0)


def alley_trip():
    """Follow the guide without patching his timers or either actor's pose."""
    from verify_route import route_keys, HALF
    art = files['AMISNEAK'][44*1024+64:44*1024+64+21*884]
    game_start()
    for site in range(PLAY_WIDTH//2048):
        base = site*2048
        tall = site%2
        setup(base+664, base+532, 524)
        cpu.pc = s['loop']
        set_word('feet', 640)
        set_word('old', 640)
        frames, contacts, visible, poses = [], [], set(), set()
        end = 128 if tall else 96
        roof = 336 if tall else 472
        for f in range(205 if tall else 165):
            t = 533+4*(f//5)+min(3, f%5)
            frame(255-route_keys(t+HALF*tall), 255)
            phase = get('alleyTime', site)
            if get('guideShown'):
                pose = get('guidePose')
                poses.add(pose)
                x, y = value16('guideX')-base, value16('guideFeet')
                assert 736 <= x <= 750 or (x <= 790 and y <= roof)
                if pose in (18, 19, 20):
                    assert x == (750 if pose == 18 else 736)
                    if not contacts or contacts[-1] != x:
                        contacts.append(x)
                if pose == 11:
                    assert (x, y) == (790, roof)
                visible.add(phase)
                for i, pixel in enumerate(art[884*pose:884*(pose+1)]):
                    if not pixel:
                        continue
                    u, v = x%8+i%34, (y-26)%8+i//34
                    if 8 <= y-26+i//34-(value16('viewY') & ~7) < 208:
                        glyph = guide_words[(v//8)*5+u//8]
                        assert m[64*glyph+(v%8)*8+u%8] == pixel, (phase, pose, x, y)
            if site < 2 and f%2 == 0:
                frames.append(colour(snap(False)).resize((640,400), Image.Resampling.NEAREST))
        print('Alley', site+1, 'contacts', contacts, 'poses', sorted(poses),
              'hidden phases', sorted(set(range(end))-visible))
        assert visible == set(range(end))
        assert contacts == [750, 736]*(1+tall)
        assert not get('guideShown') and get('alleyTime', site) == end
        assert sum(get('alleyTime', i) for i in range(2)) == end
        assert get('helloTicks') == 80 and not get('ventTicks')
        assert value16('feet') == roof and get('hp') == 9
        if frames:
            frames[0].save('stage4e-guide-%d.gif' % (site+1), save_all=True,
                           append_images=frames[1:], duration=40, loop=0)
        call('spawn')
        assert not any(get('alleyTime', i) for i in range(4))
        # A player who stops on the deck must not miss the next kick.
        set_word('worldX', base+724)
        for feet, expected in ((640, 44), (520, 76 if tall else end),
                               (500, end), (640, end)):
            set_word('feet', feet)
            for _ in range(140):
                call('stepGuide')
            assert get('alleyTime', site) == expected
        call('spawn')


if '--guide' in sys.argv:
    alley_trip()
    sys.exit(0)


def dodge_trip():
    """Render a full PAL roof dodge, including the stand-up after landing."""
    game_start()
    slot = 3
    x, floor = coord('ratStart', slot)-30, 472
    setup(x, x-132, floor-116)
    set_word('feet', floor)
    call('render')
    cpu.pc = s['loop']
    frames = []
    for f in range(130):
        # Wait ten simulation ticks, hold through the return, then stand.
        down = 12 <= f < 115
        frame(253 if down else 255, 255)
        left, top, paws, dx = displayed()
        bird_y = coord('ratY', slot)-top
        assert get('hp') == 9 and value16('worldX') == x
        assert paws-top == 116 and not get('looking')
        assert 24 <= bird_y <= 200 and 0 <= rat_x(slot)-left <= 296
        assert bool(get('ducked')) == down
        if not f % 2:
            im = snap(False)
            im.putpalette(rgb)
            frames.append(im.resize((640,400), Image.Resampling.NEAREST))
    assert get('foePhase', slot) == 104 and not get('ducked')
    frames[0].save('stage4e1-dodge.gif', save_all=True, append_images=frames[1:],
                   duration=40, loop=0)
    print('Roof dive, full turn and safe stand-up in 130 PAL frames OK')


if '--dodge' in sys.argv:
    dodge_trip()
    sys.exit(0)


def perch_trip():
    """Check the actual FCM pixels before and after each flight."""
    game_start()
    examples = []
    for slot in range(PLAY_WIDTH//256):
        if get('foeKind',slot) != 2:
            continue
        x, y = coord('ratStart',slot), coord('ratY',slot)
        surface = {696:GROUND, 448:584, 424:472, 288:336}[y]
        left, top = x-144, min(BOTTOM, surface-176)
        setup(x-40, left, top)
        set_word('feet',surface)
        for t in (0, 27, 84):
            if t:
                if t == 27:
                    cpu.x = slot
                    call('noticeFoe')
                approach, bank = (57, 72) if y == 448 else (26, 57)
                for _ in range(approach if t == 27 else bank):
                    call('updateFoes')
            assert get('foePhase',slot) == t
            im = snap()
            if t == 0:
                examples.append(im.crop((80,y-top-32,208,y-top+56)))
            if t == 27:
                assert coord('ratY',slot) == surface-18
                continue
            assert rat_x(slot) == x and coord('ratY',slot) == y
            pose = get('foeFrame',slot)
            assert pose in (16,22)
            stamp = files['FOES'][512*pose:512*pose+384]
            for i, pixel in enumerate(stamp):
                if pixel:
                    assert im.getpixel((x-left+i%24, y-top-16+i//24)) == pixel, (slot, t, i)
    assert len(examples) == 6
    strip = Image.new('L', (384,88))
    for j in range(3):
        strip.paste(examples[j], (128*j,0))
    colour(strip).resize((1152,264), Image.Resampling.NEAREST).save('stage4e-perches.png')
    print('All six crows rendered on their perches before and after a dive OK')


if '--perches' in sys.argv:
    perch_trip()
    sys.exit(0)


def foe_clip_trip():
    """Check the camera edge independently of the compositor's line counters."""
    game_start()
    # Full street renderer, including HUD mask, RRB tokens and fine scroll.
    # A stationary window crow straddles the HUD at camera Y=432.
    for top in (*range(424, 441), *range(232, 257)):
        setup(1460, 1280, top)
        set_word('feet', top+108)
        image = snap()
        assert (rat_x(5), coord('ratY', 5)) == (1456, 448)
        for i, pixel in enumerate(files['FOES'][16*512:16*512+384]):
            y = 432-top+i//24
            if pixel and 8 <= y < 200:
                assert image.getpixel((176+i%24, y)) == pixel, (top, i)

    # Real patrols on the three other maps. Isolate the drawSection
    # compositor against a blank tile and cover every source row, including
    # non-aligned heights reached during dives. Preserve both HUD spans.
    for world, slot, x in ((1, 5, 1420), (2, 10, 2716), (4, 10, 2764)):
        cpu.a = world
        call('startWorld')
        assert (rat_x(slot), coord('ratY', slot)) == (x, 584)
        for j in range(24):
            if j != slot:
                m[s['ratHi']+j] = 255
        m[s['got']:s['got']+46] = [1]*46
        m[s['section']] = x//512
        set_word('paddedX', (x & ~7)-24)
        set_word('coarseY', BOTTOM)
        m[0x40000:0x40040] = bytes(64)
        for height in range(8, 32):
            m[s['drawnFoes']] = 0
            m[s['ratY']+slot] = (BOTTOM+height) % 256
            m[SCREEN:SCREEN+PAGE_BYTES] = pack('<H', 0x1000)*(PAGE_BYTES//2)
            guards = m[SCREEN:SCREEN+STRIDE+FG]
            call('drawSection')
            assert m[SCREEN:SCREEN+STRIDE+FG] == guards
            assert get('drawnFoes') == int(height > 8), (world, height)
            if height == 8:
                continue
            pose = get('foeFrame', slot)
            bank, offset = ('FOES', pose) if world == 2 else ('HOME', pose-50)
            assert 0 <= offset < (66 if world == 2 else 16)
            pixels = files[bank][offset*512:offset*512+384]
            expected = Image.new('L', (32, 32))
            expected.paste(Image.frombytes('L', (24,16), pixels), (x%8, height-16))
            for line in range(8, 32):
                start = SCREEN+line//8*STRIDE+FG
                actual = bytearray()
                for col in range(4):
                    addr = 64*m.word(start+2*col)+8*(line%8)
                    actual.extend(m[addr:addr+8])
                assert actual == expected.crop((0,line,32,line+1)).tobytes(), (world, height, line)
    print('Four worlds: clipped foes, HUD guards and both vertical edges OK')


if '--foe-clip' in sys.argv:
    foe_clip_trip()
    sys.exit(0)


def loot_trip():
    """Check visible phases, slot ownership, collection and stale glyphs."""
    game_start()
    examples = (0, 30, 20)
    reel = [Image.new('L', (3*48, 36)) for _ in range(4)]
    active = [slot for slot in ITEMS if coord('fishX',slot) < PLAY_WIDTH]
    assert len(active) == 23
    for slot in active:
        x, y = coord('fishX', slot), coord('fishY', slot)
        left = min(RIGHT, max(0, x-144))
        top = min(BOTTOM, y-88)
        setup(left+32, left, top)
        set_word('feet', top+144)
        for name in ('rats','ratHi'):
            m[s[name]:s[name]+32] = [255]*32
        if slot in BISCUITS:
            m[s['timer']] = 8
            m.motion.clear()
            call('render')
            assert (slot,1) not in m.motion
            m[s['covered']+get('biscuitPot', slot-20)] = 0
        start = (0x1568+2*slot if slot < 20 else 0x1590+4*(slot-20))
        pos = SCREEN+(y-top)//8*STRIDE+FG+(x-left)//4
        for phase in (0,1,2,3,0):
            previous = get('lootPhase',slot)
            m[s['timer']] = 8*phase
            m.motion.clear()
            call('render')
            assert m.word(pos) == start and m.word(pos+2) == start+1
            if slot >= 20:
                assert m.word(pos+STRIDE) == start+2 and m.word(pos+STRIDE+2) == start+3
            assert get('lootPhase',slot) == phase and m.motion.count((slot,phase)) == (phase != previous)
            m.motion.clear()
            call('render')
            assert not m.motion
            if slot in examples:
                # Game pixels only. The three crops show the actual
                # backgrounds that emerge between turns of the coil.
                dy = y-top - (15 if slot < 20 else 10)
                frame = snap(False).crop((x-left-16,dy,x-left+32,dy+36))
                reel[phase].paste(frame,(48*examples.index(slot),0))
        m[s['got']+slot] = 1
        m[s['timer']] = 8
        m.motion.clear()
        call('render')
        assert (slot,1) not in m.motion and m.word(pos) != start
    frames = [colour(f).resize((864,216),Image.Resampling.NEAREST) for f in reel]
    frames[0].save('stage4e-loot.gif', save_all=True, append_images=frames[1:], duration=200, loop=0)
    print('Four poses, selective DMA, stationary removal and wraparound in all 23 playable slots OK')


if '--loot' in sys.argv:
    loot_trip()
    sys.exit(0)


def prop_trip():
    """Compare rendered object pixels and release of temporary glyph slots."""
    from xemu_smoke import projected_objects

    game_start()
    for quarter in range(PLAY_WIDTH//2048):
        for i, (offset, y, width, height) in enumerate(((616, 672, 32, 24),
                                                       (984, 688, 40, 8),
                                                       (1880, 688, 72, 8))):
            x = quarter*2048+offset
            setup(x, min(RIGHT, x-144))
            for name in ('rats', 'ratHi'):
                m[s[name]:s[name]+32] = [255]*32
            addr = s['lidTicks']+2*quarter+i-1 if i else s['cartonFrame']+quarter
            samples = {}
            for t in ((0, *range(10, -1, -1)) if i else (0, 1, 2, 3, 0)):
                m[addr] = t
                call('render')
                left, top, _, _ = displayed()
                overlays = projected_objects(m, s, left, top, files)
                pixels = bytearray()
                for v in range(y//8, (y+height)//8):
                    for u in range(x//8, (x+width)//8):
                        off = (v-top//8)*STRIDE+FG+2*(u-left//8)
                        actual = m.word(SCREEN+off)
                        assert actual == overlays.get((u, v), m.word(PAGE+off)), (x, t, u, v)
                        pixels.extend(m[64*actual:64*(actual+1)])
                pose = (0, 1, 1, 2, 2, 3, 3, 3, 3, 2, 1)[t] if i else t
                assert samples.setdefault(pose, bytes(pixels)) == pixels, (x, t, pose)
            assert len(set(samples.values())) == 4, (x, y)
    print('Two cartons and four lids, all frame transitions and restoration OK')


if '--props' in sys.argv:
    prop_trip()
    sys.exit(0)


def resident_trip():
    """Check torso contrast over the real glass at every occupied window."""
    from xemu_smoke import projected_objects

    game_start()
    poses = 0
    samples = {}
    for i in range(s['sceneHigh']-s['sceneX']-32):
        if get('sceneRate', i) != 4 or get('sceneMask', i) != 15:
            continue
        x = (get('sceneX', i)+256*get('sceneHigh', i))*8
        y = get('sceneY', i)*8
        if x >= PLAY_WIDTH:
            continue  # Reserved animation slots outside the live map.
        glass = street.crop((x, y, x+48, y+32))
        # Test all ten visible poses against each background. A dark
        # window and a lit one also get full display-list comparisons.
        for t in range(3, 13):
            data = files['FOES']
            pos = 71*512+64*(get('sceneFirst', i)+t)
            pose = Image.new('L', glass.size)
            for k in range(pos+1, pos+data[pos], 4):
                u, v, address = unpack_from('<BBH', data, k)
                glyph = Image.frombytes('L', (8, 8), data[address:address+64])
                pose.paste(glyph, (8*u, 8*v))
            for v in range(16, 23):
                assert sum(0 != pose.getpixel((u, v)) != glass.getpixel((u, v))
                           for u in range(13, 20)) >= 6, (i, t, v)
            poses += 1
        samples.setdefault(glass.getpixel((16, 20)), (x, y, get('sceneDelay', i)))
    assert poses == 120 and len(samples) >= 2
    panels = []
    for x, y, delay in list(samples.values())[:2]:
        left, top = x-128, y-112
        setup(left+40, left, top)
        set_word('feet', y+32)
        panel = []
        for t in range(7, 23):  # Open the looping preview in mid-wave.
            m[s['timer']] = ((t-delay) & 15)*16
            call('render')
            projected_objects(m, s, left, top, files)
            panel.append(snap(False).crop((104, 48, 200, 160)))
        panels.append(panel)
    frames = []
    for a, b in zip(*panels):
        page = Image.new('L', (192, 112))
        page.paste(a, (0, 0))
        page.paste(b, (96, 0))
        frames.append(colour(page).resize((768, 448), Image.Resampling.NEAREST))
    frames[0].save('stage4e-windows.gif', save_all=True, append_images=frames[1:],
                   duration=400, loop=0)
    print('120 resident poses on lit and dark glass, two full projection cycles OK')


if '--residents' in sys.argv:
    resident_trip()
    sys.exit(0)


def ambience_trip():
    """Play the approach, then examine fixed cameras across a full clock cycle."""
    from xemu_smoke import projected_objects

    def capture():
        left, top, _, _ = displayed()
        projected_objects(m, s, left, top, files)
        return colour(snap(False)).resize((640, 400), Image.Resampling.NEAREST)

    game_start()
    clocks, flight = set(), []
    # The cradle route now passes above this flock. Walk up to it on
    # the pavement and stay at the bench for the whole takeoff sequence.
    setup(392, 240)
    no_rats()
    cpu.pc = s['loop']
    for f in range(210):
        frame(255-(8 if f < 20 else 0), 255)
        clocks.add(get('birdTime'))
        assert not get('birdTime', 1)
        if f % 2 == 0:
            flight.append(capture())
    assert clocks == set(range(145)) and get('hp') == 9, (
        min(clocks), max(clocks), value16('worldX'), value16('feet'), get('hp'))
    flight[0].save('stage4e-pigeons.gif', save_all=True, append_images=flight[1:],
                   duration=40, loop=0)
    print('Flight OK')
    for half in (0, 1):
        setup(2048*half+520)
        assert not value16('birdTime')
        set_word('feet', 528)
        call('startleBirds')
        assert not value16('birdTime')
        set_word('feet', GROUND)
        for i in range(160):
            call('startleBirds')
        assert get('birdTime', 4*half) == 144 and not get('birdTime', 1-half)
    panels = []
    for x, left, top, feet in ((48, 0, 568, 744), (1042, 816, 568, 744),
                               (1168, 1064, 568, 696), (1384, 1184, 432, 528)):
        game_start()
        setup(x, left, top)
        set_word('feet', feet)
        m[s['phase']] = 0
        panel = []
        for t in range(0, 256, 4):
            m[s['timer']] = t
            call('render')
            panel.append(capture())
        panels.append(panel)
        print('Camera OK', left, top)
    views = []
    for tiles in zip(*panels):
        page = Image.new('RGB', (1280, 800))
        for i, tile in enumerate(tiles):
            page.paste(tile, (640*(i % 2), 400*(i//2)))
        views.append(page)
    views[0].save('stage4e-street.gif', save_all=True, append_images=views[1:],
                  duration=100, loop=0)


if '--ambience' in sys.argv:
    ambience_trip()
    sys.exit(0)


# The older named diagnostic trips below use the historical street.
# The current route has mandatory walls and a different set of landings.
if not set(sys.argv[1:])-{'--quick'} or '--preview' in sys.argv or '--street' in sys.argv:
    street_trip('--preview' in sys.argv)
    sys.exit(0)
if '--perf' in sys.argv or '--perf-full' in sys.argv:
    verify_perf.run(sys.modules[__name__])
    sys.exit(0)
if '--preview' in sys.argv or '--nap-preview' in sys.argv or len(sys.argv) == 1:
    nap_trip('--preview' in sys.argv or '--nap-preview' in sys.argv)
if '--nap-preview' in sys.argv:
    sys.exit(0)
if '--preview' in sys.argv or '--life-preview' in sys.argv or len(sys.argv) == 1:
    life_trip('--preview' in sys.argv or '--life-preview' in sys.argv)
if '--life-preview' in sys.argv:
    sys.exit(0)
score_preview = '--score-preview' in sys.argv or '--pickup-preview' in sys.argv
if '--preview' in sys.argv or score_preview or len(sys.argv) == 1:
    pickup_trip('--preview' in sys.argv or score_preview)
if score_preview:
    sys.exit(0)
if '--preview' in sys.argv or '--crow-preview' in sys.argv or len(sys.argv) == 1:
    crow_trip('--preview' in sys.argv or '--crow-preview' in sys.argv)
if '--crow-preview' in sys.argv:
    sys.exit(0)
if '--preview' in sys.argv or '--enemy-preview' in sys.argv or len(sys.argv) == 1:
    enemy_trip('--preview' in sys.argv or '--enemy-preview' in sys.argv)
if '--enemy-preview' in sys.argv:
    sys.exit(0)
if '--preview' in sys.argv or '--sneak-preview' in sys.argv or len(sys.argv) == 1:
    sneak_trip('--preview' in sys.argv or '--sneak-preview' in sys.argv)
if '--sneak-preview' in sys.argv:
    sys.exit(0)
trellis_trip('--preview' in sys.argv or '--trellis-preview' in sys.argv)
if '--trellis-preview' in sys.argv:
    sys.exit(0)
wall_trip(False)
wall_trip('--preview' in sys.argv or '--wall-preview' in sys.argv, delay=11)
if '--wall-preview' in sys.argv:
    sys.exit(0)
verify_perf.check_raster(sys.modules[__name__])
test_hud_edge()
test_fire2()
game_start()
print('Cold cache, projection and pinned HUD and collectibles OK')
frame(239, 255)
assert get('state') == 1
frame(255, 0)
assert value16('feet') == GROUND-11
frame(255, 255)
setup()
tick(0)
colour(snap()).resize((960, 600), 0).save('Heimweg.png')
# A fast run at street level. Jump from just before each puddle.
# In streets 3 and 6 launch again to clear the bin on the far side.
goal = PLAY_WIDTH-48
for x in range(0, goal, 2):
    block, local = divmod(x, SECTION)
    jump = local == 300 or (block in (2, 5) and local == 408)
    tick(8 | (16 if x % 18 == 0 else 0) | int(jump))
    assert value16('worldX') == x+2, (x, value16('feet'))
assert get('state') == 5 and get('hp') == 9 and not get('score')
assert camera() == RIGHT and any(rat_x(i) == 65535 for i in range(16))


def restart():
    # Release the controls, then exercise the actual joystick edge and
    # the complete refresh after previously displaying a distant page.
    tick(0)
    call('render')
    check_hud()
    prior = m.tile_count
    cpu.pc = s['loop']
    if get('state') == 5:
        frame(239, 255)
        assert get('state') == 5 and get('nextDelay') == 123
        m[s['menuRequest']] = 5  # M cancels the intermission
        m.last_rect = None
    frame(239, 255)
    assert m.tile_count == prior + 41*24
    assert m[0xd011] == 0x1b and not get('resumeDisplay')
    assert get('room') == camera() == 0 and value16('cameraY') == BOTTOM
    assert get('state') == 0
    frame(239, 255)  # Holding fire must not skip the selection.
    assert get('state') == 0
    frame(255, 255)
    frame(239, 255)
    assert get('state') == 1 and get('hp') == 9 and get('lives') == 3 and get('score') == 0
    assert not get('treats') and not get('coils') and not value16('points')
    assert value16('timeLeft') == 390 and not get('rested')
    assert all(not get('got', i) for i in ITEMS)
    assert all(rat_x(i) == coord('ratStart', i) for i in range(16))


restart()
# Exercise the full game-over path on the last life. life_trip covers
# the intermediate prompt and the protected street restart.
m[s['lives']] = 1
for _ in range(1000):
    tick(8 if value16('worldX') < 320 else 0)
    if get('state') != 1:
        break
assert get('state') == 3 and not get('hp') and not get('lives')
restart()

# Cross all seven boundaries in each direction without stopping. Keep
# the puddles harmless to isolate tracking and persistence from damage.
no_rats()
m[s['got']+1] = 1
m[s['score']] = 1
for key, positions in [(8, range(2, goal, 2)), (4, range(goal-4, -1, -2))]:
    for pos in positions:
        old = camera()
        m[s['hurt']] = 2
        block, local = divmod(value16('worldX'), SECTION)
        jump = block in (2, 5) and local == (408 if key == 8 else 484)
        tick(key | int(jump))
        assert value16('worldX') == pos and value16('cameraY') == BOTTOM, (key, pos)
        centre = pos+12-camera()
        if key == 8:
            assert 0 <= camera()-old <= 4
            if pos <= 180:
                assert camera() == 0
            elif 260 <= pos <= RIGHT+132:
                assert centre == 144
        else:
            assert 0 <= old-camera() <= 4
            if pos >= RIGHT+100:
                assert camera() == RIGHT
            elif 164 <= pos <= RIGHT:
                assert centre == 176
        assert get('hurt') == 1 and get('got', 1) and get('score') == 1
        assert all(rat_x(i) == 65535 for i in range(16))
    assert camera() == (RIGHT if key == 8 else 0)
setup(4*SECTION-6, 4*SECTION-154)
tick(8+32)
for _ in range(3):
    tick(8)
assert get('room') == 4 and value16('worldX') == 4*SECTION+2 and value16('feet') == GROUND-38
for _ in range(32):
    tick(0)
assert camera() == 4*SECTION-154 and get('pan') == 0
print('Camera tracking, reverse, limits, persistent state and airborne transition OK')

# Take the two low awnings in each block to reach all ten fish.
setup()
views = Image.new('RGB', (640, 800))
for room in range(8):
    assert get('room') == room
    for x in range(0, min(SECTION, goal-room*SECTION), 2):
        jump = x in (44, 146, 300) or (room in (2, 5) and x == 408)
        tick(8 | (16 if x % 18 == 0 else 0) | int(jump))
        assert value16('worldX') == room*SECTION+x+2
        if x == 192:
            views.paste(colour(snap()), (320*(room % 2), 200*(room//2)))
            assert get('got', room) and get('hp') == 9
    assert get('score') == room+2+int(room >= 4) and get('hp') == 9
assert get('state') == 5 and camera() == RIGHT
call('render')
check_hud()
views.save('Street.png')
views.resize((1280, 1600), 0).save('Spielbilder.png')
print('Ten fish, full health, goal and restart OK')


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
setup(146)
no_rats()
set_word('feet', 696)
for key, p in [(8, 18), (0, 19), (0, 19), (0, 19), (0, 19), (8, 18), (8, 20), (0, 21)]:
    tick(key)
    assert not get('grounded') and not get('jumping') and pose() == p
for _ in range(3):
    tick(0)
assert get('grounded') and pose() == 10
print('Walk-off without a false jump pose OK')


# Pixel oracle. Paste the raw sprites and icons at their world positions on a
# crop of the original street. Pillow clips each sprite to the visible area.

def enemy_pixels(i):
    kind, phase = get('foeKind', i), get('foePhase', i)
    left = get('dir', i) == 255
    if not kind:
        pose = 50 + 8*left + ((-1-rat_x(i)//2 if left else rat_x(i)//2) % 8)
        return bytes(192) + files['FOES'][pose*512:pose*512+384]
    if 120 <= phase < 240:
        pose = 31 + (phase//8 % 4) + 4*left + 8*(kind == 2)
    elif phase == 240:
        pose = (4 + 8*left if kind == 1 else 18 + 6*left) + get('timer')//4 % 4
    elif kind == 1:
        if 1 <= phase <= 12:
            pose = 2 + phase//4 % 2
        elif 13 <= phase <= 60:
            pose = 4 + phase//4 % 4
        else:
            pose = get('timer')//16 % 2
        pose += 8*left
    else:
        pose = 16 + 6*left
        if 1 <= phase <= 12:
            pose += 1
        elif 44 <= phase <= 53:
            pose = 29 if 47 <= phase <= 50 else 28 + 2*left
        elif 13 <= phase < 84:
            pose += 2 + phase//2 % 4
    return bytes(192) + files['FOES'][pose*512:pose*512+384]


def compare(cat=0):
    left, top = camera(), value16('cameraY')
    expected = backdrop(left, top)
    front = street.crop((left, top, left+320, top+200))
    expected.paste(front, (0, 0), front.point(alpha))

    def overlay(actor, x, y):
        expected.paste(actor, (x-left, y-top), actor.point(lambda i: 255 if i else 0))

    for slots, art, key in ITEM_FRAMES[get('timer')//8 % 4]:
        for i in slots:
            if get('got', i) or (i in BISCUITS and get('covered', get('biscuitPot',i-20))):
                continue
            for part in range(len(art)//64):
                offset = 64*part
                stamp = Image.frombytes('L', (8, 8), art[offset:offset+64])
                stamp = stamp.point(lambda p: 0 if p == key else p)
                overlay(stamp, coord('fishX', i)+8*(part%2), coord('fishY', i)+8*(part//2))
    for room in range(8):
        for i in (room*2+1, room*2):
            if rat_x(i) != 65535:
                actor = Image.frombytes('L', (24, 24), enemy_pixels(i))
                overlay(actor, rat_x(i), coord('ratY', i)-24)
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
        set_word('feet', 688+dy)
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
# New poses use the same clipping, offsets and blink path. Exercise
# every interval boundary and verify that a repeated pose costs no DMA.
for i in range(32):
    setup(272, scroll=5)
    no_rats()
    m[s['grounded']] = 0
    m[s['attack']] = int(i >= 16)
    m[s['face']] = 5 if i & 8 else 0
    m[s['lastWall']] = 4 if i & 8 else 8
    phase = i % 8
    if phase < 5:
        m[s['wallAge']] = (1, 4, 8, 12, 16)[phase]
    else:
        m[s['kickTicks']] = (13, 11, 9)[phase-5]
    before = len(m.wall_loads)
    for dy in range(8):
        set_word('feet', 688+dy)
        compare(84+i)
        seen.add((84+i, dy))
    assert m.wall_loads[before:] == [84+i]
    m[s['hurt']] = 4
    compare()
# Decouple the previous displayed pose from the current foot position
# to cover even offsets that would not occur in a steady climbing cycle.
for pose in range(116, 189):
    setup(272, scroll=5)
    no_rats()
    m[s['phase']] = 3
    m[s['fromX']] = 5
    m[s['fromY']] = BOTTOM & 255
    m[s['fromPose']] = pose
    before = len(m.wall_loads)
    for dy in range(8):
        set_word('feet', 688+dy)
        m[s['fromFeet']] = (688+dy) & 255
        compare(pose)
        seen.add((pose, dy))
    assert m.wall_loads[before:] == [pose]
setup()
assert len(seen) == 189*8
print('189 RRB poses, eight Y offsets, wall DMA, attack, high X and blink OK')


# Read back all the physical FCM tiles including the stun and return poses.
# Vary the camera by one pixel and the actor by two, its native step.
seen_foes = set()
for i, phases in [(2, (0, 0, 1, 4, 16, 20, 24, 28)), (1, (0, 1, 16, 18, 20, 22, 44, 49))]:
    home = coord('ratStart', i)
    setup(home-80, home-196, BOTTOM-8)
    y = coord('ratY', i)
    for left in (0, 1):
        m[s['dir']+i] = 255 if left else 1
        for ix, phase in enumerate(phases):
            m[s['foePhase']+i] = phase
            m[s['timer']] = 16 if ix == 1 else 0
            if i == 2:
                expected_pose = 8*left + ix
            elif phase in (44, 49):
                expected_pose = 29 if phase == 49 else 28 + 2*left
            else:
                expected_pose = 16 + 6*left + ix
            for offset in range(8):
                m[s['ratY']+i] = (y-offset) & 255
                m[s['rats']+i] = (home+2*offset) & 255
                set_word('camera', home-196+offset)
                compare()
                assert get('foeFrame', i) == expected_pose
                seen_foes.add((expected_pose, offset))
    for left in (0, 1):
        m[s['dir']+i] = 255 if left else 1
        for phase in (128, 136, 144, 152, 240):
            m[s['foePhase']+i] = phase
            m[s['timer']] = 8
            for offset in range(8):
                m[s['ratY']+i] = (y-offset) & 255
                m[s['rats']+i] = (home+2*offset) & 255
                set_word('camera', home-196+offset)
                compare()
                seen_foes.add((get('foeFrame', i), offset))
assert len(seen_foes) == 47*8
print('All 47 dog and crow poses at eight pixel offsets match the source across DMA and FCM')

# Read the actual tiles at every pickup, then remove it without moving
# the camera. Include both edges, the HUD seam and the last partial row.
for slot in ITEMS:
    x, y = coord('fishX', slot), coord('fishY', slot)
    for dx, dy in ((313, 96), (-7, 96), (144, 5), (144, 197), (144, 80)):
        left = min(RIGHT, max(0, x-dx))
        top = min(BOTTOM, max(0, y-dy))
        setup((left & ~1)+148, left, top)
        set_word('feet', top+144)
        no_rats()
        compare()
        previous = m.map_rows
        m[s['got']+slot] = 1
        field, amount = (('score', 100) if slot in FISH else
                         ('treats', 300) if slot in BISCUITS else ('coils', 200))
        m[s[field]] = 1
        set_word('points', amount)
        compare()
        assert m.map_rows == previous
print('23 pickups, edge clipping, HUD seam and stationary removal OK')

# Partial actors at both edges, a byte wrap and the last clipped column.
for left in [0, 8, 255, 256, 511, 512, 2047, 2048, RIGHT-1, RIGHT] + [
        SECTION*room + offset for room in range(7)
        for offset in (120, 139, 151, 174, 183, 270, 308, 392, 472)]:
    setup((left & ~1)+148, left)
    compare()

# All 64 fine offsets, including when a wall moves behind the HUD.
setup(1240, 1080, 368)
set_word('feet', 520)
hud = compare()
for top in range(368, 376):
    set_word('cameraY', top)
    for left in range(1080, 1088):
        set_word('camera', left)
        previous = m.map_rows
        assert compare() == hud
        assert m.map_rows == previous
# Cross the map file seam, high bytes, cache wraps and screen corners.
for left in (0, 1, 2023, 2048, RIGHT-1, RIGHT):
    for top in (0, 1, 185, 255, 256, 375, 376, 383, 384, 511, 512, BOTTOM-1, BOTTOM):
        setup((left & ~1)+148, left, top)
        set_word('feet', top+152)
        compare()
print('All 64 fine offsets, camera corners, bank crossings and fixed HUD OK')

for room in range(8):
    base = room*SECTION
    setup(base, base)
    no_rats()
    compare()
    m[s['got']+room] = 1
    set_word('feet', GROUND-1)
    for offset in (0, 130, 196, 294):
        set_word('worldX', base+offset)
        compare()
    set_word('feet', GROUND)
    set_word('worldX', base+STREET[room][1])
    tick(0)
    tick(0)
    assert get('hp') == 8 and get('hurt')
print('Fish overlays, removal and eight puddles OK')

setup(RIGHT+178, RIGHT)
for i, pos in enumerate((RIGHT+172, RIGHT+186), 14):
    m[s['rats']+i], m[s['ratHi']+i] = pos & 255, pos >> 8
compare()


def route_keys(t):
    # Twelve shelf jumps followed by a leap over the first chimney.
    jump = t in (22, 70, 122, 168, 212, 260, 350, 398, 446, 494, 542, 590, 652)
    return (8 if t < 153 or 320 <= t < 478 else 4 if t < 650 else 0) + int(jump)


def route_state():
    fields = ('state', 'room', 'vy', 'grounded', 'pan', 'landing', 'strideTick',
              'face', 'hp', 'hurt', 'score', 'treats', 'coils', 'attack', 'timer')
    return (camera(), value16('cameraY'), value16('worldX'), value16('feet'),
            value16('points'), value16('timeLeft'), get('subSecond'),
            *(get(f) for f in fields), *(rat_x(i) for i in range(16)))


def ascent():
    """Compute the 40 Hz trace, including sprite and parallax pixel probes."""
    setup()
    m[s['timer']] = 0
    trace = []
    visited = set()
    for t in range(680):
        tick(route_keys(t))
        call('choosePose')
        trace.append((route_state(), cpu.a))
        if get('grounded'):
            visited.add(value16('feet'))
        if t in (0, 42, 91, 174, 236, 320, 460, 495, 553, 623, 663, 679):
            compare(cpu.a)
        if t == 663:
            assert value16('cameraY') == 0 and value16('feet') == 38
    assert {row*8 for _, _, row in STREET[0][0][:-1]} <= visited, visited
    assert get('state') == 1 and get('score') == 2 and get('hp') == 9
    return trace


def pal_trip(trace, preview):
    """Match the 50 Hz display against every 40 Hz endpoint."""
    setup()
    m[s['timer']] = 0
    cpu.pc = s['loop']
    frames = []
    for f in range(1, 851):
        ticks = (4*f+4)//5
        frame(255-route_keys(ticks-1), 255)
        assert get('phase') == f % 5 and route_state() == trace[ticks-1][0], f
        expected = trace[round(4*f/5)-1][1]
        assert rrb() == expected, f
        x, y, feet, dx = displayed()
        assert 32 <= feet-y <= 188
        if preview and f % 2:
            image = snap(render=False)
            image.putpalette(rgb)
            frames.append(image)
    if preview:
        frames[0].save('stage2i.gif', save_all=True, append_images=frames[1:],
                       duration=40, loop=0, optimize=True)
    assert get('timer') == 680 % 256 and get('phase') == 0
    print('850 PAL frames, 680 matching ticks, twelve ledges and roof apex OK')


def drop():
    # A full-height leap crosses the map seam, then two low-byte wraps.
    setup(954, 814, 0)
    set_word('feet', 104)
    cpu.pc = s['loop']
    max_speed = peak = 0
    call('preparePage')
    for f in range(85):
        before = m.tile_count
        cpu.pc = s['loop']
        frame(255-(8*(f < 36) + (f == 0)), 255)
        peak = max(peak, m.tile_count-before)
        x, y, feet, dx = displayed()
        assert 32 <= feet-y <= 188 and rrb() is not None
        if get('vy') < 128:
            max_speed = max(max_speed, get('vy'))
        if f % 5 == 4:
            call('choosePose')
            compare(cpu.a)
    assert max_speed == 32 and peak <= 41*4+21
    assert value16('feet') == GROUND and get('grounded')
    assert bytes(m[COLLISION]) == files['L1COL']
    print(f'Roof to pavement, terminal velocity {max_speed}, peak {peak} tile fetches OK')


def test_taps():
    # A tap confined to the display-only fifth frame must survive key-up.
    # Check every phase for the five digital controls. POTX is tested above.
    for phase in range(5):
        for key in (1, 16, 4, 8):
            setup(60)
            no_rats()
            cpu.pc = s['loop']
            for _ in range(phase):
                frame(255, 255)
            frame(255-key, 255)
            if phase == 4:
                assert get('edge') == key and value16('worldX') == 60
                frame(255, 255)
            assert get('edge') == 0
            assert value16('feet') == (GROUND-11 if key == 1 else GROUND)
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
pal_trip(ascent(), '--preview' in sys.argv)
drop()
assert m.high_copy


def sweep_cache():
    """Walk all columns both ways while traversing all vertical slots."""
    setup()
    call('preparePage')
    initial = m.tile_count
    positions = list(range(473)) + list(range(471, -1, -1))
    peak = 0
    for i, x in enumerate(positions):
        before = m.tile_count
        y = 71-abs(i%142-71)
        set_word('camera', min(RIGHT, x*8+i%8))
        set_word('cameraY', min(BOTTOM, (71-y)*8+(i+3)%8))
        call('preparePage')
        peak = max(peak, m.tile_count-before)
    assert peak <= 41+24
    print(f'944 diagonal steps, {m.tile_count-initial} tile fetches, peak {peak} per step')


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
        ('LAUF', 20, GROUND, 8, None),
        ('STANDSPRUNG', 12, GROUND, 0, 3),
        ('MIT ANLAUF', 68, 696, 8, 3),
        ('FALL', 72, 696, 8, None),
    ):
        setup(2*start, scroll=max(0, 2*start-148))
        no_rats()
        m[s['got']] = 1
        set_word('feet', height)
        clip = []
        poses = []
        for t in range(32):
            tick(keys + int(t == jump))
            image = snap()
            poses.append(rrb())
            x = value16('worldX')+12-camera()-27
            y = height-104-value16('cameraY')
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


print('Continuous street verified')
