"""python3 build_crystal.py  (NumPy, Pillow). OBJ units = 1/16 block, Y up."""
from pathlib import Path
from itertools import combinations
from math import sin, cos, radians
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
COLORS = dict(cyan=('053155','008fae','5ce1e6','c2ffff','faffff'),
              red=('520e29','ca1838','ff5349','ffbb90','fff9ee'),
              gold=('693615','da7514','ffd059','fff2a6','fffff5'),
              off=('071122','13263e','314862','53687f','8393a5'))
# Each UV island is an upright triangle with a three pixel gutter.
UV = np.array([[32,3.5],[3.5,60.5],[60.5,60.5]])
def offset(i):
    return np.array([64*(i%4),64*(i//4)])

def atlas(colors):
    palette=np.array([list(bytes.fromhex(c)) for c in colors])
    out=np.empty((256,256,4),np.uint8)
    y,x=np.mgrid[:64,:64]+.5
    t=np.clip((y-3.5)/57,0,1)
    u=np.clip((x-32)/28.5,-t,t)
    d=np.minimum((t-abs(u))*25.49,(1-t)*57)
    glint=np.exp(-d**2/0.97)
    bevel=np.exp(-d/4)
    fade=77+101*np.exp(-d/3.4)
    for i in range(16):
        # Tint varies with the facet normal. Broader reflected band on one edge.
        side=u if i%2 else -u
        band=np.exp(-((side-.28*t+.26)/.31)**2)
        light=.45*(side+.1)+.67*band+.34*(1-t)+.46*bevel
        if i<10:
            value=.18+i*.219+light+glint*(2.45-i*.15)
            alpha=fade
        elif i<14:
            value=2.66+(i-10)*.32+light+.30*glint
            alpha=255
        else:
            value=2.45+light+.65*glint+.3*(i-14)
            alpha=255
        a,b=offset(i)
        tile=out[b:b+64,a:a+64]
        for k in range(3):
            tile[:,:,k]=np.rint(np.interp(value,np.arange(5),palette[:,k]))
        tile[:,:,3]=np.rint(alpha)
    return out

def polar(deg,y,r):
    return [r*cos(radians(deg)),y,r*sin(radians(deg))]

def hull(points):
    # Supporting planes only. No hidden walls, equator caps or internal seams.
    p=np.array(points,float)
    for ids in combinations(range(len(p)),3):
        a,b,c=p[list(ids)]
        n=np.cross(b-a,c-a)
        n/=np.linalg.norm(n)
        s=(p-a)@n
        if s.min() < -1e-7 and s.max()>1e-7: continue
        if s.max()>1e-7:
            n=-n
            ids=ids[::-1]
        yield ids,n

def build(detail):
    shell=[[0,9.4,0],[0,-6,0]]
    shell += [polar(*q) for q in [(0,0,3.6),(59,1.42,3.47),(117,-.91,3.55),
               (180,.77,3.53),(239,-1.53,3.43),(300,.43,3.57),
               (31,-2.29,2.98),(153,3.02,2.84),(272,2.47,3.04)]]
    if detail:
        shell += [polar(*q) for q in [(86,3.76,2.65),(206,-2.91,2.66),(329,-1.53,3.18)]]
    heart=[[0,4.7,0],[0,-3,0]]+[polar(60*i+13,y,1.55) for i,y in enumerate([0,.74,-.45,.38,-.68,.24])]
    pieces=[('crystal',shell),('heart',heart)]
    if detail:
        # Two solid, tapered slivers. Each has a slightly different cant.
        for angle,h in [(0,1), (143,-1)]:
            pieces.append(('heart',[polar(angle-24,2.49*h,1.92 if h>0 else 1.72),polar(angle+27,-1.87*h,1.94),
                                    polar(angle,0,2.39),polar(angle+8,.27*h,2.02)]))
    out=['# Guild crystal | UV origin bottom left']
    model=[]
    vi=ti=ni=0
    for part,(name,points) in enumerate(pieces):
        if part<2: out.append('o '+name)
        for v in points: out.append('v %.8f %.8f %.8f'%tuple(v))
        for ids,n in hull(points):
            j=np.argmax([abs(points[k][1]) for k in ids])
            ids=ids[j:]+ids[:j]
            level=.49+.32*n[1]-.21*n[0]+.16*sin(3*np.arctan2(n[2],n[0])+.7)
            idx=int(np.clip(level*10,0,9)) if part==0 else int(np.clip(level*4,0,3))+10
            if part>1: idx=14+int(n[1]>0)
            xy=UV+offset(idx)
            for x,y in xy: out.append('vt %.9f %.9f'%(x/256,1-y/256))
            ni+=1
            out.append('vn %.8f %.8f %.8f'%tuple(n))
            out.append('f '+' '.join(f'{vi+k+1}/{ti+i+1}/{ni}' for i,k in enumerate(ids)))
            ti+=3
            model.append((part,np.array(points)[list(ids)],xy))
        vi+=len(points)
    path=ROOT/('b' if detail else 'a')
    path.mkdir(exist_ok=True)
    (path/'crystal.obj').write_text('\n'.join(out)+'\n',encoding='ascii')
    for key,colors in COLORS.items():
        pixels=atlas(colors)
        im=Image.fromarray(pixels)
        im.save(path/f'crystal_{key}.png')
        if key=='cyan': im.save(path/'crystal.png')
    print(path.name,len(model),'triangles')
    return model

def render(model,texture,angle,bg):
    # Orthographic preview. Cull back faces and draw the opaque heart first.
    H,W=bg.shape[:2]
    buf=np.full((H,W),-1e6)
    for part,verts,uv in sorted(model,key=lambda m:m[0],reverse=True):
        a=radians(angle*(-1.35 if part else 1))
        p=verts@np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
        if np.cross(p[1]-p[0],p[2]-p[0])[2]<=1e-8: continue
        p[:,:2]=p[:,:2]*[H/17,-H/17]+[W/2,H*.6]
        l,t=np.floor(p[:,:2].min(0)).astype(int)
        r,b=np.ceil(p[:,:2].max(0)).astype(int)
        y,x=np.mgrid[t:b,l:r]
        w=np.stack([x+.5,y+.5,np.ones_like(x)],-1)@np.linalg.inv(np.c_[p[:,:2],np.ones(3)])
        z=w@p[:,2]
        keep=(w.min(2)>=-1e-8)&(z>buf[y,x]+1e-7)
        y,x=y[keep],x[keep]
        buf[y,x]=z[keep]
        u,v=(w[keep]@uv).astype(int).T
        rgba=texture[v,u].astype(float)
        bg[y,x]+=(rgba[:,:3]-bg[y,x])*(rgba[:,3:]/255)
    return bg

def sheet(models):
    from PIL import ImageDraw, ImageFont
    page=Image.new('RGB',(1280,1260),'#0e1a2a')
    draw=ImageDraw.Draw(page)
    def label(x,y,s,size,c):
        try: font=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',size,index=1)
        except OSError: font=ImageFont.load_default(size=size)
        draw.text((x,y),s,font=font,fill=c,anchor='mm')
    tex=atlas(COLORS['cyan'])
    for i,title in enumerate(['A    /    CLEAR','B    /    INNER LIGHT']):
        label(320+i*640,39,title,29,'#ccfaff')
        for j,angle in enumerate([18,96]):
            cx=160+i*640+j*320
            label(cx,85,str(angle)+'°',20,'#a4bad0')
            for k in range(3):
                y,x=np.mgrid[:760,:640]
                rng=np.random.default_rng(61)
                if k==0: bg=np.full((760,640,3),255.)
                else:
                    field=rng.normal(size=(95,80))
                    noise=field[y//8,x//8]*.045+field[y//40,x//40]*.055
                    bg=(1+noise[:,:,None])*([85,121,54] if k==1 else [14,27,45])
                rgb=render(models[i],tex,angle,bg)
                thumb=Image.fromarray(np.clip(rgb,0,255).astype('uint8')).resize((320,380),Image.Resampling.LANCZOS)
                page.paste(thumb,(cx-160,110+k*380))
    draw.rectangle((638,110,641,1250),fill='#23374b')
    page.save(ROOT/'options.webp',lossless=True)

if __name__=='__main__':
    sheet([build(False),build(True)])
