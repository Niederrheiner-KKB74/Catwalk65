"""Stage 4d9. Run from build. Drive the continuous street from disk at PAL pace."""
from statistics import median

from py65.devices.mpu6502 import MPU
from verify_loader import assets, install_level, symbols
from verify_pace import view

UP, DOWN, LEFT, RIGHT, PAW, JUMP = 1, 2, 4, 8, 16, 32
HALF, SECOND = 1079, 1113  # Two kicks before the basket, four after it.


def route_keys(t, level=1):
    """Continuous simulation ticks, including both different roof heights."""
    if t >= HALF:
        t -= HALF
    elif t >= 434:
        t += 34  # Skip the two extra kicks on the introductory climb.
    if 504 <= t < 510:
        return DOWN | PAW*(t >= 506)
    if t >= 510:
        t -= 6
    jumps = (22, 68, 106, 253, 278, 313, 390, 400, 417, 434, 451, 614, 661, 710, 748)
    jumps += (998,) if level == 1 else (873, 920, 975)
    return RIGHT | PAW*(t % 10 < 4) | UP*any(0 <= t-j < 4 for j in jumps)


class Street:
    def __init__(self, level):
        self.cpu = MPU()
        self.ram, self.s = self.cpu.memory, symbols()
        files = assets(level)
        code, self.terrain = files['CATWALK'][2:], files['L1COL']
        self.ram[0x2001:0x2001+len(code)] = code
        self.ram[0x6700:0x6700+len(self.terrain)] = self.terrain
        install_level(self.ram, files, self.s, level)
        self.reset()

    def get(self, name, i=0):
        return self.ram[self.s[name]+i]

    def word(self, name):
        return self.cpu.WordAt(self.s[name])

    def set(self, name, value):
        self.ram[self.s[name]] = value

    def put(self, name, value):
        self.ram[self.s[name]:self.s[name]+2] = value.to_bytes(2, 'little')

    def call(self, name):
        cpu = self.cpu
        cpu.pc = self.s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == 0xfff:
                return cpu.a
        raise AssertionError((name, hex(cpu.pc)))

    def reset(self):
        self.call('reset')
        for label in ('timer', 'keys', 'last', 'edge'):
            self.set(label, 0)

    def place(self, x, y):
        self.put('worldX', x)
        self.put('prevX', x)
        self.put('feet', y)
        self.set('room', x//512)
        self.put('cameraY', min(y-108, 568))

    def tick(self, key=0, repeat=1):
        for _ in range(repeat):
            self.set('keys', key)
            self.call('sampleInput')
            self.call('tick')

    def journey(self, level):
        get, word = self.get, self.word
        centres = []
        drops, kicks, t = [], 0, 0
        # Compare the landing with the last displayed view BEFORE the
        # feet leave the platform. Include the whole 8px landing strip.
        last_left, last_top = 0, 568
        for f in range(6000):
            before = get('grounded')
            old_y = word('feet')
            self.set('keys', route_keys(t % (HALF+SECOND), 1+t//(HALF+SECOND)))
            self.call('palFrame')
            self.call('projectFrame')
            left, top, feet, _ = view(get, word)
            assert 32 <= feet-top <= 189, (level, t, feet, top)
            # Compare exactly the same elevated frames across camera
            # revisions, using displayed coordinates rather than CPU ticks.
            if feet <= 672:
                centres.append(feet-top-12)
            if get('phase'):
                t += 1
                if before and not get('grounded'):
                    takeoff = last_top, old_y, last_left
                if not before and get('grounded') and word('feet') > takeoff[1]:
                    height = word('feet')-takeoff[0]
                    assert 8 <= height <= 192, (level, t, word('worldX'), height)
                    x = word('worldX')-takeoff[2]
                    assert 0 <= x and x+24 <= 320, (level, t, x)
                    drops.append(height)
                kicks += get('kickTicks') == 13
                if t == HALF+SECOND:
                    assert word('worldX') == 4096 and get('state') == 1
                    assert get('room') == 8 and word('timeLeft') == 336
                if t == HALF:
                    assert word('worldX') == 2048 and word('feet') == 744
            last_left, last_top = left, top
            if get('state') != 1:
                break
        assert get('state') == 2, (t, word('worldX'), word('feet'))
        assert word('worldX') == 8144 and get('lives') == 3 and kicks == 12
        assert all(get('escapeStep',i)==10 for i in range(4)) and len(drops) >= 48
        assert bytes(self.ram[0x6700:0x6700+len(self.terrain)]) == self.terrain
        assert get('hp') == 9
        high = sum(y < 72 for y in centres)
        print(f'PAL centre median Y={median(centres)}, upper third {high}/{len(centres)}')
        assert 100 <= median(centres) <= 108 and high*10 < len(centres)
        # This route takes all four awnings above the rack crows.
        # Only the two dogs on the pavement award 50-point stuns.
        assert word('timeLeft') == 281 and word('points') == 3160
        assert sum(bool(get('spent', i)) for i in range(16)) == 14
        print(f'LEVEL{level}: door in {t} ticks, {get("hp")} hearts, {kicks} kicks, '
              f'{len(drops)} visible descents, lowest landing Y={max(drops)}')

    def alley_waits(self):
        # Approach on foot, stop for two seconds before the first jump,
        # then finish the normal route. Do not fast-forward the guide.
        for site in range(4):
            tall = site % 2
            base = site * 2048
            self.reset()
            self.place(base+664, 640)
            self.put('camera', base+532)
            for t in range(332, 466+34*tall):
                if t == 390:
                    self.tick(0, 80)
                    assert self.get('alleyTime', site) == 44
                    assert self.word('feet') == 640
                self.tick(route_keys(t+HALF*tall, 1+site//2))
            assert self.get('alleyTime', site) == (128 if tall else 96)
            assert self.get('grounded') and self.word('feet') == (336 if tall else 472)
        print('Toffi waits on the wall and leads Ami to all four roofs OK')

    def actions(self, level):
        get, word, tick = self.get, self.word, self.tick
        for half in range(2):
            origin = 2048*half
            for n, stop in enumerate((264, 200, 320, 264)[:2+level]):
                self.reset()
                self.place(origin+512*n+stop-10, 744)
                tick(RIGHT | DOWN, 10)
                assert word('worldX') == origin+512*n+stop
                tick(RIGHT | JUMP)
                tick(RIGHT, 24)
                if n == 1:  # Step onto the works barrier, below the alley deck.
                    assert word('worldX') <= origin+760 and word('feet') == 696
                else:
                    assert word('worldX') == origin+512*n+stop
            self.reset()
            self.place(origin+228, 640)
            tick(0, 36)
            assert get('hp') == 9 and get('potPhase') == 36
            tick(0, 15)
            assert get('hp') == 8 and get('potPhase') == 48
            tick(0, 100)
            assert get('hp') == 8
            tick(LEFT, 50)
            assert get('spent', half) and not get('spent', 1-half)
            self.call('spawn')
            self.place(origin+228, 640)
            tick(0, 68)
            assert get('potPhase') == 0 and get('hp') == 9 and get('spent', half)
            self.reset()
            self.place(origin+228, 640)
            self.set('hurt', 64)
            tick(0, 55)
            assert get('hp') == 9 and get('spent', half)
            # Walk out of the trigger page and return without dying.
            self.place(origin+412, 640)
            tick()
            self.place(origin+228, 640)
            tick(0, 72)
            assert not get('potPhase') and get('hp') == 9
            self.reset()
            assert not word('spent')
            self.place(origin+228, 640)
            tick(0, 37)
            assert get('spent', half) and get('potPhase') == 37
            self.call('spawn')
            assert get('spent', half) and not get('potPhase')
            self.place(origin+108, 448)
            tick(RIGHT | PAW)
            assert get('rewardPhase') and get('covered', half)
            self.call('spawn')
            assert not get('covered', half) and get('covered', 1-half)
            assert not get('got', 20+2*half) and not get('rewardPhase')
            for direction in (LEFT, RIGHT):
                self.reset()
                x = origin+(156 if direction == LEFT else 108)
                self.place(x, 448)
                self.set('hp', 7)
                self.set('face', 5 if direction == RIGHT else 0)
                tick(PAW)
                assert get('covered', half) and not get('treats')
                tick(0, 12)
                tick(PAW | direction)
                assert get('covered', half) and get('rewardPhase') == 1
                tick(0, 9)
                assert get('covered', half) and not get('treats')
                tick()
                assert not get('covered', half) and get('rewardPhase') == 11
                tick(0, 55)
                assert not get('rewardPhase') and not get('treats')
                self.call('spawn')
                assert not get('covered', half)
                self.place(origin+132, 496)
                self.set('hp', 7)
                tick()
                assert get('treats') == 1 and get('hp') == 8 and word('points') == 310
                assert not get('rewardPhase') and get('got', 20+2*half)
                self.call('spawn')
                assert not get('covered', half) and get('got', 20+2*half)
            self.reset()
            self.place(origin+1256, 640)
            self.put('probeX', origin+1300)
            self.put('probeY', 584)
            assert self.call('material') == 0
            tick(PAW)
            tick(0, 9)
            assert get('escapeStep', half) == 10 and not get('escapeStep', 1-half)
            self.call('spawn')
            for x in range(1287, 1369):
                self.put('probeX', origin+x)
                self.put('probeY', 584)
                assert self.call('material') == (2 if x == 1368 else int(x >= 1288))
            self.reset()
            assert not word('escapeStep') and get('covered', half)
        # One uninterrupted survey from a roof. The clock keeps running.
        self.place(2852, 336)
        tick(DOWN, 100)
        assert word('cameraY') == 568 and get('looking') and word('timeLeft') < 390
        tick(RIGHT, 8)
        assert word('worldX') == 2852 and get('looking')
        tick(0, 24)
        assert word('worldX') == 2852 and word('feet') == 336 and not get('looking')
        assert word('feet')-word('cameraY') == 80
        print('Street gates, warning, hit protection, facing, both first-window biscuits, retries, escape and survey OK')


if __name__ == '__main__':
    game = Street(1)
    game.journey(1)
    game.alley_waits()
    game.actions(1)
