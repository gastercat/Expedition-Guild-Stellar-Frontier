"""Orthographic concept sheet only. Run python3 -B concept.py with Pillow and NumPy."""
from pathlib import Path
import sys
from math import sin,cos,radians
import numpy as np
from PIL import Image, ImageDraw,ImageFont
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parents[2]/'scripts/art'),str(D.parent/'guild_crystal')]
from guild_metal import light
from build_crystal import render
cr=D.parent/'guild_crystal/a'
facets=[];v=[];uv=[]
for line in (cr/'crystal.obj').read_text().splitlines():
    k,*a=line.split()
    if k=='o': part=int(a[0]=='heart')
    if k=='v': v.append(list(map(float,a)))
    if k=='vt': uv.append([float(a[0])*256,256-float(a[1])*256])
    if k=='f':
        i,j,_=(np.array([list(map(int,s.split('/'))) for s in a])-1).T
        facets.append((part,np.array(v)[i],np.array(uv)[j]))
S=2
def view(kind,az,off=False):
    device=kind>2
    H,W=(156*S,305*S) if device else (265*S,350*S)
    scale=(7.8 if device else 8.95)*S
    y,x=np.mgrid[:H,:W]
    buffer=np.full((H,W),-999.)
    rgb=np.zeros((H,W,3))+[16,28,46]+(1-((x/W-.5)**2+(y/H-.5)**2)*2)[:,:,None]*[10,15,20]
    mid=W*.5 if device else W*.5-3.7*scale*cos(radians(az))
    floor=H-(33 if device else 40)*S
    rgb*=1-.62*np.exp(-((x-mid)/(scale*6.8))**2-((y-floor)/(scale*2))**2)[:,:,None]
    a=radians(az); b=radians(21 if device else (6 if az==0 else (10 if az<0 else 16)))
    rot=np.array([[cos(a),sin(a)*sin(b),sin(a)*cos(b)],[0,-cos(b),sin(b)],[-sin(a),cos(a)*sin(b),cos(a)*cos(b)]])
    pitch=radians(-25 if off else 0)
    spin=np.array([[cos(pitch),sin(pitch),0],[-sin(pitch),cos(pitch),0],[0,0,1]])
    pivot=12.65
    moving=False
    def project(p):
        q=np.array(p,dtype=float)
        if moving and kind!=2:
            q[...,0]-=.16*np.maximum(q[...,0]-4,0)
        if moving:q=q@spin+[0,pivot,0]
        return q@rot
    def face(pts,m):
        p=project(pts)
        n=np.cross(p[1]-p[0],p[2]-p[0])
        if abs(n[2])<1e-6:return
        n=n/np.linalg.norm(n)*np.sign(n[2])
        xy=p[:,:2]*scale+[mid,floor]
        l,t=np.maximum(np.floor(xy.min(0)).astype(int),0)
        r,b=np.minimum(np.ceil(xy.max(0)).astype(int)+1,[W,H])
        if r<=l or b<=t:return
        mask=Image.new('1',(r-l,b-t))
        ImageDraw.Draw(mask).polygon([tuple(q) for q in xy-[l,t]],1)
        yy,xx=np.where(np.asarray(mask));yy+=t;xx+=l
        u=(xx-mid)/scale;w=(yy-floor)/scale
        z=(p[0]@n-u*n[0]-w*n[1])/n[2]
        keep=z>=buffer[yy,xx]-1e-6
        yy,xx,z,u,w=(q[keep] for q in (yy,xx,z,u,w))
        buffer[yy,xx]=z
        if m in ('cyan','white'):
            rgb[yy,xx]=[34,62,76] if off else ([92,225,230] if m=='cyan' else [207,255,255])
        else:
            lit=np.dot(n,[-.35,-.8,.46])
            rgb[yy,xx]=light(m,(u+.42*w+.23*z)/8.5+.15,1+w/25,lit)*(.78+.24*lit)
    def bar(m,c,size,cut=.17,axis=0,shape=None):
        # Draw the end caps and visible strips of a chamfered silhouette.
        i,j,k=axis,(axis+1)%3,(axis+2)%3
        h,w,d=np.array(size)[[i,j,k]]/2
        e=min(w,d)*cut
        outline=shape or [(w-e,d),(-w+e,d),(-w,d-e),(-w,-d+e),(-w+e,-d),(w-e,-d),(w,-d+e),(w,d-e)]
        rings=[np.roll(np.array([[s,b,a] for b,a in outline]),i,axis=1)+c for s in (-h,h)]
        for ring in rings:face(ring,m)
        for q in range(len(outline)):
            face([rings[0][q-1],rings[0][q],rings[1][q],rings[1][q-1]],m)
    def deck(m,y,width,h,cut=.5):bar(m,[0,y,0],[width,h,width],cut,1)
    if kind==3:
        floor=H-55*S
        deck('black',.7,16,1.4,.14);deck('shell',1.6,15.8,.8,.14)
        for m,w in [('navy',13.4),('gold',11.7),('black',10.9),('cyan',8.4),('gun',7.7),('black',4.4)]:
            deck(m,2.01,w,.025,.59)
        for i in [-1,1]:
            for j in [-1,1]:bar('gold',[i*6.2,2.1,j*6.2],[1,.2,1],.4,1)
    elif kind==4:
        for m,y,w,h in [('gun',.75,10,1.5),('gold',1.75,8,.5),('navy',6,6,8),('shell',10,7.5,6),('gold',13.2,7,.4),('navy',13.7,6,.6)]:deck(m,y,w,h)
        for m,x,r in [('gold',3.85,5),('black',4.1,4),('gun',4.25,2.9),('cyan',4.4,1.6)]:bar(m,[x,10,0],[.35,r,r],.58)
        bar('cyan',[0,6,3.05],[.52,4,.13],axis=1)
    else:
        for m,h,w,t in [('black',.55,14,1.1),('shell',1.55,13.6,.9),('gold',2.2,12,.4),('black',2.75,10, .7),('navy',3.65,11,1.1),('gold',4.4,10.5,.4)]:
            deck(m,h,w,t,.59)
        for s in [-1,1]:
            # Side cheeks leave the entire central pitch arc clear.
            z=s*4.85
            bar('gold',[0,0,z],[1,1,1],axis=2,shape=[(-3.3,4.4),(3.3,4.4),(1.9,14),(-1.9,14)])
            bar('navy' if kind!=1 else 'shell',[0,0,z+s*.6],[1,1,.7],axis=2,shape=[(-3,4.8),(3,4.8),(2.3,9),(.6,13),(-1.6,12)])
            for m,zz,diam in [('black',4.2,3.6),('gold',5.55,5.4),('gun',6,4.3),('navy',6.2,3),('cyan',6.34,1.48)]:
                bar(m,[0,pivot,s*zz],[diam,diam,1 if zz<=5.55 else .34],.58,2)
        moving=True
        bar('black',[-.4,0,0],[8,5.2,7.8],.45)
        bar(['shell','navy','blue'][kind],[-1,0,0],[6,5.6,7.85],.45)
        for m,x,h,w in [('gold',-4.1,4.4,6.3),('navy',-4.5,3.9,5.6),('black',-4.83,2.85,4.9)]:
            bar(m,[x,0,0],[.65,h,w],.42)
        for j in range(1+kind):
            if kind==1: bar('cyan',[-5.2,0,(j-.5)*2],[.16,1.95,.64])
            else:bar('cyan',[-5.2,(j-kind/2)*.88,0],[.16,.46,3.65 if j!=1 else 2.5])
        for s in [-1,1]:
            bar('gold',[0,0,3.96*s],[2,2,.82],.55,2)
        if kind==0:
            for m,x,l,h in [('gun',6.8,9,3.6),('shell',5.7,6.4,4.45),('gold',9,.6,4.6),('navy',11.6,4.6,3.45),('lip',13.7,1.7,4.3),('black',14.62,.25,3.42),('cyan',14.8,.18,2.35),('white',14.92,.12,1.23)]:
                bar(m,[x,0,0],[l,h,h],.53)
            for s in [-1,1]:bar('cyan',[6.2,.2,s*2.24],[4.5,.33,.1])
        elif kind==1:
            bar('gold',[3.1,0,0],[1.7,4.7,7.6],.28)
            for s in [-1,1]:
                for m,x,l,h,w in [('navy',8.6,10.2,3.4,2.65),('shell',8.5,9.7,2.5,2.85),('gold',12.7,.65,3.1,3),('black',13.65,.86,2.64,2.54),('cyan',14.14,.22,1.9,1.36)]:
                    bar(m,[x,0,2.52*s],[l,h,w],.33)
                bar('cyan',[8,0,1.05*s],[8,.74,.23])
                bar('navy',[7.8,0,3.98*s],[7,1,.1])
                bar('cyan',[7.8,0,4.05*s],[5.7,.36,.1])
        else:
            bar('gold',[3,0,0],[1.5,6.1,6.1],.46)
            bar('cyan',[4,0,0],[.65,3.1,3.1],.59)
            for s in [-1,1]:
                def fin(m,w,outline):
                    bar(m,[0,0,0],[1,1,w],axis=2,shape=[(x,s*y) for x,y in outline])
                fin('shell',4.7,[(2,1.45),(6,2.1),(12,1.4),(10,3.7),(5,4.7),(2,3.1)])
                fin('navy',4.86,[(3,1.8),(6,2.18),(11.65,1.48),(9,2.9),(5,3.45)])
                fin('cyan',4.92,[(4,1.85),(6,2.1),(11.7,1.43),(10.6,1.91),(6,2.46)])
                fin('gold',5,[(4,2),(4.6,2.12),(5.7,4.57),(5,4.7)])
        for m,y0,r,h in [('black',2.88,4.6,.44),('gold',3.26,4.15,.4),('navy',3.57,3.4,.25)]:
            bar(m,[-1.3,y0,0],[r,h,r],.55,1)
        px,py,pz=project([-1.3,5.94,0])
        n=round(scale*6.6/2)*2
        l=round(mid+px*scale)-n//2;t=round(floor+py*scale)-round(.6*n)
        tile=rgb[t:t+n,l:l+n]
        tex=np.asarray(Image.open(cr/('crystal_off.png' if off else 'crystal_cyan.png')))
        overlay=render(facets,tex,az+18,tile.copy())
        visible=buffer[t:t+n,l:l+n]<pz+1.35
        tile[visible]=overlay[visible]
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8')).resize((W//S,H//S),Image.Resampling.LANCZOS)
if __name__=='__main__':
    page=Image.new('RGB',(1536,1024),'#091322')
    pen=ImageDraw.Draw(page)
    def label(x,y,text,size,color='#d7e9ff'):
        font=ImageFont.truetype('/System/Library/Fonts/SFNSMono.ttf',size)
        pen.text((x,y),text,font=font,anchor='mm',fill=color)
    label(60,29,'EG / 07',16,'#efbc65')
    for j,head in enumerate(['01   FRONT   /   3Q','02   PROFILE','03   REAR','04   POWER OFF']):
        label(286+355*j,29,head,17,'#82e6ee' if j<3 else '#eab86a')
        for i in range(3):
            y=54+270*i
            page.paste(view(i,[44,0,-107,27][j],j==3),(111+355*j,y))
    for i,title in enumerate(['LANCE','FORK','ARC']):
        y=54+270*i
        label(55,y+110,'ABC'[i],42)
        label(55,y+152,title,16,'#83e5ea')
    page.paste(view(3,39),(110,864))
    page.paste(view(4,45),(815,864))
    for x,title,sz in [(455,'FLOOR SOCKET','16 × 16 × 2'),(1160,'POWER COUPLER','H 14')]:
        label(x+100,926,title,22)
        label(x+100,966,sz,17,'#efbc65')
    page.save(D/'turret_options.webp',lossless=True)
