"""Run with python ../tools/verify.py --perf from build/.

The py65 NMOS 6502 cycle counts measure relative CPU work only. DMA costs
are separate, without bus arbitration, Attic latency or video timing.
"""
from statistics import mean


# Totals from the stable 2i3 program (4351a82), same inputs and warm-up.
# Keep the four metrics separate. Converting DMA bytes to CPU cycles
# would imply timing assumptions about the physical MEGA65.
BASELINE = {
    #       py65 cycles, jobs, DMA bytes, tile fetches
    'Idle': (1_223_172, 950, 358_500, 0),
    'Run': (1_993_444, 1_979, 950_224, 312),
    'Climb': (22_698_775, 35_928, 8_608_114, 7_772),
    'Fall': (2_139_388, 5_666, 870_512, 2_995),
}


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


def run(v):
    """Reuse the normal loader, DMA checks, rendered frames and controls."""
    class Meter(v.Ram):
        jobs = size = 0

        def __setitem__(self, address, value):
            super().__setitem__(address, value)
            if address == 0xd705:
                job = self[0xd701] * 256 + value
                # Both extended layouts have four extra option bytes.
                extended = self[job] == 0x80 or self[job+1] == 0x80
                self.size += self.word(job + (7 if extended else 3))
                self.jobs += 1

    v.m = v.cpu.memory = ram = Meter(v.m)
    print('Per-frame mean / peak (change from Stage 2i3)')
    print('Route  Frames | py65 cycles | DMA jobs | DMA bytes | Tile fetches')

    def measure(name, inputs):
        samples = []
        for keys in inputs:
            before = v.cpu.processorCycles, ram.jobs, ram.size, ram.tile_count
            v.frame(255-keys, 255)
            after = v.cpu.processorCycles, ram.jobs, ram.size, ram.tile_count
            samples.append(tuple(b-a for a, b in zip(before, after)))
        print(f'{name:6s} {len(samples):5d}', end='')
        for values, old in zip(zip(*samples), BASELINE[name]):
            change = f'{100*(sum(values)/old-1):+.1f}%' if old else 'n/a'
            print(f' | {mean(values):.1f}/{max(values)} ({change})', end='')
        print()

    # Exclude initial population of the cache and the fire-to-start frame.
    v.game_start()
    v.frame(239, 255)
    measure('Idle', [0]*50)
    assert v.value16('worldX') == 0 and v.get('grounded')

    v.game_start()
    v.frame(239, 255)
    measure('Run', (v.awning_keys((4*f+4)//5 - 1) for f in range(1, 151)))
    assert v.value16('worldX') == 240 and v.get('hp') == 3

    v.game_start()
    v.frame(239, 255)
    measure('Climb', (v.awning_keys((4*f+4)//5 - 1) for f in range(1, 1128)))
    assert (v.value16('worldX'), v.value16('feet'), v.get('hp')) == (1076, 192, 3)

    v.game_start()
    v.setup(954, 814, 0)
    v.set_word('feet', 104)
    v.call('render')
    v.cpu.pc = v.s['loop']
    measure('Fall', (8*(f < 36) + (f == 0) for f in range(85)))
    assert v.value16('feet') == v.GROUND and v.get('grounded')
