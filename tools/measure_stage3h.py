"""Read the approved Stage 3h disk and measure candidate layouts in memory.

Run with Python 3.10+ from any directory. No files are created. These
allocation trials keep the published PRG for a constant cost. They do
not turn it into a loader for the new file names. See docs/stage3h-memory.md.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

import d81
from lzpack import pack_checked, unpack


RELEASE = Path(__file__).resolve().parents[1] / 'releases' / 'stage3h'
COMMON = ('ACTORS', 'AMIRRB', 'AMIWALL', 'AMISNEAK', 'FOES')
ART = ('L1GFX', 'L1GFX2', 'L1GFX3')
LOCAL = ART + ('L1MAP', 'L1LOW', 'L1COL', 'L1BACK', 'LOOT')
CAPACITY = 79 * 40  # Track 40 is reserved.


def blocks(data):
    return (len(data) + 253) // 254


def allocated(image):
    """Count allocated sectors from the BAM, checking each track bitmap."""
    used = 0
    for t in range(80):
        if t == 39:
            continue
        i = (39*40 + 1 + t//40)*256 + 16 + 6*(t % 40)
        free = int.from_bytes(image[i+1:i+6], 'little').bit_count()
        assert image[i] == free
        used += 40 - free
    return used


def check_disk(files):
    entries = [(name, data, d81.PRG if name == 'CATWALK' else d81.SEQ)
               for name, data in files.items()]
    image = d81.build_disk(entries)
    for name, data, _ in entries:
        assert d81.read_file(image, name) == data
    used = allocated(image)
    assert used == sum(map(blocks, files.values()))
    return used


def trial(label, prg, once, per_level):
    """Fill a second D81 with distinct files of identical level-one size."""
    shared = {'CATWALK': prg, **once}
    single = check_disk({**shared, **per_level})
    reserve = sum(map(blocks, shared.values()))
    cost = sum(map(blocks, per_level.values()))
    count, left = divmod(CAPACITY - reserve, cost)
    copies = {f'{i:02d}-{k}': v for i in range(1, count+1) for k, v in per_level.items()}
    assert check_disk({**shared, **copies}) == CAPACITY - left
    print(f'{label:24} {len(shared)+len(per_level):5} {single:5} {CAPACITY-single:5}'
          f' {reserve:5} {cost:5} {count:5} {left:5}')


def bundle(streams, names):
    # The prototype keeps member sizes in the PRG. Each WZ stream
    # starts with a new dictionary and keeps its own 16-bit limits.
    data = b''.join(streams[k] for k in names)
    offset = 0
    for k in names:
        end = offset + len(streams[k])
        assert unpack(data[offset:end]) == unpack(streams[k])
        offset = end
    assert offset == len(data)
    return data


def compact_collision(raw):
    assert len(raw) == 48 * 256
    rows = [raw[i:i+256] for i in range(0, len(raw), 256)]
    unique = list(dict.fromkeys(rows))
    base = 0x8500
    pages = bytes((base >> 8) + unique.index(r) for r in rows)
    data = b''.join(unique) + pages
    assert base + len(data) <= 0x9f00
    for i, page in enumerate(data[-48:]):
        offset = (page << 8) - base
        assert data[offset:offset+256] == rows[i]
    packed = pack_checked(data)
    print(f'L1COL  {len(rows)} rows, {rows.count(bytes(256))} blank, {len(unique)} unique')
    print(f'RAM    {len(raw)} -> {len(data)}, {len(raw)-len(data)} bytes saved')
    print(f'WZ     {len(pack_checked(raw))} -> {len(packed)} bytes')
    return packed


def check_trial(path, streams, compact, core, level):
    """Optionally compare a local experiment with the approved WZ streams."""
    image = path.read_bytes()
    prg = d81.read_file(image, 'CATWALK')
    assert len(image) == 819200 and prg[:2] == b'\x01\x20'
    assert 0x1fff + len(prg) <= 0x5a00
    try:
        combined = d81.read_file(image, 'CORE')
    except KeyError:
        parts = dict(streams, L1COL=compact)
    else:
        assert combined == core
        parts = {'CORE': core, 'LEVEL01': level}
    for key, data in parts.items():
        assert d81.read_file(image, key) == data
    used = allocated(image)
    assert used == blocks(prg) + sum(map(blocks, parts.values()))
    # PRG includes its 2-byte address. $5A00 is the first occupied
    # byte above the code in both experimental layouts.
    free = 0x5a00 - (0x2001 + len(prg) - 2)
    print(f'{path}  {len(prg)} PRG bytes, {used} blocks, {free} bytes before screen')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('trials', type=Path, nargs='*', help='Optional experimental D81 files')
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    for line in (RELEASE / 'SHA256SUMS').read_text(encoding='ascii').splitlines():
        expected, name = line.split()
        assert sha256((RELEASE / name).read_bytes()).hexdigest() == expected
    image = (RELEASE / 'CATWALK65.D81').read_bytes()
    prg = d81.read_file(image, 'CATWALK')
    assert prg == (RELEASE / 'CATWALK.PRG').read_bytes()
    streams = {n: d81.read_file(image, n) for n in COMMON + LOCAL}
    assert allocated(image) == blocks(prg) + sum(map(blocks, streams.values()))
    compact = compact_collision(unpack(streams['L1COL']))
    core = bundle(streams, COMMON)
    level = bundle(streams, LOCAL)
    smaller = bundle({**streams, 'L1COL': compact}, LOCAL)
    print(f'CORE   {len(core)} bytes, {blocks(core)} blocks')
    print(f'LEVEL  {len(level)} bytes, {blocks(level)} blocks, compact {len(smaller)} bytes')
    for path in args.trials:
        check_trial(path, streams, compact, core, smaller)
    print('Layout                   Files  Used  Free  Once   Per  Sets  Left')
    trial('Current, repeat all SEQs', prg, {}, streams)
    trial('Current, share five', prg, {n: streams[n] for n in COMMON},
          {n: streams[n] for n in LOCAL})
    trial('One SEQ per level', prg, {}, {'ALL': core+level})
    trial('CORE + LEVEL', prg, {'CORE': core}, {'LEVEL': level})
    trial('CORE + ART + DATA', prg, {'CORE': core},
          {'ART': bundle(streams, ART), 'DATA': bundle(streams, LOCAL[len(ART):])})
    trial('CORE + compact LEVEL', prg, {'CORE': core}, {'LEVEL': smaller})
    # Size allowance only. A future header could store version/count
    # in eight bytes and six bytes per stream for lengths and checksum.
    trial('Compact + header budget', prg, {'CORE': bytes(8+6*len(COMMON))+core},
          {'LEVEL': bytes(8+6*len(LOCAL))+smaller})


if __name__ == '__main__':
    main()
