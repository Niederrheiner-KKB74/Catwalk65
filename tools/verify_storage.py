"""Check the combined street, Attic allocation and D81 capacity from build/."""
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
    banks = [raw[k] for k in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL','EAST')]
    assert old[0][:4096] == banks[0][:4096]
    assert old[6] == raw['L1BACK'] and old[7][-768:] == raw['LOOT'][152*64:164*64]
    before = list(street_tiles(old[:3], old[3]+old[4]))
    joined = b''.join(raw[k] for k in ('L1MAP','L1LOW','L1E','L1SE'))
    start = 1024 if name == 'LEVEL2' else 0
    after = list(street_tiles(banks,b''.join(joined[i:i+1024] for i in range(start,len(joined),2048))))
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
    assert image == d81.build_disk(entries, title='CATWALK65 4E6', disk_id='E6')
    free = free_blocks(image)
    assert free + sum((len(data)+253)//254 for _, data, _ in entries) == 3160
    print(f'Disk, {len(entries)} files, {3160-free} blocks used, {free} free')
    for name, data, _ in entries:
        print(f'{name:10} {len(data):6} bytes, {(len(data)+253)//254} blocks')

    old = (root/'releases/stage4b1/CATWALK65.D81').read_bytes()
    members = disk_members(image, symbols())
    raw = {name: unpack(data) for name,data in members.items()}
    assert raw['REEDS'][0xc000:0xc700] == Path('gen/level2/collision.bin').read_bytes()
    assert raw['REEDS'][0xc000:0xc700] == raw['L1COL']
    spans = sorted((address,address+len(raw[name])) for name,(address,_,_) in SLOTS.items())
    labels = symbols()
    spans = sorted(spans + [(0x8300800, 0x8300800+labels['loaderEnd']-0x7000),
                            (0x828c000, 0x828ca40)])
    cursor, used = 0x8000000, 0
    for start,end in spans:
        assert cursor <= start < end <= 0x8800000
        used += end-start
        cursor = end
    print(f'Attic {used:,} bytes used, {8388608-used:,} free, {0x8800000-cursor:,} contiguous at end')
    # Reconstruct each trail from its actual disk atlas and map words.
    banks = [raw[k] for k in ('L1GFX','L1GFX2','L1GFX3','LOCAL','EAST',
                               'FORESTA','FORESTB','YARDA','YARDB','GARDENA','GARDENB')]
    for name in ('WOOD', 'COURT', 'GROVE'):
        data = raw[name]
        assert len(data) == 0xcc00
        top = raw[{'WOOD':'TREE','COURT':'LOFT','GROVE':'ROSE'}[name]]
        assert len(top)==0x8400
        source = (Path('gen')/(name.lower()+'.pixels')).read_bytes()
        width = 4096
        assert len(source) == width*768
        # The 32 omitted rows use exactly the same tiles as the first stored row.
        assert source[:256*width] == source[256*width:264*width]*32
        for i, tile in enumerate(street_tiles(banks, top[:0x4000]+data[:0xc000])):
            row, col = divmod(i, width//8)
            offset = (row+32)*8*width+col*8
            assert tile == b''.join(source[j:j+8] for j in range(offset,offset+8*width,width)), (name,i)
        print(f'{name} matches all 49,152 source cells including the sky')
    streets = [compare_4b1(old, name, raw, (source/'records.bin').read_bytes())
               for name,source in (('LEVEL1',Path('gen')),('LEVEL2',Path('gen/level2')))]
    locals_by_level = [raw['LOCAL'],raw['EAST']]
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

    common = streets[0] & streets[1]
    art = raw['L1GFX'][4096:] + raw['L1GFX2'] + raw['L1GFX3']
    library = {art[i:i+64] for i in range(0, len(art), 64)}
    assert common <= library <= streets[0] | streets[1]
    assert len(art) == 64*len(library)
    for bank, street in zip(locals_by_level, streets):
        expected = street - library
        assert len(bank) == 64*len(expected)
        assert {bank[i:i+64] for i in range(0, len(bank), 64)} == expected
    # All three shared banks include the 64 HUD cells in their combined total.
    shared = [raw[k] for k in ('L1GFX', 'L1GFX2', 'L1GFX3')]
    peak = max(len(bank)//64 for bank in shared+locals_by_level)
    assert peak < 1024
    # One fewer slot per bank cannot fit all the art, even after promotion.
    overflow = sum(max(0, len(tiles-common)-(peak-1)) for tiles in streets)
    assert 64+len(common)+overflow > 3*(peak-1)
    print(f'{len(common)} common glyphs, {len(library)-len(common)} promoted, '
          f'peak {peak} cells, both local banks disjoint')


if __name__ == '__main__':
    verify()
