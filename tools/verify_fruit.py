"""Test all 18 trail breakables with the assembled campaign. Run from build/."""
import struct
import sys
from pathlib import Path

from verify_route import Street, DOWN, PAW
from verify_trail_actions import material, project, start

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
import breakables
import pickups
from journey import SITES


LOOT = 0x55a00
WORLDS = {1: ('WOOD', 'FOREST', 5), 2: ('COURT', 'YARD', 7), 4: ('GROVE', 'GARDEN', 9)}


def background(files, n, x, y):
    """Reconstruct four cells from the actual map and its two tile banks."""
    terrain, name, first = WORLDS[n]
    cells = bytearray()
    for j in range(4):
        offset = (y//8-48+j//2)*512+x//8+j%2
        word, = struct.unpack_from('<H', files[terrain], 2*offset)
        bank, tile = divmod(word-0x1000, 1024)
        assert bank in (first, first+1)
        atlas = files[name+'AB'[bank-first]]
        cells.extend(atlas[64*tile:64*tile+64])
    assert len(cells) == 256
    return cells


def render(a, n, site, frame, collected=False):
    x, upper, lower = (SITES[n]+breakables.AUTO[n])[site]
    duration = 9 if site < 3 else 8
    top = upper-16 + 8*round((lower-upper)*min(frame,duration)**2/(8*duration**2))
    cell = project(a, min(x-128, 3776), lower-192, 'drawFruit')

    def slots(y):
        return [cell(x+8*(j%2), y+8*(j//2)) for j in range(4)]

    slot = 48+4*site
    assert slots(top) == list(range(slot, slot+4)), (n, site, frame, slots(top))
    bg = background(a.files, n, x, top)
    art = pickups.cells(breakables.pose(n, site, frame).tobytes())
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


def check(a, n, site):
    x, upper, lower = SITES[n][site]
    start(a, n, x-4, lower)
    assert not any(a.get('fruitState', j) for j in range(3))
    assert material(a, x+8, upper) == 1
    assert not any(material(a, x+8, y) for y in range(upper+8, lower, 8))
    assert material(a, x+8, lower) in (1, 2)
    a.tick()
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
    for frame in range(1, 11):
        a.tick(PAW if frame == 1 else 0)
        assert a.get('fruitState', site) == frame and a.word('points') == 10
        assert all(j == site or not a.get('fruitState', j) for j in range(3))
        render(a, n, site, frame)

    # Wait through a full biscuit rotation and keep swatting the old spot.
    for _ in range(4):
        a.tick(PAW)
        a.tick(repeat=7)
        assert a.get('fruitState', site) == 10 and a.word('points') == 10
        render(a, n, site, 10)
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
    render(a, n, site, 10, collected=True)

    # A life restart preserves both the broken object and the pickup flag.
    a.call('spawn')
    for i in range(24):
        a.ram[a.s['ratHi']+i] = 255
    a.place(x-4, lower)
    a.tick()
    assert a.get('fruitState', site) == 10 and a.word('points') == 10+300*reward
    render(a, n, site, 10, collected=True)


def hazard(a, n, site):
    x, upper, lower = breakables.AUTO[n][site-3]

    def reset():
        start(a, n, x-4, lower)
        for i in range(24):
            a.ram[a.s['ratHi']+i] = 255
        assert not any(a.get('fruitState', j) for j in range(6))

    reset()
    for u in (x,x+8):
        assert material(a,u,upper) == 1 and material(a,u,lower) in (1,2)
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
        poses.add(int(bool(state & 4)))
        render(a,n,site,int(bool(state & 4)))
    assert poses == {0,1}
    for frame in range(2,10):
        a.tick()
        assert a.get('fruitState',site) == frame
        render(a,n,site,frame)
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
        for t in range(1,38):
            a.place(x-4+side*(46-2*t),lower)
            a.call('stepFruit')
        assert a.get('hp') == 9 and a.get('fruitState',site) == 9
    reset()
    a.set('hurt',64)
    a.tick(repeat=40)
    assert a.get('hp') == 9 and a.get('fruitState',site) == 9
    # An intentional strike on the lip wins on the last warning tick.
    # No damage or extra points even if Ami lands beneath it immediately.
    reset()
    a.tick(repeat=30)
    a.place(x-10,upper)
    a.set('attack',1)
    a.call('stepFruit')
    assert a.word('points') == 10 and a.get('fruitState',site) == 1
    a.place(x-4,lower)
    for _ in range(16):
        a.call('stepFruit')
    assert a.get('hp') == 9 and a.get('fruitState',site) == 9
    assert a.word('points') == 10 and not a.get('treats')


if __name__ == '__main__':
    game = Street(1, campaign=True)
    for world in WORLDS:
        for i in range(3):
            check(game, world, i)
            hazard(game, world, i+3)
        print(f'{world}: three paw sites, three hazards, 63 poses, warnings, '
              f'swats, two biscuits, one-hit damage, retries and DMA OK')
