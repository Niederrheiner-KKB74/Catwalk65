"""Run in build/. Check Stage 3e1 space savings and trial D81 layouts in memory.

Use the actual Level 1 payloads as stand-ins. This measures file allocation
only. The game loads one level and the published disk contains one copy.
"""
from pathlib import Path

import d81
from lzpack import unpack
from verify_loader import SLOTS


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
                 for name in SLOTS if name not in shared]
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
    # Same program and current level for both layouts. The raw disk
    # is a capacity comparison only. The loader expects WZ streams.
    raw = [('CATWALK', Path('CATWALK.PRG').read_bytes(), d81.PRG)]
    raw.extend((name, Path('gen', slot[2]).read_bytes(), d81.SEQ)
               for name, slot in SLOTS.items())
    old = d81.build_disk(raw)
    new = Path('CATWALK65.D81').read_bytes()
    assert len(old) == len(new) == 819200
    before, after = {}, {}
    for name in ('CATWALK', *SLOTS):
        before[name] = d81.read_file(old, name)
        after[name] = d81.read_file(new, name)
        if name != 'CATWALK':
            assert unpack(after[name]) == before[name], name
        print(f'{name:10} {len(before[name]):6} -> {len(after[name]):6} bytes')
    for image, files in ((old, before), (new, after)):
        free = free_blocks(image)
        assert free + sum((len(data)+253)//254 for data in files.values()) == 3160
        print(f'{3160-free} blocks used, {free} free')
        # LOOT now contains local street pixels, so each level needs its own.
        for shared in ((), ('ACTORS', 'AMIRRB', 'AMIWALL', 'AMISNEAK', 'FOES')):
            copies, unused = capacity(files, shared)
            print(f'  {copies} sets, {unused} blocks left, shared: CATWALK', *shared)


if __name__ == '__main__':
    verify()
