"""Run python3 -B build.py (NumPy + Pillow). Right handed, 1/16 block, forward -Z."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[3]/'scripts/art'))
import guild_metal as gm
import guild_crystal as gc
from obj_model import rx,ry

P=np.array([0.,12.65,0.])
C=P+[0,6.10,1.3]
S=.38
M=np.array([[-2.52,P[1],-12.61],[2.52,P[1],-12.61]])
names=list(gm.ALLOYS)+['lamp','lens']
def atlas(name,off):
    tex=np.zeros((256,256,4),np.uint8)
    glow=np.zeros_like(tex)
    tex[:,:,3]=255
    for i,m in enumerate(names):
        a=i%3*85;b=i//3*64
        y,x=np.mgrid[:64,:85]
        u=np.clip((x-2)/80,0,1);v=np.clip((y-2)/59,0,1)
        tile=tex[b:b+64,a:a+85]
        if i<9:
            tile[:,:,:3]=gm.light(m,u*3.6+.11,v).round()
        else:
            tile[:,:,:3]=[29,49,71] if off else ([92,225,230] if m=='lamp' else [200,255,255])
            if not off and (i==9 or name=='turret_on'):glow[b:b+64,a:a+85]=tile
    tex[:,255]=tex[:,254]
    Image.fromarray(tex).save(D/(name+'.png'))
    Image.fromarray(glow).save(D/(name+'_glow.png'))

class Model:
    def __init__(self):
        self.parts={}
    def part(self,name):
        self.faces=self.parts.setdefault(name,[])
    def face(self,q,mat,inside):
        n=np.cross(q[1]-q[0],q[2]-q[0])
        n/=np.linalg.norm(n)
        if (q[0]-inside)@n<0:
            q=q[::-1];n=-n
        # Continuous diagonal highlights in object space. Project the second
        # UV direction across the highlight so even end caps have UV area.
        slope=np.array([.62,-.7,.36])
        cross=np.cross(slope,n)
        if np.linalg.norm(cross)<.01: slope=slope+[.1,0,0];cross=np.cross(slope,n)
        u=.5+q@slope/36
        if np.dot(cross,[0,-1,.01])<0:cross=-cross
        v=.5+(q-[0,9,0])@(cross/np.linalg.norm(cross))/40
        i=names.index(mat)
        assert min(u.min(),v.min())>=0 and max(u.max(),v.max())<=1
        xy=np.c_[85*(i%3)+2.5+80*u,64*(i//3)+2.5+59*v]
        for j in range(1,len(q)-1):
            ids=[0,j,j+1]
            self.faces.append((q[ids],n,xy[ids]))
    def prism(self,mat,axis,lo,hi,center,w,h,cut=.45,shape=None,caps=(True,True)):
        a,b=w/2,h/2
        e=min(a,b)*cut
        outline=shape or [(a-e,b),(-a+e,b),(-a,b-e),(-a,-b+e),(-a+e,-b),(a-e,-b),(a,-b+e),(a,b-e)]
        rings=[np.roll(np.array([[s,x,y] for x,y in outline],float),axis,axis=1)+center for s in (lo,hi)]
        inside=np.mean(rings,axis=(0,1))
        for cap,r in zip(caps,rings):
            if cap:self.face(r,mat,inside)
        for j in range(len(outline)):
            self.face(np.array([rings[0][j-1],rings[0][j],rings[1][j],rings[1][j-1]]),mat,inside)
    def column(self,levels,top=None):
        # One continuous profile, including nested flat annuli.
        prev=None
        for m,y,w,f in levels:
            r=w/2; t=r*(1-f)
            ring=np.array([[a,y,b] for a,b in [(t,r),(-t,r),(-r,t),(-r,-t),(-t,-r),(t,-r),(r,-t),(r,t)]])
            if prev is None:self.face(ring,m,[0,y+1,0])
            else:
                for j in range(8):
                    q=np.array([prev[j-1],prev[j],ring[j],ring[j-1]])
                    self.face(q,m,[0,y-1 if w<=old else y+1,0] if y==last else [0,y,0])
            prev=ring;last=y;old=w
        self.face(ring,top or m,[0,y-1,0])
    def save(self,name,limit):
        lines=['# EGSF | '+name];idx={k:{} for k in ('v','vt','vn')}
        def ref(k,q):
            key=' '.join('%.9f'%x for x in q)
            if key not in idx[k]:
                idx[k][key]=len(idx[k])+1
                lines.append(k+' '+key)
            return idx[k][key]
        for part,faces in self.parts.items():
            lines.append('o '+part)
            for q,n,t in faces:
                f=[]
                for p,(u,v) in zip(q,t):
                    f.append('%d/%d/%d'%(ref('v',p),ref('vt',[u/256,1-v/256]),ref('vn',n)))
                lines.append('f '+' '.join(f))
        count=sum(map(len,self.parts.values()))
        print(name,count,{k:len(v) for k,v in self.parts.items()})
        assert count<=limit
        (D/(name+'.obj')).write_text('\n'.join(lines)+'\n',encoding='ascii')
        if name=='coupler': atlas(name,False)
        else:
            for s in ['on','off']:atlas(name+'_'+s,s=='off')

def machines():
    t=Model();p=t.prism
    t.part('base')
    t.column([('black',0,14,.59),('black',.94,14,.59),('lip',1.1,13.6,.59),('shell',1.97,13.6,.59),('gold',2.35,12,.59),('black',2.35,10,.59),('black',3.05,10,.59)])
    t.part('yoke')
    t.column([('navy',3.09,10,.59),('navy',3.36,11,.59),('navy',4.18,11,.59),('gold',4.56,10.65,.59)])
    for s in [-1,1]:
        def cheek(m,x0,x1,d=0,shape=None):
            p(m,0,*sorted([s*x0,s*x1]),P if shape is None else np.zeros(3),d,d,.5858,shape)
        cheek('gold',4.22,5.4,shape=[(4.52,-3.3),(4.52,3.3),(13.6,1.88),(13.6,-1.88)])
        cheek('shell',5.36,6.05,shape=[(4.85,-3),(4.85,3),(9.2,2.3),(12,1.2),(12,-1.6),(9,-2.35)])
        for args in [('black',4.12,4.27,3.4),('gold',5.35,6.15,5.4),('gun',6.13,6.5,4.3),('navy',6.48,6.67,3),('lamp',6.65,6.8,1.48)]:cheek(*args)
    t.part('barrel')
    def tube(m,start,end,w,h,x=0,dy=0,cut=.4):
        p(m,2,-end,-start,P+[x,dy,0],w,h,cut)
    tube('navy',-4,2.5,7.82,5.6)
    tube('gold',-4.26,-3.98,6.6,4.8)
    tube('navy',-4.8,-4.24,5.85,4.3)
    tube('black',-5,-4.78,5,3.12)
    tube('gold',2.48,3.95,7.6,4.76)
    for s in [-1,1]:
        x=2.52*s
        tube('lamp',-5.08,-4.98,.68,1.96,s,.0,.24)
        tube('navy',3.92,11.86,2.65,3.4,x)
        tube('shell',4.1,11.13,2.86,2.45,x)
        tube('gold',11.1,11.66,3,3.16,x)
        tube('black',11.85,12.41,2.55,2.65,x)
        tube('lamp',12.4,12.57,1.52,1.94,x)
        tube('lens',12.56,12.61,.68,1.12,x)
        tube('lamp',4.36,10.9,.12,.7,s*1.065)
        tube('navy',4.42,10.62,.13,1.05,s*3.977)
        tube('lamp',4.88,10.18,.08,.36,s*4.058)
        p('gun',0,*sorted([s*3.89,s*4.095]),P,2.6,2.6,.58)
    for m,l,h,w in [('black',2.78,3.06,4.6),('gold',3.05,3.46,4.15),('navy',3.45,3.7,3.4)]:
        p(m,1,l,h,P+[0,0,1.3],w,w,.55)
    t.save('turret',1500)
    q=Model();q.part('socket')
    q.column([('black',-2,16,.14),('black',-.63,16,.14),('shell',-.02,15.9,.14),('shell',0,13.4,.59),('navy',0,11.7,.59),('gold',0,10.9,.59),('black',0,8.45,.59),('lamp',0,7.68,.59),('gun',0,4.4,.59)],top='black')
    for x in (-6.3,6.3):
        for z in (-6.3,6.3):q.prism('gold',1,-.2,0,[x,0,z],1,1,.45,caps=(False,True))
    q.save('socket',300)
    c=Model();c.part('coupler')
    c.column([('gun',0,10,.5),('gun',1.5,10,.5),('gold',1.5,8,.5),('gold',2,8,.5),('navy',2,6,.5),('navy',7,6,.5),('shell',7,7.5,.5),('shell',13,7.5,.5),('gold',13.4,7,.5),('navy',14,6,.5)])
    for m,a,b,w in [('gold',3.43,4.04,5),('black',4.02,4.26,4),('gun',4.24,4.45,2.9),('lamp',4.43,4.6,1.6)]:
        c.prism(m,2,-b,-a,[0,10,0],w,w,.58,caps=(True,False))
    c.prism('lamp',0,2.98,3.1,[0,4.5,0],4,.5,.32,caps=(False,True))
    c.save('coupler',300)
    return t,q,c

def check(t):
    def points(part):return np.concatenate([f[0] for f in t.parts[part]])
    assert points('base')[:,1].max()<points('yoke')[:,1].min()
    # Yaw preserves vertical separation. The upper fork is entirely
    # outside the swept barrel slab, and pitch/recoil preserve X.
    fork=points('yoke')
    assert abs(fork[fork[:,1]>4.56,0]).min()>=4.12
    b=points('barrel')
    assert np.max(abs(b[:,0]))<4.12 and -b[:,2].min()<=16
    for m in M: assert np.any(np.isclose(b[:,2],m[2]) & (abs(b[:,0]-m[0])<.35))
    assert C[1]-6*S>P[1]+3.7
    # Include an enclosing cylinder of the spinning crystal. Vertical
    # displacement between 0.1-degree samples is under 0.03 units.
    q=np.vstack([b,[C+[0,y*S,z*S] for y in (-6,9.4) for z in (-3.6,3.6)]])
    values=[]
    for a in np.linspace(-25,50,751):
        for r in (0,.45):
            y=(q-P+[0,0,r])@rx(a)[1]+P[1]
            values.append((y.min(),y.max()))
    lo,hi=np.min(values),np.max(values)
    assert lo>4.59 and hi<23.97
    print('sweep',lo,hi,'nose',M.tolist(),'crystal',C.tolist(),S)

def view(model,name,az,off=False,w=440,h=370,scale=13):
    # Rasterise the actual UVs. The crystal comes from guild_crystal A.
    tex=np.array(Image.open(D/(name+'.png')))
    tall,wide=h*2,w*2
    y,x=np.mgrid[:tall,:wide]
    buf=np.full((tall,wide),-1e6)
    rgb=np.zeros((tall,wide,3))+[12,21,37]+np.exp(-((x/w-1)**2+(y/h-1)**2))[:,:,None]*[16,26,35]
    turret='barrel' in model.parts
    angle=-25 if off else 0
    rot=rx(-16 if turret else -23)@ry(az)
    target=[0,10.4,-2.7] if turret else [0,6.8 if name=='coupler' else -.9,0]
    def draw(q,n,xy,texture,emit=False):
        p=(q-target)@rot.T
        norm=rot@n
        if norm[2]>=-1e-7:return
        p[:,:2]=p[:,:2]*[-scale*2,-scale*2]+[w,h]
        l,t=np.maximum(np.floor(p[:,:2].min(0)).astype(int),0)
        r,b=np.minimum(np.ceil(p[:,:2].max(0)).astype(int),[wide,tall])
        if r<=l or b<=t:return
        y,x=np.mgrid[t:b,l:r]
        weights=np.stack([x+.5,y+.5,np.ones_like(x)],-1)@np.linalg.inv(np.c_[p[:,:2],np.ones(3)])
        z=-(weights@p[:,2])
        keep=(weights.min(2)>-1e-7)&(z>buf[y,x]+1e-7)
        y,x=y[keep],x[keep]
        buf[y,x]=z[keep]
        u,v=(weights[keep]@xy).astype(int).T
        color=texture[v,u].astype(float)
        shade=1 if emit else .75+.23*norm@[-.36,.78,-.49]
        rgb[y,x]+=(color[:,:3]*shade-rgb[y,x])*color[:,3:]/255
    for key,faces in model.parts.items():
        for q,n,uv in faces:
            if key=='barrel':q=(q-P)@rx(angle).T+P;n=rx(angle)@n
            draw(q,n,uv,tex,not off and uv[0,1]>192)
    if turret:
        crystal=np.asarray(Image.open(gc.HOME/('crystal_off.png' if off else 'crystal_cyan.png')))
        for part in ['heart','crystal']:
            R=rx(angle)@ry(17 if part=='heart' else -17)
            for q,n,uv in gc.read(part):
                draw(q@R.T*S+(C-P)@rx(angle).T+P,R@n,uv,crystal,True)
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)

def preview(t,q,c):
    sheet=Image.new('RGB',(1440,1024),'#0b1524')
    draw=ImageDraw.Draw(sheet)
    try:font=ImageFont.truetype('/System/Library/Fonts/SFNSMono.ttf',18)
    except OSError:font=ImageFont.load_default(size=18)
    def label(x,y,s):draw.text((x,y),s,fill='#a6e8ea',font=font,anchor='mm')
    for j,a in enumerate((46,87,207)):
        label(260+460*j,30,['B   /   DUAL RAIL','PROFILE','REAR'][j])
        for k in range(2):sheet.paste(view(t,'turret_off' if k else 'turret_on',a,k),(40+460*j,54+375*k))
    for j,(obj,name,s) in enumerate([(q,'socket_on',10),(q,'socket_off',10),(c,'coupler',10)]):
        sheet.paste(view(obj,name,34,name.endswith('off'),440,185,s),(40+460*j,805))
        label(260+460*j,1005,name.upper().replace('_','   /   '))
    sheet.save(D/'preview.webp',lossless=True)

if __name__=='__main__':
    models=machines()
    check(models[0])
    preview(*models)
