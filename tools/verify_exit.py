"""Run from build/. Test level selection and the assembled SYS return with py65.

Model the keyboard queue, matrix and raster only. Xemu and hardware tests
are needed for the real VIC-IV, KERNAL, keyboard timing and BASIC prompt.
"""
from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols


VIC = (0xd011, 0xd015, 0xd016, 0xd020, 0xd021, 0xd030, 0xd031,
       *range(0xd048, 0xd050), 0xd051, 0xd054, *range(0xd058, 0xd05f),
       *range(0xd060, 0xd066), 0xd070, 0xd07a, 0xd07b)
PALETTE = frozenset(base + i for base in (0xd100, 0xd200, 0xd300) for i in range(48))
SAVED = (*VIC, *PALETTE, 0xfa, 0xfb, 0xdc00, 0xdc02, 0xd614)


class ExitRam(list):
    def __init__(self, prg):
        super().__init__([0] * 65536)
        assert prg[:2] == b'\x01\x20'
        self[0x2001:0x2001+len(prg)-2] = prg[2:]
        self.raster = 247
        self.keys = []
        self.held = 0

    def __getitem__(self, addr):
        if addr == 0xd610:
            return self.keys[0] if self.keys else 0
        if addr == 0xd613:
            assert self[0xd614] == 2
            if self.held:
                self.held -= 1
                self.keys.append(ord('x'))  # Auto-repeat before key-up.
                return 0x7f
            return 0xff
        if addr == 0xd012:
            self.raster = (self.raster + 1) & 255
            return self.raster
        if addr in PALETTE:
            assert self[0xd070] & 0xc0 == 0
        return super().__getitem__(addr)

    def __setitem__(self, addr, value):
        if isinstance(addr, slice):
            super().__setitem__(addr, value)
            return
        if addr == 0xd610:
            self.keys.pop(0)
            return
        if addr in (0xd011, 0xd016, 0xd031):
            assert not self[0xd05d] & 0x80  # Legacy writes while HOTREG is off.
        if addr in PALETTE:
            assert self[0xd070] & 0xc0 == 0
        super().__setitem__(addr, value)


def verify():
    s = symbols()
    m = ExitRam(assets()['CATWALK'])
    cpu = MPU(memory=m)
    # The standalone PRG does not include the CORE digit lookup.
    m[s['msg4']+1:s['msg4']+3] = [44, 46]

    def until(pc):
        for _ in range(10000):
            cpu.step()
            if cpu.pc == pc:
                return
        raise AssertionError(f'No return to {pc:04x}, stopped at {cpu.pc:04x}')

    # Reuse the same program and snapshot area, as with RUN after X.
    for mode in range(6):  # Title, play, home, game over, retry, level clear
        for key in (b'xX12' if mode in (0, 2, 3) else b'xX'):
            expected = {a: (a*23 + mode*31 + key + (a >> 8)) & 255 for a in SAVED}
            expected[0xd011] = 0x1b
            expected[0xd070] = 0xc3
            for a, value in expected.items():
                list.__setitem__(m, a, value)
            list.__setitem__(m, 0xd011, 0x9b)  # Includes live raster high bit.
            m.keys = list(b'xY')
            cpu.pc = s['game_start']
            initial_sp = cpu.sp = 0x5f + 32*mode
            cpu.stPushWord(0xffe)  # Simulated SYS calling frame.
            until(s['system_save'])
            assert cpu.p & cpu.INTERRUPT
            # Stop immediately after the save. Other tests cover gameplay.
            until(m[0x101+cpu.sp] + (m[0x102+cpu.sp] << 8) + 1)
            assert not m.keys
            for a in SAVED:
                if a != 0xd614:
                    list.__setitem__(m, a, expected[a] ^ 0xff)
            m[0xd070] = m[0xd05d] = 0
            m[0xd404], m[0xd418] = 0x11, 0xf
            m[s['state']] = mode
            for level in (1, 2):
                other = 3-level
                change = str(other).encode()
                for queue in (b'', b'aYy039', change, change+str(level).encode()):
                    m[s['currentLevel']] = m[s['requestedLevel']] = level
                    cpu.pc = s['poll_exit']
                    m.keys = list(queue)
                    cpu.stPushWord(0xffd)
                    until(0xffe)
                    assert not m.keys and not (cpu.p & cpu.CARRY)
                    assert m[s['currentLevel']] == level
                    selected = other if mode in (0, 2, 3) and queue == change else level
                    assert m[s['requestedLevel']] == selected, (mode, level, queue)
            for menu_key in b'Mm':
                m[s['menuRequest']] = 0
                m.keys = [menu_key]
                cpu.pc = s['poll_exit']
                cpu.stPushWord(0xffd)
                until(0xffe)
                assert not m.keys and not (cpu.p & cpu.CARRY)
                assert bool(m[s['menuRequest']]) == bool(mode)
            m[s['menuRequest']] = 0
            cpu.pc = s['loop']
            target = key-ord('0') if key in b'12' else 0
            if target:
                m[s['currentLevel']] = m[s['requestedLevel']] = 3-target
                m.keys = [key]
                until(s['load_level'])
                assert cpu.sp == initial_sp-4  # SYS plus one JSR
                assert m[s['requestedLevel']] == target
            else:
                # X wins over a level request in the same keyboard queue.
                m.keys = [ord('1'), key, ord('z')]
                m.held = mode
                until(0xfff)
                assert cpu.sp == initial_sp
            assert not (cpu.p & cpu.INTERRUPT)
            assert not m.keys and not m.held
            assert m[0xd404] == m[0xd418] == 0
            if target:
                # The KERNAL gets its ports and scratch bytes back while
                # the game keeps its own palette, screen and colour RAM.
                for a in (0xfa, 0xfb, 0xdc00, 0xdc02, 0xd614):
                    assert m[a] == expected[a], hex(a)
                assert m[0xd011] == 0x1b and m[0xd070] == 0
                assert m[0xd060:0xd062] == [0, 0x9f]
                assert m[0xd058] == 80 and m[0xd05e] == 40
                assert m[0x9f00+12*80+42] == m[s['msg4']+target]
                # verify_loader exercises the actual I/O. Model its two
                # returns here to check that the SYS frame stays balanced.
                if target == 1:
                    cpu.pc = s['ld_show_basic']
                    until(m[0x101+cpu.sp] + (m[0x102+cpu.sp] << 8) + 1)
                    cpu.p |= cpu.CARRY
                    until(0xfff)
                    assert cpu.sp == initial_sp
                else:
                    cpu.pc = cpu.stPopWord()+1
                    cpu.p &= ~cpu.CARRY
                    until(s['setupDisplay'])
                    assert cpu.sp == initial_sp-2 and cpu.p & cpu.INTERRUPT
                    # A later X still restores the original BASIC snapshot.
                    cpu.pc = s['exit_to_basic']
                    until(0xfff)
                    assert cpu.sp == initial_sp
            for a, value in expected.items():
                assert list.__getitem__(m, a) == value, hex(a)
    # Run the same stick edge detector on both title screens, including
    # a direction held through a load, a diagonal and a fire+right start.
    for level in (1, 2):
        for keys in (0, 4, 8, 9, 12, 16, 24):
            for last in (0, 4, 8, 28):
                m[s['currentLevel']] = m[s['requestedLevel']] = level
                m[s['keys']], m[s['last']] = keys, last
                cpu.pc = s['selectWithStick']
                cpu.stPushWord(0xffd)
                until(0xffe)
                chosen = {4: 1, 8: 2}.get(keys, level) if not keys & last else level
                assert m[s['requestedLevel']] == chosen
                assert bool(cpu.p & cpu.CARRY) == (chosen != level)
    print('Level selection guards, resume and disk error returns OK')
    print('SYS return passed for X and x in all six states, including held keys.')


if __name__ == '__main__':
    verify()
