"""Exercise the actual startup assembly with mocked KERNAL vectors and DMAgic.

Run from the build directory. No ROM required. This only models the services
used by the loader, not timing or the VIC. See docs/stage4e.md for Xemu.
"""
import re
import struct
from pathlib import Path
from py65.devices.mpu6502 import MPU
import d81
from lzpack import unpack

# An independent expectation, including the addresses and the on-disk order.
SLOTS = {
    'ACTORS': (0x8300000, 0x7d00, 'actors.bin'),
    'AMIRRB': (0x8302000, 0x12000, 'ami_rrb.bin'),
    'AMIWALL': (0x8310000, None, 'ami_wall.bin'),
    'AMISNEAK': (0x8320000, None, 'ami_sneak.bin'),
    'FOES': (0x8330000, None, 'foes.bin'),
    'L1GFX':  (0x8000000, None, 'tiles.bin'),
    'L1GFX2': (0x8010000, None, 'tiles2.bin'),
    'L1GFX3': (0x8020000, None, 'tiles3.bin'),
    'L1BACK': (0x8220000, 0x5a800, 'backdrop.bin'),
    'FORESTA': (0x8050000, None, 'foresta.bin'),
    'FORESTB': (0x8060000, None, 'forestb.bin'),
    'YARDA': (0x8070000, None, 'yarda.bin'),
    'YARDB': (0x8080000, None, 'yardb.bin'),
    'GARDENA': (0x8090000, None, 'gardena.bin'),
    'GARDENB': (0x80a0000, None, 'gardenb.bin'),
    'HOME': (0x80b0000, None, 'home.bin'),
    'WOOD': (0x8260000, None, 'wood.bin'),
    'COURT': (0x8270000, None, 'court.bin'),
    'GROVE': (0x8290000, None, 'grove.bin'),
    'DENS': (0x80c0000, None, 'dens.bin'),
    'EXTRAS': (0x80d0000, None, 'extras.bin'),
    'TRICKS': (0x80e0000, None, 'tricks.bin'),
    'SWINGA': (0x80f0000, None, 'swinga.bin'),
    'SWINGB': (0x8100000, None, 'swingb.bin'),
    'SWINGC': (0x8110000, None, 'swingc.bin'),
    'SWINGD': (0x8120000, None, 'swingd.bin'),
    'POND': (0x8130000, None, 'pond.bin'),
    'REEDS': (0x8140000, None, 'reeds.bin'),
    'RAIL': (0x8150000, None, 'rail.bin'),
    'CRADLE': (0x8160000, None, 'cradle.bin'),
    'FERRY': (0x8170000, None, 'ferry.bin'),
    'TREE': (0x82a0000, None, 'tree.bin'),
    'LOFT': (0x82b0000, None, 'loft.bin'),
    'ROSE': (0x82d0000, None, 'rose.bin'),
    'MOTES': (0x8350000, None, 'motes.bin'),
    'BREEZE': (0x8360000, None, 'breeze.bin'),
    'LIGHTS': (0x8370000, None, 'lights.bin'),
    'POLLEN': (0x8380000, None, 'pollen.bin'),
    'ALBUM': (0x8390000, None, 'album.bin'),
    'AUDIO': (0x8040000, None, 'audio.bin'),
    'MUSIC12': (0x8180000, None, 'music12.bin'),
    'MUSIC34': (0x8190000, None, 'music34.bin'),
    'LOCAL': (0x8030000, None, 'local.bin'),
    'L1MAP':  (0x8200000, None, 'maps.bin'),
    'L1LOW':  (0x8210000, None, 'lower.bin'),
    'L1COL':  (0x8230000, 0x7300, 'collision.bin'),
    'LOOT': (0x8340000, None, 'street_loot.bin'),
}
CORE, LEVEL = tuple(SLOTS)[:-5], tuple(SLOTS)[-5:]
BUNDLES = {'CORE': CORE, 'LEVEL1': LEVEL}
HEADER = 431
RECORDS = 55
STRIDE = 6
BOOT = 0x3000
CODE_SAVE = 0x40000
PROJECTION = 0x8259000
TERRAIN_BASE = SLOTS['L1COL'][1]
TERRAIN = slice(TERRAIN_BASE, TERRAIN_BASE+0x400)
OBJECTS = slice(TERRAIN.stop, TERRAIN_BASE+0x600)


def member_offset(labels, i):
    # Convert the table address to a PRG offset, including the load word.
    # Six-byte size records have a separate destination table.
    table = labels['loaderImage'] + labels['ld_table'] - labels['load_stage2']
    return 2 + table - 0x2001 + i*STRIDE


def disk_members(disk, labels, level=1):
    """Split CORE using the PRG and the selected level using only its header."""
    program = d81.read_file(disk, 'CATWALK')
    data = d81.read_file(disk, f'LEVEL{level}')
    expected = (b'CWLV', 7, level, 5, 3, 4096, 768, 16, 32, 46, 1)
    assert struct.unpack_from('<4sBBBBHHBBBB', data) == expected
    assert sum(data[:HEADER-2]) & 0xffff == struct.unpack_from('<H', data, HEADER-2)[0]
    streams = {}
    for filename, pos in (('CORE', 0), (f'LEVEL{level}', HEADER)):
        data = d81.read_file(disk, filename)
        for i, name in enumerate(BUNDLES[filename]):
            offset = member_offset(labels, len(streams))
            if filename == 'CORE':
                directory = program[offset:offset+6]
            else:
                assert program[offset:offset+6] == bytes(6), name
                assert data[16+7*i] == i+1, name
                directory = data[17+7*i:23+7*i]
            length, checksum, size = struct.unpack('<HHH', directory)
            assert size >= 8 and pos+size <= len(data), name
            streams[name] = data[pos:pos+size]
            raw = unpack(streams[name])
            assert len(raw) == length and sum(raw) & 0xffff == checksum, name
            pos += size
        assert pos == len(data), filename
    return streams


def install_level(ram, files, labels, level=1):
    """Populate loaded metadata for tests entering play directly after SYS."""
    if files is None:
        files = assets(level)
    if 'tablesJob' in labels:
        ram[0x8000:0x8500] = files['DENS'][0xf200:0xf700]
    data = files['HEADER']
    assert len(data) == HEADER and data[5] == level
    start = labels['levelHeader']
    assert labels['levelRecords'] == start+RECORDS
    ram[start:start+HEADER] = data
    ram[labels['patrolData']:labels['patrolData']+320] = files['PATROLS']
    # The descriptor table belongs to the loader, not to the running
    # game. In 5h its execution address now contains movement code.
    ram[labels['currentLevel']] = level
    ram[labels['requestedLevel']] = level


def expand_collision(data):
    """Reconstruct the original metatiles independently of the generator."""
    assert len(data) == 1024
    offsets = data[256:608]
    assert all(n % 4 == 0 for n in offsets)
    strips = [b''.join(data[p:p+4] for p in offsets[i:i+8]) for i in range(0, 352, 8)]
    assert len(set(strips)) == 44
    assert set(data[-384:]) == set(range(44)), 'Invalid or missing collision strip'
    return b''.join(strips[i] for i in data[-384:])


def assets(level=1):
    disk = Path('CATWALK65.D81').read_bytes()
    assert len(disk) == 819200
    directory = (39 * 40 + 3) * 256
    assert disk[directory:directory+2] == bytes((0, 255))
    assert not any(disk[directory+2+3*32:directory+256]), 'Unexpected files'
    for i, name in enumerate(['CATWALK', *BUNDLES]):
        entry = directory + i * 32 + 2
        assert disk[entry] == (d81.SEQ if i else d81.PRG)
        assert disk[entry+3:entry+19].rstrip(b'\xa0') == name.encode()
        payload = d81.read_file(disk, name)
        blocks, = struct.unpack_from('<H', disk, entry+28)
        assert blocks == (len(payload)+253)//254, name
    files = {'CATWALK': d81.read_file(disk, 'CATWALK')}
    assert files['CATWALK'] == Path('CATWALK.PRG').read_bytes()
    gen = Path('gen')
    source = gen if level == 1 else gen/'level2'
    files['HEADER'] = d81.read_file(disk, f'LEVEL{level}')[:HEADER]
    records = (source/'street_records.bin').read_bytes()
    assert files['HEADER'][RECORDS:RECORDS+342] == records[:342]
    files['PATROLS'] = records[342:]
    assert len(files['PATROLS']) == 320
    for name, stream in disk_members(disk, symbols(), level).items():
        files[name] = unpack(stream)
        directory = gen if name in CORE else source
        assert files[name] == (directory/SLOTS[name][2]).read_bytes(), name
    valid = set()
    for i, name in enumerate(('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL')):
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
    assert len(files['AMIWALL']) == 61*1024+64+3*884
    # The sleeping frames follow the 36 low poses in the same DMA bank.
    assert len(files['AMISNEAK']) == 44*1024+64+21*34*26+(96+128)*5+4+108*5
    assert 71*512 < len(files['FOES']) < 65536 and len(files['FOES']) % 64 == 0
    loot = files['LOOT']
    assert len(loot) == 164*64+20352+3*144*64
    # Five HUD glyphs with solid sky guards on both sides. The final
    # guard for the multiplication sign reaches the end of bank 5.
    for tile in range(154, 164, 2):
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
    terrain = expand_collision(files['L1COL'])
    assert len(terrain) == 48*256
    for i in range(8):
        water = 1 if i % 4 == 1 else 20
        assert terrain[46*256+i*32+water] & 0xf0 == (0xa0 if i%4 == 1 else 0xf0)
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
        self.code_jobs = []
        self.loaded_overlay = None

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        if key != 0xd705:
            return
        assert self[0xd702] == self[0xd704] == 0
        j = self[0xd701] * 256 + value
        sym = self.overlay
        resident = ('saveCodeJob', 'installJob', 'restoreCodeJob', 'restoreJob')
        assert j in (sym[k] for k in resident) or BOOT <= j <= sym['loaderEnd']-17
        b = self[j:j+17]
        assert b[:2] == [10, 128] and b[3] == 129 and b[5:7] == [0, 0]
        assert b[15:] == [0, 0]
        n = b[7] + b[8] * 256
        src = b[9] + (b[10] << 8) + (b[11] << 16) + (b[2] << 20)
        dst = b[12] + (b[13] << 8) + (b[14] << 16) + (b[4] << 20)
        assert n and b[11] < 16 and b[14] < 16
        image = sym['loaderImage']
        if j in (sym['saveCodeJob'], sym['installJob'], sym['restoreCodeJob']):
            assert n == sym['loaderEnd']-BOOT == sym['prgEnd']-image
            expected = ((sym['saveCodeJob'], BOOT, CODE_SAVE),
                        (sym['installJob'], image, BOOT),
                        (sym['restoreCodeJob'], CODE_SAVE, BOOT))
            assert (j, src, dst) == expected[len(self.code_jobs)]
            self.code_jobs.append(j)
            if j == sym['restoreCodeJob']:
                # Preserve the loader as executed, including descriptor
                # updates, before the assembled program restores gameplay.
                self.loaded_overlay = bytes(self[BOOT:BOOT+n])
            self[dst:dst+n] = self[src:src+n]
            return
        assert (dst+n <= 0x1f800 or 0x5a800 <= dst < dst+n <= 0x60000
                or dst >= 0x8000000), 'Startup wrote outside the reserved slots'
        if j in (sym['backupJob'], sym['restoreJob']):
            assert n == sym['loaderEnd'] - BOOT == sym['prgEnd'] - image
            if j == sym['backupJob']:
                assert self.fault != 'no attic' and (src, dst) == (image, 0x8300800)
                self.attic.update(enumerate(self[src:src+n], dst))
            else:
                assert (src, dst) == (0x8300800, image)
                self[dst:dst+n] = [self.attic[src+i] for i in range(n)]
            return
        if dst >= 0x8000000:
            if self.stream is None:
                assert (src, dst, n) == (0xbf00, 0x8000000, 1)  # probe
            else:
                # The expanded size bounds even a corrupt stream. Never
                # permit a transfer to an adjacent file or a stale page.
                offset = self.emitted
                assert dst == SLOTS[self.stream][0]+offset
                assert src == 0x8000 + offset % 0x4000 and src % 256 == 0
                assert n == min(256, len(self.expected[self.stream])-offset)
                self.emitted += n
            if self.fault != 'no attic':
                self.attic.update(enumerate(self[src:src+n], dst))
            return
        if dst == 0xbf00:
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
            assert dst == 0xbf00
            self[dst:dst+n] = self[src:src+n]


def seq_input(name, streams, fault, metadata):
    """Feed one contiguous SEQ to CHRIN, optionally damaging a member."""
    prefix = b'' if name == 'CORE' else metadata
    data = prefix + b''.join(streams[k] for k in BUNDLES[name])
    if fault == f'long_{name}':
        return data + b'?'
    if fault == f'first_{name}':
        return data[:1]
    if fault == f'page_{name}':
        return data[:256]
    if fault == f'header_end_{name}':
        return prefix
    pos = len(prefix)
    for member in BUNDLES[name]:
        end = pos+len(streams[member])
        if fault == f'badheader_{member}':
            return data[:pos] + b'X' + data[pos+1:]
        if fault == f'corrupt_{member}':
            # Change the last literal of a short fixture.
            return data[:end-3] + bytes([data[end-3] ^ 1]) + data[end-2:]
        if fault == f'short_{member}':
            return data[:end-1]
        if fault == f'boundary_{member}':
            return data[:end]
        pos = end
    return data


def boot(files, labels, fault='', device=8, streams=None, *, warm=None, level=1):
    if streams is None:
        # Feed CHRIN from the actual disk. No recompression in this path.
        disk = Path('CATWALK65.D81').read_bytes()
        streams = disk_members(disk, labels, level)
    if warm is None:
        assert level == 1
        ram = StartupRam(fault)
        ram.overlay = labels
        program = files['CATWALK']
        assert program[:2] == b'\x01\x20' and program[6:11] == b'\x9e8448'
        assert 0x2001+len(program)-2 == labels['prgEnd'] <= 0x7d00
        assert labels['load_stage2'] == BOOT and labels['loaderEnd'] <= 0x3a00
        assert labels['loaderEnd'] <= labels['loaderImage'] <= TERRAIN_BASE
        assert labels['levelHeader'] == 0x7715
        for i, name in enumerate(CORE):
            p = member_offset(labels, i)
            assert struct.unpack_from('<HHH', program, p) == (
                len(files[name]), sum(files[name]) & 0xffff, len(streams[name])), name
        ram[0x2001:0x2001+len(program)-2] = program[2:]
        ram[0xba] = device
        entry = 8448
        bundles = ['CORE', 'LEVEL1']
        expected = tuple(SLOTS)
    else:
        ram = warm
        # A diagnostic re-entry at ld_first skips both SYS and the
        # installer. Reinstall the captured cold loader for this call only.
        assert ram.loaded_overlay is not None
        ram[BOOT:labels['loaderEnd']] = ram.loaded_overlay
        ram.chrin, ram.reads, ram.stream = 0, [], None
        ram.fault = fault
        ram[labels['requestedLevel']] = level
        entry = labels['ld_first']
        bundles = [f'LEVEL{level}']
        expected = LEVEL
    ram.expected = files
    length = labels['loaderEnd']-BOOT
    before = ram[CODE_SAVE+length:0x5a800], ram[0x5a800+len(files['L1BACK']):0x60000]
    cpu = MPU(memory=ram, pc=entry)
    if warm is not None:
        cpu.a = len(CORE)*3
    cpu.p &= ~cpu.INTERRUPT
    cpu.stPushWord(0xffe)
    active = opened = bank_set = awaiting_status = False
    basic_visible = True
    output = bytearray()
    names, members = [], []
    # Bound both KERNAL reads and output loops, including malformed streams.
    for _ in range(20000 + 100*sum(len(files[f])+len(streams[f]) for f in SLOTS)):
        pc = cpu.pc
        if pc in (0xfff, labels['game_start']):
            break
        if pc == labels['exit_to_basic']:
            # verify_exit checks the actual restore, including the SYS frame.
            assert fault and not basic_visible and not opened and not active
            assert cpu.p & cpu.INTERRUPT
            basic_visible = True
            cpu.p &= ~cpu.INTERRUPT
            cpu.pc = cpu.stPopWord()+1
            continue
        if pc == labels['wz_begin']:
            # Check every member boundary while the KERNAL channel stays open.
            assert active and opened and not awaiting_status
            index, rem = divmod(ram[labels['ld_index']], 3)
            assert index == len(members)+len(SLOTS)-len(expected) and rem == 0
            member = tuple(SLOTS)[index]
            assert member in BUNDLES[name]
            prefix = 0 if name == 'CORE' else HEADER
            assert pos == prefix + sum(len(streams[k]) for k in BUNDLES[name] if k in members)
            if members:
                assert ram.emitted == len(files[members[-1]])
            ram.stream, ram.emitted = member, 0
            members.append(member)
        if pc < 0xff00:
            cpu.step()
            continue
        assert not cpu.p & cpu.INTERRUPT
        cpu.p &= ~cpu.CARRY
        if pc == 0xffd2:
            assert basic_visible and not active and not opened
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
            assert name == bundles[len(names)], (name, bundles)
            names.append(name)
        elif pc == 0xffc0:
            assert not opened
            if fault == f'missing_{name}':
                cpu.p |= cpu.CARRY
            else:
                opened = True
                data = seq_input(name, streams, fault, files['HEADER'])
                pos = 0
        elif pc == 0xffc6:
            assert opened and cpu.x == 2
            if fault == f'chkin_{name}':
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
            if ((fault == f'read_{name}' and pos == 257) or
                    (fault == f'read_last_{name}' and pos == len(data))):
                cpu.a |= 2
        elif pc == 0xffcc:
            active = False
        elif pc == 0xffc3:
            assert not active and opened and cpu.a == 2
            if not fault:
                assert pos == len(data) and members[-1] == BUNDLES[name][-1], name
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
    assert before == (ram[CODE_SAVE+length:0x5a800], ram[0x5a800+len(files['L1BACK']):0x60000])
    assert len(ram.code_jobs) == 3 and ram.loaded_overlay is not None
    if warm is None:
        overlay = ram.loaded_overlay
        assert bytes(ram[CODE_SAVE:CODE_SAVE+length]) == program[BOOT-0x1fff:labels['loaderEnd']-0x1fff]
    else:
        overlay = bytes(ram[BOOT:labels['loaderEnd']])
        ram[BOOT:labels['loaderEnd']] = ram[CODE_SAVE:CODE_SAVE+length]
    assert ram[BOOT:labels['loaderEnd']] == ram[CODE_SAVE:CODE_SAVE+length], fault
    if warm is None and fault != 'no attic':
        assert 'CATWALK65 1.1 RC1 - ATTIC OK' in text
    if fault == 'bank5':
        assert bytes(ram[0x5a800:0x5a800+len(files['L1BACK'])]) != files['L1BACK']
    if fault:
        assert pc == 0xfff and cpu.p & cpu.CARRY, (fault, text)
        if fault.startswith('metadata_'):
            assert not set(members).intersection(LEVEL), fault
        if warm is None:
            start = labels['loaderImage']
            assert bytes(ram[start:labels['prgEnd']]) == program[2+start-0x2001:], fault
        return text
    assert pc == (0xfff if warm is not None else labels['game_start']) and not cpu.p & cpu.CARRY
    assert names == bundles
    assert ('CHECKSUMS OK' in text) if warm is None else not text
    assert members == list(expected) and ram.emitted == len(files[members[-1]])
    assert [line for line in text.splitlines() if line.startswith('LOADING ')] == [
        'LOADING '+file for file in bundles if warm is None]
    assert ram.chrin == HEADER + sum(len(streams[k]) for k in expected)
    assert ram[labels['currentLevel']] == level
    start = labels['levelHeader']
    assert bytes(ram[start:start+HEADER]) == files['HEADER']
    start = labels['patrolData']
    assert bytes(ram[start:start+320]) == files['PATROLS']
    for i, name in enumerate(LEVEL):
        p = labels['ld_level_table']-BOOT + STRIDE*i
        assert overlay[p:p+6] == files['HEADER'][17+7*i:23+7*i], name
    reads = [(0x8000000, 1)] * (0 if warm is not None else 2)
    for name, (attic, chip, _) in SLOTS.items():
        data = files[name]
        source = attic if chip is None else chip
        reads.extend((source+i, min(256, len(data)-i)) for i in range(0, len(data), 256))
        if chip is not None:
            assert bytes(ram[chip:chip+len(data)]) == data
        assert bytes(ram.attic[attic+i] for i in range(len(data))) == data
    if warm is None:
        saved = bytes(ram.attic[0x8300800+i] for i in range(length))
        assert saved == program[2+labels['loaderImage']-0x2001:]
    assert ram.reads == reads, 'Wrong verification source, page order or partial page length'
    return ram


def seal(metadata):
    return bytes(metadata[:-2]) + struct.pack('<H', sum(metadata[:-2]) & 0xffff)


def fixture(files, labels, streams):
    """Update CORE in a private PRG and level descriptors only on 'disk'."""
    program = bytearray(files['CATWALK'])
    metadata = bytearray(files['HEADER'])
    for i, name in enumerate(SLOTS):
        raw = files[name]
        data = struct.pack('<HHH', len(raw), sum(raw) & 0xffff, len(streams[name]))
        if name in CORE:
            p = member_offset(labels, i)
            program[p:p+6] = data
        else:
            p = 17 + 7*(i-len(CORE))
            metadata[p:p+6] = data
    return dict(files, CATWALK=bytes(program), HEADER=seal(metadata))


def test_overlay_limit(files, labels, streams):
    """Run the actual loader at the future resident limit with dirty game RAM."""
    # Insert filler just before the loader image. The three jobs that
    # point into the PRG must follow it. All execution addresses stay put.
    image = SLOTS['L1COL'][1]
    original = labels['loaderImage']
    length = labels['loaderEnd'] - BOOT
    padded = dict(labels, loaderImage=image, prgEnd=image+length)
    program = bytearray(files['CATWALK'])
    at = original-0x1fff
    program[at:at] = b'\xa5' * (image-original)
    for offset in (labels['installJob']+9, labels['restoreJob']+12,
                   image+labels['backupJob']-BOOT+9):
        assert struct.unpack_from('<H', program, offset-0x1fff)[0] == original
        struct.pack_into('<H', program, offset-0x1fff, image)
    # On a second RUN, writable bytes need not equal the original PRG.
    dirty = bytes((i*73+19) & 255 for i in range(length))
    program[BOOT-0x1fff:BOOT-0x1fff+length] = dirty
    test = dict(files, CATWALK=bytes(program))
    ram = boot(test, padded, streams=streams)
    assert bytes(ram[image:image+1024]) == files['L1COL']
    # The X path restores the pristine PRG from Attic RAM even after
    # the tile cache has overwritten the temporary code backup.
    ram[CODE_SAVE:CODE_SAVE+length] = [0x55]*length
    ram[image:image+length] = [0x33]*length
    cpu = MPU(memory=ram, pc=labels['restoreLoader'])
    cpu.stPushWord(0xffe)
    for _ in range(100):
        cpu.step()
        if cpu.pc == 0xfff:
            break
    assert cpu.pc == 0xfff and bytes(ram[image:image+length]) == program[-length:]
    assert bytes(ram[BOOT:BOOT+length]) == dirty
    # The collision copy has overwritten the beginning of the PRG image
    # by the time the failing checksum sends control back to BASIC.
    result = boot(test, padded, 'corrupt_L1COL', streams=streams)
    assert 'CHECKSUM ERROR: LEVEL1' in result.splitlines()
    print(f'Loader image at ${image:04X}, dirty code, X restore and late error recovery OK')


def ext(n):
    return b'\xff'*(n//255) + bytes([n % 255])


def header(n):
    return b'WZ' + n.to_bytes(3, 'little')


def test_wz(files, labels, streams):
    """Hand-coded WZ streams, independent of the production encoder."""
    # The seven-byte period exposes a wrap at the wrong page. Fill
    # $8000 through $BFFF, then copy at the maximum distance.
    ring = (b'ABCDEFG'*2341)[:16384]
    raw = ring + ring + ring[:5]
    end = bytes(3)
    body = (b'\x7fABCDEFG\x07\x00' + ext(16377-19) +
            b'\x0f\x00\x40' + ext(16389-19) + end)
    stream = header(len(raw)) + body
    assert unpack(stream) == raw
    packed = dict(streams, AMIRRB=stream)
    boot(fixture(dict(files, AMIRRB=raw), labels, packed), labels, streams=packed)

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
        packed = dict(streams, AMIRRB=data)
        test = fixture(dict(files, AMIRRB=b'A'*size), labels, packed)
        result = boot(test, labels, fault=fault, streams=packed)
        assert 'WRONG SIZE: CORE' in result.splitlines(), (fault, result)
    print(f'Overlapping and 16 KiB matches OK, {len(bad)} malformed WZ streams rejected')
    return len(bad)


def test_metadata(files, labels, ram):
    """Re-sign malformed headers so checksums cannot hide a missing guard."""
    from level_format import Library, decode_level
    library = Library(Path('gen'))

    streams = disk_members(Path('CATWALK65.D81').read_bytes(), labels, 1)
    tail = b''.join(streams[k] for k in LEVEL)
    metadata = files['HEADER']
    bad = {}
    for offset in range(16):
        data = bytearray(metadata)
        data[offset] ^= 1
        bad[f'prefix {offset}'] = seal(data)
    for i, member in enumerate(LEVEL):
        slot = 16 + 7*i
        for kind, delta, value in (('index', 0, 0), ('raw', 1, 0), ('packed', 5, 7)):
            data = bytearray(metadata)
            if delta:
                struct.pack_into('<H', data, slot+delta, value)
            else:
                data[slot] = value
            bad[f'{member} {kind}'] = seal(data)
    for pos in range(RECORDS-4, RECORDS):
        data = bytearray(metadata)
        data[pos] ^= 1
        bad[f'library ID {pos}'] = seal(data)
    for slot in range(32):
        for value in (len(library.profiles), 255, metadata[RECORDS+342+(slot ^ 1)]):
            data = bytearray(metadata)
            data[RECORDS+342+slot] = value
            bad[f'profile {slot} value {value}'] = seal(data)
    for name, i, value in (('off-grid tile', 0, 65), ('short map', 1, 0xbfff),
                           ('large map', 2, 0xc001), ('large collision', 3, 0x401),
                           ('short items', 4, 5824)):
        data = bytearray(metadata)
        struct.pack_into('<H', data, 17+7*i, value)
        bad[name] = seal(data)

    # Look up record offsets in the assembled code. This also checks the
    # generated labels actually point inside the file-backed data.
    for field, value in (('vineX', 1), ('vineXHi', 32), ('vineTopHi', 3),
                         ('pickupFirst', 46), ('pickupNext', 0),
                         ('fishXHi', 32), ('fishYHi', 3)):
        data = bytearray(metadata)
        offset = labels[field]-labels['levelHeader']
        assert RECORDS <= offset < HEADER-2 and data[offset] != value, field
        data[offset] = value
        bad[field] = seal(data)
    bad['checksum'] = metadata[:-1] + bytes([metadata[-1] ^ 1])

    old = ram[labels['currentLevel']]
    for name, data in bad.items():
        try:
            decode_level(1, data+tail, library)
        except ValueError:
            pass
        else:
            raise AssertionError(f'Host accepted invalid level metadata: {name}')
        result = boot(dict(files, HEADER=data), labels, fault='metadata_'+name,
                      streams=streams, warm=ram, level=1)
        assert 'INVALID LEVEL: LEVEL1' in result.splitlines(), (name, result)
        assert ram[labels['currentLevel']] == old, name
    print(f'{len(bad)} invalid headers rejected by host and CPU before any level WZ stream')
    return len(bad)


if __name__ == '__main__':
    files, labels = assets(), symbols()
    ram = boot(files, labels)
    size = sum(len(files[name]) for name in SLOTS)
    print(f'Cold CORE and LEVEL1, {len(SLOTS)} members, '
          f'{ram.chrin} CHRIN reads, {size} bytes expanded and verified')

    rejected = test_metadata(files, labels, ram)
    # Literal-only inputs keep EOI and corruption tests independent of
    # match decoding. Honour fixed raw lengths and collision index bytes.
    for name in CORE:
        files[name] = files[name][:512+len(files[name]) % 256]
    files['LOCAL'] = files['LOCAL'][:64]
    files['L1BACK'] = files['L1BACK'][:0x1b80]
    streams = {name: header(len(files[name]))+b'\xf0'+ext(len(files[name])-15)
               + files[name]+bytes(2) for name in SLOTS}
    files = fixture(files, labels, streams)
    test_overlay_limit(files, labels, streams)
    for device in (0, 9):
        boot(files, labels, device=device, streams=streams)
    faults = [('no attic', 'CATWALK65 REQUIRES ATTIC RAM'),
              ('bank5', 'CHECKSUM ERROR: CORE')]
    for name in ('CORE', 'LEVEL1'):
        group = BUNDLES[name]
        for fault in ('missing', 'chkin', 'read', 'read_last'):
            faults.append((f'{fault}_{name}', f'DISK ERROR: {name}'))
        for fault in ('first', 'page', 'long'):
            faults.append((f'{fault}_{name}', f'WRONG SIZE: {name}'))
        for member in group:
            faults.append((f'badheader_{member}', f'WRONG SIZE: {name}'))
            faults.append((f'short_{member}', f'WRONG SIZE: {name}'))
            faults.append((f'corrupt_{member}', f'CHECKSUM ERROR: {name}'))
            if member != group[-1]:
                faults.append((f'boundary_{member}', f'WRONG SIZE: {name}'))
    faults.append(('header_end_LEVEL1', 'WRONG SIZE: LEVEL1'))
    for fault, error in faults:
        result = boot(files, labels, fault, streams=streams)
        assert error in result.splitlines(), (fault, result)

    # Re-seal the descriptor too. The member checksum now passes, but
    # its directory would allow terrain reads outside the resident map.
    bad = dict(files, L1COL=files['L1COL'][:-1]+b'\xff')
    packed = dict(streams, L1COL=streams['L1COL'][:-3]+b'\xff\x00\x00')
    result = boot(fixture(bad, labels, packed), labels, 'collision strip', streams=packed)
    assert 'INVALID LEVEL: LEVEL1' in result.splitlines(), result
    count = test_wz(files, labels, streams)
    print(f'Stage 8h loader OK, {len(faults)+2+count+rejected} simulated errors rejected')
