"""Indexed FCM springs, breakaway ledges and crossings for the three trails."""
from facades import Painter
from pickups import bridge
from yards import rose, spray, support


def cells(image):
    return b''.join(image.crop((x,y,x+8,y+8)).tobytes()
                    for y in range(0,image.height,8) for x in range(0,image.width,8))


def spring(cap, n, down):
    """The cap compresses towards the fixed stem in a single row of characters."""
    d = Painter(cap)
    b = d.box
    t = 3 if down else 0
    if n == 1:  # Spotted toadstool.
        d.rounded_rectangle((0,t,31,9), 5, 20, 13)
        d.rounded_rectangle((2,t,29,8), 4, 21)
        b(6,t,20,1,7)
        for u, v, w in ((3,3,3),(8,1,4),(22,2,3),(26,4,3)):
            b(u,t+v,w,2,9)
            b(u+1,t+v-1,w-1,1,8)
        for u in (7,24):
            b(u,t+5,2,2,8)
    elif n == 2:  # A velvet cushion with contrast piping and buttons.
        d.rounded_rectangle((0,t,31,9), 3, 27, 1)
        d.rounded_rectangle((1,t,30,6), 2, 28)
        b(3,t,26,1,10)
        b(2,t+1,28,1,5)
        b(0,6,32,1,6)
        for u in (4,8,22,26):
            b(u,t+2,2,2,27)
            b(u,t+2,1,1,23)
    else:  # A folded leaf, with a bright spine and diagonal veins.
        d.polygon(((0,t),(26,t),(31,t+3),(29,7),(6,7)), 51, 48)
        b(1,t,25,1,53)
        b(4,t+1,23,1,52)
        for u in (3,7,19,23):
            d.line((u,t+1,u+4,6), 53)
        b(6,6,23,1,49)
    # The upper chevron moves with the cap.
    b(10,t+1,12,7-t,1)
    chevron(b, 11, t+1)


def chevron(b, x, y):
    for i in range(10):
        v = y+abs(9-2*i)//4
        b(x+i,v,1,2,23)
        b(x+i,v,1,1,8)


def stem(d, n):
    b = d.box
    if n == 1:
        d.ellipse((154,705,165,721), 7, 13)
        b(157,710,3,10,9)
        d.ellipse((145,700,174,709), 26, 13)
        for u in range(148,173,3):
            d.line((u,704,160+(u-160)//2,708),8)
    elif n == 2:
        for y in (706,711,716):
            d.ellipse((151,y,168,y+6),16,1)
            d.line((152,y+3,166,y+1),10,2)
            d.line((153,y+2,159,y+1),9)
        b(146,704,28,3,1)
        b(147,704,26,1,6)
        b(150,721,20,3,1)
        b(151,721,18,1,11)
    else:
        d.ellipse((150,699,173,722),48)
        d.arc((151,700,172,720), 290, 172, 51, 4)
        d.arc((151,700,172,720), 310, 145, 53)
        d.arc((154,706,166,717), 90, 350, 52, 3)
        for u,v in ((166,716),(169,713),(170,709)):
            d.line((u-1,v,u+1,v+2),53)
    b(154,704,12,5,1)
    chevron(b,155,704)


def base(d, n):
    """Stump, crate pallet or cantilever over the pond. Keep both ledges clear."""
    b = d.box
    if n == 1:
        d.polygon(((618,689),(646,689),(642,708),(645,738),(650,743),
                   (614,743),(620,734),(622,706)),32)
        for u in range(623,642,5):
            d.line((u,691,u+1,709,u-1,737),34,4)
            d.line((u-1,696,u+1,709,u,716),35)
            d.line((u,721,u-1,732),33)
        for u, spread in ((620,-5),(625,-4),(632,2),(639,5)):
            d.line((u+2,731,u,738,u+spread,741),33,4)
            d.line((u+1,731,u,736,u+spread,741),34,2)
            d.line((u,733,u+spread//2,739),35)
        for u in (615,618,642,645):
            d.line((u,742,u-3,737,u,740,u+3,735),50,2)
            d.line((u,742,u+2,738),53)
        b(616,688,32,3,32)
        b(617,688,30,2,51)
        for u in (619,625,636,643):
            b(u,689,4,4,50)
            b(u,688,2,2,53)
    else:
        if n == 4:
            d.line((622,692,643,714),13,5)
            d.line((622,692,643,714),25,2)
        b(616,688,32,5,13)
        b(617,689,30,2,26)
        for u in (618,640):
            b(u,691,6,5,13)
            b(u+1,692,4,3,25)
            b(u+1,692,1,2,7)


def ledge(d, n):
    b = d.box
    if n == 1:  # A split log with exposed rings and a mossy crown.
        d.rounded_rectangle((0,0,31,15),4,34,32)
        for u,v,w in ((3,5,9),(16,4,9),(10,8,7),(4,11,8),(18,12,6)):
            b(u,v,w,2,33)
            b(u+2,v,w-2,1,25)
        for i,c in enumerate((32,26,7,25,26,24)):
            d.ellipse((21+i,1+i,31-i,15-i),c)
        b(1,1,24,2,51)
        b(3,0,20,1,54)
        for u in (2,7,18):
            b(u,1,4,4,52)
            b(u+1,1,2,1,54)
    elif n == 2:  # Empty slatted fruit box.
        for u in (1,26):
            b(u,1,5,15,24)
            b(u+1,1,2,15,7)
        for v in (0,6,12):
            b(0,v,32,4,13)
            b(1,v,30,3,26)
            b(1,v,30,1,8)
            for u in (3,28):
                b(u,v+1,2,2,24)
                b(u,v+1,1,1,10)
    else:  # Dry cuttings lashed into a bundle with garden twine.
        for i in range(4):
            y = 1+4*i
            d.line((i,y,17,y+1,31-i,y),13,3)
            d.line((i,y,17,y+1,31-i,y),26)
            b(4*i+3,y,6,1,7)
            b(24-i,y,4,1,25)
        for u in (6,24):
            b(u,0,3,16,49)
            b(u,1,2,13,52)
            b(u,3,1,5,53)
            b(u-1,9,5,2,50)
    # An existing split is a hint that this footing will give way.
    d.line((16,0,13,4,16,5,14,8),1,2)


def crumble(frame, n, phase):
    d = Painter(frame)
    if phase < 2:
        ledge(d,n)
        if phase:
            d.polygon(((13,0),(19,0),(16,4),(20,6),(15,11),(17,15),(12,15),
                       (12,11),(15,7),(11,5)),1)
            d.line((19,0,17,4,21,6,16,11,18,14),8)
            d.line((10,5,6,7,3,6),1,2)
        return
    # Splinters fall into a shallow mound. The rest of the stamp reveals
    # the exact scenery that was underneath the intact object.
    shade, face, edge = {1:(32,34,26), 2:(13,26,8), 4:(13,25,7)}[n]
    if phase == 2:
        for a,b,c,e in ((1,4,12,12),(18,11,30,3),(3,10,9,11),(20,14,29,9)):
            d.line((a,b,c,e),shade,5)
            d.line((a,b-1,c,e-1),face,3)
            d.line((a,b-2,c,e-2),edge)
        for u,v in ((6,1),(14,6),(21,4),(27,1)):
            d.line((u,v,u+2,v+1),edge,2)
    for u,v,w in ((1,14,7),(5,12,5),(11,14,8),(19,12,6),(23,14,7)):
        d.box(u,v,w,16-v,shade)
        d.box(u+1,v,w-2,1,face)
        d.point((u+1,v),edge)
    if n != 2:
        for u in (3,17,22):
            d.line((u,14,u+3,12),51,2)
            d.point((u+2,12),53)


def anchors(d, n):
    """Keep the fork of the oak and the trellis post in the static map."""
    if n == 1:
        # A low fork over the bank. The outer twigs remain when the silk
        # snaps. The separate upright limb pivots at the sawn knot.
        for points, width in (
                ((1305,599,1290,588,1273,581,1260,581,1250,575), 6),
                ((1269,581,1262,571,1254,569), 3),
                ((1298,621,1289,612,1288,600), 5)):
            d.line(points,32,width)
            d.line(points,34,width-2)
            d.line(tuple(c-(i%2) for i,c in enumerate(points)),25)
        for u,v in ((1244,569),(1251,561),(1265,572),(1295,609)):
            spray(d,u,v)
    elif n == 4:
        # Match the upright supports on both sides of the raised beds.
        support(d,1288,534,True,582)
        d.box(1279,531,18,5,13)
        d.box(1280,532,16,2,26)
        # A clipped ivy run behind the cord makes its four repeated
        # character cells meet the sloped glass roof without visible seams.
        for y in range(536,568,8):
            d.box(1280,y,8,8,48)
            d.line((1280,y,1282,y+2,1280,y+7),50,2)
            d.point((1281,y+1),52)
            d.line((1287,y,1286,y+5,1287,y+6),50)
        spray(d,1272,533)
        spray(d,1271,548)
        spray(d,1271,555,False)
        d.line((1290,576,1299,567,1302,549,1297,545),48,3)
        d.line((1290,576,1299,567,1302,549,1297,545),51)
        for x,y in ((1289,558),(1295,549),(1291,538)):
            spray(d,x,y)
        rose(d,1298,542)
        rose(d,1295,565,27,29,6)


def web(image, n):
    """Sixteen foreground cells shown only until the first paw strike."""
    if n == 1:
        # Fan out from a small hub. The last spoke meets the hanging spider
        # on the very next row. Four threads attach to the tips of the fork.
        im = image.crop((1256,584,1288,616))
        d = Painter(im)
        for u,v in ((3,0),(13,0),(27,1),(31,10),(31,21),(28,31)):
            d.line((u,v,19,12),59)
        d.line((3,0,9,10,19,12,23,19,28,31),45)
        for band in ((3,0,10,2,13,0,21,4,27,1,27,7,31,10,28,16,31,21,27,25,28,31),
                     (9,5,12,6,15,4,20,7,24,5,24,9,27,11,25,15,28,19,25,21,25,25),
                     (14,9,17,8,21,10,22,9,25,11,23,14,24,16,22,18,20,15)):
            d.line(band,10)
        for x,y in ((6,2),(14,8),(20,6),(26,4),(24,15),(22,18),(27,26),(19,12)):
            d.box(x,y,1,2,9)
            d.point((x+1,y),45)
    elif n == 4:
        # The standing side rail uses the regular pivot animation. Two more
        # columns of crossed wooden laths fill out its face while upright.
        im = image.crop((1296,464,1312,528))
        d = Painter(im)
        for y in range(-12,64,12):
            for direction in (1,-1):
                line = (0,y,12,y+direction*12)
                d.line(line,24,3)
                d.line(line,8 if direction==1 else 26)
        d.box(11,0,5,64,48)
        d.box(12,1,3,62,51)
        d.box(12,1,1,62,53)
        for y in (0,60):
            d.box(0,y,16,4,13)
            d.box(0,y+1,15,2,25)
            d.box(0,y+1,15,1,7)
            d.point((13,y+2),9)
        for x,y in ((5,2),(-2,8),(5,38),(4,46)):
            spray(d,x,y)
        rose(d,5,8,27,29,6)
        rose(d,7,43)
    else:
        return bytes(16*64)
    return cells(im)


def crossing(image, n):
    """FCM order matches the common ten-step folding animation."""
    if n == 2:
        return bridge()
    y = 584 if n == 1 else 528
    rope = image.crop((1280,y,1288,y+56))
    d = Painter(rope)
    if n == 1:
        # The spider hangs from the silver strand below the web.
        d.line((4,0,4,45),45)
        d.line((5,33,5,38),59)
        d.point((3,36),9)
        for x in (0,7):
            for v in (41,44,48,51):
                d.line((x,v,3,46),32)
        d.ellipse((1,41,6,48),32)
        d.ellipse((2,42,5,47),21)
        d.box(3,43,2,2,23)
        d.box(1,47,6,5,32)
        d.point((3,50),6)
        d.point((4,50),6)
        d.box(2,48,1,2,9)
        d.box(5,48,1,2,9)
        # Knotted bark and the mossy walking edge of the fallen branch.
        flat = ('lhlhhlll','mgmmmllm','gggmgmgg','poogbggb',
                'booobpoo','wbppobbb','bwwbbwww','wwwwwwww')
        standing = ('wppobgmw','wpoobgmw','wpobbglm','wbpbbolm',
                    'wbppbogw','wbbobogw','wpobbbgw','wppbbggw')
        pivot = ('wlmmlhlh','gbpppoml','wpooobgm','wpobpobb',
                 'wpoooobb','wbpoobww','wwbbbwww','wwwwwwww')
        colours = dict(w=32,b=33,o=35,p=26,g=50,m=52,l=53,h=54)
    else:
        # Thin twine under the hinge, double bow at paw height.
        d.line((4,2,4,43),13,2)
        d.line((4,2,4,43),9)
        d.box(2,2,6,3,13)
        d.box(3,3,5,1,26)
        d.point((4,4),8)
        for x in (0,7):
            d.line((x,53,4,45,x,42,x,46,4,45),1,4)
        for x in (0,7):
            d.line((x,53,4,45,x,42,x,46,4,45),20,3)
            d.line((x,52,4,45,x,42,x,46,4,45),21,2)
            d.box(x,42,1,2,9)
        d.box(3,44,2,3,23)
        # A green lattice with blond strips of willow.
        flat = ('hhhhhhhh','pppppppp','wogghggw','wghhggow',
                'wgpphhgw','wpgggghw','mmmmmmmm','wwwwwwww')
        standing = ('wmmlgggw','wmmllggw','wmmlhlgw','wmmmlhlw',
                    'wmmgmlhw','wmmggmlw','wmmgggmw','wmmlgggw')
        pivot = ('wwwwwwww','woppppow','wphhhhpw','wphwwhpw',
                 'wphwwhpw','wphhhhpw','woppppow','wwwwwwww')
        colours = dict(w=48,b=49,o=25,p=26,g=50,m=51,l=52,h=8)
    slant = ('.....wph','....wphg','...wphgo','..wphgow',
             '.wphgow.','wphgow..','phgow...','hgow....')
    def tile(rows):
        return bytes(0 if p=='.' else colours[p] for row in rows for p in row)
    def cord(i):
        return rope.crop((0,i*8,8,i*8+8)).tobytes()
    return b''.join((tile(flat),cord(0),cord(4),cord(5),tile(standing),
                     tile(pivot),tile(slant),cord(6)))


def decorate(image, n):
    """Bake the resting spring and supports, return break, recoil and bridge cells."""
    d = Painter(image)
    stem(d,n)
    base(d,n)
    cap = image.crop((144,696,176,704))
    recoil = cap.copy()
    spring(cap,n,False)
    spring(recoil,n,True)
    image.paste(cap,(144,696))
    bg = image.crop((616,672,648,688))
    frames = bytearray()
    for phase in range(4):
        frame = bg.copy()
        crumble(frame,n,phase)
        frames.extend(cells(frame))
    frames.extend(cells(recoil))
    # The second bridge shares the first bridge's 16 foreground
    # characters and cord cels. Keep the same fork or trellis behind
    # the hanging parts when the player opens either crossing.
    anchors(d,n)
    if n in (1,4):
        x,y,w,h = (1240,552,80,88) if n==1 else (1264,464,48,120)
        image.paste(image.crop((x,y,x+w,y+h)),(x+2048,y))
    frames.extend(crossing(image,n))
    return bytes(frames)
