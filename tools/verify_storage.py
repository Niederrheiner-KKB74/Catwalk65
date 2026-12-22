"""Check the 4096-pixel street, Attic allocation and D81 capacity from build/."""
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


def verify():
    root = Path(__file__).resolve().parents[1]
    image = Path('CATWALK65.D81').read_bytes()
    prg = Path('CATWALK.PRG').read_bytes()
    assert len(image) == 819200 and d81.read_file(image, 'CATWALK') == prg
    bundled = {name: d81.read_file(image, name) for name in BUNDLES}
    entries = [('CATWALK', prg, d81.PRG)] + [
        (name, data, d81.SEQ) for name, data in bundled.items()]
    assert image == d81.build_disk(entries, title='CATWALK65 4F', disk_id='4F')
    free = free_blocks(image)
    assert free + sum((len(data)+253)//254 for _, data, _ in entries) == 3160
    print(f'Disk, {len(entries)} files, {3160-free} blocks used, {free} free')
    for name, data, _ in entries:
        print(f'{name:10} {len(data):6} bytes, {(len(data)+253)//254} blocks')

    old = (root/'releases/stage4b1/CATWALK65.D81').read_bytes()
    members = disk_members(image, symbols())
    raw = {name: unpack(data) for name,data in members.items()}
    assert not {'EAST', 'L1E', 'L1SE'} & set(raw)
    assert raw['REEDS'][0xc000:0xfc00] == bytes(0x3c00)
    verify_collision(raw['L1COL'], 'Street')
    spans = sorted((address,address+len(raw[name])) for name,(address,_,_) in SLOTS.items())
    labels = symbols()
    spans = sorted(spans + [(0x8300800, 0x8300800+labels['loaderEnd']-0x7300),
                            (0x828c300, 0x828ca40)])
    cursor, used = 0x8000000, 0
    for start,end in spans:
        assert cursor <= start < end <= 0x8800000
        used += end-start
        cursor = end
    print(f'Attic {used:,} bytes used, {8388608-used:,} free, {0x8800000-cursor:,} contiguous at end')
    # Reconstruct each trail from its actual disk atlas and map words.
    # The street leaves bank 4 empty. Trail art stays in banks 5..10.
    banks = [b'']*5 + [raw[k] for k in ('FORESTA','FORESTB','YARDA','YARDB','GARDENA','GARDENB')]
    for name in ('WOOD', 'COURT', 'GROVE'):
        data = raw[name]
        assert len(data) == 0xcc00
        assert data[0xc000:0xc300] == bytes(0x300)
        verify_collision(data[0xc300:0xc700], name)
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
