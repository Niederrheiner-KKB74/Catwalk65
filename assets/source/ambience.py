"""Transparent animated FCM stamps. Native pixels, no change to the maps."""
from PIL import Image, ImageDraw
import living
from street_layout import SHOPS, POTS, TREATS, DANGER

BASE = 71*512
INK = dict(zip("#pwlyrgtdvihsmacub",
               (1, 3, 9, 10, 23, 21, 18, 19, 16, 11, 12, 8, 26, 20, 7, 6, 25, 24)))


def stamp(d, x, y, *rows):
    for j, row in enumerate(rows):
        for i, key in enumerate(row):
            if key != '.':
                d.point((x+i, y+j), INK[key])


def pigeon(d, t):
    # Perch at y=724. A short push-off gives way to a climbing flight.
    sill = t == 31
    if sill:
        t = 0
    x = 4*t
    y = 320+4*sill-4*t-8*max(0, t-6)
    if not t:
        stamp(d, x, y, '.........####', '........#vllp#', '........#gw#lyy',
              '........#ggdp#', '....#####dgdp#', '...#llwlvlvvp#',
              '...#lvvvlvlll#', '..#vvppvlvllv#', '.#pppppplvvv#',
              '#######pppp#', '.......r.r', '......rr.rr')
        return
    stamp(d, x, y, '..........####', '.........#vllp#', '.........#gw#lyy',
          '....######ggd#', '###pvvvvldggp#', '#pplllwlvlvv#',
          '.##ppppvvvv#', '...###ppp##', '......rr')
    if t % 4 == 1:
        stamp(d, x+1, y-7, '##', '#l###', '#wllv#', '.#lvvl#', '.#llppv#',
              '..#vvllv#', '...#pvlv#', '....#pvv#', '.....#vv#', '......#p#', '.......#')
    elif t % 4 == 3:
        stamp(d, x+1, y+5, '.....#vv#', '....#vll#', '...#pvlv#', '..#vvll#',
              '.#llppv#', '.#lvvl#', '#wllv#', '#l###', '##')
    else:
        stamp(d, x, y+2, '.....####', '..###lllv#', '##wwllvvv#', '#ppppppp#', '.#######')


def steam(d, t):
    for j in range(2):
        k = (t+4*j) % 8
        u = 6+(-2, -1, 0, 1, 1, 0, -1, -2)[k]+4*j
        v = 19-2*k-j
        for n in range(5):
            if k < 6 or n % 2:
                x = u+(0, 1, 1, 0, -1)[n]
                if k < 5:
                    d.point((x+1, v-n), 11)
                d.point((x, v-n), 9 if k < 6 else 10)


def butterfly(d, t):
    x = (0, 3, 6, 10, 14, 18, 23, 28, 32, 35, 34, 30, 25, 19, 12, 5)[t]
    y = (9, 6, 4, 3, 5, 9, 12, 12, 9, 5, 3, 5, 8, 12, 14, 13)[t]
    if t % 2:
        stamp(d, x+2, y, '.#.#', '#y#y#', '#r#r#', '.m#m', '..#')
    else:
        stamp(d, x, y, 'hh.#.#.hh', 'yhy.#.yhy', 'ryym#myyr', '.mrr#rrm', '..ry#yr', '..m.#.m')


def signal(d, t):
    if t in (0, 1):
        d.ellipse((4, 5, 10, 11), 20)
        d.ellipse((5, 6, 7, 7), 22)
    elif t == 2:
        d.ellipse((4, 5, 10, 11), 8)
        d.ellipse((5, 6, 8, 9), 9)
        for u, v in ((0, 8), (2, 2), (7, 0), (12, 2), (14, 8)):
            d.point((u, v), 23)


def laundry(d, t):
    wind = (0, 1, 2, 2, 1, 0, -1, -1)[t]
    for x, y, colour, trim, shirt in ((6, 2, 10, 9, True), (24, 3, 18, 19, False),
                                       (39, 2, 28, 6, True)):
        for v in range(13):
            u = x + (v*wind//8)
            w = 12 if shirt else 11
            if shirt and v < 6:
                d.line((u-3, y+v, u+w+2, y+v), trim if v == 5 else colour)
            d.line((u, y+v, u+w-1, y+v), trim if v in (1, 11, 15) else colour)
            d.point((u+2, y+v), trim)
            d.point((u+w-2, y+v), 11 if shirt else 17)
        if shirt:
            d.line((x+4, y, x+7, y), 1)
        for i in (0, 10):
            d.line((x+i, y-1, x+i, y+2), 26)


def resident(d, t):
    if not 3 <= t < 13:
        return
    # The inner pane spans columns 11..22. The sill starts at row 26.
    # A red cardigan, cream shirt and dark hem read on both kinds of glass.
    stamp(d, 11, 12,
          '....#ss#....',
          '..##haah##..',
          '.#cr#hh#rc#.',
          '#crrmwwmrrr#',
          '#rrrmhwmrmr#',
          '..#rmwwmrmr#',
          '..#rmhwmrmr#',
          '..#rmwwmrmr#',
          '..#rmhwmr#m#',
          '..#rmwwmr#m#',
          '..#rmhhmr#h#',
          '..#mmmmm#ha#',
          '..######aha#',
          '..##########')
    # The head dips over the collar on arrival and departure.
    stamp(d, 11, (5, 3, 2, 2, 2, 2, 2, 2, 3, 5)[t-3],
          '....####....',
          '..##suub##..',
          '.#ushssuub#.',
          '.#ssuuaabb#.',
          '.#ubaahhaa#.',
          '.#ba#aa#ab#.',
          '.#ba#aa#aa#.',
          '.#acaaaaca#.',
          '..#amhhma#..',
          '...#amma#...',
          '....#ss#....')
    # Swing the forearm about the elbow. The sleeve stays attached to
    # the shoulder as the hand reaches across the narrow window bar.
    if t < 5 or t > 10:
        stamp(d, 11, 17,
              '#rm',
              '#rm',
              '#rm',
              '#rm',
              '#rm',
              '#hh',
              '#ah',
              '#ha',
              '###')
    elif t in (5, 10):
        stamp(d, 4, 11,
              '.#.#.....',
              '#h#h#....',
              '#haa#....',
              '.#as#....',
              '..#hh###r',
              '....#rrcr',
              '....#rrmm',
              '.....#mm#',
              '......##.')
    else:
        if t % 2:
            stamp(d, 5, 8,
                  '..#.#.',
                  '.#h#h#',
                  '#hhaa#',
                  '.#aas#',
                  '.#as#.',
                  '.#hh#.',
                  '..#cr#',
                  '..#rr#')
        else:
            stamp(d, 3, 8,
                  '.#.#....',
                  '#h#h#...',
                  '#hhaa#..',
                  '.#aas#..',
                  '..#as#..',
                  '...#hh#.',
                  '...#cr#.',
                  '....#rr#')
        stamp(d, 8, 16, '#rmcr', '#rrrm', '.#mm#', '..##.')


def leaf(d, t):
    if t >= 29:
        return
    x = 16+int(1.7*t)+(0, 2, 4, 4, 3, 0, -2, -2)[t % 8]
    y = min(90, 3*t)
    if t % 4 < 2:
        stamp(d, x, y, '..yy', '.yys', 'sgg', 'i')
    else:
        stamp(d, x, y, 'i', '.syyy', '..sg')


def paper(d, t):
    if t > 27:
        return
    x = t*6
    y = 16-(0, 1, 4, 7, 8, 6, 3, 1)[t % 8]
    if t % 4 in (0, 1):
        stamp(d, x, y, '....llllwww', '..wwwwvwwl', '.wwvvwwwll', 'lwwwwwlll', '.llllll')
    else:
        stamp(d, x+2, y, '....ll', '...lww', '..lwww', '.lwwvl', 'lwwvl', 'llwl', '.ll')


def carton(d, t):
    """Uncreased parcel, buckling seam, crushed sides and a folded remnant."""
    rim, dark, side, face, edge, tape = 1, 24, 25, 26, 7, 8
    if t == 3:
        d.polygon([(0, 23), (2, 19), (11, 20), (17, 18), (30, 20),
                   (31, 23)], fill=side, outline=rim)
        d.line([(2, 20), (11, 21), (17, 19), (28, 20)], edge)
        d.line((6, 22, 23, 22), dark)
        d.line((12, 21, 15, 20), tape)
        return
    top = (0, 0, 8)[t]
    bend = (0, 2, 4)[t]
    mid = (top+23)//2
    d.polygon([(0, top), (31, top), (31-bend, mid), (31, 23),
               (0, 23), (bend, mid)], fill=face, outline=rim)
    d.polygon([(25, top+1), (30, top+1), (30-bend, mid),
               (30, 22), (25, 22), (25-bend, mid)], fill=side)
    d.line([(25, top+1), (25-bend, mid), (25, 22)], dark)
    d.line((2, 22, 29, 22), dark)
    d.rectangle((11, top+1, 15, 21), fill=edge)
    d.rectangle((12, top+1, 14, 21), fill=tape)
    d.line([(1, top+1), (10, top+1), (16, top+1+bend), (30, top+1)], edge)
    d.line([(1, top+4), (10, top+4), (16, top+4+bend), (29, top+4)], dark)
    # Postage label and the crease where the folded flaps meet.
    d.rectangle((5, 16, 10, 20), fill=9)
    d.line((6, 17, 9, 17), side)
    d.line((6, 19, 8, 19), side)
    if t:
        d.line([(12, top), (17, top+3), (14, top+5), (18, top+8)], rim)
        d.line([(17, top+4), (19, top+3), (21, top+4)], dark)
        d.line([(bend+1, mid), (8, mid+1), (10, mid-1), (14, mid+1)], dark)
        d.line([(17, mid+1), (20, mid-1), (30-bend, mid)], dark)
        if t == 1:
            stamp(d, 3, 5, 'rr...rr', '.hr.rh.', '...r...')
            stamp(d, 18, 12, '...h...', 'm..h..m', '.m.r.m.', '...r...')
    else:
        stamp(d, 17, 10, '...m...', '.m.m.m.', '.m...m.', '...m...', '..mmm..', '.mmmmm.', '.mm.mm.')


def spring_lid(d, t, pair=False):
    """Lift the sprung rim over the matching recessed bin top."""
    if not t:
        return
    y = (0, 4, 2, 0)[t]
    width = 36 if pair else 40
    for i in range(2 if pair else 1):
        x = i*width
        shade, light = (24, 26) if i else (16, 18)
        d.rectangle((x, y, x+width-1, y+3), fill=1)
        d.line((x+1, y, x+width-2, y), 9)
        d.rectangle((x+1, y+1, x+width-2, y+2), fill=light)
        mid = x+width//2
        d.line((mid-5, y+2, mid+4, y+2), shade)
        if t >= 2:
            for u in (x+5, x+width-9):
                for v in range(y+4, 8):
                    left = u+(v % 2)
                    d.line((left, v, left+2, v), 23 if v % 2 else 8)


def paired_lids(d, t):
    spring_lid(d, t, pair=True)


def generate(out, prefix):
    """Frame lists followed by a deduplicated library of transparent cells."""
    assert len(prefix) == BASE
    def clay(d, t):
        # Reuse the actor cels. Frames 3..6 add directional drift and
        # half-tile vertical steps between release and impact.
        pos = (47+min(t, 2) if t < 3 else 47)*512
        dx = 4 if t < 3 else (8 if t < 5 else 0)
        dy = 4 if t in (4, 6) else 0
        for i, pixel in enumerate(prefix[pos:pos+384]):
            if pixel:
                d.point((dx+i%24, dy+i//24), pixel)

    groups = ((clay, 7), (pigeon, 32), (steam, 8), (butterfly, 16), (signal, 4),
              (laundry, 8), (resident, 16), (leaf, 32), (paper, 32),
              (carton, 4), (spring_lid, 4), (paired_lids, 4))
    frames, tiles, directory = [], {}, {}
    start = BASE+sum(n for _, n in groups)*64
    # The first 31 approved poses remain byte-identical. Poses 31..65
    # transfer only 384 bytes of each 512-byte slot. Reuse the two spare
    # cells per pose before growing the tail of the bank. RRB poses 66..70
    # include guard cells which must stay clear.
    spare = [i*512+j for i in range(31, 66) for j in (384, 448)]
    assert all(not any(prefix[i:i+64]) for i in spare)
    offsets = iter(spare+list(range(start, 65536-64, 64)))
    for draw, count in groups:
        directory[draw] = len(frames), count-1
        for t in range(count):
            im = Image.new('L', (192, 336))
            draw(ImageDraw.Draw(im), t)
            entry = bytearray([0])
            if im.getbbox():
                l, top, r, bottom = im.getbbox()
                for y in range(top//8*8, bottom, 8):
                    for x in range(l//8*8, r, 8):
                        glyph = im.crop((x, y, x+8, y+8)).tobytes()
                        if any(glyph):
                            if glyph not in tiles:
                                offset = next(offsets, None)
                                if offset is None:
                                    raise ValueError('FOES stamp library exceeds 64 KiB bank')
                                tiles[glyph] = offset
                            offset = tiles[glyph]
                            entry.extend((x//8, y//8, offset & 255, offset >> 8))
            assert len(entry) <= 64, (draw, t, len(entry))
            entry[0] = len(entry)
            frames.append(entry.ljust(64, b'\x00'))
    data = bytearray(prefix+b''.join(frames))
    for glyph, offset in tiles.items():
        data[offset:offset+64] = glyph
    print(f'Ambience: {len(frames)} frames, {len(tiles)} glyphs, {len(data)} bytes including FOES')
    assert len(data) < 65536
    (out/'foes.bin').write_bytes(data)
    sites, flocks = [], []
    pots = [(cx+offset,y,landing) for offset in (0,4096) for cx,y,landing in POTS]
    dangers = [x+offset for offset in (0,4096) for x in DANGER]

    def site(kind, x, y, delay=0, rate=2, level=0):
        if level and level != 1+origin//4096:
            return
        first, mask = directory[kind]
        if kind == pigeon:
            mask = len(flocks)-1
        u = (origin+x)//8
        assert not (x | y) & 7
        sites.append((u & 255, u >> 8, y//8, first, mask, delay, rate))

    origin = 0
    for cx, y, landing in pots:
        site(clay, cx-16, y-16, (landing-y)//4, 128)
    for half in range(4):
        origin = 2048*half
        site(carton, 616, 672, half, 129)
        site(spring_lid, 984, 688, 2*half, 130)
        site(paired_lids, 1880, 688, 2*half+1, 130)
        flocks.append((origin+408,600))
        for x, delay in ((472, 8), (496, 20)):
            site(pigeon, x, 392, delay, 0)
        for x, feet in ((1056,584), (1352,464), (1544,584)):
            flocks.append((origin+x-76,feet-112))
            site(pigeon, x, feet-336, 6, 0)
        for x, w in ((288, 32), (736, 48), (1824, 32)):
            for u in (x, x+w-16):
                site(signal, u, 680, x//32, 3, 2 if x == 1824 else 0)
        site(laundry, 1296, 464, 3*half, 3)
        site(leaf, 1272, 648, 11*half, 3)
        site(paper, 352, 720, 5*half, 3)
        for cx, y, delay in ((496, 552, 11), (592, 552, 1), (1232, 280, 9),
                             (1232, 552, 13), (1448, 552, 7), (1656, 552, 10)):
            site(resident, cx-24, y, delay+half, 4)
        for level in (1, 2):
            for cx, idx in ((104, 0), (1136, 3)):
                if SHOPS[level][6*(half%2)+idx] in ('BACKSTUBE', 'CAFE'):
                    site(steam, cx-8, 664, 2*idx, 2, level)
            for x, idx in ((80, 0), (896, 2), (1104, 3)):
                if SHOPS[level][6*(half%2)+idx] in ('BLUMEN', 'GARTEN'):
                    site(butterfly, x, 656, half*6, 2, level)
    # The playable street ends at x=4096. Retain all collision slots,
    # including the old pot records, but draw only the live western sites.
    sites = [s for s in sites if s[1] < 2]
    # Bound every 41-column viewport, including the district boundary.
    # Only one pot can be moving, so add its extra cost once.
    assert 0 < len(sites) <= 128 and len(frames) <= 256
    peak = [[0]*473 for _ in range(72)]
    extra = 0
    for lo, hi, y, first, mask, delay, rate in sites:
        group = frames[first:first+(mask+1 if rate else 32)]
        width = max(max(row[1:row[0]:4], default=0) for row in group)
        height = max(max(row[2:row[0]:4], default=0) for row in group)
        assert width <= 32 and height <= 41 and (rate <= 7 or rate in (128, 129, 130))
        x = hi*256+lo
        cost = max(row[0]//4 for row in group)
        if rate == 128:
            idle = max(row[0]//4 for row in group[:3])
            extra = max(extra,cost-idle)
            cost = idle
        costs = {}
        for left in range(max(0,x-40), min(len(peak[0]),x+width+1)):
            costs[left] = cost if rate else max(
                sum(0 <= x+dx-left <= 40 for dx in row[1:row[0]:4]) for row in group)
        for top in range(max(0,y-25), min(len(peak),y+height+1+(delay//2 if rate == 128 else 0))):
            for left in range(max(0,x-40), min(len(peak[top]),x+width+1)):
                # Every stamp must fit the actual 41 by 25 view. Clay
                # can land lower, account for it separately below.
                peak[top][left] += costs[left]
    # Include the new sites in the same bound, not in a separate budget.
    names = ('X', 'High', 'Y', 'First', 'Mask', 'Delay', 'Rate')
    layout = bytearray()
    lines = [f'.const SCENE_COUNT = {len(sites)}']

    def table(name, values):
        lines.append(f'.label {name} = ${0x8000+len(layout):04x}')
        layout.extend(values)

    chapters = [living.pack(out, world, sites, peak, extra) for world in range(1, 5)]
    # At boot install the street directory. Each chapter replaces only
    # these rows from its own bank, leaving gameplay and lookup tables intact.
    stride = len(sites)+living.SLOTS
    for i, name in enumerate(names):
        table('scene'+name, chapters[2][i*stride:(i+1)*stride])
    table('sceneLast', chapters[2][-2:-1])
    table('sceneBase', chapters[2][-1:])
    lines.append(f'.const SITE_BYTES = {len(layout)}')
    lines.append(f'.const N_POTS = {len(pots)}')
    lines.append(f'.const N_DANGER = {len(dangers)}')

    # These tables replace the two obsolete static rat frames at runtime.

    table('biscuitPot', TREATS[1]+tuple(i+len(POTS) for i in TREATS[2]))
    for name, coords in (('pawX', [cx-12 for cx, _, _ in pots]),
                         ('pawY', [y-12 for _, y, _ in pots]),
                         ('hazard', [cx-68 for cx in dangers]),
                         ('flockX', [x for x,y in flocks]),
                         ('flockY', [y for x,y in flocks])):
        table(name, [v & 255 for v in coords])
        table(name+'Hi', [v >> 8 for v in coords])
    # Immutable lookup tables share the space vacated by unused sites.
    # Keep the pre-boot screen addresses in the executable.
    projection = [0x9000+i*41*4 for i in range(32)]
    guide = [0xb040+i*884 for i in range(21)]+[0xf440+i*884 for i in range(3)]
    for name, addresses in (('rowStart', projection), ('guideSrc', guide)):
        table(name+'Lo', [a & 255 for a in addresses])
        table(name+'Hi', [a >> 8 for a in addresses])
    table('guideLift', [2*(i+(i*(28-i)+7)//14) for i in range(29)])
    table('guideLong', [2*((44*i+14)//28) for i in range(29)])
    table('potDrop', [(floor-y)//4 for _, y, floor in pots])
    assert len(layout) <= 0x410
    (out/'sites.bin').write_bytes(layout.ljust(0x410, b'\0'))
    (out/'ambience.asm').write_text(chr(10).join(lines)+chr(10), encoding='ascii')
