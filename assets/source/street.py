from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
C=['110f26','211934','393052','56416a','90608a','c97888','f39381','ffbb82','ffe8a0','fff6df','e3ced1','977a87','65485a','382737','4ccffd','1b669c','213957','386079','58a399','98db9c','a73551','e44f50','ff9154','ffce49','805056','b16a57','de9367','694262','9d5270','d77471','46345d','74507a']
pal=[int(s[i:i+2],16) for s in C for i in [0,2,4]]
def new(w,h,c=0):
 a=Image.new('P',(w,h),c);a.putpalette(pal);return a
def use(a):
 global d,r,l,p
 d=ImageDraw.Draw(a);r=d.rectangle;l=d.line;p=d.polygon
def put(a,x,y):
 im.paste(a,(x,y),a.convert('L').point(lambda k:255 if k else 0))
def save(a,name,z=1):
 a.resize((a.width*z,a.height*z),0).save(name+'.png')
Path('palette.bin').write_bytes(bytes((x%16)*16+x//16 for j in range(3) for x in pal[j::3]))
sprites=[]
for flip in range(2):
 for f in range(5):
  a=new(24,24);use(a)
  if f<4:
   t=int(f==1)
   for col,w in [(1,5),(12,3)]:
    l([(8,16),(4,15),(2,12),(2,7+t*2)],col,w)
   l((1,8+t*2,1,12),11)
   for x,k in [(7,-1),(10,1),(14,-1),(17,1)]:
    j=(2*k if f==1 else -k if f==0 else 0)
    y=20 if f==2 else 23
    l((x,17,x+j,y-1),1,4);l((x,17,x+j,y-1),10 if k<0 else 9,2);l((x+j,y-1,x+j+1,y-1),12)
   d.ellipse((4,11+t,19,20+t),9,1);d.ellipse((6,12+t,12,16+t),10)
   p([(9,7+t),(9,1+t),(14,4+t),(17,4+t),(21,1+t),(22,12+t),(19,16+t),(16,19+t),(11,17+t),(8,13+t)],9,1)
   p([(10,3+t),(14,6+t),(10,8+t)],12);p([(20,3+t),(17,6+t),(20,9+t)],12)
   d.ellipse((10,6+t,20,14+t),12);p([(16,7+t),(13,14+t),(20,14+t)],9)
   for x in [12,18]:
    r((x,9+t,x+1,11+t),1);l((x,10+t,x,11+t),14);d.point((x,9+t),9)
   l((15,12+t,16,12+t),13);l((12,15+t,15,16+t),10)
   if f==3:
    r((16,15,23,19),1);r((16,16,22,18),9);l((21,16,21,18),12)
    for i in range(3):l((21-i,8+i*2,23-i,10+i*2),8)
  else:
   l([(7,20),(2,20),(1,17),(4,16)],6)
   d.ellipse((4,12,18,22),1);d.ellipse((5,13,17,20),3)
   d.ellipse((11,10,17,16),1);d.ellipse((12,11,16,15),5)
   p([(15,15),(18,14),(23,20),(14,21)],1);l((17,17,19,16),23,2)
   r((21,19,22,20),5);l((8,22,10,22),6);l((15,22,17,22),6)
  sprites.append(a.transpose(0) if flip else a)
Path('actors.bin').write_bytes(b''.join(a.tobytes() for a in sprites))
sheet=new(120,48)
for n,a in enumerate(sprites):sheet.paste(a,(24*(n%5),24*(n//5)))
save(sheet,'Figuren',6)
tiles=[]
def tile(a):
 b=a.tobytes()
 if b not in tiles:tiles.append(b)
 return tiles.index(b)
def cells(a):
 return [tile(a.crop((x,y,x+8,y+8))) for y in range(0,a.height,8) for x in range(0,a.width,8)]
font=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',10)
# binary font mask
def letter(c):
 a=new(8,8,1);m=Image.new('1',(8,8));ImageDraw.Draw(m).text((1,-2),c,font=font,fill=1);a.paste(9,(0,0,8,8),m);return tile(a)
messages=['AMI  HEIMWEG    FEUER ZUM START','AMI     FISCH       STRASSE   /4','ZU HAUSE!    FEUER FUER NOCH MAL','OH NEIN!    FEUER FUER NEUSTART']
with open('hud.asm','w') as o:
 for i,s in enumerate(messages+['0123456789']):
  print('msg%d: .byte '%i+','.join(str(letter(c)) for c in (s if i==4 else s.center(40))),file=o)
heart=new(8,8,1);use(heart);p([(0,2),(2,1),(4,3),(6,1),(7,2),(7,4),(4,7),(0,4)],21);d.point((2,2),9)
with open('hud.asm','a') as o:print('.label HEART =',tile(heart),file=o)
fish=new(16,8,4);use(fish);p([(0,1),(5,3),(9,0),(13,1),(15,4),(11,7),(6,6),(5,5),(0,7)],23);l((7,2,11,1),9);d.point((12,3),1)
ft=cells(fish)
levels=[[(8,17,18),(20,28,14),(31,37,18)],[(5,11,19),(14,20,15),(24,30,11)],[(6,12,17),(16,23,13),(27,34,17)],[(6,13,18),(16,22,14),(25,31,18)]]
maps=[]
atlas=new(320,800)
for n,plats in enumerate(levels):
 im=new(320,200,1);use(im)
 for i,c in enumerate([30,3,31,4,5,6,7,7,7,6,6,6]):r((0,8+i*8,319,15+i*8),c)
 for x,y in [(15,20),(90,27),(142,12),(269,19),(306,29)]:
  l((x-1,y,x+1,y),8);l((x,y-1,x,y+1),8)
 x=[208,64,160,240][n];d.ellipse((x,32,x+31,63),8)
 for x in range(0,320,16):
  y=64+((x//16+n)%4)*8;r((x,y,x+15,111),4)
  for yy in range(y+4,108,8):r((x+3,yy,x+4,yy+2),6);r((x+10,yy,x+11,yy+2),5)
 for x in range(0,320,64):
  i=x//64+n;y=80+16*(i%3);wall=[27,30,24][i%3]
  r((x,y,x+63,175),wall);r((x,y,x+63,y+7),1);r((x,y,x+63,y+1),11)
  r((x+8,y-8,x+15,y-1),2)
  for xx in range(x+8,x+64,24):
   for yy in range(y+16,168,32):
    r((xx,yy,xx+15,yy+23),1);r((xx+2,yy+2,xx+13,yy+20),[7,17,22][i%3])
    l((xx+7,yy,xx+7,yy+20),2,2);l((xx,yy+8,xx+15,yy+8),2,2);l((xx,yy+23,xx+15,yy+23),11)
 for x in [32,248]:
  r((x+3,104,x+4,175),1);r((x,96,x+7,111),1);r((x+1,98,x+6,107),23);r((x+2,99,x+5,105),9)
 for x in range(0,320,8):
  r((x,176,x+7,183),2);r((x,176,x+6,181),11);l((x,176,x+6,176),9)
  if x%32<16:l((x,193,x+7,193),25,2)
 for x in [[208],[8],[280],[56]][n]:
  r((x+12,136,x+19,175),13);r((x+13,136,x+15,175),24)
  d.ellipse((x,119,x+31,150),1);d.ellipse((x+1,114,x+30,145),16)
  d.ellipse((x+3,113,x+25,134),17);d.ellipse((x+5,113,x+18,125),18)
  for u,v in [(8,117),(14,121),(20,131),(9,134),(24,123)]:l((x+u,v,x+u+2,v-1),19)
  r((x+6,166,x+25,175),20);r((x+4,165,x+27,168),25);l((x+5,165,x+26,165),7)
 for lo,hi,y in plats:
  for x in range(lo*8,hi*8,8):
   yy=y*8;r((x,yy,x+7,yy+7),1);r((x,yy,x+7,yy+5),21 if x%16 else 9);l((x,yy+5,x+7,yy+5),20 if x%16 else 10)
 if n==3:
  r((272,128,311,175),1);r((276,132,307,175),25);r((279,135,304,154),8)
  l((291,135,291,154),24,2);l((279,145,304,145),24,2);r((301,161,304,164),23)
  p([(286,163),(288,161),(292,164),(296,161),(298,163),(292,170)],20)
 x=[216,144,192,168][n]
 r((x,176,x+23,183),16);r((x,177,x+23,179),15)
 l((x+1,176,x+22,176),14);l((x+4,177,x+9,177),9);l((x+14,179,x+20,179),14)
 for j in [2,10,18]:l((x+j,182,x+j+2,182),17)
 m=cells(im);maps+=m
 a,b,y=plats[1];im.paste(fish,(a*8+16,y*8-16));put(sprites[0],8,152);put(sprites[9],120,152);put(sprites[4],224,152)

 atlas.paste(im,(0,n*200))
 print(n,len(tiles))
with open('hud.asm','a') as o:
 for name,v in [('lefts',[a*4 for q in levels for a,b,y in q]),('rights',[b*4 for q in levels for a,b,y in q]),('tops',[y*8 for q in levels for a,b,y in q]),('fishX',[(q[1][0]+2)*4 for q in levels]),('fishY',[q[1][2]*8-16 for q in levels]),('fishTiles',ft)]:
  print(name+': .byte '+','.join(map(str,v)),file=o)
save(atlas,'Strasse',2)
Path('maps.bin').write_bytes(bytes(maps));Path('tiles.bin').write_bytes(b''.join(tiles))
assert len(tiles)<=208



