"""Replay Stage 3f damage, recovery and nine lives from the D81. Run in build/."""
from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols


LEFT, RIGHT, FIRE1, FIRE2 = 4, 8, 16, 32
PLAY, LOST, RETRY = 1, 3, 4
SECTION, GROUND = 512, 744


def verify():
    files, s = assets(), symbols()
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    terrain = slice(0x8500, 0x8500+len(files['L1COL']))
    ram[terrain] = files['L1COL']

    def call(name):
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == 0xfff:
                return
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def get(name):
        return ram[s[name]]

    def word(name):
        return cpu.WordAt(s[name])

    def block(name, size):
        return bytes(ram[s[name]:s[name]+size])

    def start():
        call('reset')
        for name in ('timer', 'keys', 'last', 'edge'):
            ram[s[name]] = 0

    def place(x, y=GROUND):
        ram[s['room']] = x//SECTION
        for name, value in (('worldX', x), ('feet', y)):
            ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def tick(keys=0, count=1):
        for _ in range(count):
            ram[s['keys']] = keys
            call('sampleInput')
            call('tick')

    def frame(keys=0):
        ram[s['keys']] = keys
        call('palFrame')

    def status():
        return get('state'), get('lives'), get('hp')

    def foes():
        return tuple(block(name, 16) for name in
                     ('rats', 'ratHi', 'ratY', 'dir', 'foePhase', 'foeFrame'))

    def scene():
        return (word('worldX'), word('feet'), word('camera'), word('cameraY'),
                get('timer'), get('phase'), get('hurt'), foes())

    def check_spawn(room, lives):
        x = SECTION*room
        assert status() == (PLAY, lives, 3) and get('room') == room
        assert word('worldX') == word('prevX') == x and word('feet') == GROUND
        assert word('camera') == max(0, x-128) and word('cameraY') == 568
        assert get('grounded') and get('hurt') == (0 if lives == 9 else 64)
        for name in ('pan', 'phase', 'vy', 'attack', 'landing', 'strideTick',
                     'wallTime', 'kickTicks', 'jumping', 'climbing', 'ducked'):
            assert not get(name), name
        assert foes() == home

    start()
    home = foes()
    check_spawn(0, 9)

    # Stop in the first puddle. A rat at the same spot in the same tick
    # cannot take a second heart. Protection expires exactly on tick 90.
    place(320)
    for hearts in (2, 1, 0):
        ram[s['rats']], ram[s['ratHi']] = 64, 1
        tick()
        assert get('surface') == 3 and get('hurt') == 90
        assert status() == ((PLAY, 9, hearts) if hearts else (RETRY, 8, 0))
        if hearts:
            tick(count=89)
            assert get('hp') == hearts and get('hurt') == 1
    tick(FIRE1)
    check_spawn(0, 8)
    place(320)
    tick(count=63)
    assert get('hp') == 3 and get('hurt') == 1
    tick()
    assert get('hp') == 2 and get('hurt') == 90
    print('Simultaneous hazards, 90-tick hit protection and 64-tick grace OK')

    # Start on a rat, wake a dog or stand under a diving crow. Each can
    # also take the final heart. Movement cannot pan the frozen scene.
    for x, delay in ((120, 1), (632, 13), (386, 21)):
        for hp in (3, 1):
            start()
            place(x)
            ram[s['hp']] = hp
            tick(RIGHT if x != 386 else 0)
            tick(count=delay-1)
            assert get('hurt') == 90 and get('hp') == hp-1, (x, hp)
            if hp == 3:
                assert status() == (PLAY, 9, 2)
                continue
            assert status() == (RETRY, 8, 0)
            frozen = scene()
            tick(RIGHT | FIRE2, 100)
            assert scene() == frozen
            assert status() == (RETRY, 8, 0)
            tick(FIRE1)
            check_spawn(x//SECTION, 8)
    print('Rat, dog and crow hits, last-heart loss and frozen retry scene OK')

    # Jump from a high awning into the street 3 puddle. Follow the
    # last step of the fall before freezing, even on a fatal landing.
    start()
    place(1344, 360)
    ram[s['camera']:s['camera']+2] = (1216).to_bytes(2, 'little')
    ram[s['cameraY']:s['cameraY']+2] = (208).to_bytes(2, 'little')
    ram[s['hp']] = 1
    tick()
    tick(LEFT | FIRE2)
    tick(LEFT, 23)
    tick(RIGHT, 18)
    assert status() == (RETRY, 8, 0) and word('feet') == GROUND
    assert word('feet')-word('cameraY') <= 188, scene()[:4]
    frozen = scene()
    tick(RIGHT, 10)
    assert scene() == frozen
    tick(FIRE1)
    check_spawn(2, 8)
    print('Fatal puddle landing stays fully visible while waiting for fire OK')

    # Lose one life per street. Pickups, including the healing biscuit,
    # stay taken across every retry. A swatted enemy returns at home.
    start()
    taken = bytearray(24)
    for room, yarn in enumerate((320, 400, 112, 200, 112, 400, 112, 200)):
        base = room*SECTION
        place(base+block('rats', 16)[room*2]-20)
        tick(FIRE1)
        assert block('ratHi', 16)[room*2] == 255
        ram[s['hp']] = 1
        for kind, (x, y) in enumerate(((192, 640), (112, 696), (yarn, 584-56*room))):
            place(base+x, y)
            tick()
            taken[kind*8+room] = 1
            assert block('got', 24) == taken and get('hp') == (1 if not kind else 2)
        place(base+320)
        tick(count=160)
        assert status() == (RETRY, 8-room, 0), (room, status())
        tick(FIRE1)
        check_spawn(room, 8-room)
        assert block('got', 24) == taken
        assert all(get(k) == room+1 for k in ('score', 'treats', 'yarn'))
        tick(count=96)
        assert get('surface') == 2 and get('grounded') and not get('hurt')
        assert word('worldX') == base and get('hp') == 3
        ram[s['hp']] = 1
        place(base+112, 696)
        tick()
        assert get('hp') == 1 and block('got', 24) == taken
    place(base+320)
    tick()
    assert status() == (LOST, 0, 0)
    tick(FIRE1)
    check_spawn(0, 9)
    assert not any(block('got', 24)) and not any(get(k) for k in ('score', 'treats', 'yarn'))
    print('Eight safe spawns, healing, all 24 persistent pickups and full reset OK')

    # One continuous PAL game from here on. No position or health edits.
    # Keep fire pressed from before each fatal hit until after the prompt.
    start()
    for lives in range(9, 0, -1):
        check_spawn(0, lives)
        for _ in range(200):
            frame(RIGHT)
        assert word('worldX') == 320 and get('surface') == 3
        for _ in range(240):
            frame(FIRE1)
            if get('state') != PLAY:
                break
        expected = (RETRY if lives > 1 else LOST, lives-1, 0)
        assert status() == expected, (lives, status())
        for _ in range(16):
            frame(FIRE1)
            assert status() == expected
        frame()
        assert status() == expected
        frame(FIRE1)
    check_spawn(0, 9)
    assert bytes(ram[terrain]) == files['L1COL']
    print('PAL joystick replay, eight retries, held fire, game over and restart OK')


if __name__ == '__main__':
    verify()
