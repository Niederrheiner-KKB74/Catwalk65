"""Indexed 24x24 FCM poses. Coordinates are native pixels. No resampling."""
from pathlib import Path
from PIL import Image, ImageDraw
import sys

out = Path(sys.argv[1])
original = (out/'actors.bin').read_bytes()[:5760]
palette = (out/'palette.bin').read_bytes()
rgb = bytes(v%16*16+v//16 for i in range(32) for v in palette[i::32])
ink = dict(zip('#wscbne.', [1,9,10,11,12,13,14,0]))
# Ears, seal mask, white blaze and blue eyes
head = [
 '#..........#.',
 '#b#.......#b#',
 '#bb#######bb#',
 '#bcswwwwscbb#',
 '#scbbbbbbbcw#',
 '#wbbbbwwbbbw#',
 '#wbb#bwwb#bb#',
 '#wbwebwwbewb#',
 '#wb#ebwwbe#b#',
 '#wwbwwnnwwbw#',
 '.#wwwwwwwww#.',
 '..#swwwwww#..',
 '...##swww#...',
 '.....####....']
def cat(kind):
    a=Image.new('P',(24,24));a.putpalette(rgb)
    d=ImageDraw.Draw(a)
    def limb(points,colour=9,tail=False):
        for width,c in [(5 if tail else 4,1),(3 if tail else 2,colour)]:
            d.line(points,c,width,joint='curve')
            for x,y in points:
                k=width//2
                d.ellipse((x-k,y-k,x+k-1+(width%2),y+k-1+(width%2)),c)
        x,y=points[-1]
        if tail: d.line((x-1,y,x,y),11)
        else: d.line((x-1,y,x,y),12)
    def face(x,y,tilt):
        for yy in range(24):
            for xx in range(24):
                u,v=xx-x-6,yy-y-6
                i=6+round(.96*u+.28*tilt*v)
                j=6+round(.96*v-.28*tilt*u)
                if 0<=i<13 and 0<=j<14 and head[j][i]!='.':
                    a.putpixel((xx,yy),ink[head[j][i]])
    def body(x,y,u,v):
        for k,c in [(5,1),(4,9)]:
            for i in range(11):
                h=x+(u-x)*i//10;w=y+(v-y)*i//10
                d.ellipse((h-k,w-k,h+k,w+k),c)
        d.ellipse((x-3,y-3,x+2,y+1),10)
        d.line((x-2,y+2,u,v+3),10)
    if kind=='rise':
        limb([(7,16),(3,15),(2,11),(3,9)],12,True)
        limb([(10,15),(10,20),(8,22)],10)
        body(8,16,15,10)
        limb([(8,16),(6,20),(3,22)])
        limb([(15,13),(19,12),(22,9)])
        face(9,2,-1)
    if kind=='reach':
        limb([(11,16),(6,19),(3,16),(3,12)],12,True)
        limb([(14,15),(16,19),(15,22)],10)
        body(11,16,13,9)
        limb([(10,16),(9,20),(8,22)])
        limb([(15,12),(19,9),(20,4)])
        face(6,1,0)
    if kind=='crest':
        limb([(7,13),(3,11),(2,7),(4,5)],12,True)
        limb([(10,13),(12,17),(10,18)],10)
        body(8,13,16,13)
        limb([(7,14),(6,17),(4,18)])
        limb([(16,14),(19,17),(22,17)])
        face(10,3,0)
    if kind=='fall':
        limb([(7,11),(4,8),(4,4),(7,2)],12,True)
        limb([(8,11),(6,14),(3,14)],10)
        limb([(15,15),(15,19),(16,21)],10)
        body(8,10,15,15)
        limb([(7,10),(4,11),(2,10)])
        limb([(15,16),(19,20),(22,21)])
        face(9,6,1)
    if kind=='dive':
        limb([(10,8),(6,6),(6,3),(9,2)],12,True)
        limb([(14,10),(17,6),(17,3)],10)
        body(11,8,13,15)
        limb([(10,9),(7,9),(4,7)])
        limb([(11,15),(9,20),(8,22)],10)
        limb([(15,15),(18,20),(19,22)])
        face(6,7,1)
    if kind=='tuck':
        limb([(11,15),(6,16),(3,13),(3,10)],12,True)
        body(11,14,14,12)
        limb([(10,15),(9,18),(11,19)])
        limb([(15,13),(17,16),(19,15)])
        face(7,2,0)
    if kind=='land':
        limb([(7,18),(3,17),(2,13),(3,10)],12,True)
        body(8,17,15,18)
        limb([(7,18),(6,21),(8,22)])
        limb([(16,18),(18,21),(21,22)])
        face(10,6,0)
    return a

names=['rise','reach','fall','dive','land','crest','tuck']
poses={name:cat(name) for name in names}
def data(name,side):
    a=poses[name]
    return (a.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if side else a).tobytes()
base=bytearray(original)
for side in range(2):
    k=(2+5*side)*576
    base[k:k+576]=data('crest',side)
(out/'actors.bin').write_bytes(base)
(out/'air.bin').write_bytes(b''.join(data(name,side) for side in range(2) for name in names[:5]))
(out/'tuck.bin').write_bytes(data('tuck',0)+data('tuck',1))
sheet=Image.new('P',(24*5,48),2);sheet.putpalette(rgb)
for row,seq in enumerate([['rise','crest','fall'],['reach','tuck','dive']]):
    for i,name in enumerate(['stand']+seq+['land']):
        a=Image.frombytes('P',(24,24),bytes(base[:576])) if not i else poses[name]
        sheet.paste(a,(24*i,24*row),Image.frombytes('L',a.size,a.tobytes()).point(lambda v:255 if v else 0))
sheet.resize((960,384),0).save(out/'Jump.png')
