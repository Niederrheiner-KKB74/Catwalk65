"""Run in build/. Exercise Toffi's street encounters on the assembled disk.

Check the actual composited FCM pixels and Ami's RRB slot. Physical
joystick taps use the CIA and POT X paths on every PAL phase.
"""
from pathlib import Path

from verify_cw6 import MPU
from verify_route import LEFT, RIGHT, UP, DOWN, PAW, JUMP
from verify_wash import GROUND, WALL_BUFFER, game_with_graphics

GUIDE_WORDS = (*range(0x1692, 0x16a0), *range(0x7d9, 0x7df))


def verify():
    game = game_with_graphics()
    ram, s = game.ram, game.s
    cpu = game.cpu = MPU(memory=ram)
    get, word, call = game.get, game.word, game.call
    wall = game.files['AMIWALL']
    guide = game.files['AMISNEAK'][44*1024+64:44*1024+64+21*884] + wall[61*1024+64:]

    def sync():
        for _ in range(500000):
            cpu.step()
            if cpu.pc == s['loop']:
                return
        raise AssertionError(('No return to PAL loop', hex(cpu.pc)))

    def frame(key=0):
        ram[0xdc00] = 255-(key & 31)
        ram[0xd419] = 0 if key & JUMP else 255
        ram[0xd012] = 248
        cpu.pc = s['loop']
        cpu.step()
        ram[0xd012] = 249
        sync()

    def start(world=3, x=0):
        game.reset()
        cpu.a = world
        call('startWorld')
        game.place(x, GROUND)
        game.put('camera', max(0, x-144))
        assert not get('helloTicks') and not get('ventTicks')

    def idle(count):
        for _ in range(count):
            game.set('keys', 0)
            call('palFrame')

    def ami():
        # A cached stream can remain after a return to a resident pose.
        # Read the first RRB glyph at the current interpolated height.
        row = (word('viewFeet')-word('coarseY')-24)//8
        address = 0x8500+row*192+90*2
        glyph = ram.word(address)
        if glyph != (WALL_BUFFER >> 6)+1:
            assert 0x481 <= glyph < 0x7d9, hex(glyph)
            return 0
        pose = get('wallCache')
        if pose == 188:
            assert bytes(ram[WALL_BUFFER:WALL_BUFFER+1088]) == wall[60*1024:61*1024+64]
        return pose

    def toffi():
        assert get('guideShown')
        pose = get('guidePose')
        x, y = word('guideX'), word('guideFeet')
        image = guide[pose*884:(pose+1)*884]
        assert len(image) == 884 and bytes(ram[0x7900:0x7c74]) == image
        for i, pixel in enumerate(image):
            if pixel:
                u, v = x%8+i%34, (y-26)%8+i//34
                glyph = GUIDE_WORDS[(v//8)*5+u//8]
                assert ram[64*glyph+(v%8)*8+u%8] == pixel, (pose, x, y, i)
        return pose, x, y

    # Start on the title so POT X is calibrated before the direct launch.
    cpu.pc = s['game_start']
    sync()
    frame()
    list.__setitem__(ram, 0xd610, ord('3'))
    frame()
    assert get('worldId') == 3 and not get('phase') and not get('helloTicks')
    contact = []
    for f in range(1, 201):
        frame()
        tick = f-f//5
        assert get('helloTicks') == min(tick, 80) and get('washTicks') == tick
        assert (word('worldX'), word('feet'), word('points'), get('hp')) == (0, GROUND, 0, 9)
        assert (390-word('timeLeft'))*40 + get('subSecond') == tick
        pose, x, y = toffi()
        if tick < 20 or tick >= 80:
            assert (x, y) == (64, 696)
        if pose in (21, 22):
            assert (x, y) == (26, GROUND)
            if not contact or pose != contact[-1]:
                contact.append(pose)
        # Interpolation can hold the preceding tick for one frame.
        shown = tick-(f%5 >= 3)
        assert ami() == (188 if 39 <= shown <= 51 else 176 if shown == 160 else 0), (f, tick)
    assert contact == [21, 22, 21, 22, 21], contact
    for _ in range(320):
        idle(1)
        assert get('helloTicks') == 80 and call('choosePose') != 188
    print('Street greeting, contact pixels, return to table and ordinary grooming OK')

    # Enter the greeting naturally on each branch. Only the fifth display
    # frame defers simulation. The old pose must vanish on the sampled frame.
    for phase in range(5):
        for key in (LEFT, RIGHT, UP, DOWN, PAW, JUMP):
            start()
            idle(54+phase)
            frame()
            assert get('phase') == phase and ami() == 188
            frame(key)
            assert ami() != 188 and not get('washTicks'), (phase, key)
            assert get('guideShown') and get('guidePose') == 11, (phase, key)
            if phase == 4:
                assert get('edge') & key
                frame()
            if key == RIGHT:
                assert word('worldX') == 2
            elif key == LEFT:
                assert word('worldX') == 0 and get('face')
            elif key in (UP, JUMP):
                assert not get('grounded') and word('feet') == GROUND-11
            elif key == DOWN:
                assert get('ducked')
            else:
                assert get('attack') == 11
            for _ in range(52):
                idle(1)
                assert call('choosePose') != 188
            assert get('helloTicks') == 80
    print('30 single-frame joystick taps interrupt contact on all five PAL phases OK')

    # Running off during contact must latch the shop trigger until Toffi
    # is back on his table, then continue with the normal demonstration.
    start()
    idle(54)
    for _ in range(46):
        game.set('keys', RIGHT)
        call('palFrame')
    assert get('helloTicks') == 80 and get('guideTime') == 1
    idle(76)
    frame()
    assert get('guideTime') == 60 and toffi()[1:] == (120, 640)
    print('Running through the greeting preserves the first shop demonstration OK')

    for world in (1, 2, 4):
        start(world)
        idle(54)
        frame()
        assert not get('guideShown') and ami() == 0
    start()
    frame(RIGHT)
    idle(54)
    frame()
    assert ami() == 0 and get('helloTicks') == 80
    call('spawn')
    assert not get('helloTicks') and not get('ventTicks')
    print('Other worlds, early movement and reset OK')

    # Drive the actual sample mixer after each step. A retrigger would
    # appear as a fresh request while Toffi is holding the wall.
    meow = (Path(__file__).resolve().parents[1]/'assets/audio/meow.s8').read_bytes()
    for site in range(2):
        x = 696+2048*site
        start(x=x-2)
        game.set('sampleRequest', 0)
        call('stepGuide')
        assert not get('alleyTime', site) and not get('sampleRequest')
        game.place(x, GROUND)
        for t in range(60):
            call('stepGuide')
            assert get('sampleRequest') == int(t == 0), (site, t)
            call('playCalls')
            assert not get('sampleRequest')
            if t == 0:
                assert ram[0xd720] == 0x82 and ram.word(0xd72a) == 0xc000
                assert ram.word(0xd727) == 0xc000+len(meow)+4
                assert ram.audio.ram[:len(meow)+4] == meow+bytes(4)
        assert get('alleyTime', site) == 44
        start(x=x)
        game.set('sampleRequest', 2)  # Pending hiss has priority.
        call('stepGuide')
        assert get('sampleRequest') == 2 and get('alleyTime', site) == 1
        game.set('sampleRequest', 0)
        call('stepGuide')
        assert not get('sampleRequest')
    print('One PCM meow per alley, wall hold and queued hiss priority OK')

    start(x=900)
    poses = set()
    for _ in range(40):
        frame()
        pose, x, y = toffi()
        assert (x, y) == (1022, GROUND)
        poses.add(pose)
    assert {5, 23} <= poses
    game.place(1006, GROUND)
    game.put('camera', 862)
    for _ in range(42):
        frame()
        pose, x, y = toffi()
    assert (x, y, get('ventTicks')) == (1100, 696, 32)
    game.place(1040, GROUND)
    game.put('camera', 896)
    frame(DOWN)
    assert get('inCellar') and not get('guideShown')
    frame()
    frame(DOWN)
    assert not get('inCellar') and word('worldX') == 1040
    assert toffi()[1:] == (1100, 696)
    print('Vent hint, cafe jump and cellar round trip OK')


if __name__ == '__main__':
    verify()
