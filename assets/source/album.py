"""Stage 8e. Four 40 x 24 album pages and shared FCM inserts.

All the image data is generated in the same 48 colours as the postcards.
Only the small inserts change while a result is visible.
"""
import struct

from PIL import Image
import portraits
import sign_type
import title
from facades import Painter

WORLDS = ('WALD', 'HINTERHÖFE', 'STRASSE', 'GÄRTEN')
AWARDS = ('SAMTPFOTE', 'FISCHLIEBHABERIN', 'WIRBELWIND',
          'SCHATZJÄGERIN', 'NEUN LEBEN', 'PERFEKTER HEIMWEG')
HINTS = ('OHNE VERLETZUNG', 'ALLE FISCHE + GOLD', 'MAX. 90 SEKUNDEN',
         '4 GEHEIMRÄUME', 'OHNE LEBENSVERLUST', 'ALLES SAMMELN')
# The physical chapter records use three shared slot ranges. The eastern
# half of the old street is still present in storage, outside the camera.
GOLD = 3
EXTRA = {'5':'1f10101e01011e', '6':'0e10101e11110e', '7':'1f010204080808',
         '8':'0e11110e11110e', '9':'0e11110f01010e', ':':'000c0c000c0c00', ',':'00000000000c0c08'}


def totals(gen):
    result = []
    for name in ('wood', 'court', 'street_records', 'grove'):
        data = (gen/(name+'.bin')).read_bytes()
        record = data if name == 'street_records' else data[0xc74c:]
        seen = set()
        for i in record[96:104]:
            while i != 255:
                assert i not in seen and i < 46
                seen.add(i)
                i = record[112+i]
        fish, treats, coils = (len(seen.intersection(slots)) for slots in
                               (range(20), range(20,30), range(30,46)))
        result.append((fish, coils, treats, GOLD))
    assert 0 < sum(map(sum, result)) <= 255
    return result


def text(d, x, y, string, colour=9, step=6):
    for char in string:
        if char in EXTRA:
            for j, bits in enumerate(bytes.fromhex(EXTRA[char])):
                for i in range(5):
                    if bits & (16 >> i):
                        d.point((x+i, y+j), colour)
        else:
            title.label(d, x, y, char, colour)
        x += step


def paw(d, x, y, light):
    edge, fur, shine = (25, 47, 9) if light else (1, 3, 31)
    for dx, dy in ((1,5), (5,2), (9,2), (13,5)):
        d.ellipse((x+dx-1, y+dy, x+dx+1, y+dy+4), edge)
        d.ellipse((x+dx-1, y+dy, x+dx+1, y+dy+3), fur)
        d.point((x+dx, y+dy), shine)
    for row, w in enumerate((2,4,4,5,5,5,4)):
        d.box(x+7-w, y+8+row, 2*w+1, 1, edge if row==6 else fur)
    d.box(x+6, y+8, 3, 1, shine)
    d.box(x+6, y+14, 3, 1, 1)


def medal(d, x, y, i, lit):
    # A different enamel colour for each ribbon. Unwon rosettes retain
    # their silhouette and a central recess in place of the gold star.
    ribbon, dark = ((6, 20), (45, 43), (19, 17), (47, 25), (37, 28), (42, 44))[i]
    if not lit:
        ribbon, dark = 31, 3
    for u in (x+3, x+9):
        d.box(u, y+8, 4, 7, dark)
        d.box(u, y+11, 2, 4, ribbon)
        d.point((u+(3 if u==x+3 else 0),y+14), 2)
    for r, c in enumerate((25, 8, 23, 25) if lit else (1, 31, 3, 2)):
        d.ellipse((x+2+r, y+r, x+13-r, y+11-r), c)
    if lit:
        for j, bits in enumerate((4,4,31,14,10)):
            for k in range(5):
                if bits & 1<<k:
                    d.point((x+6+k, y+3+j), 9)
        d.point((x+4, y+2), 42)
    else:
        d.box(x+6, y+5, 4, 2, 3)


def icon(d, x, y, row):
    b = d.box
    if row in (0,3):
        body, under, edge = (45, 44, 43) if row==0 else (8, 23, 22)
        d.polygon([(x+7,y-3),(x+11,y-5),(x+11,y+4),(x+7,y+1)], edge)
        d.polygon([(x-2,y-2),(x+1,y-6),(x+5,y-3)], edge)
        d.ellipse((x-8,y-4,x+7,y+4), under)
        d.ellipse((x-7,y-4,x+5,y+1), body)
        b(x-5,y-2,2,2,1)
        b(x-1,y-3,4,1,42)
        b(x+1,y+2,3,2,edge)
    elif row == 1:
        for k in range(4):
            u = x-7+k*4
            d.ellipse((u-1,y-5,u+4,y+5), outline=20)
            d.ellipse((u-1,y-6,u+4,y+4), outline=6)
            b(u+1,y-6,2,1,9)
    elif row == 2:
        for u,v,r in ((-5,-2,2),(-2,-5,2),(2,-5,2),(5,-2,2),(0,3,4)):
            d.ellipse((x+u-r,y+v-r,x+u+r,y+v+r), 25)
            d.ellipse((x+u-r,y+v-r,x+u+r,y+v+r-1), 7)
            b(x+u-1,y+v-r,2,1,8)
    elif row == 4:
        d.ellipse((x-6,y-6,x+6,y+5), 26)
        b(x-6,y,13,6,26)
        d.ellipse((x-4,y-4,x+4,y+4), 1)
        b(x-4,y,9,6,1)
        b(x-7,y+5,15,2,25)
        b(x-3,y-1,2,2,47)
        b(x+1,y-1,2,2,47)
    elif row == 5:
        for j, w in enumerate((5,6,7,7,7,6,5,4,3,2,1)):
            b(x-w,y-5+j,2*w+1,1,6 if j<3 else 21 if j<8 else 20)
        b(x-1,y-5,3,1,2)
        b(x,y-4,1,1,2)
        b(x-5,y-3,3,1,9)
    else:
        d.ellipse((x-6,y-6,x+6,y+6), 47)
        d.ellipse((x-4,y-4,x+4,y+4), 1)
        b(x,y-3,1,4,9)
        b(x,y,3,1,9)


def page(world, counts, total):
    image = Image.new('L', (320,192), 1)
    d = Painter(image)
    b = d.box
    for x,y,r in ((10,7,1),(57,6,1),(68,23,2),(77,10,0),(85,31,1),(94,14,0)):
        for u in (x, 319-x):
            title.star(d,u,y,r)
    caption = f'KAPITEL {world} / 4'
    text(d, 161-4*len(caption), 5, caption, 47, 8)
    for x in (100, 220):
        title.star(d,x,8,2)
    # Match the chapter-card capitals and both original faces.
    name = Image.new('L', (320,64), 1)
    sign_type.lettering(Painter(name), WORLDS[world-1])
    image.paste(name.crop((86,20,234,41)), (86,15))
    for x in (6,162):
        b(x,42,152,125,25)
        b(x+1,43,150,123,8)
        b(x+2,44,148,121,2)
        b(x+4,164,144,1,3)
        for u in (x,x+149):
            for v in (42,164):
                b(u,v,3,3,1)
    portraits.stamp(d, 33, 2)
    portraits.stamp(d, 284, 1, True)
    for x,y,s in ((98,40,'ERGEBNIS'),(224,40,'IM KAPITEL')):
        w = len(s)*7
        b(x-w//2-6,y-2,w+10,11,1)
        text(d,x-w//2,y,s,47,7)
    for i, label in enumerate(('FISCHE', 'SPIRALEN', 'BISKUITS', 'GOLDFISCHE',
                               'GEHEIMRAUM', 'VERLETZUNGEN', 'RESTZEIT')):
        y = 56+16*i
        icon(d, 20, y+3, i)
        text(d, 34, y, label, 41)
        if i < 4:
            text(d, 121, y, '/', 11)
            text(d, 129, y, str(counts[i]), 10, 8)
        if i==6:
            text(d, 121, y, ':', 8)
    b(168,99,138,1,31)
    text(d, 175,104,'HEIMWEG',47,7)
    text(d,257,104,'/',11)
    text(d,265,104,str(total),10,8)
    for i in range(6):
        medal(d,168,48+i*16+16*(i//3),i,False)
    for i in range(5):
        paw(d,16+i*24,171,False)
    for x in (140,224):
        b(x,174,1,10,31)
    text(d,153,176,'← → TIPPS',45,7)
    text(d,236,176,'FEUER 1 →',47,8)
    return image


def build(gen):
    counts = totals(gen)
    inserts = []
    def cells(im):
        return [im.crop((x,y,x+8,y+8)).tobytes() for y in range(0,im.height,8)
                for x in range(0,im.width,8)]
    def strip(string):
        im = Image.new('L',(8*len(string),8),2)
        text(Painter(im), 1, 0, string, 8, 8)
        inserts.extend(cells(im))
    strip('0123456789 JA NEIN')
    for i in range(6):
        im = Image.new('L',(16,16),2)
        medal(Painter(im),0,0,i,True)
        inserts.extend(cells(im))
    # Paw rows are anchored on the last three tile rows of the page.
    im = Image.new('L',(16,24),1)
    paw(Painter(im),0,3,True)
    inserts.extend(cells(im))
    assert len(inserts) == 48
    strip(':,')
    ids = {}
    def tile(pix):
        return 0x1000+len(inserts)+ids.setdefault(pix,len(ids))
    maps = bytearray()
    for world, goal in enumerate(counts,1):
        maps.extend(struct.pack('<960H', *(tile(p) for p in cells(page(world, goal, sum(map(sum, counts)))))))
    lines = []
    for group in (AWARDS, HINTS):
        for string in group:
            assert len(string)<=18
            im = Image.new('L',(112,16),2)
            text(Painter(im),0,5,string,9 if group==AWARDS else 45)
            lines.append([tile(p) for p in cells(im)])
    # Replace the chapter number, leaving the world name in place, if
    # writes failed. Use the same height and alignment as the caption.
    warning = Image.new('L', (112,16), 1)
    text(Painter(warning), 17, 5, 'NUR IM RAM', 6, 8)
    warning_words = [tile(p) for p in cells(warning)]
    # Race numbers use the same opaque ground as the existing results.
    variants = []
    for label, colour in (('OHNE ZEITLIMIT', 45), ('ZEIT          ', 41),
                          ('BESTE         ', 47), ('GANZER HEIMWEG', 41),
                          ('NEUE BESTZEIT ', 47)):
        im = Image.new('L', (112, 8), 2)
        text(Painter(im), 1, 0, label, colour, 8)
        variants.extend(tile(p) for p in cells(im))
    (gen/'time-labels.bin').write_bytes(struct.pack('<70H', *variants))
    atlas = b''.join(inserts)+b''.join(ids)
    data = bytes(1792)+maps+atlas
    assert len(data) < 65536 and len(atlas) <= 65536, len(data)
    assert min(atlas)>0
    (gen/'album.bin').write_bytes(data)
    # Each toggle replaces two rows of 14 map words per award.
    asm = ['albumFish:', ' .byte '+','.join(str(r[0]) for r in counts),
           'albumTargets:', ' .byte '+','.join(str(sum(r)) for r in counts),
           '.label ALBUM_TOTAL = '+str(sum(map(sum,counts))),
           '.label ALBUM_GOLD = '+str(GOLD), 'albumText:']
    asm += [' .word '+','.join(map(str,row)) for row in lines]
    asm += ['albumWarning:', ' .word '+','.join(map(str,warning_words))]
    (gen/'album.inc').write_text('\n'.join(asm)+'\n', encoding='ascii')
    print(f'Album: {len(atlas)//64} tiles, {len(data)} bytes. Targets {counts}')
