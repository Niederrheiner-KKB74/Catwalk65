"""Run in build/. Check the actual 5a player, both PCM triggers and a full loop."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
from verify_exit import ExitRam, AUDIO_REGS
from verify_loader import assets
from verify_storage import PCM_SIZE, ROW_BYTES, SONG_ROWS


class Trace(ExitRam):
    def __init__(self, files):
        self.events = []
        super().__init__(files)

    def __setitem__(self, addr, value):
        if isinstance(addr, int):
            if 0xd400 <= addr < 0xd480:
                assert addr % 32 < 25, hex(addr)
            if addr in AUDIO_REGS:
                self.events.append((addr, value))
        super().__setitem__(addr, value)


def verify():
    files = assets()
    m = Trace(files)
    s = m.sym
    cpu = MPU(memory=m)

    def call(name):
        cpu.pc = s[name]
        sp = cpu.sp
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == 0xfff:
                assert cpu.sp == sp
                return
        raise AssertionError((name, hex(cpu.pc)))

    def key(ch):
        m.keys = [ord(ch)]
        call('poll_exit')
        assert not m.keys and not (cpu.p & cpu.CARRY)

    def word(addr):
        return m[addr]+256*m[addr+1]

    def position():
        return word(s['songPos'])

    controls = (0xd420,0xd427,0xd42e,0xd460,0xd467,0xd46e,0xd407,0xd447,0xd40e,0xd44e)
    active = set()
    list.__setitem__(m, 0xd419, 0xba)  # Simulated external POT X input
    call('audioInit')
    song = files['AUDIO'][PCM_SIZE:]
    assert m[0xd711] & 128 and all(m[0xd418+i] for i in range(0,128,32))
    assert m.audio.installed and position() == PCM_SIZE
    for i in range(SONG_ROWS):
        call('audioTick')
        for addr, part in zip(controls, (0,1,2,3,4,5,6,6,7,7)):
            start = ROW_BYTES*i+5*part
            assert bytes(m[addr+j] for j in (0,1,3,6,4)) == song[start:start+5], (i, addr)
            if m[addr+4] & 1:
                active.add(addr)
        call('audioTick')
        assert position() == PCM_SIZE + ((i+1) % SONG_ROWS)*ROW_BYTES
    assert active == set(controls)
    assert m[0xd419] == 0xba
    print('All 1,200 register rows and 2,400 PAL ticks, ten music voices, wrap and POT X OK')

    # Play a jump over the first row, mute the score, audition both samples,
    # then resume. Neither part of the jump can interrupt the music player.
    cpu.a, cpu.x, cpu.y = 26, 73, 52
    call('beep')
    assert (cpu.x, cpu.y) == (73,52)
    call('audioTick')
    assert (m[0xd401], m[0xd441]) == (26,26)
    key('s')
    paused = position()
    assert all(not m[addr+4] for addr in controls)
    assert m[0xd404] & m[0xd444] & 1
    for n in range(6):
        call('stepEffect')
        call('audioTick')
        assert bool(m[0xd404] & m[0xd444] & 1) == (n < 5)
    assert position() == paused
    root = Path(__file__).resolve().parents[1]/'assets/audio'
    for k, sample, rate in [('A','meow',9000), ('f','hiss',8300)]:
        key(k)
        m.events.clear()
        call('audioTick')
        start = word(0xd72a)
        end = word(0xd727)
        assert word(0xd721) == start and not m[0xd72c] and not m[0xd723]
        assert 0xc000 <= start < end <= 0xffff
        assert m.audio.ram[start-0xc000:end-0xc000] == (root/(sample+'.s8')).read_bytes()+bytes(4)
        assert word(0xd724) == round(rate*(1<<24)/40500000) and not m[0xd726]
        assert m[0xd71c] == m[0xd729] > 0
        assert m.events[0] == (0xd720, 2) and m.events[-1] == (0xd720, 0x82)
        assert [addr for addr,_ in m.events if 0xd72a <= addr <= 0xd72c] == [0xd72a,0xd72b,0xd72c]
        m.events.clear()
        call('audioTick')
        assert not m.events and position() == paused
    key('S')
    call('audioTick')
    call('audioTick')
    assert position() == paused + ROW_BYTES
    m[s['state']] = 1
    for ch in 'aF':
        key(ch)
        assert m[s['sampleRequest']] == 0
    cpu.x, cpu.y, cpu.a = 71, 36, 10
    call('beep')
    assert (cpu.x, cpu.y) == (71,36)
    assert m[0xd444] == 0x81 and m[0xd404] == 0x11
    # Gameplay events must be edge-triggered and work with the score muted.
    key('S')
    m[s['homeMode']] = 2
    m[s['homeClock']] = 55
    call('homeTick')
    assert m[s['sampleRequest']] == 1
    call('audioTick')
    call('homeTick')
    assert m[s['sampleRequest']] == 0
    m[s['homeMode']] = 0
    m[s['keys']] = 2
    m[s['ducked']] = 1
    m[s['napTicks']] = 31
    m[s['worldX']:s['worldX']+2] = (2048+12).to_bytes(2,'little')
    m[s['feet']:s['feet']+2] = (744).to_bytes(2,'little')
    call('updateNap')
    assert m[s['rested']] and m[s['sampleRequest']] == 1
    call('audioTick')
    for foe, request in ((0,0), (1,2), (2,0)):
        cpu.x = 0
        m[s['foeKind']] = foe
        call('swatFoe')
        assert m[s['sampleRequest']] == request
        call('audioTick')
    for _ in range(98):
        call('audioTick')
    assert m[s['hissLock']] == 0
    cpu.x = 0
    call('swatFoe')
    assert m[s['sampleRequest']] == 2
    print('Wake-up, basket, rats, predator and bird contacts, two-second hiss lock OK')
    call('audioExit')
    assert all(m[0xd418+i] == 0 for i in range(0,128,32))
    assert not m.audio.installed and m.audio.ram == bytes([0xa5])*PCM_SIZE
    print('Jump, swat, music toggle, isolated meow and hiss, DMA address order and silence on exit OK')


if __name__ == '__main__':
    verify()
