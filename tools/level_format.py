"""Stage 4d12 CWLV v6. The loader owns all DMA destinations.

Each directory entry bounds one WZ stream. File offsets need not fit
in 16 bits, since both readers advance from member to member.
"""
import struct
import zlib

import lzpack

SHARED_ART = {'L1GFX': 'tiles.bin', 'L1GFX2': 'tiles2.bin', 'L1GFX3': 'tiles3.bin'}
CORE_MEMBERS = ('ACTORS', 'AMIRRB', 'AMIWALL', 'AMISNEAK', 'FOES', *SHARED_ART, 'L1BACK')
JOURNEY = ('FORESTA', 'FORESTB', 'YARDA', 'YARDB', 'GARDENA', 'GARDENB', 'HOME', 'WOOD', 'COURT', 'GROVE', 'DENS', 'EXTRAS',
           'TRICKS', 'SWINGA', 'SWINGB', 'SWINGC', 'SWINGD')
CORE_MEMBERS += JOURNEY
LEVEL_IDS = (1,)
LEVEL_SOURCES = {
    'LOCAL': 'local.bin', 'EAST': 'level2/local.bin',
    'L1MAP': 'map0.bin', 'L1LOW': 'map1.bin', 'L1E': 'map2.bin', 'L1SE': 'map3.bin',
    'L1COL': 'collision.bin', 'LOOT': 'street_loot.bin',
}
LEVEL_MEMBERS = tuple(LEVEL_SOURCES)
WIDTH, HEIGHT, SECTION = 8192, 768, 512
ROOMS, MAP_COLS, MAP_ROWS = WIDTH // SECTION, WIDTH // 8, HEIGHT // 8
BAND_BYTES = MAP_COLS * (MAP_ROWS // 4) * 2
COLLISION_BYTES = 44*32 + 384
CELLAR_BYTES = 288*64 + 24*40*2
MOTION_OFFSET = 164*64 + CELLAR_BYTES
LOOT_BYTES = MOTION_OFFSET + 3*144*64
PREFIX = struct.Struct('<4sBBBBHHBBBB')
ENTRY = struct.Struct('<BHHH')
# Low and high bytes occupy separate arrays, as indexed by the CPU.
RECORDS = struct.Struct('<' + '16s'*7 + '46s'*5 + '32s'*10)
LIBRARY_OFFSET = PREFIX.size + len(LEVEL_MEMBERS)*ENTRY.size
RECORD_OFFSET = LIBRARY_OFFSET + 4
PATROL_OFFSET = RECORDS.size - 10*32
RECORD_BYTES = PATROL_OFFSET + 32
HEADER_BYTES = RECORD_OFFSET + RECORD_BYTES + 2


def join_street(gen):
    """Compile the two source districts into one continuous map and object index."""
    folders = gen, gen/'level2'
    maps = [(d/'maps.bin').read_bytes() + (d/'lower.bin').read_bytes() for d in folders]
    data = bytearray()
    for row in range(MAP_ROWS):
        for side, source in enumerate(maps):
            for (word,) in struct.iter_unpack('<H', source[row*1024:(row+1)*1024]):
                # Local tiles have separate banks, including in a single DMA row.
                data.extend(struct.pack('<H', word + (1024 if side and word >= 0x1c00 else 0)))
    assert len(data) == 4*BAND_BYTES
    for i in range(4):
        (gen/f'map{i}.bin').write_bytes(data[i*BAND_BYTES:(i+1)*BAND_BYTES])

    # The eastern works barriers are the only collision differences.
    # Check every metatile against the overlay in collision.asm.
    west, east = [(d/'collision.bin').read_bytes() for d in folders]
    def cell(m, row, x):
        return m[m[-384+row*8+x//32]*32 + x%32]

    for row in range(48):
        for x in range(256):
            mask = 0xff if row < 46 else 0x0f
            extra = mask if 37 <= row <= 46 and x%128 in (114,115) else 0
            expected = (cell(west, row, x) & ~extra) | (extra & 0xaa)
            if cell(east, row, x) != expected:
                raise ValueError(f'Unsupported east collision change at metatile {x},{row}')
    layout = struct.Struct('<' + '8s'*7 + '23s'*5 + '16s'*10)
    districts = [layout.unpack((d/'records.bin').read_bytes()) for d in folders]
    # Keep type-major pickup order in the chains, flags and masked glyphs.
    order = [(side,i) for a,b in ((0,10),(10,15),(15,23))
             for side in range(2) for i in range(a,b)]
    loot = [(d/'loot.bin').read_bytes() for d in folders]
    assert loot[0][72*64:] == loot[1][72*64:]
    cells = bytearray()
    for side,i in order:
        offset, size = (2*i,2) if i < 10 else (20+4*(i-10),4)
        cells.extend(loot[side][offset*64:(offset+size)*64])
    cells.extend(loot[0][72*64:])
    cells.extend((gen/'cellar.bin').read_bytes())
    # Frame zero stays at offset zero. Alternate frames follow the room
    # in the same slot order so each DMA needs only a bank-relative offset.
    assert len(cells) == MOTION_OFFSET
    motion = [(d/'loot_motion.bin').read_bytes() for d in folders]
    for phase in range(3):
        for side, i in order:
            offset, size = (2*i,2) if i < 10 else (20+4*(i-10),4)
            offset += phase*72
            cells.extend(motion[side][offset*64:(offset+size)*64])
    assert len(cells) == LOOT_BYTES < 65536
    (gen/'street_loot.bin').write_bytes(cells)
    fields = []
    for field,(a,b) in enumerate(zip(*districts)):
        # X high bytes for vines, pickups, spawn, left and right limits.
        if field in (1, 9, 13, 15, 17):
            b = bytes(v+(WIDTH//2)//256 for v in b)
        if 7 <= field <= 11:
            values = bytes((a,b)[side][i] for side,i in order)
        else:
            values = a+b
        fields.append(values)
    heads, links = [255]*ROOMS, [255]*len(order)
    for i in reversed(range(len(order))):
        section = fields[9][i]//2
        links[i], heads[section] = heads[section], i
    fields[6:8] = bytes(heads), bytes(links)
    (gen/'street_records.bin').write_bytes(RECORDS.pack(*fields))


def _prefix(level_id):
    if level_id not in LEVEL_IDS:
        raise ValueError(f'Unsupported level {level_id}')
    # Signature, format, ID, members, CORE ABI, pixel dimensions,
    # climbing lanes, enemies, pickups, midpoint baskets.
    return PREFIX.pack(b'CWLV', 6, level_id, len(LEVEL_MEMBERS), 3, WIDTH, HEIGHT,
                       ROOMS, 32, 46, 1)


def validate_records(records, collision=None):
    """Check all coordinates and every index before writing the disk."""
    if len(records) != RECORDS.size:
        raise ValueError('Invalid gameplay record length')
    fields = iter(RECORDS.unpack(records))

    def words():
        return [lo | hi << 8 for lo, hi in zip(next(fields), next(fields))]

    def supported(x, y):
        if collision is None:
            return True
        strip = collision[-384 + (y//16)*8 + (x//512)%8]
        cell = collision[32*strip + (x//16)%32]
        shift = 4*((y//8) % 2) + 2*((x//8) % 2)
        return ((cell >> shift) & 3) in (1, 2)

    for i, (x, top, bottom) in enumerate(zip(words(), words(), words())):
        if not (i*SECTION <= x <= (i+1)*SECTION-24 and 24 <= top < bottom < HEIGHT
                and (x | top | bottom) % 8 == 0
                and supported(x+12, top) and supported(x+12, bottom)):
            raise ValueError(f'Invalid climbing lane {i}')

    heads, following = next(fields), next(fields)
    xs, ys = words(), words()
    visited = 0
    for section, slot in enumerate(heads):
        while slot != 255:
            # Every link advances, and a slot can belong to only one
            # section. Counting all visits therefore detects omissions.
            if slot >= len(xs) or following[slot] <= slot:
                raise ValueError(f'Invalid pickup chain in section {section}')
            visited += 1
            x, y = xs[slot], ys[slot]
            floor = y + (8 if slot < 20 else 16)
            if not (section*SECTION <= x <= (section+1)*SECTION-16 and floor < HEIGHT
                    and (x | y) % 8 == 0 and supported(x, floor) and supported(x+8, floor)):
                raise ValueError(f'Invalid pickup {slot} in section {section}')
            slot = following[slot]
    if visited != len(xs):
        raise ValueError('Unreachable pickup record')

    starts, left, right, feet = words(), words(), words(), words()
    homes, kinds = next(fields), next(fields)
    for i, (x, lo, hi, y, home, kind) in enumerate(zip(starts, left, right, feet, homes, kinds)):
        base = (i//2)*SECTION
        # Rats step by two and turn on exact equality. Dog charges
        # and crow flights stay within one horizontal page. A roof
        # aerial is scenery above a solid roof, never a new platform.
        mast = kind == 2 and (x-base, y) in ((400, 424), (400, 288))
        if not (i*256 <= lo < x < hi < (i+1)*256 and hi <= base+SECTION-24
                and (x | lo | hi) % 2 == 0
                and (mast or 336 <= y <= 744) and y % 8 == 0 and y % 256 == home
                and kind <= 2 and supported(x+12, y+48 if mast else y)
                and (kind != 1 or (x-base, y) == (120, 744))
                and (kind != 2 or mast or (x-base, y) in ((416, 696), (432, 448)))):
            raise ValueError(f'Invalid enemy {i}')


def patrols(records):
    # High X bytes are the slot number. Perches span two Y pages.
    for slot, data in enumerate(zip(*RECORDS.unpack(records)[-10:])):
        start, _, left, _, right, _, y, page, _, kind = data
        yield bytes((slot & 1, start, left, right, y, page, kind))


class Library:
    def __init__(self, gen):
        self.art = {k: (gen/v).read_bytes() for k, v in SHARED_ART.items()}
        self.art['L1BACK'] = (gen/'backdrop.bin').read_bytes()
        profiles = {}
        for level in LEVEL_IDS:
            folder = gen if level == 1 else gen/f'level{level}'
            records = (folder/'street_records.bin').read_bytes()
            validate_records(records, (folder/'collision.bin').read_bytes())
            for profile in patrols(records):
                profiles.setdefault(profile, len(profiles))
        self.profiles = tuple(profiles)
        if not 1 <= len(profiles) <= 255:
            raise ValueError('Enemy library exceeds byte indices')
        # Bind level IDs to this exact ordering of the banks and profiles.
        crc = zlib.crc32(b''.join(profiles))
        for raw in (*self.art.values(), (gen/'actors.bin').read_bytes(), (gen/'foes.bin').read_bytes()):
            crc = zlib.crc32(struct.pack('<I', len(raw))+raw, crc)
        self.signature = struct.pack('<I', crc)

    def compact(self, records):
        return records[:PATROL_OFFSET] + bytes(self.profiles.index(p) for p in patrols(records))

    def expand(self, records):
        fields = bytearray(records[:PATROL_OFFSET])
        enemies = []
        for slot, index in enumerate(records[PATROL_OFFSET:]):
            if index >= len(self.profiles) or self.profiles[index][0] != slot & 1:
                raise ValueError(f'Invalid patrol ID in slot {slot}')
            _, start, left, right, y, page, kind = self.profiles[index]
            enemies.append((start, slot, left, slot, right, slot, y, page, y, kind))
        for values in zip(*enemies):
            fields.extend(values)
        return bytes(fields)

    def assembly(self):
        names = ('Page', 'Start', 'Left', 'Right', 'Y', 'YHi', 'Kind')
        lines = [f'.const PROFILE_COUNT = {len(self.profiles)}']
        for name, values in zip(names, zip(*self.profiles)):
            lines.append('profile'+name+': .byte '+','.join(map(str, values)))
        lines.append('libraryID: .byte '+','.join(map(str, self.signature)))
        return '\n'.join(lines)+'\n'


def _validate_members(raw):
    banks = []
    for name in (*SHARED_ART, 'LOCAL', 'EAST'):
        glyphs, tail = divmod(len(raw[name]), 64)
        if tail or not (64 if not banks else 1) <= glyphs < 1024:
            raise ValueError(f'{name}: invalid FCM bank size')
        banks.append(glyphs)
    for name in ('L1MAP', 'L1LOW', 'L1E', 'L1SE'):
        if len(raw[name]) != BAND_BYTES:
            raise ValueError(f'{name}: invalid map length')
        for i, (word,) in enumerate(struct.iter_unpack('<H', raw[name])):
            bank, glyph = divmod(word - 0x40000//64, 1024)
            if not 0 <= bank < len(banks) or glyph >= banks[bank]:
                row, col = divmod(i, MAP_COLS)
                raise ValueError(f'{name}: invalid FCM word ${word:04x} at ({col}, {row})')
    col = raw['L1COL']
    if len(col) != COLLISION_BYTES or set(col[-384:]) != set(range(44)):
        raise ValueError('Invalid L1COL strip directory or collision buffer size')
    back = raw['L1BACK']
    # The 27 row-directory pages precede pairs of FCM glyphs. Bank 5
    # from $5fd00 is reserved for the five protected HUD symbols.
    if not 0x1b80 <= len(back) <= 0x5500 or len(back) % 64:
        raise ValueError('Invalid backdrop length or HUD overlap')
    first = (0x5a800 + 0x1b00)//64
    end = (0x5a800 + len(back))//64
    for row in range(27):
        count = 41 if row < 5 else 104
        for (word,) in struct.iter_unpack('<H', back[row*256:row*256+2*count]):
            if not first < word < end:
                raise ValueError(f'Invalid backdrop glyph pair in row {row}')
    if len(raw['LOOT']) != LOOT_BYTES:
        raise ValueError('Invalid pickup, icon and cellar bank size')
    for (word,) in struct.iter_unpack('<H', raw['LOOT'][MOTION_OFFSET-24*40*2:MOTION_OFFSET]):
        if not 0x1000 <= word < 0x1118:
            raise ValueError('Invalid cellar tile')


def decode_level(level_id, payload, library):
    """Verify one complete file, including the final member boundary."""
    header = payload[:HEADER_BYTES]
    if len(header) != HEADER_BYTES or header[:PREFIX.size] != _prefix(level_id):
        raise ValueError('Invalid CWLV header or level ID')
    if sum(header[:-2]) & 0xffff != int.from_bytes(header[-2:], 'little'):
        raise ValueError('CWLV header checksum mismatch')
    if header[LIBRARY_OFFSET:RECORD_OFFSET] != library.signature:
        raise ValueError('Level needs a different graphics or enemy library')
    records = library.expand(header[RECORD_OFFSET:-2])
    raw, packed = {}, {}
    cursor = HEADER_BYTES
    for i, name in enumerate(LEVEL_MEMBERS):
        slot, size, checksum, length = ENTRY.unpack_from(header, PREFIX.size + i*ENTRY.size)
        if slot != i+1 or length < 8 or cursor+length > len(payload):
            raise ValueError(f'{name}: invalid CWLV directory entry')
        packed[name] = payload[cursor:cursor+length]
        cursor += length
        raw[name] = lzpack.unpack(packed[name])
        if len(raw[name]) != size or sum(raw[name]) & 0xffff != checksum:
            raise ValueError(f'{name}: decoded size or checksum mismatch')
    if cursor != len(payload):
        raise ValueError('Trailing bytes after final CWLV member')
    _validate_members({**library.art, **raw})
    validate_records(records, raw['L1COL'])
    return records, raw, packed


def encode_level(level_id, raw_members, records, library):
    """Pack a CWLV file and round-trip both its directory and all bytes."""
    if set(raw_members) != set(LEVEL_MEMBERS) or len(records) != RECORDS.size:
        raise ValueError('Incomplete CWLV input')
    header = bytearray(_prefix(level_id))
    streams = bytearray()
    for slot, name in enumerate(LEVEL_MEMBERS, 1):
        raw = raw_members[name]
        packed = lzpack.pack(raw)
        header.extend(ENTRY.pack(slot, len(raw), sum(raw) & 0xffff, len(packed)))
        streams.extend(packed)
    header.extend(library.signature)
    header.extend(library.compact(records))
    header.extend(struct.pack('<H', sum(header) & 0xffff))
    payload = bytes(header + streams)
    checked_records, checked_raw, _ = decode_level(level_id, payload, library)
    if checked_records != records or checked_raw != raw_members:
        raise ValueError('CWLV round trip failed')
    return payload
