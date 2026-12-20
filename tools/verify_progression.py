"""Stage 4b. Exercise both doors and the real WZ loader on one RAM image."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import d81
from verify_loader import assets, boot, symbols

PLAY, HOME, LOST, RETRY, NEXT = range(1, 6)
RIGHT, FIRE, JUMP = 8, 16, 32


def verify():
    disk = Path('CATWALK65.D81').read_bytes()
    base = Path(__file__).resolve().parents[1]/'releases/stage4a1/CATWALK65.D81'
    approved = base.read_bytes()
    for name in ('CORE', 'LEVEL1', 'LEVEL2'):
        assert d81.read_file(disk, name) == d81.read_file(approved, name), name
    s = symbols()
    first, second = assets(1), assets(2)
    ram = boot(first, s)
    cpu = MPU(memory=ram)

    def get(label):
        return ram[s[label]]

    def word(label):
        return cpu.WordAt(s[label])

    def set_word(label, value):
        ram[s[label]:s[label]+2] = value.to_bytes(2, 'little')

    def until(pc):
        for _ in range(15000):
            cpu.step()
            if cpu.pc == pc:
                return
        raise AssertionError(hex(cpu.pc))

    def call(name):
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        until(0xfff)

    def frame(keys=0):
        ram[s['keys']] = keys
        call('palFrame')

    def place(x):
        ram[s['room']] = x//512
        set_word('worldX', x)
        set_word('prevX', x)
        set_word('feet', 744)

    def reach_door():
        place(4046)
        ram[s['last']] = ram[s['phase']] = 0
        frame(RIGHT)
        assert word('worldX') == 4048

    def player():
        return get('lives'), get('hp'), word('points')

    def clock():
        return word('timeLeft'), get('subSecond')

    # Seed a non-default run and approach the first door on the ground.
    call('reset')
    ram[s['potIdle']] = JUMP
    ram[s['hp']], ram[s['lives']] = 4, 2
    set_word('points', 4150)
    set_word('timeLeft', 17)
    ram[s['subSecond']] = 11
    ram[s['score']], ram[s['treats']], ram[s['yarn']] = 10, 5, 8
    ram[s['got']:s['got']+23] = [1]*23
    ram[s['rested']] = 1
    reach_door()
    assert get('state') == NEXT and clock() == (17, 12)
    stopped = ram[s['rats']:s['foeFrame']+16]
    for elapsed in range(125):
        assert get('nextDelay') == 125-elapsed and get('requestedLevel') == 1
        frame(RIGHT | (FIRE if elapsed % 2 else JUMP))
        assert get('state') == NEXT and not get('edge')
        assert clock() == (17, 12) and player() == (2, 4, 4150)
        assert ram[s['rats']:s['foeFrame']+16] == stopped
    assert get('requestedLevel') == 2 and get('currentLevel') == 1
    assert not get('nextDelay')
    print('125 frozen PAL frames and exactly one Level 2 request OK')

    # Boot the actual LEVEL2 on top of Level 1, including its chip copies.
    # A missing second file must not commit an active level.
    error = boot(second, s, warm=ram, level=2, fault='missing_LEVEL2')
    assert 'DISK ERROR: LEVEL2' in error and get('currentLevel') == 1
    assert player() == (2, 4, 4150)
    boot(second, s, warm=ram, level=2)
    call('beginRound')
    assert get('state') == PLAY and get('currentLevel') == 2
    assert player() == (2, 4, 4150) and clock() == (300, 0)
    assert not any(ram[s['got']:s['rested']+1])
    assert not any(get(n) for n in ('room', 'score', 'treats', 'yarn', 'hurt', 'attack', 'phase'))
    assert word('worldX') == word('camera') == 0 and word('feet') == 744
    assert get('rats') == 132 and get('potIdle') == JUMP
    print('Missing LEVEL2, real warm load, saved hearts/lives/points and fresh level state OK')

    def poll(held):
        ram[0xdc00] = 255 ^ (held & 31)
        ram[0xd419] = 0 if held & JUMP else 255
        ram[0xd012] = 248
        cpu.pc = s['loop']
        cpu.step()
        ram[0xd012] = 249
        until(s['palFrame'])
        cpu.stPopWord()  # Discard the JSR frame at this input-only probe.
        return get('keys')

    assert poll(RIGHT | FIRE | JUMP) == 0
    assert poll(RIGHT) == 0 and poll(RIGHT | FIRE) == FIRE
    assert poll(0) == 0 and poll(RIGHT | JUMP) == RIGHT | JUMP
    assert not get('blockedKeys')
    call('awardYarn')
    assert player() == (2, 4, 4350)
    # Force the timer to expire before the next collision.
    set_word('timeLeft', 1)
    ram[s['subSecond']] = 39
    frame()
    assert get('state') == RETRY and player() == (1, 0, 4350)
    frame(FIRE)
    assert get('state') == PLAY and player() == (1, 9, 4350)
    assert word('worldX') == 0 and clock() == (300, 0)
    reach_door()
    for _ in range(150):
        frame()
        assert get('state') == HOME and get('requestedLevel') == 2
    assert player() == (1, 9, 4350)
    frame(FIRE)
    assert get('state') == 0 and player() == (3, 9, 0)
    assert clock() == (300, 0) and get('currentLevel') == 2
    print('Held controls, new score, Level 2 retry, final door and clean replay OK')


if __name__ == '__main__':
    verify()
