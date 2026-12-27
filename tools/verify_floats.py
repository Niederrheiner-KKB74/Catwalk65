"""Run from build/. Test all seven horizontal carriers on the assembled campaign.

Compare screen words and DMA contents with the individual FCM poses, then
use joystick jumps from each bank to the opposite side, in both directions.
"""
from pathlib import Path
import struct
import sys

from verify_route import Street, UP, RIGHT, LEFT
from verify_swing import frame, steady_ride
from verify_trail_actions import material

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
from PIL import Image
import floats
from journey import TRACKS, CARRIERS

# Expand the two pairs of identical tracks to test both world positions.
TRACKS += ((2,2448,2544,696),(3,2568,2696,544))
CARRIERS += ('upper rail','second cradle')
RIDE = (0,1,2,3,7,5,6)


# Foot centre and the actual supporting ledge. Each row describes the
# left and right approaches, then the two expected landings (east, west).
ROUTES = (
    (((232,744),(432,744)), ((432,696),(222,744))),
    (((1640,744),(1864,744)), ((1862,688),(1630,744))),
    (((360,744),(536,744)), ((536,696),(362,744))),
    (((472,584),(664,488)), ((670,488),(462,584))),
    (((2408,744),(2584,744)), ((2584,696),(2410,744))),
    (((2408,744),(2584,744)), ((2584,696),(2410,744))),
    (((2520,584),(2712,488)), ((2718,488),(2510,584))),
)


def source(track):
    n,left,right,y = TRACKS[track]
    filename = {1:'wood.pixels', 2:'court.pixels', 3:'street.bin',4:'grove.pixels'}[n]
    raw = (Path('gen')/filename).read_bytes()
    image = Image.frombytes('L', (len(raw)//768,768), raw)
    poses = floats.pack(image,n,left,right,y)
    assert image.tobytes() == raw and len(poses) == 80
    return poses


def start(a, track, centre, height, clock=0):
    a.reset()
    a.cpu.a = TRACKS[track][0]
    a.call('startWorld')
    a.place(centre-12,height)
    a.put('camera',centre-12-144)
    a.call('selectRide')
    assert a.get('rideId') == RIDE[track]
    a.set('swingClock',clock)
    a.set('swingFrame',frame(clock))


def actual_tiles(a, left, top):
    a.put('viewX',left)
    a.put('paddedX',(left-24) & 65535)
    a.put('coarseY',top)
    a.ram[0x8500:0x9ac0] = [0]*0x15c0
    street = a.get('rideId') in (3,6)
    base = 0x55f00 if street else 0x54800
    limit = base+20*64
    if street:
        # The cradle reuses ten unused pairs. Test the first biscuit,
        # the street scenery buffer and its allocator for overwrites.
        a.ram[0x54800:0x55a00] = [41]*0x1200
        a.ram[limit:limit+128] = [83]*128
        a.ram[a.s['lootPhase']:a.s['lootPhase']+20] = [2]*20
        a.set('sceneSlot',5)
    a.call('drawSwing')
    if street:
        assert a.get('sceneSlot') == 5
        assert bytes(a.ram[0x54800:0x55a00]) == bytes([41])*0x1200
        assert bytes(a.ram[limit:limit+128]) == bytes([83])*128
        assert [a.get('lootPhase',k) for k in range(10,20)] == [2]*10
    words = struct.unpack('<2784H',bytes(a.ram[0x8500:0x9ac0]))
    result = {}
    for j,tile in enumerate(words):
        if tile:
            addr = tile*64
            assert base <= addr < limit
            row,col = divmod(j,96)
            result[left+8*(col-45),top+8*row] = bytes(a.ram[addr:addr+64])
    if street and result:
        assert [a.get('lootPhase',k) for k in range(10)] == [2]*10
    return result


def artwork(a, track, poses):
    start(a,track,*ROUTES[track][0][0])
    x0,y = poses[0][:2]
    x1 = poses[-1][0]
    middle = ((x0+x1)//2-160) & ~7
    # Full and side views, then a clip through the street cables.
    # The bookshop trolley and its wires straddle Y=512.
    top = min(y-88,568)
    for i,cx in enumerate(floats.centres(x0,x1,64)):
        assert (a.get('seatX',i),a.get('seatY',i)) == (cx & 255,y & 255)
    for i in range(160):
        cx,cy,cells = poses[min(i,159-i)]
        assert cy == y and 0 < len(cells) <= 20
        t = (4*i+4)//5
        a.set('phase',i%5)
        a.set('swingClock',t%128)
        a.set('swingFrame',frame(t))
        for left,v in ((middle,top),(max(0,x0-288),top),(x1-16,top),(middle,min(y-8,568))):
            actual = actual_tiles(a,left,v)
            expected = {(x,h):data for x,h,data in cells
                        if left-24 <= x < left+328 and v <= h < v+208}
            assert actual == expected, (track,i,left,v)
            if (left,v) == (middle,top):
                assert len(actual) == len(cells)
    if track in (3,6):
        # An inactive track must not project onto its twin.
        for left in (middle ^ 2048,3768):
            assert not actual_tiles(a,left,top)
            assert [a.get('lootPhase',k) for k in range(10)] == [2]*10


def jump(a, direction, walk_ticks):
    for t in range(32):
        a.tick((direction if t < walk_ticks else 0) | (UP if t == 0 else 0))
        if a.get('grounded'):
            assert t > 0
            return a.word('worldX')+12,a.word('feet')
    raise AssertionError(('missed landing',a.word('worldX'),a.word('feet')))


def crossing(a, track, poses, side):
    approaches,landings = ROUTES[track]
    u,v = approaches[side]
    direction = (RIGHT,LEFT)[side]
    start(a,track,u,v,(106+64*side)%128)
    assert material(a,u,v) in (1,2)
    # From the upper window, release LEFT early to avoid overshooting.
    x,y = jump(a,direction,12 if track in (3,6) and side else 21)
    centres = list(floats.centres(poses[0][0],poses[-1][0],64))
    top = poses[0][1]
    cx = centres[a.get('swingFrame')]
    dx = x-cx
    assert y == top and -24 <= dx < 24, (track,side,x,y,cx,top)
    if side == 0:
        # A horizontal carrier has a constant top, so changing only the
        # launch time changes its X at touchdown. Count consecutive good
        # phases, including a catch window that straddles the clock wrap.
        hits = [-24 <= x-centres[frame(t)] < 24 for t in range(128)]
        assert sum(hit and not hits[t-1] for t,hit in enumerate(hits)) == 1
        assert sum(hits) >= 28, (track,x,sum(hits))
        print(f'{CARRIERS[track]}: {sum(hits)/40:.2f}s boarding window from x={u}')
    camera_offset = a.word('worldX')-a.word('camera')
    clock = a.get('swingClock')
    # Wait one full period without moving the joystick, then dismount
    # near the opposite end. Test all 128 ticks, including both turns.
    for t in range(clock,clock+128+(64-64*side-clock)%128):
        cx = centres[frame(t)]
        assert a.get('swingClock') == t%128 and a.get('swingFrame') == frame(t)
        assert a.word('worldX')+12 == cx+dx and a.word('feet') == top
        assert a.word('worldX')-a.word('camera') == camera_offset
        assert a.get('surface') == 1 and a.get('grounded') and not a.get('vy')
        a.tick()
    # Release LEFT just short of the courtyard wall to avoid a wall slide.
    x,y = jump(a,direction,22 if track in (2,4,5) and side else 32)
    assert (x,y) == landings[side] and material(a,x,y) in (1,2), (track,side,x,y)
    assert a.get('hp') == 9 and a.get('lives') == 3


def recovery(a, track, poses):
    """Every forced crossing has a bank clear of hazards for a retry."""
    origin = (206,1614,338,None,2386,2386)[track]
    start(a,track,*poses[0][:2])
    for cx,_,_ in (poses[0],poses[-1]):
        a.place(cx-12,742)
        a.set('grounded',0)
        a.set('vy',5)
        a.call('palFrame')
        a.call('projectFrame')
        assert a.word('worldX') == origin and a.word('camera') == origin-144
        assert a.word('viewX') == origin-144 and not a.get('viewDX')
        assert a.get('surface') == 2 and a.word('feet') == 744
        assert a.get('grounded') and a.get('hp') == 8
        assert material(a,origin+12,744) == 2
    a.tick(0,128)
    assert a.get('hp') == 8
    # Walk back from the right shore. On the courtyard rails and
    # garden ferry this crosses a section boundary on the water tick.
    # A fatal hit freezes that frame until the player presses fire.
    for hearts, protection in ((9, 0), (9, 12), (1, 0)):
        start(a, track, *ROUTES[track][0][1])
        a.set('hp', hearts)
        a.set('hurt', protection)
        a.tick(LEFT, 4)
        assert a.get('hp') == hearts and a.word('worldX') != origin
        a.tick(LEFT)
        assert a.word('worldX') == a.word('prevX') == origin
        assert a.get('room') == origin//512 and a.get('pair') == 2*(origin//512)
        assert a.get('hp') == hearts - int(not protection)
        assert a.get('state') == (4 if hearts == 1 else 1)
        assert a.get('lives') == (2 if hearts == 1 else 3)


if __name__ == '__main__':
    game = Street(1,campaign=True)
    for i,name in enumerate(CARRIERS):
        images = source(i)
        artwork(game,i,images)
        start(game,i,*images[0][:2])
        steady_ride(game,images,*images[0][:2],garden=False)
        for side in (0,1):
            crossing(game,i,images,side)
        if i not in (3,6):
            recovery(game,i,images)
        print(f'{name}: 80 PAL poses, DMA, clipping, round trips, camera and both landings OK')
