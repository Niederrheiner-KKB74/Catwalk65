"""Catwalk65 Stage 2j SEQ codec, from WorldFight65 Stage 10a tools/lzpack.py.

WZ stores the original byte count as a 24-bit little-endian integer after
the two magic bytes. Each token gives a literal count in the high nibble
and a match length minus four in the low nibble. A count of 15 is extended
with bytes added until one is less than 255. Literal extensions precede the
literals, then a 16-bit little-endian distance precedes match extensions.
Distance zero ends the file. Catwalk limits both sizes to 16 bits and the
distance to the loader's 16 KiB history in bank zero.
"""
from collections import defaultdict

MIN_MATCH = 4
WINDOW = 16384
CHAIN = 96
MAX_SIZE = 0xffff


def _extend(out, length):
    while length >= 255:
        out.append(255)
        length -= 255
    out.append(length)


def _emit(out, literals, distance, length):
    match = length - MIN_MATCH if distance else 0
    out.append((min(len(literals), 15) << 4) | min(match, 15))
    if len(literals) >= 15:
        _extend(out, len(literals) - 15)
    out.extend(literals)
    out.extend(distance.to_bytes(2, 'little'))
    if match >= 15:
        _extend(out, match - 15)


def _longest(data, i, heads):
    best = distance = 0
    candidates = heads.get(data[i:i+MIN_MATCH], ())
    for pos in reversed(candidates[-CHAIN:]):
        if i - pos > WINDOW or i + best == len(data):
            break
        if best and data[pos+best] != data[i+best]:
            continue
        length = MIN_MATCH
        while i + length < len(data) and data[pos+length] == data[i+length]:
            length += 1
        if length > best:
            best, distance = length, i - pos
    return best, distance


def pack(data):
    """Encode one complete SEQ, using one byte of lookahead for better matches."""
    if not 1 <= len(data) <= MAX_SIZE:
        raise ValueError('WZ data size outside 1..65535')
    data = bytes(data)
    out = bytearray(b'WZ' + len(data).to_bytes(3, 'little'))
    heads = defaultdict(list)
    i = start = 0
    while i + MIN_MATCH <= len(data):
        length, distance = _longest(data, i, heads)
        heads[data[i:i+MIN_MATCH]].append(i)
        if not length:
            i += 1
            continue
        # A longer match one byte later can pay for one extra literal.
        following, offset = _longest(data, i+1, heads)
        if following > length + 1:
            i += 1
            heads[data[i:i+MIN_MATCH]].append(i)
            length, distance = following, offset
        _emit(out, data[start:i], distance, length)
        for pos in range(i+1, min(i+length, len(data)-MIN_MATCH+1)):
            heads[data[pos:pos+MIN_MATCH]].append(pos)
        start = i = i + length
    _emit(out, data[start:], 0, 0)
    if len(out) > MAX_SIZE:
        raise ValueError('WZ stream exceeds 16-bit packed length')
    return bytes(out)


def unpack(packed):
    """Decode a single WZ stream within the same bounds as the MEGA65 loader."""
    if not 8 <= len(packed) <= MAX_SIZE or packed[:2] != b'WZ':
        raise ValueError('Invalid WZ stream size or signature')
    size = int.from_bytes(packed[2:5], 'little')
    if not 1 <= size <= MAX_SIZE:
        raise ValueError('Invalid WZ output size')
    out = bytearray()
    i = 5

    def read():
        nonlocal i
        if i == len(packed):
            raise ValueError('Truncated WZ stream')
        i += 1
        return packed[i-1]

    def count(nibble):
        length = nibble
        if nibble == 15:
            while True:
                extra = read()
                length += extra
                if extra < 255:
                    break
        return length

    while True:
        token = read()
        literals = count(token >> 4)
        if i + literals > len(packed) or len(out) + literals > size:
            raise ValueError('Invalid WZ literal count')
        out.extend(packed[i:i+literals])
        i += literals
        distance = read() | (read() << 8)
        if distance == 0:
            if token & 15 or len(out) != size or i != len(packed):
                raise ValueError('Invalid WZ terminator or size')
            return bytes(out)
        if distance > min(len(out), WINDOW):
            raise ValueError('WZ distance exceeds available history')
        length = count(token & 15) + MIN_MATCH
        if len(out) + length > size:
            raise ValueError('WZ match exceeds output size')
        # Matches may overlap their source, even at distance one.
        for _ in range(length):
            out.append(out[-distance])


def pack_checked(data):
    packed = pack(data)
    if unpack(packed) != data:
        raise ValueError('WZ round trip failed')
    return packed
