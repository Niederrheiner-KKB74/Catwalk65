"""Run in build/. Check both Stage 4a files and trial D81 layouts in memory.

Repeat each level independently to estimate capacity with a shared CORE.
This measures allocation only. The test game supports level IDs 1 and 2.
"""
from pathlib import Path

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

    old = (root/'releases/stage3j/CATWALK65.D81').read_bytes()
    # Only the first WZ member changes in each bundle. Compare
    # every byte outside the three text rows and the new heart.
    members = disk_members(image, symbols())
    for bundle, keys in (('CORE', CORE), ('LEVEL1', LEVEL)):
        previous = d81.read_file(old, bundle)
        tail = b''.join(members[k] for k in keys[1:])
        assert previous.endswith(tail)
        before = unpack(previous[:-len(tail)])
        after = unpack(members[keys[0]])
        assert len(before) == len(after)
        if bundle == 'LEVEL1':
            assert before[:60*64] == after[:60*64] and before[61*64:] == after[61*64:]
        else:
            assert before[40:80] == after[40:80] and before[160:] == after[160:]
    for level in (1, 2):
        name = f'LEVEL{level}'
        source = Path('gen') if level == 1 else Path('gen/level2')
        packed = disk_members(image, symbols(), level)
        raw = {k: ((Path('gen') if k in CORE else source)/slot[2]).read_bytes()
               for k, slot in SLOTS.items()}
        for key in SLOTS:
            assert unpack(packed[key]) == raw[key], key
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


if __name__ == '__main__':
    verify()
