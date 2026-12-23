"""Run from build/. Test level selection and the assembled SYS return with py65.

Model the keyboard, raster, audio register state and physical sample RAM.
Xemu and hardware tests are needed for real timing and the BASIC prompt.
"""
from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols, SLOTS
from verify_storage import AudioDMA, PCM_SIZE


VIC = (0xd011, 0xd015, 0xd016, 0xd020, 0xd021, 0xd030, 0xd031,
       *range(0xd048, 0xd050), 0xd051, 0xd054, *range(0xd058, 0xd05f),
       *range(0xd060, 0xd066), 0xd070, 0xd07a, 0xd07b)
PALETTE = frozenset(base + i for base in (0xd100, 0xd200, 0xd300) for i in range(60))
AUDIO_REGS = (0xd711, *range(0xd71c,0xd720),
              *(base+i for base in range(0xd720,0xd760,16) for i in range(13)))
SAVED = (*VIC, *PALETTE, 0xfa, 0xfb, 0xdc00, 0xdc02, 0xd614, *AUDIO_REGS)


class ExitRam(list):
    def __init__(self, files):
        super().__init__([0] * 65536)
        prg = files['CATWALK']
        assert prg[:2] == b'\x01\x20'
        self[0x2001:0x2001+len(prg)-2] = prg[2:]
        self[0x8000:0x8500] = files['DENS'][0xf200:0xf700]
        self.sym = symbols()
        attic = {}
        for name in ('AUDIO', 'MUSIC12', 'MUSIC34'):
            attic.update(enumerate(files[name], SLOTS[name][0]))
        self.audio = AudioDMA(self.sym, attic)
        self.image = list(prg[2+self.sym['loaderImage']-0x2001:])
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
        if addr == 0xd705:
            job = self[0xd701]*256+value
            assert self[0xd702] == self[0xd704] == 0
            if self.audio.transfer(self, job):
                return
            assert job == self.sym['restoreJob'] and not self.audio.saved
            start = self.sym['loaderImage']
            data = self[job:job+17]
            assert data[:7] == [10,128,0x83,129,0,0,0] and data[9:12] == [0,8,0]
            assert data[7]+256*data[8] == len(self.image)
            assert data[12]+256*data[13] == start and data[14:] == [0,0,0]
            self[start:start+len(self.image)] = self.image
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
    files = assets()
    m = ExitRam(files)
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
    for mode in range(5):  # Title, play, home, game over, retry
        for key in b'xX':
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
            # Run the two saves on the SYS stack. Skip display setup and play.
            until(m[0x101+cpu.sp] + (m[0x102+cpu.sp] << 8) + 1)
            assert not m.keys
            original = bytes((i*17 + mode*31 + key) & 255 for i in range(PCM_SIZE))
            m.audio.ram[:] = original
            work = [(i*97 + mode + key) & 255 for i in range(0xc00)]
            m[0x1400:0x2000] = work
            cpu.pc = s['audioInit']
            cpu.stPushWord(0xffd)
            until(0xffe)
            assert m.audio.saved and m.audio.ram == original
            # Simulate playback having replaced data in all four buffers.
            m.audio.ram[:] = bytes(PCM_SIZE)
            m[0x1400:0x2000] = [0]*0xc00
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
                    selected = level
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
            m.keys = [ord('1'), key, ord('z')]
            m.held = mode
            m[s['loaderImage']:s['prgEnd']] = [0x55]*len(m.image)
            until(0xfff)
            assert m[s['loaderImage']:s['prgEnd']] == m.image
            assert not m.audio.saved and m.audio.ram == original
            assert m[0x1400:0x2000] == work
            assert cpu.sp == initial_sp
            assert not (cpu.p & cpu.INTERRUPT)
            assert not m.keys and not m.held
            assert m[0xd404] == m[0xd418] == 0
            for a, value in expected.items():
                assert list.__getitem__(m, a) == value, hex(a)
    print('SYS return, sample RAM and audio registers passed for X and x in all five states, including held keys.')


if __name__ == '__main__':
    verify()
