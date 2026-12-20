"""Run in build/. Check both Stage 4d files and trial D81 layouts in memory.

Repeat each level independently to estimate capacity with a shared CORE.
This measures allocation only. The test game supports level IDs 1 and 2.
"""
from pathlib import Path
import struct

import d81
from lzpack import unpack
from verify_loader import BUNDLES, CORE, LEVEL, SLOTS, HEADER, disk_members, symbols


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
    for count in range(1, 100):
        batch = [(f'{count:02d}-{name}', files[name], d81.SEQ)
                 for name in files if name != 'CATWALK' and name not in shared]
        try:
            candidate = d81.build_disk(entries+batch)
        except ValueError as exc:
            if str(exc) != 'disk full or empty file' or count == 1:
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


def compare_4b1(previous, name, raw, records):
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
    assert old[6] == raw['L1BACK'] and old[7][-768:] == raw['LOOT'][-768:]
    before = list(street_tiles(old[:3], old[3]+old[4]))
    after = list(street_tiles(banks, raw['L1MAP']+raw['L1LOW']))
    assert len(after) == 49152 and before != after
    street = (Path('gen' if name == 'LEVEL1' else 'gen/level2')/'street.bin').read_bytes()
    for i, tile in enumerate(after):
        y, x = divmod(i, 512)
        pos = y*8*4096 + x*8
        assert tile == b''.join(street[j:j+8] for j in range(pos, pos+8*4096, 4096))
    print(f'{name} matches all 49,152 source cells. HUD and backdrop match 4b1.')
    return set(after)


def verify():
    root = Path(__file__).resolve().parents[1]
    image = Path('CATWALK65.D81').read_bytes()
    prg = Path('CATWALK.PRG').read_bytes()
    assert len(image) == 819200 and d81.read_file(image, 'CATWALK') == prg
    bundled = {name: d81.read_file(image, name) for name in BUNDLES}
    entries = [('CATWALK', prg, d81.PRG)] + [
        (name, data, d81.SEQ) for name, data in bundled.items()]
    assert image == d81.build_disk(entries)
    free = free_blocks(image)
    assert free + sum((len(data)+253)//254 for _, data, _ in entries) == 3160
    print(f'Disk, {len(entries)} files, {3160-free} blocks used, {free} free')
    for name, data, _ in entries:
        print(f'{name:10} {len(data):6} bytes, {(len(data)+253)//254} blocks')

    old = (root/'releases/stage4b1/CATWALK65.D81').read_bytes()
    members = disk_members(image, symbols())
    # Keep Ami, HUD and the original 47 enemy poses.
    core = d81.read_file(old, 'CORE')
    prefix = b''.join(members[k] for k in CORE[:4])
    assert core.startswith(prefix)
    assert unpack(core[len(prefix):]) == unpack(members['FOES'])[:47*512]
    streets = []
    locals_by_level = []
    for level in (1, 2):
        name = f'LEVEL{level}'
        source = Path('gen') if level == 1 else Path('gen/level2')
        packed = disk_members(image, symbols(), level)
        raw = {k: ((Path('gen') if k in CORE else source)/slot[2]).read_bytes()
               for k, slot in SLOTS.items()}
        for key in SLOTS:
            assert unpack(packed[key]) == raw[key], key
        streets.append(compare_4b1(old, name, raw, (source/'records.bin').read_bytes()))
        locals_by_level.append(raw['LOCAL'])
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
            copies, unused = capacity({'CATWALK': prg, **files}, shared)
            print(f'  {label}: {copies} copies, {unused} blocks left')

    common = streets[0] & streets[1]
    art = raw['L1GFX'][4096:] + raw['L1GFX2'] + raw['L1GFX3']
    for bank, expected in [(art, common), *zip(locals_by_level, (s-common for s in streets))]:
        assert len(bank) == 64*len(expected)
        assert {bank[i:i+64] for i in range(0, len(bank), 64)} == expected
    print(f'{len(common)} street glyphs stored once, both local banks disjoint')


if __name__ == '__main__':
    verify()
