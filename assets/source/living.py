"""Stage 8d. A bank of small transparent animations for each chapter."""
from PIL import Image, ImageDraw

import city8d
import nature8d

NAMES = ('motes', 'breeze', 'lights', 'pollen')
SLOTS = 32
LISTS = 71*512   # same FCM list offsets as the original FOES bank
RESERVED = (20, 20, 0, 61)   # moving platforms in the transient glyph area
# Each of these clips may rest in its last pose between cycles.
INTERMITTENT = {'leaf', 'squirrel', 'sun', 'leak', 'casement', 'passer', 'westbound', 'frog'}


def pack(out, world, street, street_peak, falling):
    """Share glyphs across clips and share entire clips between placements."""
    bank = bytearray(LISTS)
    tiles, clips, sites = {}, {}, []
    next_tile = 0x300
    frames = 0
    source = nature8d if world in (1, 4) else city8d
    for name, x, y, draw, count, speed, delay in source.sites(world):
        assert not (x | y) & 7 and 0 <= x < 4096 and 0 <= y < 768
        assert count & (count-1) == 0 and 1 <= count <= 64
        assert 1 <= speed <= 6 and 0 <= delay < count
        if name not in clips:
            clips[name] = frames, count, draw
            for t in range(count):
                canvas = Image.new('L', (256, 320))
                draw(ImageDraw.Draw(canvas), t)
                assert canvas.getextrema()[1] < (48 if world == 3 else 60)
                record = bytearray([1])
                left, top, right, bottom = canvas.getbbox() or (0, 0, 0, 0)
                for v in range(top & ~7, bottom, 8):
                    for u in range(left & ~7, right, 8):
                        cell = canvas.crop((u, v, u+8, v+8)).tobytes()
                        if not any(cell):
                            continue
                        assert x+u < 4096 and y+v < 768, (name, x, y, u, v)
                        if cell not in tiles:
                            if next_tile == LISTS:
                                next_tile = LISTS+256*64
                            tiles[cell] = next_tile
                            next_tile += 64
                        addr = tiles[cell]
                        record.extend((u//8, v//8, addr & 255, addr >> 8))
                assert len(record) <= 64, (name, t)
                record[0] = len(record)
                bank.extend(record.ljust(64, b'\0'))
                frames += 1
        first, length, fn = clips[name]
        assert count == length and fn == draw
        # Only records with a natural resting pose may hold their final frame.
        if name in INTERMITTENT:
            assert count in (32, 64)
        # The high bit requests occasional pauses at a complete loop boundary.
        phase = delay | (128 if name in INTERMITTENT else 0)
        sites.append((x//8 & 255, x//2048, y//8, first, count-1, phase, speed))
    assert 0 < len(sites) <= SLOTS and frames <= 256 and next_tile < 65536
    for glyph, offset in tiles.items():
        if offset >= len(bank):
            bank.extend(bytes(offset+64-len(bank)))
        bank[offset:offset+64] = glyph

    # Street-only records keep their indices for the pots, birds and lids.
    # Elsewhere they are never traversed, so leave a compressible blank prefix.
    empty = (0,)*7
    rows = (street if world == 3 else [empty]*len(street))+sites
    rows += [empty]*(SLOTS-len(sites))
    header = b''.join(map(bytes, zip(*rows))) + bytes((len(street)+len(sites)-1, RESERVED[world-1]))
    assert len(header) <= 0x300
    bank[:len(header)] = header
    # Maximise each site's cost separately, so asynchronous pauses and
    # every possible clock phase are covered. Rows 1..25, columns 0..40.
    peak = street_peak if world == 3 else [[0]*473 for _ in range(72)]
    for lo, hi, y, start, mask, _, _ in sites:
        x = lo+256*hi
        poses = []
        for i in range(start, start+mask+1):
            p = LISTS+i*64
            poses.append([(x+bank[k], y+bank[k+1]) for k in range(p+1, p+bank[p], 4)])
        cells = set().union(*poses)
        assert cells
        for top in range(max(0, min(b for a,b in cells)-25), min(72, max(b for a,b in cells))):
            rows = {tuple(u for u,v in pose if top < v <= top+25) for pose in poses}
            for left in range(max(0,x-40), min(473, max(a for a,b in cells)+1)):
                peak[top][left] += max(sum(left <= u <= left+40 for u in row) for row in rows)
    limit = 72-RESERVED[world-1]
    total = max(map(max,peak))+(falling if world == 3 else 0)
    assert total <= limit, (world, total, limit)
    (out/(NAMES[world-1]+'.bin')).write_bytes(bank)
    print(f'{NAMES[world-1]}: {len(sites)} sites, {frames} frames, {len(tiles)} glyphs, bound {total}/{limit} cells')
    return header
