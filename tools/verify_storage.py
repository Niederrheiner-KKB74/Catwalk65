"""Run in build/. Check Stage 4a file packing and trial D81 layouts in memory.

Use the actual Level 1 payloads as stand-ins. This measures file allocation
only. The game loads one level at a time. Compare the actual two-level disk separately.
"""
from pathlib import Path

import d81
from lzpack import unpack
from verify_loader import BUNDLES, SLOTS, disk_members, symbols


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
    # Use exactly the same program and WZ members in both packed layouts.
    image = Path('CATWALK65.D81').read_bytes()
    prg = Path('CATWALK.PRG').read_bytes()
    assert len(image) == 819200 and d81.read_file(image, 'CATWALK') == prg
    packed = disk_members(image, symbols())
    raw = {name: Path('gen', slot[2]).read_bytes() for name, slot in SLOTS.items()}
    for name in SLOTS:
        assert unpack(packed[name]) == raw[name], name
        print(f'{name:10} {len(raw[name]):6} -> {len(packed[name]):6} bytes')
    bundled = {name: d81.read_file(image, name) for name in BUNDLES}
    for name, members in BUNDLES.items():
        assert bundled[name] == b''.join(packed[key] for key in members)
        print(f'{name:10} {len(bundled[name]):6} bytes, {len(members)} WZ members')

    for label, files, shared in (('Raw', raw, BUNDLES['CORE']),
                                 ('Separate WZ', packed, BUNDLES['CORE']),
                                 ('Bundled WZ', bundled, ('CORE',))):
        entries = [('CATWALK', prg, d81.PRG)]
        entries.extend((name, data, d81.SEQ) for name, data in files.items())
        trial = d81.build_disk(entries)
        if label == 'Bundled WZ':
            second = disk_members(image, symbols(), 2)
            payload = b''.join(second[k] for k in BUNDLES['LEVEL1'])
            assert image == d81.build_disk(entries+[('LEVEL2', payload, d81.SEQ)])
            assert payload != bundled['LEVEL1']
            print(f'Actual 4a disk: {free_blocks(image)} free blocks')
        free = free_blocks(trial)
        assert free + sum((len(data)+253)//254 for _, data, _ in entries) == 3160
        print(f'{label}, {len(entries)} files, {3160-free} blocks used, {free} free')
        copies, unused = capacity({'CATWALK': prg, **files}, shared)
        print(f'  {copies} sets, {unused} blocks left, shared: CATWALK', *shared)


if __name__ == '__main__':
    verify()
