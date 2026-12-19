"""Exercise the actual startup assembly with mocked KERNAL vectors and DMAgic.

Run from the build directory. No ROM required. This only models the services
used by the loader, not timing or the VIC. See docs/stage2i2.md for Xemu.
"""
import re
import struct
from pathlib import Path
from py65.devices.mpu6502 import MPU
import d81

# An independent expectation, including the addresses and the on-disk order.
SLOTS = {
    'L1GFX':  (0x8000000, None, 'tiles.bin'),
    'L1GFX2': (0x8010000, None, 'tiles2.bin'),
    'L1GFX3': (0x8020000, None, 'tiles3.bin'),
    'L1MAP':  (0x8204000, None, 'maps.bin'),
    'L1LOW':  (0x8210000, None, 'lower.bin'),
    'ACTORS': (0x8300000, 0x8000, 'actors.bin'),
    'AMIRRB': (0x8302000, 0x12000, 'ami_rrb.bin'),
    'L1COL':  (0x8230000, 0x8500, 'collision.bin'),
    'L1BACK': (0x8220000, 0x5a800, 'backdrop.bin'),
}


def assets():
    disk = Path('CATWALK65.D81').read_bytes()
    assert len(disk) == 819200
    files = {}
    for i, name in enumerate(['CATWALK', *SLOTS]):
        entry = (39 * 40 + 3) * 256 + i * 32 + 2
        assert disk[entry] == (d81.SEQ if i else d81.PRG)
        assert disk[entry+3:entry+19].rstrip(b'\xa0') == name.encode()
        files[name] = d81.read_file(disk, name)
        expected = Path('gen', SLOTS[name][2]) if i else Path('CATWALK.PRG')
        assert files[name] == expected.read_bytes()
    valid = set()
    for i, name in enumerate(('L1GFX', 'L1GFX2', 'L1GFX3')):
        n = len(files[name])
        assert 0 < n < 65536 and n % 64 == 0
        start = 0x1000 + 1024*i
        valid.update(range(start, start+n//64))
    for name in ('L1MAP', 'L1LOW'):
        assert len(files[name]) == 48 * 1024
        assert set(struct.unpack('<24576H', files[name])) <= valid, name
    assert len(files['ACTORS']) == 1152
    assert 0 < len(files['AMIRRB']) <= 0xd800 and len(files['AMIRRB']) % 256 == 64
    assert len(files['L1COL']) == 256 * 48
    assert 0x1b00+128 <= len(files['L1BACK']) <= 0x5800 and len(files['L1BACK']) % 64 == 0
    return files


def symbols():
    return {k: int(v, 16) for k, v in re.findall(
        r'\.label (\w+)=\$([a-f0-9]+)', Path('main.sym').read_text())}


class StartupRam(list):
    def __init__(self, fault=''):
        super().__init__([0] * 0x60000)
        self.attic = {}
        self.reads = []
        self.fault = fault

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        if key != 0xd705:
            return
        assert self[0xd702] == self[0xd704] == 0
        j = self[0xd701] * 256 + value
        assert 0x3b00 <= j and j+17 <= 0x4000
        b = self[j:j+17]
        assert b[:2] == [10, 128] and b[3] == 129 and b[5:7] == [0, 0]
        assert b[15:] == [0, 0]
        n = b[7] + b[8] * 256
        src = b[9] + (b[10] << 8) + (b[11] << 16) + (b[2] << 20)
        dst = b[12] + (b[13] << 8) + (b[14] << 16) + (b[4] << 20)
        assert n and b[11] < 16 and b[14] < 16
        assert (dst+n <= 0x1f800 or 0x5a800 <= dst < dst+n <= 0x60000
                or dst >= 0x8000000), 'Startup wrote outside the reserved slots'
        if dst >= 0x8000000:
            assert src == 0x7c00 and n <= 256
            assert any(a <= dst and dst+n <= a+len(self.expected[f])
                       for f, (a, _, _) in SLOTS.items())
            if self.fault != 'no attic':
                self.attic.update(enumerate(self[src:src+n], dst))
            return
        if dst == 0x7c00:
            assert n <= 256 and src % 256 == 0
            self.reads.append((src, n))
        else:
            assert any((src, dst, n) == (a, c, len(self.expected[f]))
                       for f, (a, c, _) in SLOTS.items() if c is not None)
        if src >= 0x8000000:
            self[dst:dst+n] = [self.attic.get(i, 0) for i in range(src, src+n)]
            if dst == 0x5a800 and self.fault == 'bank5':
                # Attic data is intact. Only a read-back from chip RAM
                # can detect this damaged final byte of the backdrop.
                self[dst+n-1] ^= 1
        else:
            assert dst == 0x7c00
            self[dst:dst+n] = self[src:src+n]


def fault_suffix(name):
    return name.removeprefix('L1').removeprefix('AMI').lower()


def boot(files, labels, fault='', device=8):
    ram = StartupRam(fault)
    ram.expected = files
    program = files['CATWALK']
    assert program[:2] == b'\x01\x20' and program[6:11] == b'\x9e8448'
    ram[0x2001:0x2001+len(program)-2] = program[2:]
    ram[0xba] = device
    cpu = MPU(memory=ram, pc=8448)
    cpu.p &= ~cpu.INTERRUPT
    cpu.stPushWord(0xffe)
    active = opened = bank_set = False
    output = bytearray()
    names = []
    # Allow for CHRIN, READST and the checksum loop for each byte,
    # plus a fixed setup allowance. The full disk exceeds 300 KiB.
    for _ in range(20000 + 40*sum(len(files[f]) for f in SLOTS)):
        pc = cpu.pc
        if pc in (0xfff, labels['game_start']):
            break
        if pc < 0xff00:
            cpu.step()
            continue
        assert not cpu.p & cpu.INTERRUPT
        cpu.p &= ~cpu.CARRY
        if pc == 0xffd2:
            assert not active and not opened
            output.append(cpu.a)
        elif pc == 0xffba:
            assert (cpu.a, cpu.x, cpu.y) == (2, max(device, 8), 2)
            bank_set = False
        elif pc == 0xff6b:
            assert cpu.a == cpu.x == 0
            bank_set = True
        elif pc == 0xffbd:
            assert bank_set
            ptr = cpu.x + 256 * cpu.y
            path = bytes(ram[ptr:ptr+cpu.a]).decode('ascii')
            assert path.endswith(',S,R')
            name = path[:-4]
            names.append(name)
        elif pc == 0xffc0:
            assert not opened
            suffix = fault_suffix(name)
            if fault == 'open' or fault == f'missing_{suffix}':
                cpu.p |= cpu.CARRY
            else:
                opened = True
                data = files[name]
                if fault == f'corrupt_{suffix}':
                    data = data[:-1] + bytes([data[-1] ^ 1])
                if fault == f'short_{suffix}':
                    data = data[:-1]
                if name == 'L1MAP':
                    if fault == 'short':
                        data = data[:-1]
                    elif fault == 'page':
                        data = data[:256]
                    elif fault == 'long':
                        data += b'?'
                    elif fault == 'corrupt':
                        # A single bad high byte near the last column.
                        data = data[:-1] + bytes([data[-1] ^ 1])
                pos = 0
        elif pc == 0xffc6:
            assert opened and cpu.x == 2
            if fault == 'chkin':
                cpu.p |= cpu.CARRY
            else:
                active = True
        elif pc == 0xffcf:
            assert active
            cpu.a = data[pos]
            pos += 1
        elif pc == 0xffb7:
            cpu.a = 0x40 if pos == len(data) else 0
            if fault == 'read' and pos == 257:
                cpu.a |= 2
        elif pc == 0xffcc:
            active = False
        elif pc == 0xffc3:
            assert not active and opened and cpu.a == 2
            opened = False
        else:
            raise AssertionError(hex(pc))
        cpu.pc = cpu.stPopWord() + 1
    else:
        raise AssertionError('loader timeout')
    assert not active and not opened
    text = output.decode('ascii')
    assert not any(ram[0x40000:0x5a800])
    assert not any(ram[0x5a800+len(files['L1BACK']):0x60000])
    if fault != 'no attic':
        assert 'CATWALK65 2I2 - ATTIC OK' in text
    if fault == 'bank5':
        assert bytes(ram[0x5a800:0x5a800+len(files['L1BACK'])]) != files['L1BACK']
    if fault:
        assert pc == 0xfff and cpu.p & cpu.CARRY, fault
        return text
    assert pc == labels['game_start'] and names == list(SLOTS) and 'CHECKSUMS OK' in text
    reads = [(0x8000000, 1)] * 2  # Attic presence probes
    for name, (attic, chip, _) in SLOTS.items():
        data = files[name]
        source = attic if chip is None else chip
        reads.extend((source+i, min(256, len(data)-i)) for i in range(0, len(data), 256))
        if chip is not None:
            assert bytes(ram[chip:chip+len(data)]) == data
        assert bytes(ram.attic[attic+i] for i in range(len(data))) == data
    assert ram.reads == reads, 'Wrong verification source, page order or partial page length'
    return ram


def small_fixture(files, labels):
    """Keep the original loader code, names, number of banks and addresses.

    After the full disk boot, repeat failure paths with fewer page loops.
    Use two pages and retain any partial page, patching just the lengths
    and sums in a private copy of the descriptors. The real PRG is untouched.
    """
    program = bytearray(files['CATWALK'])
    result = {}
    for i, name in enumerate(SLOTS):
        data = files[name]
        offset = labels['ld_table'] - 0x2001 + 2 + i*13 + 9
        assert struct.unpack_from('<HH', program, offset) == (len(data), sum(data) & 0xffff)
        data = data[:512 + len(data) % 256]
        struct.pack_into('<HH', program, offset, len(data), sum(data) & 0xffff)
        result[name] = data
    result['CATWALK'] = bytes(program)
    return result


if __name__ == '__main__':
    files, labels = assets(), symbols()
    boot(files, labels)
    print('Full disk, nine SEQ files, all DMA destinations and read-back checks OK')
    files = small_fixture(files, labels)
    for device in (0, 9):
        boot(files, labels, device=device)
    faults = [
        ('no attic', 'CATWALK65 REQUIRES ATTIC RAM'), ('open', 'DISK ERROR: L1GFX'),
        ('chkin', 'DISK ERROR: L1GFX'), ('read', 'DISK ERROR: L1GFX'),
        ('short', 'WRONG SIZE: L1MAP'), ('page', 'WRONG SIZE: L1MAP'),
        ('long', 'WRONG SIZE: L1MAP'), ('corrupt', 'CHECKSUM ERROR: L1MAP'),
        ('bank5', 'CHECKSUM ERROR: L1BACK')
    ]
    for name in SLOTS:
        suffix = fault_suffix(name)
        if name != 'L1GFX':
            faults.append((f'missing_{suffix}', f'DISK ERROR: {name}'))
        if name != 'L1MAP':
            faults.append((f'short_{suffix}', f'WRONG SIZE: {name}'))
            faults.append((f'corrupt_{suffix}', f'CHECKSUM ERROR: {name}'))
    for fault, error in faults:
        result = boot(files, labels, fault)
        assert error in result.splitlines(), result
        print(f'{fault}: {error}')
    print(f'Stage 2i2 loader OK, {len(faults)} simulated errors rejected with short fixtures')
