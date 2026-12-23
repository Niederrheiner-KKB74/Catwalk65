"""Run in build/. Play five complete SID loops and exercise all four DMA channels."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
from verify_exit import ExitRam, AUDIO_REGS
from verify_loader import assets
from verify_storage import PCM_BUFFERS, PCM_SIZE, ROW_BYTES, SONGS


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
    list.__setitem__(m, 0xd419, 0xba)  # Simulated external POT X input
    m[s['homeMode']] = 1
    call('audioInit')
    assert m[0xd711] & 128 and all(m[0xd418+i] for i in range(0,128,32))
    assert m.audio.saved and position() == SONGS[0][1]
    melodies = set()
    for world, (name, base, rows) in enumerate(SONGS):
        if world:
            m[s['homeMode']] = 0
            m[s['worldId']] = world
        song = files[name][base:base+rows*ROW_BYTES]
        melody = []
        active = set()
        for i in range(rows):
            if not world and i == 30:  # Depart without restarting the title theme.
                m[s['homeMode']] = 2
            call('audioTick')
            for addr, part in zip(controls, (0,1,2,3,4,5,6,6,7,7)):
                start = ROW_BYTES*i+3*part
                assert bytes(m[addr+j] for j in (0,1,4)) == song[start:start+3], (world, i, hex(addr))
                if m[addr+4] & 1:
                    active.add(addr)
            if m[0xd424] & 1:
                melody.append(word(0xd420))
            expected = base + ((i+1) % rows)*ROW_BYTES
            assert position() == expected
            call('audioTick')
            assert position() == expected
        assert len(set(melody)) > 3
        melodies.add(tuple(melody))
        # The armchair and garden have only pitched voices.
        expected_voices = controls[:6] if world in (0, 4) else controls
        assert active == set(expected_voices), (world, active)
    assert len(melodies) == len(SONGS)
    m[s['homeMode']] = 3
    call('audioTick')
    assert position() == SONGS[0][1] + ROW_BYTES
    call('audioTick')
    assert m[0xd419] == 0xba
    print('Five distinct SID loops, 5,400 register rows, 10,800 PAL ticks, ten voices, homecoming and POT X OK')

    # Play a jump, mute the score, audition both cat samples,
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
    clips = ('meow','hiss','owl','magpie','crow','jay','pigeon','wood','metal','wind','clack')
    clips += ('dog','fox','marten','rat','hedgehog')
    rates = (9000,8300,8000,8000,9000,10000,6200,7600,7200,5000,9700,7200,8000,8100,9200,12800)
    levels = (156,96,59,132,88,110,39,143,137,38,72,92,99,105,39,31)
    queues = ('sampleRequest','birdRequest','sceneRequest','animalRequest')

    def play(*requests):
        # If several effects coincide, every channel must keep its own clip.
        if len(requests) == 3:
            requests += (0,)
        assert tuple(m[s[q]] for q in queues) == requests
        m.events.clear()
        call('audioTick')
        assert not any(m[s[q]] for q in queues)
        for channel, index in enumerate(requests):
            base = 0xd720 + channel*16
            other = 0xd71c + channel
            writes = [(a, v) for a, v in m.events if base <= a <= base+12 or a == other]
            if not index:
                assert not writes
                continue
            sample = clips[index-1]
            body = (root/(sample+'.s8')).read_bytes()
            assert any(body) and not body[0] and not body[-1]
            start = word(base+10)
            end = word(base+7)
            assert word(base+1) == start and not m[base+12] and not m[base+3]
            assert start == tuple(PCM_BUFFERS)[channel] and end == start+len(body)+4 <= 0xffff
            data = bytes(m[start:end]) if channel == 3 else m.audio.ram[start-0xc000:end-0xc000]
            assert data == body+bytes(4), sample
            assert word(base+4) == round(rates[index-1]*(1<<24)/40500000) and not m[base+6]
            assert m[other] == m[base+9] == levels[index-1]
            assert writes[0] == (base, 2) and writes[-1] == (base, 0x82)
            assert [a-base for a,_ in writes if base+10 <= a <= base+12] == [10,11,12]
        m.events.clear()
        call('audioTick')
        assert not m.events and position() == paused

    m[s['homeMode']] = 1
    for k, index in [('A',1), ('f',2)]:
        key(k)
        play(index, 0, 0)
    for k, index in zip("VvVvVv", (3,4,5,6,7,3)):
        key(k)
        play(0, index, 0)
    for k, index in zip("GgGgG", (8,9,10,11,8)):
        key(k)
        play(0, 0, index)
    for k, index in zip("TtTtTt", (12,13,14,15,16,12)):
        key(k)
        play(0, 0, 0, index)
    key('S')
    call('audioTick')
    call('audioTick')
    assert position() == paused + ROW_BYTES
    m[s['state']] = 1
    for ch in 'aFvGt':
        key(ch)
        assert not any(m[s[q]] for q in queues)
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
    m[s['worldId']] = 3
    m[s['keys']] = 2
    m[s['ducked']] = 1
    m[s['napTicks']] = 31
    m[s['worldX']:s['worldX']+2] = (2048+12).to_bytes(2,'little')
    m[s['feet']:s['feet']+2] = (744).to_bytes(2,'little')
    call('updateNap')
    assert m[s['rested']] and m[s['sampleRequest']] == 1
    call('audioTick')
    for foe in (0, 1, 2):
        cpu.x = 0
        m[s['foeKind']] = foe
        call('swatFoe')
        assert m[s['sampleRequest']] == 2 and m[s['hissLock']] == 40
        call('audioTick')
        cpu.x = 0
        call('swatFoe')
        assert not m[s['sampleRequest']] and m[s['hissLock']] == 39
        for _ in range(39):
            call('audioTick')
        assert not m[s['hissLock']]
    print('Wake-up, basket, rats/hedgehogs, predator and bird contacts, 40-frame hiss lock OK')
    for world, material in enumerate((8, 9, 9, 8), 1):
        # Switching worlds while muted must reset the cursor without playing any notes.
        m[s['worldId']] = world
        call('audioTick')
        paused = SONGS[world][1]
        assert position() == paused and all(not m[addr+4] for addr in controls)
        call('requestHiss')
        # A nearby pigeon or platform loses to the enemy or bridge in either order.
        if world % 2:
            call('requestPigeon')
            call('requestClack')
        call('requestBird')
        call('bridgeHit')
        m[s['foeKind']] = 1
        cpu.x, cpu.a = 0, 13
        call('moveFoe')
        if not world % 2:
            call('requestPigeon')
            call('requestWind')
        play(2, world+2, material, (13,12,12,14)[world-1])
    call('requestPigeon')
    call('requestClack')
    play(0, 7, 11)
    call('requestWind')
    play(0, 0, 10)
    print('Sixteen PCM clips, correct species and bridge, four simultaneous channels OK')
    call('audioExit')
    assert all(m[0xd418+i] == 0 for i in range(0,128,32))
    assert not m.audio.saved and m.audio.ram == bytes([0xa5])*PCM_SIZE
    print('Jump, swat, music toggle, isolated meow and hiss, DMA address order and silence on exit OK')


if __name__ == '__main__':
    verify()
