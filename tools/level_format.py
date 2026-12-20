"""Stage 4a CWLV v1. The loader owns all DMA destinations.

Each directory entry bounds one WZ stream. File offsets need not fit
in 16 bits, since both readers advance from member to member.
"""
import struct

import lzpack

CORE_MEMBERS = ('ACTORS', 'AMIRRB', 'AMIWALL', 'AMISNEAK', 'FOES')
LEVEL_IDS = (1, 2)
LEVEL_SOURCES = {
    'L1GFX': 'tiles.bin', 'L1GFX2': 'tiles2.bin', 'L1GFX3': 'tiles3.bin',
    'L1MAP': 'maps.bin', 'L1LOW': 'lower.bin', 'L1COL': 'collision.bin',
    'L1BACK': 'backdrop.bin', 'LOOT': 'loot.bin',
}
LEVEL_MEMBERS = tuple(LEVEL_SOURCES)
WIDTH, HEIGHT, SECTION = 4096, 768, 512
ROOMS, MAP_COLS, MAP_ROWS = WIDTH // SECTION, WIDTH // 8, HEIGHT // 8
HALF_MAP_BYTES = MAP_COLS * (MAP_ROWS // 2) * 2
COLLISION_BYTES = 16*256 + MAP_ROWS//2
LOOT_BYTES = 92*64
PREFIX = struct.Struct('<4sBBBBHHBBBB')
ENTRY = struct.Struct('<BHHH')
# Low and high bytes occupy separate arrays, as indexed by the CPU.
RECORDS = struct.Struct('<' + '8s'*7 + '23s'*5 + '16s'*10)
RECORD_OFFSET = PREFIX.size + len(LEVEL_MEMBERS)*ENTRY.size
RECORD_BYTES = RECORDS.size
HEADER_BYTES = RECORD_OFFSET + RECORD_BYTES + 2


def _prefix(level_id):
    if level_id not in LEVEL_IDS:
        raise ValueError(f'Unsupported level {level_id}')
    # Signature, format, ID, members, CORE ABI, pixel dimensions,
    # climbing lanes, enemies, pickups, midpoint baskets.
    return PREFIX.pack(b'CWLV', 1, level_id, len(LEVEL_MEMBERS), 1, WIDTH, HEIGHT,
                       ROOMS, 16, 23, 1)


def validate_records(records, collision=None):
    """Check all coordinates and every index before writing the disk."""
    if len(records) != RECORD_BYTES:
        raise ValueError('Invalid gameplay record length')
    fields = iter(RECORDS.unpack(records))

    def words():
        return [lo | hi << 8 for lo, hi in zip(next(fields), next(fields))]

    def supported(x, y):
        if collision is None:
            return True
        page = collision[-48 + y//16] - 0x85
        cell = collision[256*page + x//16]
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
            floor = y + (8 if slot < 10 else 16)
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
        # and crow flights use single-page coordinates in enemies.asm.
        if not (i*256 <= lo < x < hi < (i+1)*256 and hi <= base+SECTION-24
                and (x | lo | hi) % 2 == 0
                and 512 <= y <= 744 and y % 8 == 0 and y % 256 == home
                and kind <= 2 and supported(x+12, y)
                and (kind != 1 or (x-base, y) == (120, 744))
                and (kind != 2 or (x-base, y) == (416, 696))):
            raise ValueError(f'Invalid enemy {i}')


def _validate_members(raw):
    banks = []
    for name in LEVEL_MEMBERS[:3]:
        glyphs, tail = divmod(len(raw[name]), 64)
        if tail or not (64 if not banks else 1) <= glyphs < 1024:
            raise ValueError(f'{name}: invalid FCM bank size')
        banks.append(glyphs)
    for name in ('L1MAP', 'L1LOW'):
        if len(raw[name]) != HALF_MAP_BYTES:
            raise ValueError(f'{name}: invalid map length')
        for i, (word,) in enumerate(struct.iter_unpack('<H', raw[name])):
            bank, glyph = divmod(word - 0x40000//64, 1024)
            if not 0 <= bank < len(banks) or glyph >= banks[bank]:
                row, col = divmod(i, MAP_COLS)
                raise ValueError(f'{name}: invalid FCM word ${word:04x} at ({col}, {row})')
    col = raw['L1COL']
    if len(col) != COLLISION_BYTES or set(col[-48:]) != set(range(0x85, 0x95)):
        raise ValueError('Invalid L1COL page directory or collision buffer size')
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
        raise ValueError('Invalid pickup and icon bank size')


def decode_level(level_id, payload):
    """Verify one complete file, including the final member boundary."""
    header = payload[:HEADER_BYTES]
    if len(header) != HEADER_BYTES or header[:PREFIX.size] != _prefix(level_id):
        raise ValueError('Invalid CWLV header or level ID')
    if sum(header[:-2]) & 0xffff != int.from_bytes(header[-2:], 'little'):
        raise ValueError('CWLV header checksum mismatch')
    records = header[RECORD_OFFSET:-2]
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
    _validate_members(raw)
    validate_records(records, raw['L1COL'])
    return records, raw, packed


def encode_level(level_id, raw_members, records):
    """Pack a CWLV file and round-trip both its directory and all bytes."""
    if set(raw_members) != set(LEVEL_MEMBERS) or len(records) != RECORD_BYTES:
        raise ValueError('Incomplete CWLV input')
    header = bytearray(_prefix(level_id))
    streams = bytearray()
    for slot, name in enumerate(LEVEL_MEMBERS, 1):
        raw = raw_members[name]
        packed = lzpack.pack(raw)
        header.extend(ENTRY.pack(slot, len(raw), sum(raw) & 0xffff, len(packed)))
        streams.extend(packed)
    header.extend(records)
    header.extend(struct.pack('<H', sum(header) & 0xffff))
    payload = bytes(header + streams)
    checked_records, checked_raw, _ = decode_level(level_id, payload)
    if checked_records != records or checked_raw != raw_members:
        raise ValueError('CWLV round trip failed')
    return payload
