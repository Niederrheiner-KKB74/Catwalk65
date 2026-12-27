"""Verify the assembled garden swing against its FCM art and a joystick crossing.

Run from build/. The campaign harness uses the PRG and data from the D81.
"""
from pathlib import Path
import struct
import sys

from verify_route import Street, UP, RIGHT, DOWN, PAW
from verify_pace import view, ride_pose

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
import swing
import yards
from trail_layout import GARDEN


def frame(t):
    t %= 128
    return min(t, 127-t)


def start(a, x, y, clock=0):
    a.reset()
    a.cpu.a = 4
    a.call('startWorld')
    assert a.get('swingClock') == a.get('swingFrame') == 0
    a.place(x, y)
    a.put('camera', x-144)
    a.set('swingClock', clock)
    a.set('swingFrame', frame(clock))


def artwork(a, poses):
    start(a, 708, 696)
    for i, (cx, top, cells) in enumerate(poses):
        assert (a.get('seatX', i), a.get('seatY', i)) == (cx % 256, top % 256)
        assert len(cells) <= 61
        a.set('swingFrame', i)
        a.set('swingClock', i)
        # Full frame, then two partial views through the guarded viewport.
        for left, y0 in ((680, 504), (448, 568), (864, 520)):
            a.put('viewX', left)
            a.put('paddedX', left-24)
            a.put('coarseY', y0)
            a.ram[0x8500:0x9ac0] = [0]*0x15c0
            a.call('drawSwing')
            words = struct.unpack('<2784H', bytes(a.ram[0x8500:0x9ac0]))
            actual = {}
            for j, tile in enumerate(words):
                if tile:
                    row, col = divmod(j, 96)
                    address = tile*64
                    assert 0x54800 <= address < 0x54800+61*64
                    actual[left+(col-45)*8, y0+row*8] = bytes(a.ram[address:address+64])
            expected = {(x, y): data for x, y, data in cells
                        if left-24 <= x < left+328 and y0 <= y < y0+208}
            assert actual == expected, (i, left, y0)
            if left == 680:
                # The bright top line is exactly the 48px catch interval.
                for x in range(cx-24, cx+24):
                    tile = actual[x & ~7, top & ~7]
                    assert tile[8*(top % 8) + x % 8] == 9
    print('Swing art: 64 poses, DMA tiles, visible seat and clipped screen words OK')


def steady_ride(a, poses, x, y, garden):
    """Run a complete round trip, including the PAL frame without a tick.

    Compare against the displayed poses rather than simulation coordinates.
    A passenger should stay fixed relative to the camera and move at most
    half a simulation sample away from the drawn seat in the garden.
    """
    a.place(x-12,y)
    a.put('camera',x-12-144)
    a.set('phase',0)
    a.set('keys',0)
    a.set('swingClock',0)
    a.set('swingFrame',0)
    a.set('grounded',1)
    a.set('surface',1)
    old_x = x
    for frame_index in range(1,161):
        a.call('palFrame')
        a.call('projectFrame')
        left,top,feet,dx = view(a.get,a.word)
        ride_x = a.word('worldX')+12+dx
        assert ride_x-left == 156 and a.get('grounded')
        assert abs(ride_x-old_x) <= (5 if garden else 4)
        old_x = ride_x
        frame_id = ride_pose(a.get('swingClock'),a.get('phase'),garden)
        if not garden:
            assert frame_id == min(frame_index%160,159-frame_index%160)
        cx,cy,_ = poses[frame_id]
        assert abs(ride_x-cx) <= (2 if garden else 1), (frame_index,ride_x,cx)
        assert abs(feet-cy) <= int(garden), (frame_index,feet,cy)
        if garden and frame_index > 4:
            assert feet-top == 116
    assert old_x == x and a.get('phase') == a.get('swingClock') == 0


def crossing(a, poses):
    start(a, 708, 696, 109)
    a.tick(UP | RIGHT)
    a.tick(RIGHT, 16)
    assert (a.word('worldX'), a.word('feet')) == (742, 641)
    # Remain six pixels left of centre for one complete cycle. The platform
    # crosses X=768 twice, with a different high byte for Ami and for the seat.
    for t in range(126, 126+128+54):
        cx, top, _ = poses[frame(t)]
        assert a.get('swingClock') == t % 128 and a.get('swingFrame') == frame(t)
        assert a.get('grounded') and a.get('surface') == 1 and not a.get('vy')
        assert a.word('worldX')+12 == cx-6 and a.word('feet') == top
        assert a.word('worldX')-a.word('camera') == 178
        a.tick()
    assert a.get('swingClock') == 52 and not a.get('strideTick')
    a.tick(UP | RIGHT)
    assert not a.get('grounded')
    a.tick(RIGHT, 26)
    assert a.get('grounded') and a.get('hp') == 9
    assert (a.word('worldX'), a.word('feet')) == (948, 672)
    print('Swing ride: approach, 128 ticks, camera, jump and landing on the deck OK')


def contact(a, poses):
    for t in (0, 15, 31, 63, 83, 112):
        _, before, _ = poses[frame(t)]
        cx, top, _ = poses[frame(t+1)]
        for dx in (-25, -24, 23, 24):
            start(a, cx-12+dx, before-2, t)
            a.set('grounded', 0)
            a.set('vy', 5)
            a.tick()
            hit = -24 <= dx < 24
            assert bool(a.get('grounded')) == hit, (t, dx)
            assert a.word('feet') == (top if hit else before+3)
        # A seat moving up through the old foot line still catches Ami.
        # A seat moving down past feet that started below it does not.
        if before != top:
            start(a, cx-12, min(top, before)+1, t)
            a.set('grounded', 0)
            a.set('vy', 2)
            a.tick()
            assert bool(a.get('grounded')) == (top < before)
    start(a, 748, 641)
    a.tick(DOWN | PAW)
    assert not a.get('grounded') and a.word('feet') == 643
    # A descending swing must never scoop Ami up again after a drop.
    for t in range(128):
        cx, top, _ = poses[frame(t)]
        start(a, cx-12, top, t)
        a.tick(DOWN | PAW)
        for _ in range(18):
            if a.get('grounded'):
                break
            a.tick()
        assert (a.word('worldX'), a.word('feet'), a.get('hp')) == (684, 696, 8), t
    print('Swing contact: both edges, rising and falling seat, drops at all 128 phases OK')


def recovery(a):
    start(a, 708, 696, 35)
    a.tick(UP | RIGHT)
    a.tick(RIGHT, 26)
    assert (a.word('worldX'), a.word('feet')) == (684, 696)
    assert a.get('grounded') and a.get('hp') == 8 and a.get('hurt') == 90
    assert a.word('camera') == 540 and a.word('prevX') == 684
    assert a.get('fromX') == 540 % 256 and a.get('fromFeet') == 696 % 256
    # Keep running. Even with the original immunity she returns on the
    # second splash, without losing another heart or renewing the timer.
    for _ in range(32):
        a.tick(RIGHT)
        if a.word('worldX') == 684:
            break
    assert a.word('worldX') == 684 and a.word('feet') == 696
    assert a.get('hp') == 8 and 0 < a.get('hurt') < 90
    for x in (715, 716, 939, 940):
        a.place(x, 741)
        a.set('grounded', 0)
        a.set('vy', 5)
        a.tick()
        inside = 728 <= x+12 < 952
        assert a.word('worldX') == (684 if inside else x)
        assert a.word('feet') == (696 if inside else 744)
        assert a.get('hp') == 8 and a.get('grounded')
    print('Swing miss: one heart, safe return, immunity and both pool edges OK')


if __name__ == '__main__':
    game = Street(1, campaign=True)
    arc = swing.pack(yards.draw(GARDEN, garden=True))
    artwork(game, arc)
    steady_ride(game, arc, *arc[0][:2], garden=True)
    print('Swing rider: steady horizontal and vertical view over 160 PAL frames OK')
    crossing(game, arc)
    contact(game, arc)
    recovery(game)
