"""Check the 4096-pixel street, audio storage, Attic RAM and D81 from build/."""
from pathlib import Path
import struct

import d81
from lzpack import unpack
from verify_loader import BOOT, PROJECTION, BUNDLES, CORE, LEVEL, SLOTS, HEADER, disk_members, symbols


AUDIO = 0x8040000
BACKUP = 0x8240000
PCM_SIZE = 0x4000
PCM_BUFFERS = {0xc000: 0x2600, 0xe600: 0xf00, 0xf500: 0xb00, 0x1400: 0xc00}
ANIMAL_START = 0x818cf00
ANIMAL_BYTES = 38 * 256
# All default songs use CW6. Only the two B comparisons use row DMA.
SONGS = (('AUDIO', 0xa000, 3888), ('MUSIC12', 0, 4800), ('AUDIO', 0xb000, 4800),
         ('AUDIO', 0xd100, 3840), ('MUSIC34', 0x8000, 3840))
CW6_FILES = ('fensterlicht', 'moos', 'dachgefluester', 'ampelsprung', 'sommerwind')
CW6_BYTES = (3843, 9466, 8262, 8045, 6853)
CW6_LIMIT = (0xb000, 0x7100, 0xd100, 0xfdc0, 0xf788)
LEGACY = {2: ('MUSIC12', 0x7100, 1400, 17), 3: ('MUSIC34', 0, 1600, 20)}


class AudioDMA:
    """Model the physical RAM underneath the CPU's ROM and I/O mappings."""

    def __init__(self, labels, attic):
        self.labels = labels
        self.attic = attic
        self.ram = bytearray([0xa5])*PCM_SIZE
        self.jobs = {labels[name]: name for name in
                     ('audioSave', 'clipJob', 'audioRestore', 'musicJob', 'animalSave', 'animalRestore')}
        self.saved = False

    def transfer(self, cpu_ram, job):
        name = self.jobs.get(job)
        if not name:
            return False
        desc = bytes(cpu_ram[job:job+17])
        assert desc[:2] == bytes((10, 128)) and desc[3] == 129
        assert desc[5:7] == desc[15:] == bytes(2)
        # Both bank bytes must leave the DMA I/O and address flags clear.
        assert desc[11] < 16 and desc[14] < 16
        n = int.from_bytes(desc[7:9], 'little')
        src = int.from_bytes(desc[9:12], 'little') + (desc[2] << 20)
        dst = int.from_bytes(desc[12:15], 'little') + (desc[4] << 20)
        if name == 'musicJob':
            world = 0 if cpu_ram[self.labels['homeMode']] else cpu_ram[self.labels['worldId']]
            assert cpu_ram[self.labels['mixRows']] and world in LEGACY, 'Unexpected row DMA for CW6'
            bank, start, rows, size = LEGACY[world]
            row, offset = divmod(src-SLOTS[bank][0]-start, size)
            assert self.saved and 0 <= row < rows and offset == 0, (world, hex(src))
            assert n == size and dst == 0xbf40
            cpu_ram[dst:dst+n] = [self.attic[src+i] for i in range(n)]
        elif name == 'clipJob':
            assert self.saved and src % 256 == n % 256 == 0 and 0 < n <= PCM_BUFFERS[dst]
            channel = tuple(PCM_BUFFERS).index(dst)
            assert cpu_ram[0xd720+16*channel] == 2, 'Stop DMA before replacing PCM'
            if channel == 3:
                assert ANIMAL_START <= src < src+n <= ANIMAL_START+ANIMAL_BYTES
                cpu_ram[dst:dst+n] = [self.attic[src+i] for i in range(n)]
            else:
                assert AUDIO <= src < src+n <= AUDIO+SONGS[0][1]
                start = dst-0xc000
                self.ram[start:start+n] = bytes(self.attic[src+i] for i in range(n))
        elif name == 'animalSave':
            assert self.saved and (src, dst, n) == (0x1400, BACKUP+PCM_SIZE, 0xc00)
            self.attic.update(enumerate(cpu_ram[src:src+n], dst))
        elif name == 'animalRestore':
            assert self.saved and (src, dst, n) == (BACKUP+PCM_SIZE, 0x1400, 0xc00)
            assert cpu_ram[0xd750] == 2
            cpu_ram[dst:dst+n] = [self.attic[src+i] for i in range(n)]
        elif name == 'audioSave':
            assert (src, dst, n) == (0xc000, BACKUP, PCM_SIZE)
            self.attic.update(enumerate(self.ram, dst))
            self.saved = True
        else:
            assert self.saved and (src, dst, n) == (BACKUP, 0xc000, PCM_SIZE)
            assert all(cpu_ram[0xd720+16*i] == 2 for i in range(4))
            self.ram[:] = bytes(self.attic[src+i] for i in range(n))
            self.saved = False
        return True


def free_blocks(image):
    # The 1581 data tracks exclude track 40, reserved for the directory.
    total = 0
    for t in range(80):
        if t == 39:
            continue
        i = (39*40+1+t//40)*256 + 16 + 6*(t % 40)
        free = int.from_bytes(image[i+1:i+6], 'little').bit_count()
        assert free == image[i], ('BAM', t+1)
        total += free
    return total


def capacity(files, shared):
    """Add copies until the next complete set no longer fits."""
    entries = [('CATWALK', files['CATWALK'], d81.PRG)]
    entries.extend((name, files[name], d81.SEQ) for name in shared)
    image = d81.build_disk(entries)
    for count in range(1, 100):
        batch = [(f'{count:02d}-{name}', files[name], d81.SEQ)
                 for name in files if name != 'CATWALK' and name not in shared]
        try:
            candidate = d81.build_disk(entries+batch)
        except ValueError as exc:
            if str(exc) != 'disk full or empty file' or not all(data for _, data, _ in batch):
                raise
            break
        entries.extend(batch)
        image = candidate
    else:
        raise AssertionError('Expected disk to fill')
    for name, data, _ in entries:
        assert d81.read_file(image, name) == data, name
    unused = free_blocks(image)
    assert unused < sum((len(data)+253)//254 for _, data, _ in batch)
    return count-1, unused


def street_tiles(banks, maps):
    # Compare indexed colours for every map cell, independent of bank layout.
    for (word,) in struct.iter_unpack('<H', maps):
        bank, cell = divmod(word-0x1000, 1024)
        assert 0 <= bank < len(banks) and cell*64 < len(banks[bank])
        yield banks[bank][cell*64:cell*64+64]


def compare_4b1(previous, raw, records):
    name = "LEVEL1"
    # Read the approved v1 disk without using the current generator.
    payload = d81.read_file(previous, name)
    assert payload[:5] == b'CWLV\x01' and payload[72:403] != records
    old, pos = [], 405
    for i in range(8):
        slot, size, checksum, packed = struct.unpack_from('<BHHH', payload, 16+7*i)
        data = unpack(payload[pos:pos+packed])
        assert slot == i+1 and len(data) == size and sum(data) & 65535 == checksum
        old.append(data)
        pos += packed
    assert pos == len(payload)
    banks = [raw[k] for k in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL')]
    assert old[0][:4096] == banks[0][:4096]
    assert old[6] == raw['L1BACK'] and old[7][-768:] == raw['LOOT'][152*64:164*64]
    before = list(street_tiles(old[:3], old[3]+old[4]))
    after = list(street_tiles(banks, raw['L1MAP'] + raw['L1LOW']))
    assert len(after) == 49152 and before != after
    street = Path('gen/street.bin').read_bytes()
    for i, tile in enumerate(after):
        y, x = divmod(i, 512)
        pos = y*8*4096 + x*8
        assert tile == b''.join(street[j:j+8] for j in range(pos, pos+8*4096, 4096))
    print(f'{name} matches all 49,152 source cells. HUD and backdrop match 4b1.')
    return set(after)


def verify_collision(data, name):
    assert len(data) == 1024
    slots = set(data[640:])
    assert slots == set(range(max(slots)+1)) and len(slots) <= 44
    offsets = data[256:256+8*len(slots)]
    assert not any(data[256+len(offsets):640])
    assert set(offsets) == set(range(0, max(offsets)+1, 4))
    groups = {data[i:i+4] for i in offsets}
    assert len(groups) == len(set(offsets))
    print(f'{name} collision: {len(slots)} strips, {len(groups)} groups, 1024 bytes')


def verify_title(raw):
    """Check all screen words and the boundaries shared with the rides."""
    for bank in ('POND', 'RAIL', 'CRADLE', 'FERRY'):
        assert len(raw[bank]) == 0xfc80
    room = struct.unpack_from('<7680H', raw['POND'], 0xc000)
    pages = struct.unpack_from('<6720H', raw['CRADLE'], 0xc000)
    assert len(set(pages[i:i+960] for i in range(0, len(pages), 960))) == 7
    modes = struct.unpack_from('<80H', raw['CRADLE'], 0xc000+7*1920)
    assert modes[:40] != modes[40:]
    assert not any(raw['CRADLE'][0xc000+7*1920+160:0xfc00])
    assert not any(raw['RAIL'][0xc000+129*64:0xfc00])
    atlas = (raw['HOME'][0x2000:] + raw['RAIL'][0xc000:0xc000+129*64]
             + raw['FERRY'][0xc000:0xfc00])
    assert len(atlas) == 1264*64
    assert set(room) == set(range(0x1000, max(room)+1)) and max(room) < 0x1000+895
    used = set(room + pages + modes)
    assert max(used) < 0x1000+1264 and used == set(range(0x1000, max(used)+1))
    assert not any(atlas[len(used)*64:]), 'Unreferenced title art'
    assert len({atlas[i:i+64] for i in range(0, len(used)*64, 64)}) == len(used)
    print(f'Title: 7 maps, {len(used)-len(set(room))} additional tiles, {1264-len(used)} free')


def verify_postcards(raw):
    """Reconstruct each displayed card from the actual packed disk."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
    import postcards
    bank = raw['REEDS']
    assert len(bank) == 0xfc80 and not any(bank[0xc000+9*640:0xe000])
    assert not any(bank[0xe500:0xfc00])
    atlas = raw['LOFT'][0x8400:] + raw['ROSE'][0x8400:]
    assert len(raw['LOFT']) == 0xffc0 and len(atlas) <= len(raw['AMIRRB'])-64
    assert atlas[:256] == bank[0xe000:0xe100]
    assert len({bank[i:i+256] for i in range(0xe000,0xe500,256)}) == 5
    used = set()
    for i in range(9):
        words = struct.unpack_from('<320H', bank, 0xc000+i*640)
        used.update(words)
        for step in range(5):
            tiles = bank[0xe000+step*256:0xe100+step*256] + atlas[256:]
            image = postcards.scene(i+1, step)
            for n, word in enumerate(words):
                y, x = divmod(n, 40)
                pos = (word-0x480)*64
                assert 0 <= pos < len(tiles)
                assert tiles[pos:pos+64] == image.crop((x*8,y*8,x*8+8,y*8+8)).tobytes()
    assert used == set(range(0x480, 0x480+len(atlas)//64))
    assert 0 < min(atlas) <= max(atlas) < 48
    print(f'Cards: 9 maps, 5 animation steps, {len(used)} tiles reconstructed')


def animation_budget(labels, raw):
    """Report separate limits. Empty Attic space cannot hold resident code."""
    resident = min(0x7300-labels['loaderImage'], 0x7d00-labels['prgEnd'])
    loader = 0x3a00-labels['loaderEnd']
    start, limit = labels['postLoadFree'], labels['postLoadLimit']
    assert resident >= 0 and loader >= 0
    assert labels['fruitDanger']+13 == labels['washTicks']
    assert labels['washTicks']+1 <= start <= limit == 0xb700
    table = labels['ld_table_end']-labels['ld_table']
    assert table == len(raw)*6 and len(raw)*3 <= 255
    assert len(CORE)*6 <= 256 and len(LEVEL)*6 <= 256
    assert all(0 < len(data) <= 65535 for data in raw.values())
    wall = 65535-len(raw['AMIWALL'])
    low = 65535-len(raw['AMISNEAK'])
    # The final 64-byte guard is already paid for. Extra WALL frames
    # retain it and share the guard between consecutive poses.
    assert SLOTS['AMIWALL'][0]+65536 == SLOTS['AMISNEAK'][0]
    assert SLOTS['AMISNEAK'][0]+65536 == SLOTS['FOES'][0]
    assert raw['AMIWALL'][61*1024:61*1024+64] == bytes(64)
    assert labels['helloTicks'] == labels['alleyTime']+2
    assert labels['ventTicks']+1 == labels['cartonFrame']
    assert labels['savedAudio']+66 == labels['cw6Left'] < labels['cw6End'] <= 0xc000
    assert 0x12000+len(raw['AMIRRB']) <= 0x1f640
    print(f'Resident +{resident}, boot overlay +{loader}, post-load state +{limit-start} bytes')
    print(f'Loader {len(raw)*3}/255 target bytes, {len(CORE)*6}/256 CORE and {len(LEVEL)*6}/256 level bytes')
    print(f'Encodable bytes: AMIWALL +{wall} ({wall//1024} Ami poses), '
          f'AMISNEAK +{low} ({low//884} guide poses)')


def verify():
    root = Path(__file__).resolve().parents[1]
    image = Path('CATWALK65.D81').read_bytes()
    prg = Path('CATWALK.PRG').read_bytes()
    assert len(image) == 819200 and d81.read_file(image, 'CATWALK') == prg
    bundled = {name: d81.read_file(image, name) for name in BUNDLES}
    entries = [('CATWALK', prg, d81.PRG)] + [
        (name, data, d81.SEQ) for name, data in bundled.items()]
    assert image == d81.build_disk(entries, title='CATWALK65 1.1RC1', disk_id='8H')
    free = free_blocks(image)
    assert free + sum((len(data)+253)//254 for _, data, _ in entries) == 3160
    print(f'Disk, {len(entries)} files, {3160-free} blocks used, {free} free')
    for name, data, _ in entries:
        print(f'{name:10} {len(data):6} bytes, {(len(data)+253)//254} blocks')

    old = (root/'releases/stage4b1/CATWALK65.D81').read_bytes()
    members = disk_members(image, symbols())
    raw = {name: unpack(data) for name,data in members.items()}
    code = Path('results.bin').read_bytes()
    assert 0 < len(code) <= 0x700
    assert SLOTS['ALBUM'][:2] == (0x8390000, None)
    assert raw['ALBUM'][:0x700] == code.ljust(0x700, b'\0')
    atlas = len(raw['ALBUM']) - 0x700 - 4*1920
    assert atlas > 0 and atlas % 64 == 0
    print(f'ALBUM: {len(code)} overlay bytes, four chapter maps and {atlas//64} glyphs')
    assert not {'EAST', 'L1E', 'L1SE'} & set(raw)
    verify_postcards(raw)
    verify_title(raw)
    verify_collision(raw['L1COL'], 'Street')
    assert CORE[-3:] == ('AUDIO', 'MUSIC12', 'MUSIC34')
    for bank, address in zip(CORE[-3:], (AUDIO, 0x8180000, 0x8190000)):
        assert SLOTS[bank][:2] == (address, None)
        end = {'AUDIO': 0xfdc0, 'MUSIC12': ANIMAL_START-0x8180000+ANIMAL_BYTES,
               'MUSIC34': 0xf788}[bank]
        assert len(raw[bank]) == end <= 65535
    for i, name in enumerate(CW6_FILES):
        bank, start, frames = SONGS[i]
        end = start + CW6_BYTES[i]
        assert end <= CW6_LIMIT[i] <= len(raw[bank])
        score = raw[bank][start:end]
        assert score == (root/'assets/audio'/(name+'.cw6')).read_bytes()
        assert score[:6] == struct.pack('<4sH', b'CW6\x01', frames)
        assert not any(raw[bank][end:CW6_LIMIT[i]])
    for i, (bank, start, rows, size) in LEGACY.items():
        limit = 0xcf00 if i == 2 else 0x8000
        assert start + rows*size <= limit <= len(raw[bank])
        assert not any(raw[bank][start+rows*size:limit])
    print(f'Audio: {SONGS[0][1]+ANIMAL_BYTES} bytes for samples, {sum(CW6_BYTES)} CW6 bytes in {len(SONGS)} songs and both B tracks')
    spans = sorted((address,address+len(raw[name])) for name,(address,_,_) in SLOTS.items())
    labels = symbols()
    animation_budget(labels, raw)
    spans = sorted(spans + [(PROJECTION, PROJECTION+32*41*4),
                            (0x8300800, 0x8300800+labels['loaderEnd']-BOOT),
                            (BACKUP, BACKUP+PCM_SIZE+0xc00),
                            (0x828c300, 0x828ca40)])
    cursor, used = 0x8000000, 0
    for start,end in spans:
        assert cursor <= start < end <= 0x8800000
        used += end-start
        cursor = end
    print(f'Attic {used:,} bytes used, {8388608-used:,} free, {0x8800000-cursor:,} contiguous at end')
    # Reconstruct each trail from its actual disk atlas and map words.
    # The audio bank at index 4 must never be referenced by a tile.
    banks = [b'']*5 + [raw[k] for k in ('FORESTA','FORESTB','YARDA','YARDB','GARDENA','GARDENB')]
    # Forest and courtyard share a bank. Check ownership independently of
    # pixel equality, even if two tiles happen to contain the same colours.
    remaining = set()
    for bank, tiles in enumerate(banks):
        assert len(tiles) % 64 == 0 and len(tiles) < 65536
        remaining.update(0x1000 + bank*1024 + i for i in range(len(tiles)//64))
    for name in ('WOOD', 'COURT', 'GROVE'):
        data = raw[name]
        assert len(data) == 0xcc00
        assert data[0xc000:0xc300] == bytes(0x300)
        verify_collision(data[0xc300:0xc700], name)
        top = raw[{'WOOD':'TREE','COURT':'LOFT','GROVE':'ROSE'}[name]]
        # TREE also stores seven ten-frame canopy drops after the pickups.
        if name == 'WOOD':
            assert len(top) == 0x8400 + 7*10*256
        else:
            assert 0x8400 < len(top) < 65536 and len(top)%64 == 0
        source = (Path('gen')/(name.lower()+'.pixels')).read_bytes()
        width = 4096
        assert len(source) == width*768
        # The 32 omitted rows use exactly the same tiles as the first stored row.
        assert source[:256*width] == source[256*width:264*width]*32
        words = top[:0x4000]+data[:0xc000]
        used = set(struct.unpack('<32768H', words))
        assert used <= remaining, (name, 'overlapping or missing atlas cells')
        remaining.difference_update(used)
        for i, tile in enumerate(street_tiles(banks, words)):
            row, col = divmod(i, width//8)
            offset = (row+32)*8*width+col*8
            assert tile == b''.join(source[j:j+8] for j in range(offset,offset+8*width,width)), (name,i)
        print(f'{name} matches all 49,152 source cells including the sky')
    assert not remaining, 'unreferenced trail artwork'
    street = compare_4b1(old, raw, Path('gen/records.bin').read_bytes())
    packed = members
    name = 'LEVEL1'
    heart = raw['L1GFX'][60*64:61*64]
    rows = [heart[i:i+8] for i in range(0, 64, 8)]
    assert set(heart) == {1, 21}
    assert all(r == r[::-1] and r[0] == 1 for r in rows)
    assert [r.count(21) for r in rows] == [0, 2, 6, 6, 6, 4, 2, 0]
    assert bundled['CORE'] == b''.join(packed[k] for k in CORE)
    assert bundled[name][HEADER:] == b''.join(packed[k] for k in LEVEL)
    print(f'{name}: {sum(len(raw[k]) for k in LEVEL)} raw bytes, '
          f'{len(bundled[name])-HEADER} packed bytes plus {HEADER} metadata')

    # Include all metadata in both unbundled layouts as a separate
    # directory entry, so comparisons charge the same per-level data.
    header = {'CWLV': bundled[name][:HEADER]}
    for label, files, shared in (('Raw', {**raw, **header}, CORE),
                                 ('Separate WZ', {**packed, **header}, CORE),
                                 ('Bundled WZ', {'CORE': bundled['CORE'],
                                                 name: bundled[name]}, ('CORE',))):
        fixed = (len(prg)+253)//254 + sum((len(files[k])+253)//254 for k in shared)
        if fixed > 3160:
            assert label == 'Raw'
            print(f'  {label}: fixed data alone exceeds disk capacity by {fixed-3160} blocks')
            continue
        copies, unused = capacity({'CATWALK': prg, **files}, shared)
        assert copies or label == 'Raw'
        print(f'  {label}: {copies} copies, {unused} blocks left')

    # No unused or duplicated street art, including promoted eastern tiles.
    banks = [raw[k] for k in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL')]
    art = b''.join(banks)[4096:]
    assert len(art) == 64*len(street)
    assert {art[i:i+64] for i in range(0, len(art), 64)} == street
    peak = max(len(bank)//64 for bank in banks)
    assert peak == (len(street)+64+3)//4 < 1024
    print(f'{len(street)} unique street tiles, peak {peak} cells, all four banks checked')


if __name__ == '__main__':
    verify()
