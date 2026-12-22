"""Street district boundary, shared basket and independent flocks in world 3."""
from verify_route import Street, LEFT, RIGHT, DOWN, PAW


def verify():
    g = Street(1, campaign=True)
    get, word = g.get, g.word
    g.place(4000,744)
    g.put('camera',3872)
    g.put('points',1230)
    g.set('hp',6)
    g.put('timeLeft',215)
    for index in (0,10,20,25,30,38):
        g.ram[g.s['got']+index] = 1
    for side in (0,1):
        g.ram[g.s['covered']+12*side] = 0
        g.ram[g.s['spent']+8*side] = 2
        g.ram[g.s['escapeStep']+2*side] = 10

    def retained():
        # The disk member remains LEVEL1 even though this is story world 3.
        assert get('worldId') == 3 and get('currentLevel') == 1
        assert word('points') == 1230
        assert all(get('got',i) for i in (0,10,20,25,30,38))
        for side in (0,1):
            assert not get('covered',12*side) and get('spent',8*side) == 2
            assert get('escapeStep',2*side) == 10

    for direction, target in ((RIGHT,4140),(LEFT,4000),(RIGHT,4108)):
        for _ in range(70):
            old = word('camera')
            g.tick(direction)
            assert get('state') == 1 and get('hp') == 6 and get('lives') == 3
            assert abs(word('camera')-old) <= 4 and get('room') == word('worldX')//512
            retained()
            if word('worldX') == target:
                break
        assert word('worldX') == target
    assert word('timeLeft') == 211
    # The map boundary is no longer the basket. Stop here first,
    # then check the new midpoint between the two western houses.
    g.tick(DOWN,32)
    assert not get('rested')
    g.place(3084,744)
    g.put('camera',2956)
    g.tick(DOWN,31)
    assert not get('rested')
    g.tick(DOWN)
    assert get('rested')
    g.call('loseLife')
    g.tick(PAW)
    assert get('lives') == 2 and word('worldX') == 3084 and get('room') == 6
    retained()
    g.call('returnTitle')
    assert get('state') == 0 and not word('points') and not get('rested')
    assert not any(get('got',i) for i in range(46))
    assert get('homeMode') == 1 and word('worldX') == 68
    g.set('selectWorld', 3)
    g.tick()
    assert get('state') == 1 and get('worldId') == 3 and not get('homeMode')
    assert not word('worldX') and get('lives') == 3 and get('hp') == 9
    print('Crossing both ways, HUD continuity, basket, retry and fresh title OK')

    for quarter in range(3):
        for flock,(x,y) in enumerate(((480,744),(1056,584),(1352,464),(1544,584))):
            g.reset()
            index = 4*quarter+flock
            g.place(2048*quarter+x,y)
            for t in range(1,151):
                g.call('startleBirds')
                assert get('birdTime',index) == min(t,144)
            assert sum(get('birdTime',j) for j in range(16)) == 144
    print('Twelve flocks, fifteen pigeons, independent triggers and timer saturation OK')


if __name__ == '__main__':
    verify()
