from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent
root=D.parents[2]
sys.path.insert(0,str(root/'scripts/art'))
from guild_metal import light
def kit(b):
    im=Image.new('RGBA',(32,32))
    pen=ImageDraw.Draw(im)
    def poly(m,*pts,f=1):
        mask=Image.new('1',im.size)
        ImageDraw.Draw(mask).polygon(list(zip(pts[::2],pts[1::2])),1)
        for y,x in zip(*np.where(np.asarray(mask))):
            c=light(m,(x+.38*y)/12+.03,y/32)*f if m else (8,10,26)
            im.putpixel((int(x),int(y)),(*np.clip(c,0,255).astype(int),255))
    def box(m,x,y,w,h,f=1):poly(m,x,y,x+w-1,y,x+w-1,y+h-1,x,y+h-1,f=f)
    # Two metal-tipped tool rolls behind the shouldered pack.
    for x,y in [(3,7),(24,10)]:
        poly(None,x-2,y+3,x+1,y-3,x+4,y-3,x+6,y,x+5,y+10,x-1,y+10)
        poly('gun',x-1,y+3,x+1,y-2,x+4,y-2,x+5,y,x+4,y+9,x,y+8)
        poly('shell',x,y+2,x+1,y-2,x+3,y-2,x+2,y+2)
        box('gold',x,y+3,5,1)
    poly(None,1,13,9,9,25,10,31,14,28,25,25,28,17,28,16,26,11,26,10,28,3,28,0,25)
    poly('navy',2,14,24,12,29,15,27,24,24,27,18,27,16,24,9,24,9,27,3,27,1,24)
    box('black',8,18,14,7)
    for x,y in [(2,15),(22,16)]:
        box(None,x-1,y-2,7,12)
        box('gun',x,y,5,9)
        box('shell' if not b else 'navy',x,y-1,5,5)
        box('gold',x,y+3,5,1)
        box('shell',x,y+6,4,2)
        box('lip',x,y+8,5,1)
    poly(None,7,10,11,3,20,3,24,7,24,18,19,23,9,23,6,20)
    poly('gold',9,10,12,4,19,4,23,8,22,12)
    poly('navy',10,10,13,5,19,5,22,8,21,12)
    box(None,13,6,6,3)
    box('shell',13,4,6,1)
    shell,flap=('navy','shell') if b else ('shell','navy')
    poly(shell,8,11,12,8,21,8,23,10,21,18,18,21,8,21,7,19)
    poly('lip',8,19,19,19,23,12,21,19,18,22,9,22,f=.77)
    poly('gold',8,11,10,10,21,10,19,18,15,21,11,21,8,18)
    poly(flap,9,11,20,11,18,17,15,20,12,20,9,17)
    if b:
        for x in (2,22):
            poly('shell',x,15,x+4,13,x+4,15,x,18)
            box('gold',x+2,18,2,2)
        poly('navy',10,15,14,10,18,15,14,20)
        box('gold',8,11,1,6);box('gold',21,10,1,5)
    else:
        box('gold',7,19,3,2);box('gold',18,19,3,2)
    for y,row in enumerate(['...x...','...x...','..xxx..','xxxoxxx','..xxx..','...x...','...x...']):
        for x,p in enumerate(row):
            if p!='.':pen.point((11+x,12+y),'#5CE1E6' if p=='x' else '#eeffff')
    return im
out=Image.new('RGB',(1000,200),'#8B8B8B')
items=[Image.open(root/f'kubejs/assets/egsf/textures/item/repair_kit_{k}.png').convert('RGBA') for k in ['iron','rift','dragon']]
for name in 'ab':
    icon=kit(name=='b')
    assert set(np.unique(np.asarray(icon)[:,:,3]))=={0,255}
    icon.save(D/(name+'.png'))
    items.append(icon)
for i,item in enumerate(items):
    assert item.size==(32,32)
    tile=item.resize((192,192),Image.Resampling.NEAREST)
    out.paste(tile,(4+i*200,4),tile)
out.save(D/'options.png')
