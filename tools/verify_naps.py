"""Exercise Stage 3g sleep and street checkpoints from the D81. Run in build/."""
from py65.devices.mpu6502 import MPU

from verify_loader import assets, symbols


UP, DOWN, LEFT, RIGHT, FIRE1, FIRE2 = 1, 2, 4, 8, 16, 32
PLAY, HOME, LOST, RETRY = 1, 2, 3, 4
SECTION, GROUND, BASKET = 512, 744, 256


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

    # Activate all eight streets in a non-sequential order. Each life
    # returns to the centre of its own basket, even after an off-centre nap.
    start()
    saved = bytearray(8)
    for n, room in enumerate((7, 0, 5, 1, 6, 3, 2, 4)):
        base = room*SECTION
        place(base+BASKET-11)
        tick(DOWN, 32)
        saved[room] = 1
        assert flags() == saved and word('worldX') == base+BASKET-11
        ram[s['hp']] = 1
        tick(RIGHT, 32)
        assert word('worldX') == base+308 and get('surface') == 3
        assert get('state') == RETRY and not get('napTicks')
        tick(FIRE1)
        check_spawn(room, base+BASKET, 8-n)
        assert flags() == saved
        tick(count=100)
        assert get('hp') == 3 and not get('hurt') and word('worldX') == base+BASKET
    place(base+320)
    tick(count=181)
    assert get('state') == LOST
    tick(FIRE1)
    check_spawn(0, 0, 9)
    assert not any(flags())

    # A previous street's basket must not affect an unvisited street.
    place(BASKET)
    tick(DOWN, 32)
    place(SECTION+320)
    tick(count=181)
    assert get('state') == RETRY
    tick(FIRE1)
    check_spawn(1, SECTION, 8)
    assert flags() == bytes([1])+bytes(7)
    place(4046)
    tick(RIGHT)
    assert get('state') == HOME
    tick(FIRE1)
    check_spawn(0, 0, 9)
    assert not any(flags())
    print('Eight independent safe checkpoints, street fallback and both full resets OK')

    # Reach every basket on a single life. Stay on the pavement and
    # jump the puddles and obstacles with all encounters enabled.
    start()
    for x in range(0, 4048, 2):
        room, local = divmod(x, SECTION)
        assert word('worldX') == x and get('room') == room
        if local == 0:
            assert flags() == bytes([1])*room + bytes(8-room)
        if local == BASKET:
            tick(count=12)  # Let the previous swat finish.
            tick(DOWN, 32)
            assert get('rested', room) and get('napTicks') == 32
        jump = local == 300 or (room in (2, 5) and local == 408)
        tick(RIGHT | (FIRE1 if x % 18 == 0 else 0) | (FIRE2 if jump else 0))
    assert get('state') == HOME and get('hp') == 3 and get('lives') == 9
    assert flags() == bytes([1])*8
    tick()
    tick(FIRE1)
    check_spawn(0, 0, 9)
    assert not any(flags())
    print('Home via all eight baskets on one life, full hearts and new-game reset OK')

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
