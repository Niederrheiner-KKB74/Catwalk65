#!/usr/bin/env python3
"""Ami, the player character of Catwalk65 (drawn by Claude, modelled on the owner's Ragdoll cat).

32x21 pixels = two 16-colour VIC-IV sprites side by side (16x21, 8 bytes per row,
left pixel in the high nibble, nibble 0 = transparent). Poses: stand, walk1-4, jump;
facing right (_r) and mirrored (_l). Every sprite block is 192 bytes (3x64) so that
sprite pointers (address/64) fit.

Writes build/gen/ami_sprites.inc (KickAssembler) and build/gen/ami_decoded.png
(sheet decoded back from the bytes, for checking).
Usage: python3 assets/source/ami.py [OUTDIR]
"""
import sys
from pathlib import Path
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / 'build/gen'
OUT.mkdir(parents=True, exist_ok=True)
from PIL import Image
W,H=32,21
PAL={'.':None,'K':(58,40,48),'W':(255,255,255),'C':(242,232,220),'S':(212,196,182),
     'E':(122,90,80),'M':(184,152,138),'P':(242,160,168),'B':(74,160,232),'D':(30,60,120),'L':(160,215,255),'N':(104,72,64),'T':(200,176,156)}

def build(legs, tail_dy=0, tail_dx=0, body_dy=0):
    """legs: list of (x0, [dx per row 14..19 or shorter])"""
    g=[['.']*W for _ in range(H)]
    def put(x,y,c):
        if 0<=x<W and 0<=y<H: g[y][x]=c
    def ell(cx,cy,rx,ry,c):
        for y in range(H):
            for x in range(W):
                if ((x+.5-cx)/rx)**2+((y+.5-cy)/ry)**2<=1: put(x,y,c)
    def tri(p,c):
        (ax,ay),(bx,by),(cx,cy)=p
        for y in range(H):
            for x in range(W):
                px,py=x+.5,y+.5
                d1=(px-bx)*(ay-by)-(ax-bx)*(py-by)
                d2=(px-cx)*(by-cy)-(bx-cx)*(py-cy)
                d3=(px-ax)*(cy-ay)-(cx-ax)*(py-ay)
                if not((d1<0 or d2<0 or d3<0) and (d1>0 or d2>0 or d3>0)): put(x,y,c)
    b=body_dy
    for (cx,cy,r) in [(8,12.5,2.6),(6,10.5,2.8),(4.6,8,3.0),(4.2,5.2,3.0),(5,3,2.2)]:
        k=(12.5-cy)/9.5  # tail moves more toward tip
        ell(cx+tail_dx*k,cy+b+tail_dy*k,r,r,'W')
    for (x,y) in [(7,6),(7,7),(8,8),(8,9),(7,10),(6,11),(7,5),(6,12),(9,12),(8,13),(6,9),(5,10),(4,8),(7,4),(6,7)]:
        yy=y+b
        if 0<=yy<H and g[yy][x]=='W': put(x,yy,'C')
    for (x,y) in [(7,8),(8,11),(7,12),(6,6)]:
        yy=y+b
        if 0<=yy<H and g[yy][x]=='C': put(x,yy,'S')
    for x0,dxs in legs:
        n=len(dxs)
        for i,dx in enumerate(dxs):
            y=14+b+i
            c='W' if i>=n-2 else ('T' if i>=1 else 'S')
            put(x0+dx,y,c); put(x0+dx+1,y,c)
    ell(14.5,12.5+b,8,4.6,'C')
    for x in range(8,22):
        if 0<=16+b<H and g[16+b][x]=='C': g[16+b][x]='S'
        if 0<=15+b<H and g[15+b][x]=='C' and x%4==1: g[15+b][x]='S'

    tri([(17.5,6+b),(18.5,0.8+b),(22.5,4+b)],'E')
    tri([(25,3.6+b),(29,0.8+b),(29.8,6.5+b)],'E')
    ell(23.5,9.2+b,6.4,5.6,'W')
    for p in [(19,3),(19,4),(28,3),(28,4)]: put(p[0],p[1]+b,'P')
    for (x,y) in [(18,12),(19,13),(20,13),(19,12)]: put(x,y+b,'C')
    for (x,y) in [(22,7),(23,7),(24,7),(25,7),(22,8),(23,8),(25,8),(22,9),(25,9),(22,10),(26,10),(22,11),(26,11),(23,12),(25,12),(24,6)]: put(x,y+b,'M')
    for (x,y) in [(24,8),(23,9),(24,9),(23,10),(24,10),(25,10),(23,11),(25,11)]: put(x,y+b,'N')
    for (x,y) in [(19,5),(20,5),(27,5),(28,5)]: put(x,y+b,'M')
    for ex in (20,26):
        put(ex,7+b,'D');put(ex+1,7+b,'D');put(ex,8+b,'D');put(ex+1,8+b,'L');put(ex,9+b,'B');put(ex+1,9+b,'B')
    put(24,10+b,'P'); put(24,11+b,'N'); put(24,12+b,'M'); 
    filled=[[g[y][x]!='.' for x in range(W)] for y in range(H)]
    for y in range(H):
        for x in range(W):
            if not filled[y][x]:
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    xx,yy=x+dx,y+dy
                    if 0<=xx<W and 0<=yy<H and filled[yy][xx]: g[y][x]='K';break
    for (x,y) in []:
        yy=y+b
        if 0<=yy<H and g[yy][x] in ('W','K','C','.'): g[yy][x]='S' if g[yy][x]!='.' else 'S'
    return g

Z=[0]*6
fwd=[0,0,0,1,1,1]; back=[0,0,0,-1,-1,-1]
frames={
 'stand': build([(8,Z),(11,Z),(18,Z),(21,Z)]),
 'walk1': build([(8,fwd),(11,back),(18,back),(21,fwd)],tail_dx=-1),
 'walk2': build([(8,[0]*7),(11,[0]*5),(18,[0]*5),(21,[0]*7)],body_dy=-1,tail_dy=-1),
 'walk3': build([(8,back),(11,fwd),(18,fwd),(21,back)],tail_dx=1),
 'walk4': build([(8,[0]*5),(11,[0]*7),(18,[0]*7),(21,[0]*5)],body_dy=-1,tail_dy=-1),
 'jump':  build([(8,[0,-1,-2,-3,-4]),(11,[0,-1,-2,-3]),(18,[0,1,2,3]),(21,[0,1,2,3,4])],body_dy=-2,tail_dy=1,tail_dx=-1),
}
def img(g,scale,bg=None):
    im=Image.new('RGBA',(W*scale,H*scale),bg or (0,0,0,0))
    px=im.load()
    for y in range(H):
        for x in range(W):
            c=PAL[g[y][x]]
            if c:
                for i in range(scale):
                    for j in range(scale): px[x*scale+i,y*scale+j]=c+(255,)
    return im
ORDER=['.','K','W','C','S','E','M','P','B','D','L','N','T']   # nybble value = index
NAMES={'.':'transparent','K':'Umriss','W':'Weiss','C':'Creme','S':'Schatten','E':'Ohren','M':'Maske','P':'Rosa','B':'Augenblau','D':'Augendunkel','L':'Augenlicht','N':'Maske dunkel','T':'Beine'}
BLOCK=192  # 21 rows * 8 bytes = 168, padded to 3*64 for sprite pointers
def half(g,x0):
    out=[]
    for y in range(H):
        for x in range(x0,x0+16,2):
            out.append(ORDER.index(g[y][x])<<4 | ORDER.index(g[y][x+1]))
    return out+[0]*(BLOCK-len(out))
def mirror(g): return [r[::-1] for r in g]
sprites=[]  # (label, bytes)
for d,fn in (('r',lambda g:g),('l',mirror)):
    for n,g in frames.items():
        gg=fn(g)
        sprites.append((f'ami_{n}_{d}_a',half(gg,0)))
        sprites.append((f'ami_{n}_{d}_b',half(gg,16)))
def swap(v): return ((v<<4)|(v>>4))&0xff
pal=[PAL[c] or (0,0,0) for c in ORDER]+[(0,0,0)]*(16-len(ORDER))
def emit(kick):
    L=[]; c=';' if not kick else '//'
    L.append(f"{c} Catwalk65 - Ami-Sprites fuer den MEGA65 (16-Farben-Sprites, je 16x21 Pixel)")
    L.append(f"{c} Jedes Bild = 2 Sprites nebeneinander: _a = linke Haelfte, _b = rechte Haelfte (X+16)")
    L.append(f"{c} _r = Blick nach rechts, _l = gespiegelt. Jeder Block 192 Bytes, auf 64 Bytes ausgerichtet.")
    L.append(f"{c} Sprite-Pointer = Adresse/64. Nibble-Wert 0 = transparent.")
    L.append(f"{c} Palette: 16 Eintraege, Werte fuer $D100/$D200/$D300 bereits nibble-getauscht (siehe ami_init_kick.asm).")
    al = '.align 64' if kick else '!align 63, 0'
    by = '.byte' if kick else '!byte'
    lab = (lambda s: s+':') if kick else (lambda s: s)
    for comp,i in (('r',0),('g',1),('b',2)):
        L.append(lab(f'ami_pal_{comp}'))
        L.append(f"    {by} "+', '.join(f'${swap(p[i]):02x}' for p in pal))
    L.append(f"{c} Farben: "+', '.join(f'{k}={NAMES[ch]}' for k,ch in enumerate(ORDER)))
    L.append('')
    L.append(f"    {al}")
    for name,b in sprites:
        L.append(lab(name))
        for r in range(0,BLOCK,8):
            L.append(f"    {by} "+', '.join(f'${v:02x}' for v in b[r:r+8]))
    return '\n'.join(L)+'\n'
(OUT/'ami_sprites.inc').write_text(emit(True))
# verification: decode bytes back to image
cols=[None]+[PAL[c] for c in ORDER[1:]]
s=6; per=len(frames)
im=Image.new('RGB',(per*(W*s+10)+10,2*(H*s+10)+10),(120,200,255))
px=im.load()
for idx in range(0,len(sprites),2):
    k=idx//2; row,colm=divmod(k,per)
    for h in (0,1):
        b=sprites[idx+h][1]
        for y in range(H):
            for xb in range(8):
                v=b[y*8+xb]
                for j,nyb in enumerate((v>>4,v&15)):
                    c=cols[nyb]
                    if c:
                        X=10+colm*(W*s+10)+(h*16+xb*2+j)*s; Y=10+row*(H*s+10)+y*s
                        for a in range(s):
                            for bb in range(s): px[X+a,Y+bb]=c
im.save(OUT/'ami_decoded.png')
# round trip: the bytes must decode to exactly the drawn frames
for idx,(name,b) in enumerate(sprites):
    n=list(frames)[(idx//2)%len(frames)]; g=frames[n] if idx<len(sprites)//2 else mirror(frames[n]); x0=(idx%2)*16
    for y in range(H):
        for x in range(16):
            v=b[y*8+x//2]; nyb=v>>4 if x%2==0 else v&15
            assert ORDER[nyb]==g[y][x0+x], (name,x,y)
print(f'ami: {len(frames)} poses x 2 directions, {len(sprites)} sprite blocks, {len(sprites)*BLOCK} bytes -> ami_sprites.inc')
