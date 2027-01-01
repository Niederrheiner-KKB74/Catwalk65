"""Run from build/. Exercise the disk's record overlay against an in-memory drive."""
from binascii import crc_hqx
from pathlib import Path
import struct

from py65.devices.mpu6502 import MPU
import d81
from lzpack import unpack
from verify_exit import ExitRam
from verify_loader import disk_members, symbols


def record(generation, name=10, *, version=2, stats=bytes(48), extra=bytes(13)):
    body = bytes((name, 22, 18)) + stats + (extra[:5] if version == 1 else extra)
    assert len(body) == (56 if version == 1 else 64)
    header = b'CW6' + struct.pack('<BH', version, generation)
    return header + struct.pack('<H', crc_hqx(header + body, 0xffff)) + body


class Drive:
    """Simulate the SEQ vectors only. Like ROM 920395, report errors on READST."""

    def __init__(self, **files):
        self.files = files
        self.open = False
        self.fault = None
        self.writes = []

    def kernal(self, cpu):
        pc, ram = cpu.pc, cpu.memory
        assert not cpu.p & cpu.INTERRUPT and not ram.audio.saved
        assert (ram[0xdc00], ram[0xdc02]) == (0x17, 0x18)
        cpu.p &= ~cpu.CARRY
        if pc == 0xffba:
            assert not self.open and (cpu.a, cpu.x, cpu.y) == (2, 8, 2)
        elif pc == 0xff6b:
            assert (cpu.a, cpu.x) == (0, 0)
        elif pc == 0xffbd:
            addr = cpu.x + 256*cpu.y
            path = bytes(ram[addr:addr+cpu.a]).decode('ascii')
            self.replace = path.startswith('@')
            file, kind, self.mode = path.removeprefix('@').split(',')
            assert file in ('0:CW65-A', '0:CW65-B') and kind == 'S'
            self.slot = file[-1]
        elif pc == 0xffc0:
            self.open, self.index, self.status = True, 0, 0
            self.buffer = bytearray()
            cpu.a = ord(self.mode)
        elif pc in (0xffc6, 0xffc9):
            assert self.open and cpu.x == 2
            assert self.mode == ('R' if pc == 0xffc6 else 'W')
            if self.mode == 'W':
                assert self.replace == (self.slot in self.files)
                self.writes.append(self.slot)
        elif pc == 0xffcf:
            assert self.open and self.mode == 'R' and self.index < 254
            data = self.files.get(self.slot)
            if data is None or self.fault == 'readback' and self.writes:
                self.status, cpu.a = 0x42, 0
            else:
                cpu.a = data[self.index]
                self.index += 1
                self.status = 0x40 if self.index == len(data) else 0
        elif pc == 0xffd2:
            assert self.open and self.mode == 'W' and len(self.buffer) < 72
            self.buffer.append(cpu.a)
            self.status = int(self.fault == 'protected')
        elif pc == 0xffb7:
            cpu.a = self.status
        elif pc == 0xffcc:
            assert self.open
        elif pc == 0xffc3:
            assert self.open and cpu.a == 2
            self.open = False
            if self.mode == 'W' and not self.status:
                assert len(self.buffer) == 72 and self.buffer[:4] == b'CW6\x02'
                assert self.buffer[6:8] == struct.pack(
                    '<H', crc_hqx(self.buffer[:6] + self.buffer[8:], 0xffff))
                if self.fault == 'substitute':
                    # A different valid record defeats a CRC-only readback.
                    self.buffer = record(int.from_bytes(self.buffer[4:6], 'little'), 17)
                self.files[self.slot] = bytes(self.buffer)
        else:
            raise AssertionError(f'Unexpected KERNAL vector {pc:04x}')
        cpu.x, cpu.y = 0x71, 0xdb
        cpu.pc = cpu.stPopWord() + 1


def verify():
    s = symbols()
    disk = Path('CATWALK65.D81').read_bytes()
    members = disk_members(disk, s)
    files = {k: unpack(members[k]) for k in ('DENS', 'AUDIO', 'MUSIC12', 'MUSIC34')}
    ram = ExitRam(dict(files, CATWALK=d81.read_file(disk, 'CATWALK')))
    overlay = unpack(members['BREEZE'])[0xb200:0xb600]
    assert overlay == Path('recordio.bin').read_bytes().ljust(1024, b'\0')
    cpu = MPU(memory=ram)
    cpu.p |= cpu.INTERRUPT
    ram[0xffba] = 0x4c
    ram[s['savedPort']], ram[s['savedDir']] = 0x17, 0x18
    start, slot, status = (s[k] for k in ('playerProfile', 'saveSlot', 'saveStatus'))
    tail = slice(s['profileTail'], s['profileTail']+8)
    music = slice(s['cw6Left'], s['cw6End'])
    pattern = [0x51 ^ i for i in range(music.stop - music.start)]

    def call(label, drive=None):
        cpu.pc = s[label]
        cpu.stPushWord(0xffe)
        for _ in range(150000):
            if cpu.pc == 0xfff:
                assert cpu.sp == 255 and cpu.p & cpu.INTERRUPT
                return
            if cpu.pc >= 0xff00:
                drive.kernal(cpu)
            else:
                cpu.step()
        raise AssertionError(f'{label} stuck at {cpu.pc:04x}')

    call('audioInit')
    ram[music] = pattern
    ram[s['musicOff']], ram[s['songId']] = 1, 3
    ram[0xfa], ram[0xfb] = 0x21, 0x43

    def check(drive, expected_slot, expected, result=None, name=None):
        ram[0x7300:0x7700] = overlay
        if name is None:
            ram[slot] = ram[status] = 0
            ram[start:start+64] = defaults[:64]
            ram[tail] = defaults[64:]
            call('diskRead', drive)
        else:
            ram[start+8] = name
            call('diskSave', drive)
        assert not drive.open and ram.audio.saved
        assert (ram[0xdc00], ram[0xdc02]) == (0x80, 0xc0)
        assert ram[music] == pattern and (ram[s['musicOff']], ram[s['songId']]) == (1, 3)
        assert (ram[0xfa], ram[0xfb]) == (0x21, 0x43)
        if len(expected) == 64:
            assert expected[:4] == b'CW6\x01'
            expected = expected[:59] + bytes(13)
        assert ram[slot] == expected_slot
        assert bytes(ram[start:start+64] + ram[tail]) == expected
        assert ram[status] == (int(bool(expected_slot)) if result is None else result)

    defaults = bytes(8) + record(0)[8:]
    drive = Drive()
    check(drive, 0, defaults)
    for n in range(1, 4):
        check(drive, 2-n%2, record(n, n), name=n)
    assert drive.writes == ['A', 'B', 'A']
    assert drive.files == {'A': record(3, 3), 'B': record(2, 2)}
    check(drive, 1, record(3, 3))
    check(Drive(A=record(0xffff), B=record(0)), 2, record(0))
    drive = Drive(B=record(0xffff))
    check(drive, 2, record(0xffff))
    check(drive, 1, record(0, 7), name=7)
    print('Empty disk, A/B/A, exact CRC, both generations and wrap OK')

    # V1 kept five unused bytes in its CRC. Neither those nor an older
    # v2's additional eight bytes may leak into the new mode records.
    stats, extra = bytes(range(1, 49)), bytes(range(0xa1, 0xae))
    legacy = record(0xffff, version=1, stats=stats, extra=b'OLD!!')
    stale = record(0xfffe, extra=extra)
    check(Drive(A=stale, B=legacy), 2, legacy)
    check(Drive(A=legacy, B=record(0xffff)), 1, legacy)
    check(Drive(A=legacy, B=record(0, version=1)), 2, record(0, version=1))
    drive = Drive(A=legacy)
    check(drive, 1, legacy)
    assert not drive.writes
    migrated = record(0, 7, stats=stats)
    check(drive, 2, migrated, name=7)
    assert drive.files == {'A': legacy, 'B': migrated}
    check(drive, 2, migrated)
    ram[start+59:start+64], ram[tail] = extra[:5], extra[5:]
    updated = record(1, 6, stats=stats, extra=extra)
    check(drive, 1, updated, name=6)
    assert drive.files == {'A': updated, 'B': migrated}
    check(drive, 1, updated)
    print('V1 migration, mixed generations, split v2 profile and cold reload OK')

    bad = record(5)[:-1] + b'!'
    for broken in (bad, record(5, version=1)[:-1] + b'!', record(5)[:18],
                   record(5)[:64], bytes(254)):
        drive = Drive(A=record(4), B=broken)
        check(drive, 1, record(4))
        check(drive, 2, record(5, 6), name=6)
        assert drive.files == {'A': record(4), 'B': record(5, 6)}
    for foreign in (b'other', b'CW6\x00'+bytes(60), record(9, version=3),
                    record(9, version=1)+b'!', record(9)+b'!',
                    bytes(64)+b'other', bytes(72)+b'other', bytes(254)+b'!'):
        drive = Drive(A=record(4), B=foreign)
        check(drive, 1, record(4))
        check(drive, 1, record(4)[:8] + record(4, 6)[8:], 2, name=6)
        assert not drive.writes and drive.files['B'] == foreign
    for fault in ('protected', 'substitute'):
        drive = Drive(B=record(4))
        check(drive, 2, record(4))
        drive.fault = fault
        check(drive, 2, record(4)[:8] + record(4, 6)[8:], 2, name=6)
        assert drive.files['B'] == record(4) and drive.writes == ['A']
    # A user may insert a different disk between the title and first save.
    drive = Drive()
    check(drive, 0, defaults)
    drive.files['B'] = record(9)
    check(drive, 0, bytes(8)+record(1,6)[8:], 2, name=6)
    assert not drive.writes and drive.files == {'B': record(9)}

    # Fail verification after a real write, then change the name and
    # the tail in RAM. The exact pending generation must be recognised.
    for empty in (True, False):
        drive = Drive() if empty else Drive(A=record(9))
        slot0, initial = (0, defaults) if empty else (1, record(9))
        first = 1 if empty else 10
        check(drive, slot0, initial)
        drive.fault = 'readback'
        ram[start+59:start+64], ram[tail] = extra[:5], extra[5:]
        pending = record(first, 6, extra=extra)
        check(drive, slot0, initial[:8]+pending[8:], 2, name=6)
        assert bytes(ram[s['outgoing']:s['outgoing']+72]) == pending
        drive.fault = None
        ram[tail.stop-1] = 9
        latest = record(first+1, 7, extra=extra[:-1]+bytes([9]))
        check(drive, 2 if empty else 1, latest, name=7)
        assert drive.files['A' if empty else 'B'] == pending
        assert drive.writes == (['A','B'] if empty else ['B','A'])
    print('Recovery, changed disks, write protection, mismatches and readback retry OK')


if __name__ == '__main__':
    verify()
