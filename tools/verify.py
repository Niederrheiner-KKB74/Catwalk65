from py65.devices.mpu6502 import MPU
from pathlib import Path
from PIL import Image
from struct import unpack
from verify_loader import assets, boot, symbols
s=symbols()
files=assets()
tiles=files['L1GFX']
world=files['L1MAP']
atlas=range(0x1000,0x1000+len(tiles)//64)
dynamic=range(0x1d0,0x200)
assert len(world)==16000 and len(atlas)>256
assert all(i in atlas for i in unpack('<8000H',world))
def page(room):
 return b''.join(world[y*640+room*80:y*640+room*80+80] for y in range(25))
class Ram(list):
 def __setitem__(self,k,v):
  super().__setitem__(k,v)
  if k==0xd705:
   j=self[0xd701]*256+v
   if j==s['clear']:return
   assert j in (s['job'],s['mapJob'],s['pageJob'],s['tileJob'])
   assert self[j:j+3]==[10,0,0] and self[j+11:j+13]==[0,0]
   w=lambda a:self[j+a]+256*self[j+a+1]
   n,b,t=w(3),w(5)+(self[j+7]<<16),w(8)+(self[j+10]<<16)
   if j==s['mapJob']:
    assert n==80 and 0x50000<=b<=0x50000+len(world)-80 and 0x4000<=t<=0x47d0-80
   if j==s['pageJob']:
    assert (n,b,t)==(2000,0x4000,0x3000)
   if j==s['tileJob']:
    assert n==64 and b%64==t%64==0 and t//64 in dynamic
    assert b//64 in atlas or b//64 in dynamic
   if j==s['job']:
    assert n==576 and t==0x3c00
   self[t:t+n]=self[b:b+n]
m=Ram(boot(files,s))
cpu=MPU(memory=m)
def call(name):
 cpu.pc=s[name];cpu.stPushWord(0xffe)
 for _ in range(90000):
  cpu.step()
  if cpu.pc==0xfff:return
 raise RuntimeError(hex(cpu.pc))
def get(k):return m[s[k]]
def tick(k):
 m[s['keys']]=k;call('tick')
def snap():
 call('render')
 a=Image.new('P',(320,200))
 pal=Path('gen/palette.bin').read_bytes()
 a.putpalette(bytes(x%16*16+x//16 for i in range(32) for x in pal[i::32]))
 for i in range(1000):
  j=0x3000+i*2
  word=m[j]+256*m[j+1]
  assert word in atlas or word in dynamic
  t=word*64
  for y in range(8):
   for x in range(8):a.putpixel((i%40*8+x,i//40*8+y),m[t+y*8+x])
 return a
assert bytes(m[8197:8202])==b'\x9e8448'
cpu.pc=s['game_start']
def until_loop():
 for _ in range(120000):
  cpu.step()
  if cpu.pc==s['loop']:return
 raise RuntimeError(hex(cpu.pc))
until_loop()
assert get('state')==0
def frame(joy,pot):
 m[0xdc00]=joy;m[0xd419]=pot;m[0xd012]=248
 cpu.step();m[0xd012]=249
 until_loop()
frame(239,255)
assert get('state')==1
frame(255,0)
assert get('feet')==165
frame(255,255)
call('reset');tick(0)
a=snap();a.resize((960,600),0).save('Heimweg.png')
for i in range(1300):
 tick(8+16*(i%9==0)+int(get("rx")==[98,62,86,74,106,66,90,78][get("room")]))
 if get('state')!=1:break
print(i,get('state'),get('room'),get('hp'))
assert get('state')==2 and get('hp')==3
tick(0);tick(16)
assert get('room')==0
for i in range(700):
 tick(8)
 if get('state')!=1:break
assert get('state')==3
tick(0);tick(16)
# Cross all seven boundaries and collect all eight fish without losing a heart.
jumps=[(16,58),(14,36),(14,40,80),(16,40),(18,46,86),(14,36),(16,60),(22,44,76)]
views=Image.new("RGB",(640,800))
for room in range(8):
 assert get('room')==room
 assert bytes(m[0x4000:0x47d0])==page(room)
 for x in range(148 if room!=7 else 136):
  tick(8+int(x in jumps[room])+16*(x%9==0))
  if x==46:
   views.paste(snap(),(320*(room%2),200*(room//2)))
   assert m[0x3042]==m[s['msg4']+room+1] and m[0x3046]==m[s['msg4']+8]
 print(room,get('score'),get('hp'))
 assert get('score')==room+1 and get('hp')==3
assert get('state')==2
views.save('Street.png')
views.resize((1280,1600),0).save('Spielbilder.png')
print('Eight fish, full health, goal and restart OK')

# Inspect every actual DMA pose across four jumps, including the landing.
def pose():
 call('render')
 ptr=m[s['src']]+256*m[s['src']+1]
 assert bytes(m[0x3c00:0x3e40])==bytes(m[ptr:ptr+576])
 return ptr
def address(i):
 if i<10:return 0x8000+i*576
 if i<20:return 0xa800+(i-10)*576
 return s['tuck']+(i-20)*576
for i in [2,10,11,12,13,14,20]:
 a,b=address(i),address(i+1 if i==20 else i+5)
 assert all(m[a+y*24+x]==m[b+y*24+23-x] for x in range(24) for y in range(24))
for key,left,vertical in [(8,0,0),(4,1,0),(0,0,1),(0,1,1)]:
 call('reset');tick(0)
 m[s['rx']]=26 if key==4 else 0
 m[s['face']]=left*5
 for t in range(27):
  tick(key+(32 if t==0 else 0))
  if t<9:i=10+vertical+5*left
  elif t<14:i=20+left if vertical else 2+5*left
  elif t<22:i=12+vertical+5*left
  elif t<26:i=14+5*left
  else:i=5*left
  if t<26:assert pose()==address(i),(key,t,i)
  else:assert pose() in [address(i),address(i+1)]
call('reset');tick(0);tick(5)
assert pose()==address(16)
tick(8);assert pose()==address(10)
tick(0);assert pose()==address(11)
tick(16);call('render')
assert m[0x3c00+10*24+21]==8 and get('attack')
print('Jump, turn, wall, air attack, mirror and landing OK')

call('reset');tick(0)
m[s['rx']]=61
m[s['feet']]=144
tick(8)
assert not get('grounded')
for _ in range(4):tick(0)
assert pose()==address(13)
tick(8)
assert pose()==address(12)
print('Walk-off and fall OK')


# Pixel oracle independent of the compositor: decode the disk map, then
# paste an indexed pose at the native coordinates, respecting transparency.
def background(room):
    expected = Image.new('L', (320, 200))
    for k, word in enumerate(unpack('<1000H', page(room))):
        off = (word - 0x1000)*64
        glyph = Image.frombytes('L', (8, 8), tiles[off:off+64])
        expected.paste(glyph, (8*(k % 40), 8*(k // 40)))
    return expected


def overlay(canvas, data, x, y):
    actor = Image.frombytes('L', (24, 24), data)
    canvas.paste(actor, (x, y), actor.point(lambda i: 255 if i else 0))


def compare(canvas):
    actual = snap()
    assert actual.tobytes()[8*320:] == canvas.tobytes()[8*320:]
    assert bytes(m[0x4000:0x47d0]) == page(get('room'))
    return bytes(m[0x3000:0x3050])


call('reset')
tick(0)
high = False
icons = (Path(__file__).resolve().parents[1]/'src/street/tiles.bin').read_bytes()
for room in range(8):
    m[s['room']] = room
    call('enter')
    m[s['rats']:s['rats']+2] = [255, 255]
    expected = background(room)
    overlay(expected, files['ACTORS'][:576], 0, 152)
    for part in range(2):
        data = icons[(31+part)*64:(32+part)*64]
        icon = Image.frombytes('L', (8, 8), data)
        x = m[s['fishX']+room]*2+part*8
        y = m[s['fishY']+room]
        expected.paste(icon, (x, y), icon.point(lambda i: 0 if i == 4 else 255))
    compare(expected)
    m[s['got']] = 1
    # Pose at both sides and on every two-pixel shift. Include cells where
    # low bytes alias the HUD, and a full high-index tile under the actor.
    for x in (0, 65, 98, 147):
        m[s['rx']] = x
        m[s['feet']] = 175
        expected = background(room)
        overlay(expected, files['ACTORS'][:576], x*2, 151)
        compare(expected)
        high |= any(word >= 0x1100 for i, word in enumerate(unpack('<1000H', page(room)))
                    if 18 <= i//40 < 22 and 0 <= i%40-x//4 < 4)
assert high

# Walking into the centre of each puddle costs one heart. Invulnerability
# must protect the next frame as well, even in the final street.
for room in range(8):
    call('reset')
    m[s['room']] = room
    call('enter')
    m[s['rats']:s['rats']+2] = [255, 255]
    m[s['rx']] = m[s['water']+room]+6
    tick(0)
    tick(0)
    assert get('hp') == 2 and get('hurt')
print('Eight fish overlays, removal and puddle damage OK')
call('reset')
m[s['room']] = 7
call('enter')
m[s['got']] = 1
# Both rats and Ami can occupy the same cell. Order is rat 1, rat 0, Ami.
m[s['rats']:s['rats']+2] = [86, 93]
m[s['rx']] = 89
m[s['feet']] = 176
expected = background(7)
for frame, x in [(4, 93), (9, 86), (0, 89)]:
    overlay(expected, files['ACTORS'][frame*576:(frame+1)*576], 2*x, 152)
compare(expected)
# At the apex on the 88-pixel awning the source begins above the display.
m[s['room']] = 1
call('enter')
m[s['got']] = 1
m[s['rats']:s['rats']+2] = [255, 255]
m[s['rx']] = 100
m[s['feet']] = 88
call('render')
hud = bytes(m[0x3000:0x3050])
for t in range(12):
    tick(32 if not t else 0)
    expected = background(1)
    ptr = address(11 if t < 9 else 20)
    overlay(expected, bytes(m[ptr:ptr+576]), 200, get('feet')-24)
    assert compare(expected) == hud
assert get('feet') == 22
assert bytes(m[0x40000:0x40000+len(tiles)]) == tiles
assert bytes(m[0x50000:0x50000+len(world)]) == world
print('Full-word background, edges, overlap, high tiles, clipped apex and HUD OK')
