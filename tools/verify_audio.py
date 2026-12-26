"""Run in build/. Play five complete SID loops and exercise all four DMA channels."""
import csv
import hashlib
from pathlib import Path
from verify_cw6 import MPU
from verify_exit import ExitRam, AUDIO_REGS
from verify_loader import assets
from verify_storage import PCM_BUFFERS, PCM_SIZE, ROW_BYTES, ROW_SIZES, SONGS


class Trace(ExitRam):
    def __init__(self, files):
        self.events = []
        self.sid = []
        super().__init__(files)

    def __setitem__(self, addr, value):
        if isinstance(addr, int):
            if 0xd400 <= addr < 0xd480:
                assert addr % 32 < 25, hex(addr)
                self.sid.append(addr)
            if addr in AUDIO_REGS:
                self.events.append((addr, value))
        super().__setitem__(addr, value)


def mix_reference(song, street):
    """Recover every byte of the approved mix and check each cyclic rest."""
    if street:
        stride, rows, counts = 20, 1600, (12, 41, 58)
        digest = '4b63b61d98e7c15440d5c1b6217f776e938ff19714b49f133ad789daab2d828c'
    else:
        stride, rows, counts = 17, 1400, (25, 90, 44)
        digest = 'c3a4969b6426683f74b81c844b4cfcaa931faddb1ee6efc8fa22983c0d47991d'
    original = bytearray(song)
    original[2::stride] = bytes(v & 15 for v in song[2::stride])
    if street:
        # Only the closing run is optional. Recover the complete 6c score
        # independently of the mixer's cutoff calculation.
        markers = [i for i, v in enumerate(song[8::stride]) if v & 128]
        assert markers == list(range(1512, 1575))
        for i in markers:
            assert not song[i*stride+8] & 1
            original[i*stride+8] = 0x21
    assert hashlib.sha256(original).hexdigest() == digest
    flags = bytearray(rows)
    for gate, bit, count in zip((4, 8, 12), (16, 32, 64), counts):
        on = bytes(v & 1 for v in song[gate::stride])
        starts = [i for i in range(rows) if on[i] and not on[i-1] and not on[i-2]]
        assert len(starts) == count
        for i in starts:
            flags[i-1] |= bit
            flags[i-2] |= bit
    assert flags == bytes(v & 0xf0 for v in song[2::stride])
    if street:
        assert flags[-1] & flags[-2] & 64  # The bass starts at the wrap.
    return original, flags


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

    def compare(ch, expected):
        cursor = position(), m[s['mixPhase']], m[s['mixPulse']]
        m.sid.clear()
        key(ch)
        assert not m.sid and m[s['mixOriginal']] == expected
        assert cursor == (position(), m[s['mixPhase']], m[s['mixPulse']])

    controls = (0xd420,0xd427,0xd42e,0xd460,0xd467,0xd46e,0xd407,0xd447,0xd40e,0xd44e)
    root = Path(__file__).resolve().parents[1]/'assets/audio'
    list.__setitem__(m, 0xd419, 0xba)  # Simulated external POT X input
    m[s['homeMode']] = 1
    call('audioInit')
    assert m[0xd711] & 128 and all(m[0xd418+i] for i in range(0,128,32))
    assert m.audio.saved and position() == SONGS[0][1]

    def forest():
        # This digest covers the actual 4,800 register images captured from
        # the owner's WALD65 audition program, not the CW6 encoder output.
        reference = '910fc7d88104baaefa03e996eaef706c4eb9f4c9d8913e035113d41a8748c423'
        rows = SONGS[1][2]
        zp = [0x23,0xa9,0x71,0xe2]
        m[0xf0:0xf4] = zp
        cpu.z = 63
        music = (0xd420,0xd460)
        tune = []
        order = [base+i for base in music for i in range(21,25)]
        order.extend(base+v+i for base in music for v in (0,7,14) for i in (0,1,2,3,5,6,4))
        for loop in range(2):
            trace = hashlib.sha256()
            for i in range(rows):
                if loop and i in (0, 511, rows-1):
                    frozen = m[s['cw6Left']:s['cw6End']]
                    key('S')
                    compare('B', False)
                    cpu.a = 26
                    call('beep')
                    for _ in range(3):
                        call('stepEffect')
                        call('audioTick')
                        assert m[0xd404] & m[0xd444] & 1
                        assert all(m[a+4] == 0 for a in controls)
                        assert m[s['cw6Left']:s['cw6End']] == frozen
                    key('s')
                    for _ in range(3):
                        call('stepEffect')
                if i == 164:
                    call('requestMeow')
                effects = m[0xd400:0xd407]+m[0xd440:0xd447]
                m.sid.clear()
                call('audioTick')
                assert cpu.z == 63 and m[0xf0:0xf4] == zp
                assert word(s['cw6Left']) == rows-1-i
                assert m.sid[-50:] == order
                assert (not loop and not i) or len(m.sid) == 50
                assert effects == m[0xd400:0xd407]+m[0xd440:0xd447]
                if i == 164:
                    assert m[0xd720] == 0x82 and not m[s['sampleRequest']]
                for addr, fc in zip(music, (817,938)):
                    trace.update(bytes(m[addr:addr+25]))
                    assert m[addr+21]+8*m[addr+22] == fc
                    assert not (m[addr+23] & 4 or m[addr+24] & 128)
                if m[0xd424]&1:
                    tune.append(word(0xd420))
            assert trace.hexdigest() == reference, trace.hexdigest()
        assert len(set(tune)) > 8
        print('Two 4,800-frame forest loops match WALD65 at every register, including S and effects')
        return tuple(tune)

    def performance(world, song, base, size):
        # Independent register map for the 50 Hz performances. Two full
        # passes catch loop, mute and retrigger bugs as well as bank drift.
        yard, street, garden = world == 2, world == 3, world == 4
        rows = {2: 1400, 3: 1600, 4: 1800}[world]
        voices = (0xd420,0xd427,0xd42e,0xd407)
        offsets = (0x20,0x21,0x23,0x26,0x24,0x2e,0x2f,0x34,0x32,
                   0x27,0x28,0x2d,0x2b,0x07,0x08,0x0b,0x36)
        if street:
            offsets += (0x0e,0x0f,0x12)
            voices += (0xd40e,)
        tune = []
        gates = [0]*len(voices)
        prev = (0,)*len(voices)
        assert size == len(offsets) and len(song) == rows*size
        if garden:
            # Interrupt a sustained triangle with bass and answer sounding.
            pause = rows + 1257
            with (root/'noch_ein_zaun.csv').open(encoding='ascii', newline='') as f:
                notes = list(csv.DictReader(f))
            expected_starts = [
                [int(r['frame']) for r in notes if int(r[part+'_frames'])]
                for part in ('lead','bass','answer')]
            expected_starts.append([int(r['frame']) for r in notes if int(r['tick_peak']) >= 42])
            starts = [[] for _ in voices]
        else:
            pause = rows + (922 if street else 358)
        compare_mixes = yard or street
        if compare_mixes:
            original, flags = mix_reference(song, street)
            age = width = 0
            # Compare during a long bend, while paused, then through an
            # entire extra pass of the hardware-approved original mix.
            switches = {pause-12: 'B', pause-7: 'b', pause: 'B',
                        pause+7: 'b', 2*rows: 'B'}
            if street:
                # A switch into the hard-sync accent must keep its CTRL bits.
                switches.update({rows+1099: 'B', rows+1102: 'b'})
                # Bring the old fill in and out while the melody is held.
                switches.update({rows+1558: 'b', rows+1566: 'B'})
            legacy = False
        leaving_forest = m[s['songId']] == 1
        passes = 3 if compare_mixes else 2
        for frame in range(passes*rows):
            i = frame % rows
            if compare_mixes and frame in switches and frame != pause:
                legacy = not legacy
                compare(switches[frame], legacy)
            if frame == pause:
                # Resume at the next frame while a six-frame jump is still sounding.
                paused = base + i*size
                key('s')
                assert position() == paused
                assert all(not m[a+4] for a in controls)
                if compare_mixes:
                    legacy = not legacy
                    compare(switches[frame], legacy)
                cpu.a = 26
                call('beep')
                for _ in range(3):
                    call('stepEffect')
                    call('audioTick')
                    assert position() == paused and m[0xd404] & m[0xd444] & 1
                    assert all(not m[a+4] for a in controls)
                key('s')
            effects = m[0xd400:0xd407] + m[0xd440:0xd447]
            m.sid.clear()
            call('audioTick')
            assert effects == m[0xd400:0xd407] + m[0xd440:0xd447], (world, frame)
            row = song[size*i:size*(i+1)]
            if compare_mixes:
                row = original[size*i:size*(i+1)]
                if row[4] & 1:
                    phase = 16-abs(16-age%32)
                    width = 0x400 + 48*phase if street else 0x380 + 64*phase
                    age += 1
                elif yard or flags[i] & 16:
                    age = 0
                assert m[s['mixOriginal']] == legacy and m[s['mixPhase']] == age%32
                ads = [0x15,0x08,0x17]   # lead, pluck, bass
                if not legacy:
                    ads = [0x25,0x15,0x15] if street else [0x24,0x04,0x16]
                    if width:
                        row[2] = width >> 8
                    if street:
                        if 1512 <= i < 1575:
                            # The shared low-pass filter follows only the
                            # lead, even when switching in the middle of a note.
                            row[8] = 0x20
                            row[16] = 12
                            if row[4] & 1:
                                start = i
                                while original[(start-1)*size+4] & 1:
                                    start -= 1
                                row[16] = max(31, 57-4*(i-start))
                        if row[16] >= 58:
                            row[16] = 52 + (row[16]-58)//2
                        elif row[16] >= 31:
                            row[16] -= 5
                    elif row[16] >= 24:
                        row[16] -= 4
                    for j, sr in enumerate((3,7,11)):
                        if flags[i] & (16 << j):
                            ads[j] = row[sr] = 0
            if garden and frame == 0:
                # The previous scene finished in comparison mode. Check
                # reset and verify that B is ignored outside the two mixes.
                compare('b', False)
                assert not any(m[s[a]] for a in ('mixPhase','mixPulse'))
                assert not m[0xd422] and not m[0xd462]
            for side in (0xd400,0xd440):
                for off, value in zip(offsets, row):
                    if side == 0xd440 and off == offsets[2]:
                        value += 2
                    assert m[side+off] == value, (world, frame, hex(side+off), value, m[side+off])
                assert (m[side+0x37], m[side+0x38]) == (0x15 if garden else 0x35, 0x1a)
                assert m[side+0x0a] == 8
                if garden:
                    assert (m[side+0x25],m[side+0x2c],m[side+0x33]) == (0x86,0x26,0xa6)
                    assert word(side+0x0c) == 0x04a1 and word(side+0x13) == 0x3205
                    lead = 0x11 if 1125 <= i < 1350 or i >= 1673 else 0x41
                    for off, on in ((0x24,lead),(0x2b,0x11),(0x32,0x11),(0x0b,0x81)):
                        if m[side+off] & 1:
                            assert m[side+off] == on, (i, hex(side+off), m[side+off])
                else:
                    assert m[side+0x0c] == (0x52 if yard else 0x02)
                    assert m[side+0x0d] == (0x61 if street else 0x01)
                    assert word(side+0x13) == 0x3205
                    assert m[side+0x22] == (0 if legacy else width & 255)
                    for ad, off in zip(ads, (0x25,0x33,0x2c)):
                        addr = side + off
                        assert m[addr] == ad, (frame, hex(addr), ad)
                        # Forest exit clears both chips before the normal profile.
                        # Every row must then write AD and SR before CTRL.
                        writes = [a-addr for a in m.sid if abs(a-addr) <= 1]
                        resets = (1 + int(leaving_forest)) if frame == 0 else 0
                        assert writes[-3:] == [0,1,-1] and writes.count(-1) == 1+resets, (frame, writes)
                if yard or garden:
                    assert not m[side+0x12] & 1
            if pause <= frame < pause+3:
                assert m[0xd404] & m[0xd444] & 1
                call('stepEffect')
                if frame == pause+2:
                    assert not (m[0xd404] | m[0xd444]) & 1
            assert position() == base + ((i+1) % rows)*size
            curr = tuple(m[a+4]&1 for a in voices)
            if garden:
                if frame == pause:
                    assert curr[:3] == (1,1,1)
                if frame < rows:
                    for track, gate, old in zip(starts,curr,prev):
                        if gate and not old:
                            track.append(i)
            if yard:
                if i <= 200:
                    assert curr[0] == (i == 200)
                if 535 <= i < 575:
                    assert not any(curr[:3])
            if curr[0]:
                tune.append(word(0xd420))
            gates = [n+int(g and not p) for n,g,p in zip(gates,curr,prev)]
            prev = curr
            if i == rows-1:
                assert curr == (0,)*len(voices)
        if garden:
            assert starts == expected_starts
            assert gates == [52,180,80,120], gates
            assert len(set(tune)) > 60
            assert len(set(song[2::size][211:337])) > 1  # Pulse width during the long A.
            print('Two 1,800-frame garden loops, 26 lead attacks, 90 bass steps, 40 answers, 60 ticks, pause and jump OK')
        elif street:
            # First pass skips the final fill, second switches it on
            # mid-run, third plays all 42 entries in the original mix.
            assert gates == [52*passes,83*passes,41+42+42,32*passes,40*passes], gates
            assert len(set(tune)) > 150
            assert [song[i*size+15] for i in range(22,27)] == [0x81,0x41,0x41,0x81,0x80]
            # Only decoded control bytes contain the hard-sync bit.
            assert [i for i in range(rows) if original[i*size+8] & 2] == [1100,1101,1102]
            print('Three street loops, clean ending, 6c reference, 111 detached attacks, B, sync, pause and jump OK')
        else:
            assert gates == [53*passes,90*passes,90*passes,58*passes], gates
            assert len(set(tune)) > 60
            print('Three yard loops, 6b1 reference, 159 detached attacks, stereo pulse, B, pause and jump OK')
        return tuple(tune)

    melodies = set()
    for world, (name, base, rows) in enumerate(SONGS):
        size = ROW_SIZES[world]
        song = files[name][base:base+rows*size]
        if world:
            m[s['homeMode']] = 0
            m[s['worldId']] = world
            melodies.add(forest() if world == 1 else performance(world, song, base, size))
            continue
        melody = []
        active = set()
        for i in range(rows):
            if i == 30:  # Depart without restarting the title theme.
                m[s['homeMode']] = 2
            call('audioTick')
            if i == 0:
                for sid in (0xd420, 0xd460):
                    assert m[sid+23] == 0 and m[sid+24] == 10
                    assert m[sid+19] == 0x08
                    assert m[sid-0x20+12] == 0x02
                    assert m[sid-0x20+13] == 0x01
                    assert tuple(m[sid+j] for j in (6,13,20)) == (0x63,0xa4,0x44)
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
        # The armchair has only pitched voices.
        assert active == set(controls[:6]), (world, active)
    assert len(melodies) == len(SONGS)

    def arrive(muted):
        assert m[s['songId']] == m[s['worldId']] == 4
        assert not m[s['homeMode']] and bool(m[s['musicOff']]) == muted
        # Feed the same home mode and chime as nextWorld after the room load.
        m[s['homeMode']] = 3
        cpu.a = 60
        call('beep')
        call('audioTick')
        assert not m[s['songId']] and m[0xd401] == m[0xd441] == 60
        assert (m[0xd404], m[0xd444]) == (0x11, 0x41)
        for side in (0xd400,0xd440):
            assert word(side+0x37) == 0x0a00
            assert tuple(word(side+off) for off in (0x25,0x2c,0x33,0x0c,0x13)) == (
                0x6315,0xa417,0x4408,0x0102,0x3205)
        bank, base, _ = SONGS[0]
        if muted:
            assert position() == base and all(not m[a+4] for a in controls)
            key('s')
            call('audioTick')
        for addr, part in zip(controls, (0,1,2,3,4,5,6,6,7,7)):
            start = base+3*part
            assert bytes(m[addr+j] for j in (0,1,4)) == files[bank][start:start+3]
        assert position() == base + ROW_BYTES
        call('audioTick')
        assert position() == base + ROW_BYTES  # Back to 25 Hz.
        for _ in range(6):
            call('stepEffect')
        assert not (m[0xd404] | m[0xd444]) & 1

    # From the garden restart, let the first audible tick reach both SIDs.
    call('audioTick')
    assert m[0xd40b] == m[0xd44b] == 0x81
    arrive(False)
    m[s['homeMode']] = 0
    # Switch while the street kick is live. The new percussion lives on different chips.
    m[s['worldId']] = 3
    call('audioTick')
    assert m[0xd412] & m[0xd452] & 1
    m[s['worldId']] = 1
    call('audioTick')
    for side in (0xd400,0xd440):
        assert not m[side+0x0b] and not m[side+0x12]
        assert m[side+0x32] & 1
    assert word(s['cw6Left']) == 4799
    m[s['homeMode']] = 3
    call('audioTick')
    assert position() == SONGS[0][1] + ROW_BYTES
    for side in (0xd400,0xd440):
        assert not (m[side+0x0b] | m[side+0x12]) & 1
        assert word(side+0x0c) == 0x0102 and word(side+0x13) == 0x3205
    call('audioTick')
    assert m[0xd419] == 0xba
    assert all(m[b+off] == 0 for b in (0xd420,0xd460) for off in (2,9,10,16,17,21,22))
    print('Five distinct SID tracks, 10,600 updates per combined pass, homecoming and POT X OK')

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
        for sid in (0xd420,0xd460):
            if world == 1:
                assert not any(m[sid:sid+25]) and not word(s['cw6Left'])
                continue
            assert m[sid+23] == (0,0,0x35,0x35,0x15)[world]
            assert m[sid+24] == 0x1a
            assert word(sid-0x20+12) == (0x0102,0,0x0152,0x6102,0x04a1)[world]
            if world == 4:
                assert tuple(word(sid+off) for off in (5,12,19)) == (0x6386,0xa426,0x44a6)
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
    arrive(True)
    print('Garden to home with a live tick and while muted, arrival chime and 25 Hz restart OK')
    print('Sixteen PCM clips, correct species and bridge, four simultaneous channels OK')
    call('audioExit')
    assert all(m[0xd418+i] == 0 for i in range(0,128,32))
    assert not m.audio.saved and m.audio.ram == bytes([0xa5])*PCM_SIZE
    print('Jump, swat, music toggle, isolated meow and hiss, DMA address order and silence on exit OK')


if __name__ == '__main__':
    verify()
