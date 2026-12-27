"""Small 45GS02 extension for py65 tests of the CW6 Attic reader.

Only these four instructions are added. The register checks are functional,
not a cycle model. Leave all other py65 users' dispatch tables untouched.
"""
from py65.devices.mpu6502 import MPU as Base
from verify_storage import CW6_BYTES, SONGS, SLOTS


class MPU(Base):
    instruct = Base.instruct.copy()
    cycletime = Base.cycletime.copy()
    z = 0

    def phz(self):
        self.stPush(self.z)

    def plz(self):
        self.z = self.stPop()
        self.FlagsNZ(self.z)

    def ldz(self):
        self.z = self.memory[self.pc]
        self.pc += 1
        self.FlagsNZ(self.z)

    def eom(self):
        # $EA is also a regular NOP if it does not prefix this instruction.
        m = self.memory
        if m[self.pc] != 0xb2:
            return
        assert m[self.pc+1] == 0xf0 and self.z == 0
        addr = int.from_bytes(m[0xf0:0xf4], 'little') + self.z
        labels = m.audio.labels
        song = m[labels['songId']]
        assert song < len(CW6_BYTES) and not m[labels['mixRows']]
        bank, offset, _ = SONGS[song]
        base = SLOTS[bank][0] + offset
        assert base <= addr < base+CW6_BYTES[song], (song, hex(addr))
        self.a = m.audio.attic[addr]
        self.FlagsNZ(self.a)
        self.pc += 2

    instruct[0xdb], instruct[0xfb], instruct[0xa3], instruct[0xea] = phz, plz, ldz, eom
    cycletime[0xdb], cycletime[0xfb], cycletime[0xa3] = 3, 4, 2
