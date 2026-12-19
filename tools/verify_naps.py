"""Exercise Stage 3i sleep and street checkpoints from the D81. Run in build/."""
from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols


UP, DOWN, LEFT, RIGHT, FIRE1, FIRE2 = 1, 2, 4, 8, 16, 32
PLAY, HOME, LOST, RETRY = 1, 2, 3, 4
SECTION, GROUND, BASKET = 512, 744, 256
# Independent of the layout generator. Streets 1, 3, 5 and 7 keep a basket.
BASKETS = bytes([1, 0])*4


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
                return cpu.a
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    def get(name, i=0):
        return ram[s[name]+i]

    def word(name):
        return cpu.WordAt(s[name])

    def place(x, y=GROUND):
        ram[s['room']] = x//SECTION
        for name, value in (('worldX', x), ('prevX', x), ('feet', y)):
            ram[s[name]:s[name]+2] = value.to_bytes(2, 'little')

    def start():
        call('reset')
        for name in ('timer', 'keys', 'last', 'edge'):
            ram[s[name]] = 0

    def tick(keys=0, count=1):
        for _ in range(count):
            ram[s['keys']] = keys
            call('sampleInput')
            call('tick')

    def frame(keys=0):
        ram[s['keys']] = keys
        call('palFrame')

    def flags():
        return bytes(ram[s['rested']:s['rested']+8])

    def check_spawn(room, x, lives):
        assert get('room') == room and get('state') == PLAY
        assert word('worldX') == word('prevX') == x and word('feet') == GROUND
        assert word('camera') == max(0, x-128) and word('cameraY') == 568
        assert get('hp') == 3 and get('lives') == lives
        assert get('grounded') and get('hurt') == (0 if lives == 9 else 64)
        assert not any(get(k) for k in ('napTicks', 'ducked', 'attack', 'phase'))
        assert call('choosePose') == 0

    assert bytes(ram[s['hasBasket']:s['hasBasket']+8]) == BASKETS
    ram[s['rested']:s['rested']+8] = [1]*8
    start()
    assert not any(flags())

    # The window straddles the low-byte wrap. Reject the same low byte
    # half a street away and a crouch on the awning directly overhead.
    for x, y in ((0, GROUND), (12, GROUND), (500, GROUND), (243, GROUND),
                 (269, GROUND), (244, 640)):
        start()
        place(x, y)
        tick(DOWN, 40)
        assert word('feet') == y and get('ducked')
        assert not get('napTicks') and not any(flags()), (x, y)
    for x in (244, 255, 256, 268):
        start()
        place(x)
        tick(DOWN, 31)
        assert get('napTicks') == 31 and not any(flags()) and call('choosePose') == 132
        tick(DOWN)
        assert get('napTicks') == 32 and flags() == bytes([1])+bytes(7)
        assert word('worldX') == x and ram[0xd401] == 80
    print('Basket edges, low-byte aliases, elevated crouch and exact 32-tick hold OK')

    # Both edges and the page boundary of each former basket must be
    # ordinary pavement. Hold past activation and check every tick for a cue.
    for room, active in enumerate(BASKETS):
        if active:
            continue
        for local in (244, 255, 256, 268):
            start()
            place(room*SECTION+local)
            ram[0xd401] = 0
            for _ in range(40):
                tick(DOWN)
                assert get('ducked') and not get('napTicks') and not any(flags())
                assert ram[0xd401] == 0 and call('choosePose') == 132, (room, local)
    print('Streets 2, 4, 6 and 8 have no hidden nap, chime or checkpoint OK')

    # A tap confined to the fifth PAL frame is buffered as a crouch.
    # It must never count as a held direction on the next active tick.
    start()
    place(BASKET)
    for _ in range(4):
        frame()
    frame(DOWN)
    assert get('edge') & DOWN and not get('napTicks')
    frame()
    assert get('ducked') and not get('napTicks') and not any(flags())

    # Releasing on a display-only frame breaks the hold too. Without
    # the release, tick 32 would be reached on PAL frame 39.
    start()
    place(BASKET)
    for _ in range(34):
        frame(DOWN)
    assert get('napTicks') == 28
    frame()
    assert not get('napTicks')
    for _ in range(38):
        frame(DOWN)
    assert get('napTicks') == 31 and not any(flags())
    frame(DOWN)
    assert get('napTicks') == 32 and get('rested') == 1
    frame()
    assert not get('napTicks') and get('rested') == 1

    # Sneaking, attacks and a jump must each break the hold.
    start()
    place(236)
    tick(RIGHT | DOWN, 36)
    assert word('worldX') == 272 and not get('napTicks')
    tick(LEFT | DOWN, 16)
    assert word('worldX') == BASKET and not get('napTicks')
    for key in (0, LEFT, RIGHT, FIRE1 | DOWN, FIRE2 | DOWN):
        tick(DOWN, 31)
        assert not any(flags()) and get('napTicks') == 31
        tick(key)
        assert not get('napTicks') and not any(flags()), key
        if key & FIRE1:
            tick(DOWN, 10)
            assert get('attack') and not get('napTicks')
    assert word('feet') == GROUND-11
    for _ in range(40):
        tick(DOWN)
        if get('grounded'):
            break
        assert not get('napTicks')
    assert word('feet') == GROUND and not get('napTicks')
    tick(DOWN, 31)
    assert not any(flags())
    tick(DOWN)
    assert get('rested') == 1
    print('Buffered taps, sneaking, releases, changing direction, swats and jumps OK')

    # Stay asleep past the byte boundary. Neither breathing nor a second
    # nap in the same basket may play the activation note again.
    for key, base in ((RIGHT, 168), (LEFT, 172)):
        start()
        place(BASKET-2 if key == RIGHT else BASKET+2)
        tick(key)
        ram[s['hp']] = 2
        tick(DOWN, 32)
        assert get('sound') and ram[0xd401] == 80
        poses = set()
        for i in range(300):
            frame(DOWN)
            assert 32 <= get('napTicks') < 96 and get('ducked')
            assert word('worldX') == BASKET and word('feet') == GROUND
            assert get('state') == PLAY and get('lives') == 9 and get('hp') == 2
            assert not any(get(k) for k in ('score', 'treats', 'yarn'))
            assert flags() == bytes([1])+bytes(7)
            if i >= 5:
                assert not get('sound')
            poses.add(call('choosePose'))
        assert poses == set(range(base, base+4)), poses
        frame()
        assert not get('napTicks') and not get('ducked')
        for _ in range(42):
            frame(DOWN)
            assert not get('sound')
        assert get('napTicks') >= 32
    for key in (LEFT, RIGHT, FIRE1, FIRE2, UP):
        start()
        place(BASKET)
        tick(DOWN, 32)
        tick(key)
        assert not get('napTicks') and call('choosePose') < 168 and get('rested') == 1
        if key in (LEFT, RIGHT):
            assert word('worldX') == BASKET+(-2 if key == LEFT else 2)
        elif key == FIRE1:
            assert get('attack')
        else:
            assert word('feet') == GROUND-11
    print('Eight sleeping poses, repeat nap, one chime, no healing and immediate wake OK')

    # Visit every street out of sequence. A saved basket centres Ami
    # even after an off-centre nap. Other streets use their own entrance.
    start()
    saved = bytearray(8)
    for n, room in enumerate((7, 0, 5, 1, 6, 3, 2, 4)):
        base = room*SECTION
        place(base+BASKET-11)
        tick(DOWN, 32)
        saved[room] = BASKETS[room]
        assert get('napTicks') == 32*BASKETS[room]
        assert flags() == saved and word('worldX') == base+BASKET-11
        ram[s['hp']] = 1
        tick(RIGHT, 32)
        assert word('worldX') == base+308 and get('surface') == 3
        assert get('state') == RETRY and not get('napTicks')
        tick(FIRE1)
        spawn = base+BASKET*BASKETS[room]
        check_spawn(room, spawn, 8-n)
        assert flags() == saved
        tick(count=100)
        assert get('hp') == 3 and not get('hurt') and word('worldX') == spawn
    assert flags() == BASKETS
    place(base+320)
    tick(count=181)
    assert get('state') == LOST
    tick(FIRE1)
    check_spawn(0, 0, 9)
    assert not any(flags())

    # A previous save must not affect an unvisited street with a basket.
    place(BASKET)
    tick(DOWN, 32)
    place(2*SECTION+320)
    tick(count=181)
    assert get('state') == RETRY
    tick(FIRE1)
    check_spawn(2, 2*SECTION, 8)
    assert flags() == bytes([1])+bytes(7)
    place(4046)
    tick(RIGHT)
    assert get('state') == HOME
    tick(FIRE1)
    check_spawn(0, 0, 9)
    assert not any(flags())
    print('Four checkpoints, street fallback and both full resets OK')

    def run_step(x, room, local):
        jump = local == 300 or (room in (2, 5) and local == 408)
        tick(RIGHT | (FIRE1 if x % 18 == 0 else 0) | (FIRE2 if jump else 0))

    # Reach every basket on a single life. Stay on the pavement and
    # jump the puddles and obstacles with all encounters enabled.
    start()
    for x in range(0, 4048, 2):
        room, local = divmod(x, SECTION)
        assert word('worldX') == x and get('room') == room
        if local == 0:
            assert flags() == BASKETS[:room] + bytes(8-room)
        if local == BASKET:
            tick(count=12)  # Let the previous swat finish.
            tick(DOWN, 32)
            assert get('napTicks') == 32*BASKETS[room]
            assert flags() == BASKETS[:room+1] + bytes(7-room)
        run_step(x, room, local)
    assert get('state') == HOME and get('hp') == 3 and get('lives') == 9
    assert flags() == BASKETS
    tick()
    tick(FIRE1)
    check_spawn(0, 0, 9)
    assert not any(flags())
    print('Home via eight streets and four baskets on one life, full hearts and new-game reset OK')

    # A full joystick route through every retry. Keep each biscuit,
    # try every midpoint and finish on the ninth life.
    start()
    for room, active in enumerate(BASKETS):
        base = room*SECTION
        assert word('worldX') == base
        for x in range(0, BASKET, 2):
            tick(RIGHT | (FIRE2 if x == 48 else 0))
        assert word('worldX') == base+BASKET and get('treats') == room+1
        tick(DOWN, 40)
        assert get('napTicks') == active*40
        tick(RIGHT, 32)
        tick(count=181)
        assert get('state') == RETRY
        tick(FIRE1)
        spawn = base+BASKET*active
        check_spawn(room, spawn, 8-room)
        assert flags() == BASKETS[:room+1] + bytes(7-room)
        assert get('treats') == room+1 and get('got', 8+room)
        for x in range(spawn, min(base+SECTION, 4048), 2):
            run_step(x, room, x-base)
    assert get('state') == HOME and get('lives') == 1
    assert (get('treats'), get('score'), get('yarn')) == (8, 0, 0)
    print('Home with eight biscuits after eight retries and four saves OK')

    # One uninterrupted PAL run. Only joystick input from here onwards.
    # Jump to the biscuit, drop to the basket and wait in the puddle.
    start()
    for f in range(1, 161):
        frame(RIGHT | (FIRE2 if f == 31 else 0))
    assert word('worldX') == BASKET and get('treats') == get('got', 8) == 1
    for f in range(1, 41):
        frame(DOWN)
        assert get('napTicks') == (4*f+4)//5
        assert get('rested') == int(f >= 39)
    for _ in range(40):
        frame(RIGHT)
    assert word('worldX') == 320 and not get('napTicks')
    for _ in range(240):
        frame()
        if get('state') == RETRY:
            break
    assert get('state') == RETRY and get('lives') == 8
    frame(FIRE1)
    check_spawn(0, BASKET, 8)
    assert get('rested') == get('treats') == get('got', 8) == 1
    assert bytes(ram[terrain]) == files['L1COL']
    print('PAL route through biscuit, nap, life loss and checkpoint with pickup retained OK')


if __name__ == '__main__':
    verify()
