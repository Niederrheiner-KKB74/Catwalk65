"""Profile assembled gameplay from build/ via verify.py --quick --perf.

Use --perf-full for the through routes. Counts are relative py65 work,
not 45GS02 time. Raster polling is driven manually. DMA traffic counts
explicit $D705 requests, not arbitration, VIC fetches or sample playback.
"""
import argparse
from statistics import mean

from verify_cw6 import MPU
from verify_route import STREET_TICKS, route_keys
from verify_storage import AudioDMA
from verify_trails import FINISH, trail_keys


def check_raster(v):
    """Feed all PAL lines to the assembled sampler, including both wraps."""
    previous = v.m[0xd011:0xd013]
    peak = v.value16('peakLines')
    for line in range(312):
        v.m[0xd011] = 0x1b | ((line >> 8) << 7)
        v.m[0xd012] = line & 255
        elapsed = (line - 249) % 312
        for old in (0, 1, 63, 255, 256, 257, 311):
            v.set_word('peakLines', old)
            v.call('sampleRaster')
            assert v.value16('peakLines') == max(old, elapsed), (line, old, elapsed)
    v.m[0xd011:0xd013] = previous
    v.set_word('peakLines', peak)
    print('312 PAL raster values and seven prior peaks OK')


class Meter(list):
    """Model the three in-game DMA formats across all four map banks.

    The pixel oracle in verify.py knows street tile IDs. For profiling we
    need the actual index words from the current world's Attic map instead.
    The audio model also handles chip RAM behind I/O and ROM.
    """
    def __init__(self, startup, labels):
        super().__init__(startup)
        self.s = labels
        self.attic = startup.attic.copy()
        self.audio = AudioDMA(labels, self.attic)
        self.colour = bytearray(29*192)
        self.jobs = self.size = self.tiles = self.poses = self.guides = 0

    def word(self, address):
        return self[address] | self[address+1] << 8

    def __setitem__(self, key, value):
        super().__setitem__(key, 0 if key == 0xd610 else value)
        if key != 0xd705:
            return
        assert self[0xd702] == self[0xd704] == 0
        j = self[0xd701]*256 + value
        header = self[j:j+7]
        short = header[:3] == [10, 0, 0]
        if not short:
            assert (header[0:2] == [10, 128] and header[3] == 129 and header[5:7] == [0, 0]
                    or header[:6] == [128, 0, 129, 255, 10, 0] and header[6] in (0, 3)), hex(j)
        pos = j + (3 if short else 7)
        n = self.word(pos)
        assert n and self[pos+8:pos+10] == [0, 0]
        self.jobs += 1
        self.size += n
        self.tiles += j == self.s['fetchJob']
        self.poses += j == self.s['wallJob']
        self.guides += j == self.s['guideJob']
        if self.audio.transfer(self, j):
            return
        src = self.word(pos+2) + (self[pos+4] << 16)
        dst = self.word(pos+5) + (self[pos+7] << 16)
        if header[0] == 128:
            offset = dst - 0x82000
            assert 0 <= offset <= len(self.colour)-n
            data = [src & 255]*n if header[6] == 3 else self[src:src+n]
            self.colour[offset:offset+n] = bytes(data)
            return
        if not short:
            src += header[2] << 20
            dst += header[4] << 20
        if src >= 0x8000000:
            data = [self.attic[src+i] for i in range(n)]
        else:
            assert src+n <= len(self)
            data = self[src:src+n]
        if dst >= 0x8000000:
            assert dst+n <= 0x8800000
            self.attic.update(enumerate(data, dst))
        else:
            assert dst+n <= len(self) and (dst+n <= 0x20000 or dst >= 0x40000)
            self[dst:dst+n] = data


def measure(v, world, frames, idle):
    s = v.s
    ram = Meter(v.startup, s)
    cpu = MPU(memory=ram)

    def sync():
        for _ in range(500000):
            cpu.step()
            if cpu.pc == s['loop']:
                return
        raise RuntimeError(f'No return to PAL loop at {cpu.pc:04x}')

    def frame(keys):
        ram[0xdc00], ram[0xd419], ram[0xd012] = 255-keys, 255, 248
        cpu.step()
        ram[0xd012] = 249
        sync()

    def counters():
        return cpu.processorCycles, ram.jobs, ram.size, ram.tiles

    # This part of WZ history must be available after the cold loader.
    # An alternating pattern exposes both clears and stale-state writes.
    gap = slice(s['postLoadFree'], s['postLoadLimit'])
    guard = [0x55 if i % 2 else 0xaa for i in range(gap.start, gap.stop)]
    ram[gap] = guard
    cpu.pc = s['game_start']
    sync()
    frame(0)
    list.__setitem__(ram, 0xd610, ord(str(world)))
    frame(0)
    assert ram[s['worldId']] == world and not ram[s['homeMode']]
    assert ram[s['phase']] == ram.word(s['worldX']) == 0
    before = counters()
    poses, guides = ram.poses, ram.guides
    samples = []
    tick = 0
    for i in range(frames):
        keys = route_keys(tick) if world == 3 else trail_keys(world, tick)
        frame(0 if idle else keys)
        assert ram[gap] == guard, (world, i, 'Post-load workspace changed')
        after = counters()
        samples.append(tuple(b-a for a, b in zip(before, after)))
        before = after
        assert ram[s['state']] == 1 and ram[s['worldId']] == world
        assert ram[s['hp']] == 9 and ram[s['lives']] == 3
        assert ram[s['phase']] == (i+1) % 5
        tick += (i+1) % 5 != 0
    assert (390-ram.word(s['timeLeft']))*40 + ram[s['subSecond']] == tick
    if idle:
        expected = 0, 0
    elif frames == 251:
        expected = (398, 348, 402, 282)[world-1], (0, 450, 210, 210)[world-1]
    else:
        expected = 4046, (2620, 3060, 1790, 3290)[world-1]
    assert (ram.word(s['worldX']), ram.word(s['points'])) == expected, world
    result = []
    for values in zip(*samples):
        peak = max(values)
        result.append(f'{mean(values):.1f}/{peak}@{1+values.index(peak)}')
    print(world, 'idle' if idle else 'play', frames, *result, ram.poses-poses,
          ram.guides-guides, sep=' | ', flush=True)


def run(v):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quick', action='store_true')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--perf', action='store_true')
    mode.add_argument('--perf-full', action='store_true')
    parser.add_argument('--world', type=int, choices=range(1, 5))
    args = parser.parse_args()
    full = args.perf_full
    check_raster(v)
    print('Mean/peak@frame (1-based), followed by total pose transfers')
    print('World | input | frames | py65 cycles | DMA jobs | DMA bytes | tiles | Ami | Toffi')
    for world in ([args.world] if args.world else range(1, 5)):
        ticks = FINISH.get(world, STREET_TICKS)
        # Exclude the last tick, which switches banks or opens the ending.
        frames = ticks + (ticks-1)//4 - 1
        measure(v, world, 1000 if full else 251, True)
        measure(v, world, frames if full else 251, False)
