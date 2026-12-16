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



