"""Exercise the actual startup assembly with mocked KERNAL vectors and DMAgic.

Run from the build directory. No ROM required. This only models the services
used by the loader, not timing or the VIC. See docs/stage3h1.md for Xemu.
"""
import re
import struct
from pathlib import Path
from py65.devices.mpu6502 import MPU
import d81
from lzpack import unpack

# An independent expectation, including the addresses and the on-disk order.
SLOTS = {
    'L1GFX':  (0x8000000, None, 'tiles.bin'),
    'L1GFX2': (0x8010000, None, 'tiles2.bin'),
    'L1GFX3': (0x8020000, None, 'tiles3.bin'),
    'L1MAP':  (0x8204000, None, 'maps.bin'),
    'L1LOW':  (0x8210000, None, 'lower.bin'),
    'ACTORS': (0x8300000, 0x7d00, 'actors.bin'),
    'AMIRRB': (0x8302000, 0x12000, 'ami_rrb.bin'),
    'L1COL':  (0x8230000, 0x8500, 'collision.bin'),
    'L1BACK': (0x8220000, 0x5a800, 'backdrop.bin'),
    'AMIWALL': (0x8310000, None, 'ami_wall.bin'),
    'AMISNEAK': (0x8320000, None, 'ami_sneak.bin'),
    'FOES': (0x8330000, None, 'foes.bin'),
    'LOOT': (0x8340000, None, 'loot.bin'),
}


def expand_collision(data):
    """Expand the game's page index independently of the asset generator."""
    count, partial = divmod(len(data)-48, 256)
    assert 1 <= count <= 25 and not partial
    pages = {0x85+i: data[256*i:256*(i+1)] for i in range(count)}
    assert len(set(pages.values())) == count
    assert set(data[-48:]) == pages.keys(), 'Invalid or missing collision page'
    return b''.join(pages[i] for i in data[-48:])


def assets():
    disk = Path('CATWALK65.D81').read_bytes()
    assert len(disk) == 819200
    files = {}
    for i, name in enumerate(['CATWALK', *SLOTS]):
        entry = (39 * 40 + 3) * 256 + i * 32 + 2
        assert disk[entry] == (d81.SEQ if i else d81.PRG)
        assert disk[entry+3:entry+19].rstrip(b'\xa0') == name.encode()
        payload = d81.read_file(disk, name)
        blocks, = struct.unpack_from('<H', disk, entry+28)
        assert blocks == (len(payload)+253)//254, name
        files[name] = unpack(payload) if i else payload
        expected = Path('gen', SLOTS[name][2]) if i else Path('CATWALK.PRG')
        assert files[name] == expected.read_bytes(), name
    valid = set()
    for i, name in enumerate(('L1GFX', 'L1GFX2', 'L1GFX3')):
        n = len(files[name])
        assert 0 < n < 65536 and n % 64 == 0
        start = 0x1000 + 1024*i
        valid.update(range(start, start+n//64))
    for name in ('L1MAP', 'L1LOW'):
        assert len(files[name]) == 48 * 1024
        assert set(struct.unpack('<24576H', files[name])) <= valid, name
    # The checkpoint moon fills the last guarded pair of the HUD font.
    font = files['L1GFX'][:64*64]
    assert font[61*64:62*64] == font[63*64:] == bytes([1])*64
    assert len(set(font[62*64:63*64])) > 1
    assert len(files['AMIWALL']) == 48*1024+64
    # The sleeping frames follow the 36 low poses in the same DMA bank.
    assert len(files['AMISNEAK']) == 44*1024+64
    assert len(files['FOES']) == 31*512
    loot = files['LOOT']
    assert len(loot) == 92*64
    # Five HUD glyphs with solid sky guards on both sides. The final
    # guard for the multiplication sign reaches the end of bank 5.
    for tile in range(82, 92, 2):
        assert loot[(tile-1)*64:tile*64] == loot[(tile+1)*64:(tile+2)*64] == bytes([1])*64
        assert len(set(loot[tile*64:(tile+1)*64])) > 1
    assert len(files['ACTORS']) == 768+1152
    hud = files['ACTORS'][:256]
    assert hud == Path('gen/hud.bin').read_bytes()
    assert hud[210:242] == bytes(64*(i//8) + i%8 for i in range(32))
    for row in (hud[40:80], hud[170:210]):  # Play and retry
        assert row[1:3] == b'\xfc\xfe'
        assert row[3] in hud[160:170]  # Lives use the existing digit table
    assert files['ACTORS'][256:768] == (Path('gen/ami_columns.bin').read_bytes() +
                                      Path('gen/palette.bin').read_bytes()+bytes(32))
    assert 0 < len(files['AMIRRB']) <= 0xd800 and len(files['AMIRRB']) % 256 == 64
    approved = Path(__file__).resolve().parents[1]/'releases/stage3h/CATWALK65.D81'
    assert expand_collision(files['L1COL']) == unpack(d81.read_file(approved.read_bytes(), 'L1COL'))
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
        self.stream = None
        self.emitted = 0
        self.chrin = 0

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        if key != 0xd705:
            return
        assert self[0xd702] == self[0xd704] == 0
        j = self[0xd701] * 256 + value
        assert self.loader <= j and j+17 <= 0x5a00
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
            if self.stream is None:
                assert (src, dst, n) == (0x7c00, 0x8000000, 1)  # probe
            else:
                # The expanded size bounds even a corrupt stream. Never
                # permit a transfer to an adjacent file or a stale page.
                offset = self.emitted
                assert dst == SLOTS[self.stream][0]+offset
                assert src == 0x5a00 + offset % 0x4000 and src % 256 == 0
                assert n == min(256, len(self.expected[self.stream])-offset)
                self.emitted += n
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


def boot(files, labels, fault='', device=8, streams=None):
    if streams is None:
        # Feed CHRIN from the actual disk. No recompression in this path.
        disk = Path('CATWALK65.D81').read_bytes()
        streams = {name: d81.read_file(disk, name) for name in SLOTS}
    ram = StartupRam(fault)
    ram.loader = labels['load_stage2']
    ram.expected = files
    program = files['CATWALK']
    assert program[:2] == b'\x01\x20' and program[6:11] == b'\x9e8448'
    assert 0x2001+len(program)-2 <= 0x5a00, 'PRG overlaps WZ history'
    for i, name in enumerate(SLOTS):
        p = labels['ld_table'] - 0x2001 + 2 + i*15 + 9
        assert struct.unpack_from('<HHH', program, p) == (
            len(files[name]), sum(files[name]) & 0xffff, len(streams[name])), name
    ram[0x2001:0x2001+len(program)-2] = program[2:]
    ram[0xba] = device
    cpu = MPU(memory=ram, pc=8448)
    cpu.p &= ~cpu.INTERRUPT
    cpu.stPushWord(0xffe)
    active = opened = bank_set = awaiting_status = False
    output = bytearray()
    names = []
    # Bound both KERNAL reads and output loops, including malformed streams.
    for _ in range(20000 + 100*sum(len(files[f])+len(streams[f]) for f in SLOTS)):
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
                ram.stream, ram.emitted = name, 0
                data = streams[name]
                if fault == f'corrupt_{suffix}':
                    # The short fixtures end in a literal and a zero
                    # distance. Change only the literal, preserving syntax.
                    data = data[:-3] + bytes([data[-3] ^ 1]) + data[-2:]
                if fault == f'short_{suffix}':
                    data = data[:-1]
                if name == 'L1MAP':
                    if fault == 'page':
                        data = data[:256]
                    elif fault == 'long':
                        data += b'?'
                    elif fault == 'first':
                        data = data[:1]
                pos = 0
        elif pc == 0xffc6:
            assert opened and cpu.x == 2
            if fault == 'chkin':
                cpu.p |= cpu.CARRY
            else:
                active = True
        elif pc == 0xffcf:
            assert active and not awaiting_status and pos < len(data), (name, pos)
            cpu.a = data[pos]
            pos += 1
            ram.chrin += 1
            awaiting_status = True
        elif pc == 0xffb7:
            assert active and awaiting_status
            awaiting_status = False
            cpu.a = 0x40 if pos == len(data) else 0
            if (fault == 'read' and pos == 257) or (fault == 'read_last' and pos == len(data)):
                cpu.a |= 2
        elif pc == 0xffcc:
            active = False
        elif pc == 0xffc3:
            assert not active and opened and cpu.a == 2
            if not fault:
                assert pos == len(data) and ram.emitted == len(files[name]), name
            opened = False
        else:
            raise AssertionError(hex(pc))
        # No decoder state may depend on X/Y surviving a KERNAL call.
        cpu.x, cpu.y = 0xa5, 0x5a
        cpu.pc = cpu.stPopWord() + 1
    else:
        raise AssertionError('loader timeout')
    assert not active and not opened and not awaiting_status
    text = output.decode('ascii')
    assert not any(ram[0x40000:0x5a800])
    assert not any(ram[0x5a800+len(files['L1BACK']):0x60000])
    if fault != 'no attic':
        assert 'CATWALK65 3H1 - ATTIC OK' in text
    if fault == 'bank5':
        assert bytes(ram[0x5a800:0x5a800+len(files['L1BACK'])]) != files['L1BACK']
    if fault:
        assert pc == 0xfff and cpu.p & cpu.CARRY, fault
        return text
    assert pc == labels['game_start'] and names == list(SLOTS) and 'CHECKSUMS OK' in text
    assert ram.chrin == sum(map(len, streams.values()))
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


def fixture(files, labels, streams):
    """Patch only the two lengths and raw sum in private descriptor copies."""
    program = bytearray(files['CATWALK'])
    for i, name in enumerate(SLOTS):
        p = labels['ld_table'] - 0x2001 + 2 + i*15 + 9
        raw = files[name]
        struct.pack_into('<HHH', program, p, len(raw), sum(raw) & 0xffff, len(streams[name]))
    return dict(files, CATWALK=bytes(program))


def ext(n):
    return b'\xff'*(n//255) + bytes([n % 255])


def header(n):
    return b'WZ' + n.to_bytes(3, 'little')


def test_wz(files, labels, streams):
    """Hand-coded WZ streams, independent of the production encoder."""
    # A period of seven exposes a premature read wrap at $8000 as well as
    # errors at the true $9A00 boundary. Then copy at maximum distance.
    ring = (b'ABCDEFG'*2341)[:16384]
    raw = ring + ring + ring[:5]
    end = bytes(3)
    body = (b'\x7fABCDEFG\x07\x00' + ext(16377-19) +
            b'\x0f\x00\x40' + ext(16389-19) + end)
    stream = header(len(raw)) + body
    assert unpack(stream) == raw
    packed = dict(streams, L1GFX=stream)
    boot(fixture(dict(files, L1GFX=raw), labels, packed), labels, streams=packed)

    # The descriptor must bound the output even with forged header sizes.
    # An offset of $4001 aliases distance 1 if the upper bits are masked
    # before validation. Fill sufficient history to exercise that check.
    repeat = b'\x1fA\x01\x00' + ext(16384-19)
    bad = {
        'magic': (1, b'XZ\x01\x00\x00\x10A\x00\x00'),
        'size': (1, header(2)+b'\x10A\x00\x00'),
        '24-bit length': (1, header(65537)+b'\x10A\x00\x00'),
        'missing terminator': (1, header(1)+b'\x10A\x00'),
        'early terminator': (1, header(1)+end),
        'trailing data': (1, header(1)+b'\x10A\x00\x00?'),
        'match at end': (1, header(1)+b'\x11A\x00\x00'),
        'literal overrun': (1, header(1)+b'\x20AA\x00\x00'),
        'match overrun': (4, header(4)+b'\x10A\x01\x00'+end),
        'missing history': (5, header(5)+b'\x10A\x02\x00'+end),
        'outside window': (16389, header(16389)+repeat+b'\x00\x01\x40'+end),
        'literal overflow': (1, header(1)+b'\xf0'+ext(65537-15)+b'A\x00\x00'),
        'match overflow': (5, header(5)+b'\x1fA\x01\x00'+ext(65540-19)+end),
    }
    for fault, (size, data) in bad.items():
        try:
            unpack(data)
        except ValueError:
            pass
        else:
            raise AssertionError(f'Python accepted invalid WZ {fault}')
        packed = dict(streams, L1GFX=data)
        test = fixture(dict(files, L1GFX=b'A'*size), labels, packed)
        result = boot(test, labels, fault=fault, streams=packed)
        assert 'WRONG SIZE: L1GFX' in result.splitlines(), (fault, result)
    print(f'Overlapping and 16 KiB matches OK, {len(bad)} malformed WZ streams rejected')
    return len(bad)


if __name__ == '__main__':
    files, labels = assets(), symbols()
    ram = boot(files, labels)
    size = sum(len(files[name]) for name in SLOTS)
    print(f'Full disk, {len(SLOTS)} SEQ files, {ram.chrin} CHRIN reads, {size} bytes expanded and verified')

    # Short literal-only inputs keep EOI and data-corruption tests distinct
    # from format errors. Keep the final partial pages of the actual files.
    for name in SLOTS:
        files[name] = files[name][:512+len(files[name]) % 256]
    streams = {name: header(len(files[name]))+b'\xf0'+ext(len(files[name])-15)
               + files[name]+bytes(2) for name in SLOTS}
    files = fixture(files, labels, streams)
    for device in (0, 9):
        boot(files, labels, device=device, streams=streams)
    faults = [
        ('no attic', 'CATWALK65 REQUIRES ATTIC RAM'), ('open', 'DISK ERROR: L1GFX'),
        ('chkin', 'DISK ERROR: L1GFX'), ('read', 'DISK ERROR: L1GFX'),
        ('read_last', 'DISK ERROR: L1GFX'), ('first', 'WRONG SIZE: L1MAP'),
        ('page', 'WRONG SIZE: L1MAP'), ('long', 'WRONG SIZE: L1MAP'),
        ('bank5', 'CHECKSUM ERROR: L1BACK')
    ]
    for name in SLOTS:
        suffix = fault_suffix(name)
        if name != 'L1GFX':
            faults.append((f'missing_{suffix}', f'DISK ERROR: {name}'))
        faults.append((f'short_{suffix}', f'WRONG SIZE: {name}'))
        faults.append((f'corrupt_{suffix}', f'CHECKSUM ERROR: {name}'))
    for fault, error in faults:
        result = boot(files, labels, fault, streams=streams)
        assert error in result.splitlines(), (fault, result)
        print(f'{fault}: {error}')
    count = test_wz(files, labels, streams)
    print(f'Stage 3h1 loader OK, {len(faults)+count} simulated errors rejected with short fixtures')
