from py65.devices.mpu6502 import MPU
from pathlib import Path
from PIL import Image
import re
s={a:int(b,16) for a,b in re.findall(r'\.label (\w+)=\$([a-f0-9]+)',Path('main.sym').read_text())}
class Ram(list):
 def __setitem__(self,k,v):
  super().__setitem__(k,v)
  if k==0xd705:
   j=self[0xd701]*256+v
   if j==s['clear']:return
   assert j in (s['job'],s['mapJob'])
   w=lambda a:self[j+a]+256*self[j+a+1]
   n,b,t=w(3),w(5),w(8)
   self[t:t+n]=self[b:b+n]
m=Ram([0]*65536);cpu=MPU(memory=m)
prg=Path('CATWALK.PRG').read_bytes()[2:];m[8193:8193+len(prg)]=prg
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
  assert m[j+1]==1
  t=0x4000+m[j]*64
  for y in range(8):
   for x in range(8):a.putpixel((i%40*8+x,i//40*8+y),m[t+y*8+x])
 return a
assert bytes(m[8197:8202])==b'\x9e8448'
cpu.pc=8448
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
for i in range(700):
 tick(8+16*(i%9==0)+int(get("rx")==[98,62,86,74][get("room")]))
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
views=Image.new("RGB",(640,400))
for room in range(4):
 assert get('room')==room
 for x in range(148 if room!=3 else 136):
  jump=x in [[22,57],[8,37],[11,41],[11,44]][room]
  tick(8+int(jump)+16*(x%9==0))
  if x==46:views.paste(snap(),(320*(room%2),200*(room//2)))
 print(room,get('score'),get('hp'))
assert get('score')==4 and get('state')==2
views.resize((1280,800),0).save('Spielbilder.png');print('OK')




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
