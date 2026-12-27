"""Test all 25 trail breakables with the assembled campaign. Run from build/."""
import struct
import sys
from pathlib import Path

from verify_route import Street, UP, DOWN, LEFT, RIGHT, PAW
from verify_trail_actions import material, project, start

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
import breakables
import forest
import pickups
from PIL import Image
from journey import SITES


LOOT = 0x55a00
WORLDS = {1: ('WOOD', 5, ('FORESTA','FORESTB','YARDA')),
          2: ('COURT', 7, ('YARDA','YARDB')), 4: ('GROVE', 9, ('GARDENA','GARDENB'))}


def background(files, n, x, y):
    """Reconstruct four cells from the actual map and its tile banks."""
    terrain, first, banks = WORLDS[n]
    cells = bytearray()
    for j in range(4):
        offset = (y//8-48+j//2)*512+x//8+j%2
        word, = struct.unpack_from('<H', files[terrain], 2*offset)
        bank, tile = divmod(word-0x1000, 1024)
        assert first <= bank < first+len(banks)
        atlas = files[banks[bank-first]]
        cells.extend(atlas[64*tile:64*tile+64])
    assert len(cells) == 256
    return cells


def render(a, n, site, frame, collected=False):
    x, upper, lower = (SITES[n]+breakables.AUTO[n])[site]
    duration = 9 if site < 3 else 8
    top = upper-16 + 8*round((lower-upper)*min(frame,duration)**2/(8*duration**2))
    cell = project(a, max(0, min(x-128, 3776)), lower-192, 'drawFruit')

    def slots(y):
        return [cell(x+8*(j%2), y+8*(j//2)) for j in range(4)]

    # Distant sites may reuse any of the six gaps in the biscuit bank.
    # Confirm all four consecutive cells and the actual image in that slot.
    slot = slots(top)[0]
    assert slot in range(48, 72, 4), (n, site, frame, slot)
    assert slots(top) == list(range(slot, slot+4)), (n, site, frame, slots(top))
    bg = background(a.files, n, x, top)
    sprite = breakables.pose(n, site, frame)
    if n == 4 and 0 < frame < duration:
        # Even the first falling tick can still be on the original ledge.
        # Only the unstruck biscuit sites have a separate gold glint.
        assert sprite.tobytes() == breakables.pose(4, 3, 0).tobytes()
    art = pickups.cells(sprite.tobytes())
    pixels = bytes(f or b for f, b in zip(art, bg))
    pos = LOOT+64*slot
    assert bytes(a.ram[pos:pos+256]) == pixels, (n, site, frame, 'fruit DMA')

    # drawSection comes after drawFruit. Only a revealed biscuit may
    # overwrite the object, and the exposed pixels must retain the debris.
    before = slots(lower-16)
    a.set('section', x//512)
    a.call('drawSection')
    if site >= 2 or frame < 10 or collected:
        assert slots(lower-16) == before, (n, site, frame, 'unexpected biscuit')
    else:
        slot = 40+4*site
        assert slots(lower-16) == list(range(slot, slot+4)), (n, site, 'biscuit')
        biscuit = pickups.shapes(a.get('timer')//8 % 4)[1]
        expected = bytes(f or b for f, b in zip(biscuit, pixels))
        pos = LOOT+64*slot
        assert bytes(a.ram[pos:pos+256]) == expected, (n, site, 'biscuit DMA')
    return slots(top)[0]


def check(a, n, site):
    x, upper, lower = SITES[n][site]
    end = 10 if site < 3 else 9
    start(a, n, x-4, lower)
    assert not any(a.get('fruitState', j) for j in range(len(SITES[n])))
    assert material(a, x+8, upper) == 1
    assert not any(material(a, x+8, y) for y in range(upper+8, lower, 8))
    assert material(a, x+8, lower) in (1, 2)
    # Waiting underneath any forest ledge must leave the object in place,
    # including the three sites which used to trigger automatically.
    a.tick(repeat=50 if n == 1 else 1)
    assert not a.get('fruitState', site) and a.get('hp') == 9
    assert a.get('grounded') and not a.get('treats') and not a.word('points')
    render(a, n, site, 0)

    # Misses include facing away, a matching low byte on the next page
    # and a paw just outside either edge of the vertical strike range.
    a.set('attack', 1)
    for u, y in ((x+2, upper), ((x-10)^256, upper), (x-10, upper-13), (x-10, upper+14)):
        a.place(u, y)
        a.call('stepFruit')
        assert not a.get('fruitState', site) and not a.word('points')
    a.set('attack', 0)
    a.place(x+2 if site == 1 else x-10, upper)
    a.set('face', 5 if site == 1 else 0)
    a.tick()
    assert a.get('grounded') and a.word('feet') == upper
    for frame in range(1, end+1):
        a.tick(PAW if frame == 1 else 0)
        assert a.get('fruitState', site) == frame and a.word('points') == 10
        assert all(j == site or not a.get('fruitState', j) for j in range(len(SITES[n])))
        render(a, n, site, frame)

    # Wait through a full biscuit rotation and keep swatting the old spot.
    for _ in range(4):
        a.tick(PAW)
        a.tick(repeat=7)
        assert a.get('fruitState', site) == end and a.word('points') == 10
        render(a, n, site, end)
    # Drop through the ledge from the actual paw position to reach the loot.
    a.set('hp', 7)
    a.tick(DOWN | PAW)
    for _ in range(32):
        if a.get('grounded'):
            break
        a.tick()
    reward = int(site < 2)
    assert a.get('grounded') and a.word('feet') == lower
    assert a.get('treats') == reward and a.get('hp') == 7+reward
    assert [a.get('got', i) for i in (20,21)] == [site == 0, site == 1]
    assert a.word('points') == 10+300*reward
    render(a, n, site, end, collected=True)

    # A life restart preserves both the broken object and the pickup flag.
    a.call('spawn')
    for i in range(24):
        a.ram[a.s['ratHi']+i] = 255
    a.place(x-4, lower)
    a.tick()
    assert a.get('fruitState', site) == end and a.word('points') == 10+300*reward
    render(a, n, site, end, collected=True)


def trail_warning(a, n, site, tick, left, top):
    """Read the actual GOTOX words, graphic strips and HUD guards."""
    x, upper, _ = breakables.AUTO[n][site-3]
    if n == 4:
        # One unrotated apple at every phase, with no sparks or extra copy.
        shake = (0, 1, 2, 2, 1, 0, 0, -1, -2, -2, -1, 0)[tick % 12]
        phase = 3
        art = breakables.pose(4, site, 0)
    else:
        shake = (0, 1, 2, 3, 2, 1, 0, -1, -2, -3, -2, -1)[tick % 12]
        phase = 1 if shake < 0 else 2 if shake > 0 else 0
        art = breakables.pose(2, site, 0, (0, -1, 1)[phase])
    token = x-left+7+shake
    strips = b''.join(bytes(64)+art.crop((u, 0, u+8, 16)).tobytes()+bytes(64)
                      for u in (0, 8))
    src = 0xb000+512*phase
    assert a.files['EXTRAS'][src:src+512] == strips
    records = a.ram[0x9c00:0x9d04]
    a.set('fineY', top % 8)
    cell = project(a, left, top & ~7, 'drawFruit')
    assert a.get('trailWarning') == site
    if left <= x < left+304:
        # A second, precomposited object would show through the moving outline.
        for u in (x, x+8):
            for v in (upper-16, upper-8):
                assert cell(u, v) == -LOOT//64
    a.call('streetTokens')
    a.call('drawTrailWarning')
    assert a.ram[0x9c00:0x9d04] == records
    first = (upper-16-(top & ~7))//8
    for row in range(1, 26):
        pos = 0x8500+row*192+2*86
        words = struct.unpack('<3H', bytes(a.ram[pos:pos+6]))
        part = row-first
        if not (0 <= part < 3 and -8 <= token < 327):
            assert words == (0x113f, 0x16a3, 0x16a3), (row, words, token)
            continue
        clipped = token < 0
        pair = (0x1e9+part, 0x16a3) if clipped else (0x1e5+part, 0x1e9+part)
        assert words == (0x1000+token+8*clipped, *pair), (site, tick, words, token)
        for col, word in enumerate(pair, int(clipped)):
            if word == 0x16a3:
                continue
            i = 256*col+64*(part+1)
            cut = (top%8)*8 if row == 1 else 0
            expected = bytes(cut)+strips[i+cut:i+64]
            assert bytes(a.ram[64*word:64*word+64]) == expected, (site, tick, row)


def hazard(a, n, site):
    x, upper, lower = breakables.AUTO[n][site-len(SITES[n])]

    def reset():
        start(a, n, x-4, lower)
        assert not any(a.get('fruitState', j) for j in range(len(SITES[n])+len(breakables.AUTO[n])))

    reset()
    if n == 1:
        # The map itself must show foliage above the chestnut, even
        # after it has fallen.
        leaves = background(a.files, n, x, upper-32)
        assert sum(48 <= p <= 55 for p in leaves) >= 128, (site,'missing crown')
    for u in (x,x+8):
        assert material(a,u,upper) == (0 if n == 1 else 1)
        assert material(a,u,lower) in (1,2)
        assert not any(material(a,u,y) for y in range(upper+8,lower,8))
    render(a,n,site,0)
    for u, y in ((x-51,lower),(x+43,lower),(x-4,upper),
                 (x-4,lower+5), ((x-4)^256,lower)):
        a.place(u,y)
        a.call('stepFruit')
        assert not a.get('fruitState',site), (n,site,u,y)
    a.place(x-4,lower)
    poses = set()
    for t in range(30):
        a.tick()
        state = a.get('fruitState',site)
        assert state == 226+t and a.get('hp') == 9, (n,site,t,state)
        if n == 1:
            # The entire chestnut must be visible below the HUD.
            assert 8 <= upper-16-a.word('cameraY') <= 184
        if n in (2, 4):
            trail_warning(a, n, site, t, x-128-t%8, lower-192+t%8)
            if site == 4 or n == 4:
                # Check both borders and all eight vertical scroll phases.
                for left in (x+10, x+15, x-318, x-321):
                    trail_warning(a, n, site, t, left, 560+t%8)
                trail_warning(a, n, site, t, x-128, 568)
        else:
            poses.add(int(bool(state & 4)))
            render(a,n,site,int(bool(state & 4)))
    assert n != 1 or poses == {0,1}
    # One held tick in four reduces the canopy speed to 75%. Other
    # hazards continue advancing every tick. Vary the starting phase
    # by site to cover all four alignments with the simulation timer.
    a.set('timer', site)
    frame = 2
    for t in range(11):
        a.tick()
        if t and (n != 1 or a.get('timer') % 4):
            frame += 1
        assert a.get('fruitState',site) == frame, (n,site,t,frame)
        render(a,n,site,frame)
        assert not a.get('trailWarning')
        if frame == 9:
            break
    assert frame == 9 and (t in (9,10) if n == 1 else t == 7)
    assert a.get('hp') == 8 and a.get('hurt') and not a.word('points')
    # A life retry cannot restore a spent hazard. Even after immunity
    # has expired, a return to the same spot is safe.
    a.call('spawn')
    for i in range(24):
        a.ram[a.s['ratHi']+i] = 255
    a.place(x-4,lower)
    a.tick(repeat=98)
    assert a.get('fruitState',site) == 9 and a.get('hp') == 9
    render(a,n,site,9)
    # Both directions give the same time to get clear. Existing hurt
    # protection also covers a player who stays below the hazard.
    for side in (-1,1):
        reset()
        a.place(x-4+side*46,lower)
        a.call('stepFruit')
        assert a.get('fruitState',site) == 226
        for t in range(1, 41 if n == 1 else 38):
            a.place(x-4+side*(46-2*t),lower)
            a.set('timer',t)
            a.call('stepFruit')
        assert a.get('hp') == 9 and a.get('fruitState',site) == 9
        if n == 1:
            # Even after 0.6 seconds of hesitation, ten joystick ticks
            # to either side must give a safe landing on the actual map.
            reset()
            a.tick(repeat=24)
            a.tick(LEFT if side < 0 else RIGHT, 10)
            a.tick(repeat=14)
            assert a.get('hp') == 9 and a.get('fruitState',site) == 9
            assert a.get('grounded') and a.get('surface') in (1,2), (site,side)
    reset()
    a.set('hurt',64)
    a.tick(repeat=48)
    assert a.get('hp') == 9 and a.get('fruitState',site) == 9
    # An intentional strike wins on the last warning tick.
    # No damage or extra points even if Ami lands beneath it immediately.
    reset()
    a.tick(repeat=30)
    a.place(x-10,upper)
    a.set('attack',1)
    a.call('stepFruit')
    assert a.word('points') == 10 and a.get('fruitState',site) == 1
    a.place(x-4,lower)
    for t in range(18):
        a.set('timer',t)
        a.call('stepFruit')
    assert a.get('hp') == 9 and a.get('fruitState',site) == 9
    assert a.word('points') == 10 and not a.get('treats')
    if n == 1:
        # A held animation frame must still collide. Enter the hit box
        # on the stationary tick just before impact.
        reset()
        a.tick(repeat=31)
        a.place(x-22,lower)
        for t in range(2,8):
            a.set('timer',t)
            a.call('stepFruit')
        assert a.get('fruitState',site) == 7 and a.get('hp') == 9
        a.place(x-20,lower)
        a.set('timer',8)
        a.call('stepFruit')
        assert a.get('fruitState',site) == 7 and a.get('hp') == 8
        # Reach the canopy from the actual landing with jump and paw.
        # A nearby fish may have paid out on approach.
        reset()
        a.place(x-10,lower)
        a.tick(repeat=14)
        points = a.word('points')
        a.tick(UP | PAW)
        a.tick(repeat=38)
        assert a.get('grounded') and a.get('hp') == 9
        assert a.get('fruitState',site) == 9 and not a.get('fruitDanger',site)
        assert a.word('points') == points+10, site


def check_crowns():
    # A paint operation may add leaves, but never a rectangular patch
    # of another tree's bark or sky. Check on two very different grounds.
    for shade in (33, 59):
        art = Image.new('L', (4096,768), shade)
        forest.lower_crowns(art)
        for x,y,_ in breakables.AUTO[1]:
            box = (x-24,y-48,x+40,y-8)
            part = art.crop(box)
            assert set(part.tobytes()) <= {shade,48,49,50,51,52}
            assert all(part.getpixel((u,v)) == shade for u in (0,63) for v in (0,39))
            assert any(art.getpixel((u,y-12)) != shade for u in range(x+6,x+10))
            art.paste(shade, box)
        assert art.getextrema() == (shade,shade)


def garden_drop(a, from_below):
    """Reach the apple by dropping from its ledge or jumping from the lawn."""
    from verify_trails import trail_keys
    x, upper, lower = breakables.AUTO[4][1]
    a.reset()
    a.cpu.a = 4
    a.call('startWorld')
    drop = 892 if from_below else 916
    tick = warnings = 0
    shifts = []
    for frame in range(1275):
        if tick < 890:
            key = trail_keys(4, tick)
        elif tick < drop:
            key = RIGHT
        elif tick == drop:
            key = DOWN | PAW
        elif from_below and 944 <= tick < 968:
            key = RIGHT | UP*(tick == 944)
        else:
            key = 0
        a.set('keys', key)
        a.call('palFrame')
        a.call('projectFrame')
        if a.get('phase'):
            tick += 1
        if a.get('fruitState', 4) >= 226:
            warnings += 1
            assert 0 <= x-a.word('viewX') <= 304 and a.get('hp') == 9
            assert 8 <= upper - 16 - a.word('viewY') <= 184
            # Mirror preparePage's aligned map origin after interpolation.
            a.put('paddedX', (a.word('viewX') & ~7)-24)
            a.put('coarseY', a.word('viewY') & ~7)
            a.set('fineY', a.word('viewY') & 7)
            a.call('drawFruit')
            assert a.get('trailWarning') == 4
            a.call('streetTokens')
            a.call('drawTrailWarning')
            row = (upper-16-a.word('coarseY'))//8
            token = a.cpu.WordAt(0x8500+row*192+2*86)
            shifts.append(token-0x1000-7-x+a.word('viewX'))
    assert shifts[0] == shifts[-1] == 0 and set(shifts) == {-2, -1, 0, 1, 2}, shifts
    assert all(abs(v-u) <= 1 for u,v in zip(shifts, shifts[1:])), shifts
    assert warnings == 37 and a.get('hp') == 8 and a.word('feet') == lower
    assert a.word('viewY') == 568
    print(f'Garden apple from {"below" if from_below else "above"} upright through 37 frames, +/-2px, <=1px per step OK')


def cache(a):
    """Revisit all forest objects intact, with a different DMA user in between."""
    start(a,1,0,744)
    sites = SITES[1]+breakables.AUTO[1]
    slots = [render(a,1,i,0) for i in range(len(sites))]
    for i in reversed(range(len(sites))):
        assert render(a,1,i,0) == slots[i]
    for i, site in enumerate(sites):
        for j in range(i):
            # project accepts a 352px window starting at paddedX.
            if abs(site[0]-sites[j][0]) < 352:
                assert slots[i] != slots[j], (i,j,'visible objects aliasing one slot')


if __name__ == '__main__':
    check_crowns()
    game = Street(1, campaign=True)
    assert {x for x,_,_ in SITES[1]} == {184,464,960,2208,2344,3744}
    for world in WORLDS:
        fixed, falling = (6, 7) if world == 1 else (3, 3)
        assert len(SITES[world]) == fixed and len(breakables.AUTO[world]) == falling
        assert len(set(SITES[world]+breakables.AUTO[world])) == fixed + falling
        for i in range(fixed):
            check(game, world, i)
        for i in range(fixed, fixed+falling):
            hazard(game, world, i)
        print(f'{world}: {fixed} paw sites, {falling} hazards, warnings, '
              f'swats, two biscuits, one-hit damage, retries and DMA OK')
    cache(game)
    for from_below in (False, True):
        garden_drop(game, from_below)
