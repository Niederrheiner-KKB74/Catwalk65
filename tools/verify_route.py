"""Run from build. Cross world 3 at PAL pace and enter the gardens."""
from statistics import median

from py65.devices.mpu6502 import MPU
from verify_loader import TERRAIN, OBJECTS, assets, install_level, symbols
from verify_pace import view

UP, DOWN, LEFT, RIGHT, PAW, JUMP = 1, 2, 4, 8, 16, 32
HALF, SECOND = 1280, 1314
BASKET_TICK = HALF + 6
STREET_TICKS = HALF + SECOND - 24


def route_keys(t, level=1):
    """Two crossings, a short climb and a taller second alley."""
    tall = t >= HALF
    if tall:
        t -= HALF
    # Wait through one full sweep on each dock to test both reversals.
    if 232 <= t < 364 or 383 <= t < 446:
        return 0
    if 364 <= t < 383 or 446 <= t < 467:
        return RIGHT | UP*(t < 368 or 446 <= t < 450)
    if 467 <= t < 537:
        return DOWN | PAW*(3 <= (t-467) % 22 < 9 and t < 529)
    if t >= 537:
        t -= 201
    if not tall and t >= 434:
        t += 34  # Skip the two extra kicks on the introductory climb.
    if 504 <= t < 510:
        return DOWN | PAW*(t >= 506)
    if t >= 510:
        t -= 6
    jumps = (22, 68, 106, 390, 400, 417, 434, 451, 614, 661, 710, 748, 873, 920, 975)
    return RIGHT | PAW*(t % 10 < 4) | UP*any(0 <= t-j < 4 for j in jumps)


class JourneyRam(list):
    """Emulate just the DMA transfers used by the campaign state machine."""

    def __init__(self, game, files):
        super().__init__(game.ram + [0]*0x50000)
        self.s = game.s
        self.banks = {0x826: files['WOOD'], 0x827: files['COURT'],
                      0x829: files['GROVE'], 0x80b: files['HOME'],
                      0x80c: files['DENS'], 0x80d: files['EXTRAS'], 0x80e: files['TRICKS']}
        self.banks.update({0x80f+i: files['SWING'+c] for i,c in enumerate('ABCD')})
        self.banks.update({0x813+i: files[k] for i,k in enumerate(('POND','REEDS','RAIL','CRADLE','FERRY'))})
        self.banks.update({0x82a: files['TREE'], 0x82b: files['LOFT'],
                           0x82d: files['ROSE'], 0x834: files['LOOT']})
        self.banks.update({0x835+i: files[k] for i,k in enumerate(('MOTES','BREEZE','LIGHTS','POLLEN'))})
        self.banks[0x839] = files['ALBUM']
        self.banks[0x828] = bytearray(65536)

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        if key != 0xd705:
            return
        job = self[0xd701]*256+value
        desc = bytes(self[job:job+17])
        assert desc[:2] == bytes((10, 128)) and desc[3] == 129 and desc[5:7] == bytes(2)
        size = int.from_bytes(desc[7:9], 'little')
        src = int.from_bytes(desc[9:12], 'little') + (desc[2] << 20)
        dst = int.from_bytes(desc[12:15], 'little') + (desc[4] << 20)
        if dst >= 0x8000000:
            assert job in (self.s['streetTerrain'], self.s['streetActors'])
            assert 0x828c000 <= dst < dst+size <= 0x828ca40
            off = dst & 65535
            self.banks[0x828][off:off+size] = bytes(self[src:src+size])
            return
        assert job in [self.s[k] for k in ('trailTerrain', 'trailActors', 'trailColors',
                                           'homeTiles', 'titleJob', 'titleArtA', 'titleArtB', 'modeJob',
                                           'cellarRows', 'motionJob', 'timesJob',
                                           'trailTiles', 'cellarTiles', 'foeJob', 'flightJob',
                                           'tablesJob', 'lifeJob', 'albumJob', 'progressJob', 'goalIOJob',
                                           'bookJob', 'bookIOJob', 'bookArtA', 'bookArtB', 'bookArtC', 'webJob', 'fruitJob', 'warningJob', 'seatJob', 'webEnd', 'lootJob', 'swingList', 'swingArt')]
        off = src & 65535
        data = self.banks[src >> 16][off:off+size]
        assert len(data) == size and dst+size <= len(self)
        self[dst:dst+size] = data


class Street:
    def __init__(self, level, campaign=False):
        self.cpu = MPU()
        self.ram, self.s = self.cpu.memory, symbols()
        self.files = files = assets(level)
        code, self.terrain = files['CATWALK'][2:], files['L1COL']
        self.ram[0x2001:0x2001+len(code)] = code
        self.ram[TERRAIN] = self.terrain
        install_level(self.ram, files, self.s, level)
        if campaign:
            self.cpu.memory = self.ram = JourneyRam(self, files)
            self.call('saveStreet')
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

    def read_results(self):
        """Dismiss the album through the normal PAL input path."""
        assert self.get('chapterFrames') == 255 and self.get('state') == 1
        for key in (0, PAW):
            self.set('keys', key)
            self.call('palFrame')
        assert not self.get('edge') and self.get('chapterFrames') in (0, 100)

    def districts(self):
        # Both rides share a single terrain bank with the basket between them.
        self.cpu.a = 3
        self.call('startWorld')
        original = bytes(self.ram[OBJECTS])
        m = self.terrain
        for x,y in ((4095,744),(2720,488),(2048,744),(2047,744),(672,488),
                    (544,552),(2592,552),(0,744)):
            self.put('probeX',x)
            self.put('probeY',y)
            self.cpu.x = 37
            hit = self.call('material')
            assert self.cpu.x == 37 and self.get('district') == 0
            assert bytes(self.ram[TERRAIN]) == m
            assert bytes(self.ram[OBJECTS]) == original
            row = m[-384 + (y//16)*8 + x//512]
            offset = m[256+row*8+(x//64)%8]
            cell = m[offset+(x//16)%4]
            assert hit == (cell >> ((y//8%2)*4+(x//8%2)*2) & 3)
            assert hit == (1 if y == 488 else 2)
        print('Street collision at both works and the basket, header intact')

    def journey(self, level):
        get, word = self.get, self.word
        centres = []
        rides, bridges = set(), set()
        drops, kicks, t = [], 0, 0
        # Compare the landing with the last displayed view BEFORE the
        # feet leave the platform. Include the whole 8px landing strip.
        last_left, last_top = 0, 568
        for f in range(6000):
            before = get('grounded')
            old_y = word('feet')
            old_x = word('worldX')
            keys = route_keys(t)
            self.set('keys', keys)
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
                if not keys and before and word('worldX') != old_x:
                    assert old_y == 544 and get('grounded')
                    rides.add(old_x//2048)
                if 1304 <= old_x%2048 <= 1352 and before:
                    assert old_y == 584 and get('escapeStep', old_x//2048) == 10
                    bridges.add(old_x//2048)
                if t == HALF:
                    assert word('worldX') == 2048 and word('feet') == 744
            last_left, last_top = left, top
            assert get('state') == 1 and get('worldId') == 3
            # The last step immediately replaces the street and its flags.
            if word('worldX') == 4046 and word('feet') == 744:
                break
        assert t == STREET_TICKS-1 and get('lives') == 3 and kicks == 6, (t, kicks, word('worldX'), word('feet'), get('hp'))
        assert rides == bridges == {0, 1} and len(drops) >= 28
        assert bytes(self.ram[TERRAIN]) == self.terrain
        assert get('hp') == 9
        high = sum(y < 72 for y in centres)
        print(f'PAL centre median Y={median(centres)}, upper third {high}/{len(centres)}')
        assert 100 <= median(centres) <= 108 and high*10 < len(centres)
        assert (word('timeLeft'), get('subSecond')) == (390-t//40, t%40)
        assert word('points') == 1790, (word('points'),get('hp'))
        assert sum(bool(get('spent', i)) for i in range(16)) == 8, [get('spent', i) for i in range(16)]
        self.set('keys', route_keys(t))
        self.call('palFrame')
        self.read_results()
        assert get('state') == 1 and get('worldId') == 4 and get('trailBank') == 9
        assert word('worldX') == 0 and word('feet') == 744 and word('timeLeft') == 390
        assert word('points') == 1790 and get('hp') == 9 and get('lives') == 3
        print(f'World 3: gardens in {t+1} ticks, {get("hp")} hearts, {kicks} kicks, '
              f'{len(drops)} visible descents, lowest landing Y={max(drops)}')

    def alley_waits(self):
        # Approach on foot, stop for two seconds before the first jump,
        # then finish the normal route. Do not fast-forward the guide.
        for site in range(2):
            tall = site % 2
            base = site * 2048
            self.reset()
            self.place(base+672, 640)
            self.put('camera', base+540)
            for t in range(336, 466+34*tall):
                if t == 390:
                    self.tick(0, 80)
                    assert self.get('alleyTime', site) == 44
                    assert self.word('feet') == 640
                self.tick(route_keys(t+201+HALF*tall))
            assert self.get('alleyTime', site) == (128 if tall else 96)
            assert self.get('grounded') and self.word('feet') == (336 if tall else 472)
        print('Toffi waits on the wall and leads Ami to both roofs OK')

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
        assert word('cameraY') == 336-64 and get('looking') and word('timeLeft') < 390
        assert get('ducked') and word('worldX') == 2852
        # Movement resumes on the first input, including during the return pan.
        tick(RIGHT)
        assert word('worldX') == 2854 and not get('looking')
        tick(0, 24)
        assert word('worldX') == 2854 and word('feet') == 336 and not get('looking')
        assert word('feet')-word('cameraY') == 80
        print('Street gates, warning, hit protection, facing, both first-window biscuits, retries, escape and survey OK')


if __name__ == '__main__':
    game = Street(1, campaign=True)
    game.districts()
    game.journey(1)
    game.call('returnTitle')
    game.set('selectWorld', 3)
    game.tick()
    assert game.get('worldId') == 3 and not game.get('homeMode')
    game.alley_waits()
    game.actions(1)
