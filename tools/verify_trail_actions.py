"""Exercise the three new sets of outdoor interactions on the assembled PRG.

Run from build/. Inspect the actual 16-bit screen words and DMA destinations
as well as the material returned to Ami's feet.
"""
from verify_route import Street, UP, DOWN, JUMP, PAW, RIGHT


def start(a, n, x, y, keep=-1):
    a.reset()
    a.cpu.a = n
    a.call('startWorld')
    a.place(x, y)
    for i in range(24):
        if i != keep:
            a.ram[a.s['ratHi']+i] = 255
    a.set('hurt', 0)


def material(a, x, y):
    a.put('probeX', x)
    a.put('probeY', y)
    return a.call('material')


def project(a, left, top, routine):
    a.put('paddedX', (left-24) & 65535)
    a.put('viewX', left)
    a.put('coarseY', top)
    a.ram[0x8500:0x9ac0] = [0]*0x15c0
    a.call(routine)

    def cell(x, y):
        p = 0x8500 + 192*((y-top)//8) + 2*(45+(x-left)//8)
        return a.cpu.WordAt(p) - 0x55a00//64
    return cell


def props(a, n):
    for x, jump in ((132,UP),(136,JUMP),(162,UP),(163,JUMP)):
        start(a, n, x, 696)
        a.tick(jump)
        assert a.word('feet') == 680 and a.get('lidTicks') == 10
        cell = project(a, 0, 568, 'drawTrail')
        assert [cell(x, 696) for x in range(144,176,8)] == list(range(140,144))
        a.tick(repeat=12)
        assert not a.get('lidTicks') and a.word('feet') <= 576
    for centre in (143,176):
        start(a, n, centre-12, 696)
        a.tick(JUMP)
        assert not a.get('lidTicks') and a.word('feet') == 685
    start(a, n, 616, 672)
    raw = a.files['EXTRAS']
    off = 0x9000+(n-1)*4096
    assert bytes(a.ram[0x57500:0x58000]) == raw[off:off+2816]
    frames = set()
    for _ in range(40):
        a.tick()
        state = a.get('cartonFrame')
        frames.add(state)
        assert material(a,630,672) == int(state < 2)
        cell = project(a,448,568,'drawTrail')
        first = 108+8*state
        assert [cell(616+8*x,672+8*y) for y in range(2) for x in range(4)] == list(range(first,first+8))
    assert frames == set(range(4)) and a.word('feet') > 672 and a.get('grounded')

    y = {1:584, 2:472, 4:528}[n]
    start(a, n, 1256, y+56)
    for half, dx in enumerate((0,2048)):
        a.place(1256+dx,y+56)
        a.tick()
        assert a.get('grounded') and not a.get('escapeStep',half)
        cell = project(a, 1120+dx, y-112, 'drawStreetActions')
        assert cell(1280+dx,y+48) == 151 and cell(1288+dx,y) == 149
        for t in range(1,11):
            a.tick(PAW if t == 1 else 0)
            assert a.get('escapeStep',half) == t
            assert a.get('escapeStep',1-half) == 10*half
            assert all(material(a,x+dx,y) == (t == 10) for x in range(1288,1368))
            assert not material(a,1328+dx,y-8)
        cell = project(a,1120+dx,y-112,'drawStreetActions')
        assert [cell(x+dx,y) for x in range(1288,1368,8)] == [149]+[144]*9
        a.tick(RIGHT | JUMP)
        a.tick(RIGHT,22)
        assert a.get('grounded') and a.word('feet') == y and 1288 <= a.word('worldX')-dx < 1368
    print(f'{n}: launch, recoil, broken top and both bridges opened independently OK')


def birds(a, n):
    extras = a.files['EXTRAS']
    bank = (1,2,4).index(n)*0x3000
    perches = 0
    for i in range(16,24):
        start(a,n,0,744,i)
        if a.get('ratHi', i) == 255:
            # Empty sections protect the queue on both banks.
            assert a.get('rats',i) == 255
            continue
        perches += 1
        x = a.get('rats',i) + 256*a.get('ratHi',i)
        y = a.get('ratY',i) + 256*a.get('ratYHi',i)
        assert x//512 == i-16 and a.get('foeKind',i) == 2 and material(a,x+12,y)
        for k,pose in enumerate((*range(16,31),*range(39,47))):
            a.cpu.a = pose
            a.call('fetchPose')
            offset = bank+k*512
            assert bytes(a.ram[0xbc00:0xbd80]) == extras[offset:offset+384]
        # Trigger on the surface below. Check the warning, mirrored flight
        # and a full return independently of hazards on the underlying path.
        for side in (-1,1):
            start(a,n,x+side*30,y+48,i)
            a.set('ducked', 1)
            for t in range(1,85):
                a.call('enemies')
                assert a.get('foePhase',i) == t
                if t <= 12 or t == 84:
                    assert (a.get('rats',i),a.get('ratY',i)) == (x%256,y%256)
                assert a.get('hp') == 9
            start(a,n,x+side*30,y+48,i)
            for _ in range(32):
                a.call('enemies')
            assert a.get('hp') == 8
        start(a,n,x-14,y,i)
        a.set('attack', 10)
        a.call('enemies')
        assert a.get('foePhase',i) >= 120 and a.word('points') == 50, (n,i,x,y,a.get('foePhase',i),a.word('points'))
    assert perches == {1:5,2:6,4:4}[n]
    print(f'{n}: {perches} perches, warning, dive, dodge, contact, swat and 23 bird poses OK')


if __name__ == '__main__':
    game = Street(1,campaign=True)
    for world in (1,2,4):
        props(game,world)
        birds(game,world)
