"""Water lilies and travelling hoists. The playfield supplies the static backdrop."""
import math

from facades import Painter


def _pond(d, start, stop, y):
    """The back edge of the pond rises just behind the floating leaf."""
    b = d.box
    water = y+3
    b(start, water, stop-start, 5, 15)
    b(start, water, stop-start, 1, 14)
    for x in range(start,stop-8,16):
        b(x+3, water, 6, 1, 45)
        b(x+10, water+3, 5, 1, 14)
        b(x+1, water+2, 1, 1, 17)
    for x,side in ((start+3,1),(stop-4,-1)):
        # Cattails mark the edge of the walkable bank.
        for j,h in ((0,18),(3,11)):
            u = x+side*j
            b(u, water-h, 1, h+2, 51)
            b(u-1, water-h, 3, 8, 32)
            b(u, water-h+1, 1, 5, 25)
            b(u, water-h, 1, 2, 7)
        for j,h in ((-2,7),(6,9),(9,5)):
            d.line((x,water+1,x+side*j,water-h), 50, 2)
            d.line((x,water,x+side*j,water-h), 53)
        b(x-2, water+2, 6, 1, 17)


def _lily(d, x, y, i):
    """A cupped white blossom on a notched leaf and a widening wake."""
    b = d.box
    # The leaf surface doubles as the collision line. Keep the centre
    # light and the front lip in shade to give it a little thickness.
    l = x-24
    for v,inset in enumerate((3,1,0,0,1,2,4,8)):
        b(l+inset, y+v, 48-2*inset, 1, (55,54,53,53,52,51,50,49)[v])
    d.polygon(((x+5,y+2),(x+18,y+6),(x+9,y+7)), 15)
    d.line((x+5,y+2,x+19,y+6), 49)
    for dx in (-20,-11,-4,4):
        d.line((x+3,y+2,x+dx,y+5), 54)
    b(l+3, y+1, 9, 1, 19)
    b(l+34, y+2, 6, 1, 55)
    b(l+41, y+1, 2, 1, 9)

    # Pink edges turn to ivory near the centre. The two outer petals
    # rock by one pixel with the changing reflection.
    u = x-13
    lift = (i//5) % 2
    for sign in (-1,1):
        for dx,h,shade in ((4,8,29),(6,5+lift,37),(2,7+lift,41)):
            tip = u+dx*sign
            d.polygon(((u,y+1),(tip,y-h),(tip,y-3),(u+3*sign,y+1)),shade)
            d.line((u,y,tip,y-h),41)
    b(u-1, y-7, 3, 4, 37)
    b(u, y-8, 1, 4, 42)
    b(u-2, y-4, 5, 3, 23)
    b(u-1, y-4, 2, 1, 9)
    b(u-3, y-1, 7, 2, 37)
    b(u-2, y-1, 4, 1, 42)
    b(u-2, y+1, 6, 1, 50)
    # The arcs separate and fade instead of moving as a rigid shadow.
    b(x-15, y+8, 30, 2, 17)
    for step in (0,4):
        t = (i+step) % 8
        w = (t//2)+1
        for sign in (-1,1):
            b(x+sign*(17+w)-2, y+8+t//2, 4, 1, 45 if t < 4 else 14)
        b(x-6-w, y+10+t//2, 12+w*2, 1, 14 if t < 5 else 15)
    b(x-16+i%8, y+11, 3, 1, 45)


def _track(d, start, stop, top, street):
    """The horizontal slot is bolted to the wall at each end. Only three
    different fixed cells are needed on the crowded street tile sheet.
    """
    b = d.box
    dark, steel, bright = (2, 12, 11) if street else (16, 17, 18)
    b(start, top, stop-start, 8, 1)
    b(start+1, top+1, stop-start-2, 6, dark)
    b(start+1, top+1, stop-start-2, 1, bright)
    b(start+1, top+3, stop-start-2, 2, 1)
    b(start+1, top+5, stop-start-2, 1, steel)
    for x in range(start, stop, 8):
        b(x+3, top+1, 1, 1, steel)
        b(x+4, top+6, 1, 1, 1)
    for x in (start,stop-8):
        b(x+1, top+1, 6, 6, steel)
        b(x+1, top+1, 6, 1, 10)
        b(x+2, top+2, 4, 4, 1)
        b(x+3, top+3, 2, 2, 23)
        b(x+3, top+3, 1, 1, 9)


def _hoist(d, x, y, street):
    """Two steel wires and a pair of rolling sheaves carry a level deck."""
    b = d.box
    for u in (x-20,x+20):
        v = y-40
        d.ellipse((u-3, v, u+3, v+6), 1)
        d.ellipse((u-2, v+1, u+2, v+5), 22 if street else 19)
        b(u-1, v+2, 3, 3, 13)
        b(u, v+3, 1, 1, 9)
        dx,dy = ((0,-2),(2,0),(0,2),(-2,0))[x//3%4]
        b(u+dx, v+3+dy, 1, 1, 9)
        b(u-2, v+6, 5, 2, 1)
        b(u-1, v+6, 3, 1, 23 if street else 18)
        b(u, v+8, 1, 32, 1)
        for k in range(v+9,y,4):
            b(u, k, 1, 2, 10 if street else 8)
    l = x-24
    b(l, y, 48, 8, 1)
    b(l, y, 48, 1, 9)
    b(l+1, y+1, 46, 1, 23 if street else 19)
    if street:
        # A construction lift with diagonal hazard stripes.
        for i in range(5):
            for j in range(4):
                b(l+6+8*i+j, y+2+j, 4, 1, 23 if j < 3 else 22)
        b(l+2, y+6, 44, 1, 20)
    else:
        # A weathered plank and verdigris end caps in the courtyards.
        b(l+1, y+2, 46, 5, 24)
        b(l+2, y+2, 44, 3, 25)
        b(l+3, y+2, 42, 1, 7)
        for i in range(3):
            b(l+10+i*11, y+3+i%2, 6, 1, 26)
            b(l+13+i*11, y+5+i%2, 4, 1, 13)
    for u in (x-20,x+20):
        b(u-2, y, 5, 7, 1)
        b(u-1, y, 3, 6, 21 if street else 17)
        b(u-1, y, 3, 1, 7 if street else 19)
        b(u-1, y+2, 2, 2, 23 if street else 18)
        b(u-1, y+2, 1, 1, 9)


def centres(left, right, steps):
    """Sample at bin centres so the turn joins two identical end positions."""
    for i in range(steps):
        yield left + round((right-left)*(1-math.cos(math.pi*(i+0.5)/steps))/2)


def pack(image, n, left, right, y):
    """Add the fixed scenery and return 80 PAL poses on the half cycle.
    Positions are world pixels in the input map. The street and courtyard repeat their rail after 2048 pixels.
    """
    assert image.mode == 'L' and n in (1,2,3,4) and left < right
    assert (left | right | y) % 8 == 0
    start, stop = left-32, right+32
    assert 0 <= start < stop <= image.width
    if n == 1:
        _pond(Painter(image), start, stop, y)
        top, bottom = y-16, y+16
    else:
        top, bottom = y-40, y+8
        _track(Painter(image), start, stop, top, n == 3)
    assert 0 <= top < bottom <= image.height
    poses = []
    for cx in centres(left, right, 80):
        origin = (cx-24) & ~7
        edge = (cx+31) & ~7
        base = image.crop((origin, top, edge, bottom))
        frame = base.copy()
        if n == 1:
            _lily(Painter(frame), cx-origin, y-top, cx % 16)
        else:
            _hoist(Painter(frame), cx-origin, y-top, n == 3)
        cells = []
        for v in range(0,frame.height,8):
            for u in range(0,frame.width,8):
                box = (u,v,u+8,v+8)
                tile = frame.crop(box).tobytes()
                if tile != base.crop(box).tobytes():
                    cells.append((origin+u,top+v,tile))
        assert 0 < len(cells) <= 20
        poses.append((cx,y,cells))
    return poses


def pack_tracks(gen, n, image, pages, tracks, names):
    """Share identical cells between poses, preserving the fixed bank tails."""
    for k,(world,left,right,y) in enumerate(tracks):
        if world != n:
            continue
        poses = pack(image,n,left,right,y)
        bank = bytearray(80*128)
        tiles = {}
        for i,(cx,top,cells) in enumerate(poses):
            assert 0 < len(cells) <= 20 and top == y
            assert all(left-32<=x<right+32 and 504<=v<=744 for x,v,_ in cells)
            # Keep the swing's X/Y stream offsets. The two unused spans
            # now point to the twenty DMA sources for this PAL frame.
            off = 128*i
            for j in range(20):
                x,v,tile = cells[j] if j < len(cells) else (0,255,bytes(64))
                if tile not in tiles:
                    tiles[tile] = len(bank)
                    bank.extend(tile)
                address = tiles[tile]
                bank[off+j] = x & 255
                bank[off+20+j] = address & 255
                bank[off+40+j] = address >> 8
                bank[off+64+j] = v & 255
        assert len(bank) <= 0xc000, (names[k], len(tiles))
        bank = bank.ljust(0xc000,b'\0')
        if k == 0:
            bank.extend(pages)
        if k == 1:
            east = (gen/'level2'/'collision.bin').read_bytes()
            assert len(east)==0x700
            bank.extend(east)
        bank = bank.ljust(0xfc00,b'\0')
        bank.extend(cx&255 for cx in centres(left,right,64))
        bank.extend(bytes([y&255])*64)
        (gen/(names[k]+'.bin')).write_bytes(bank)
