import sys,json,math; sys.path.insert(0,'scripts/art'); sys.dont_write_bytecode=True
import numpy as np, build_triform_poses as P
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
S='/private/tmp/claude-501/s/440104353646/scratchpad/'
D=json.load(open('kubejs/assets/egsf/player_animation/triform_starburst.json'))
SEE=P.in_hand('twin'); N=360; SS=2; M=N*SS
HITS=[10+3*k for k in range(16)]
PAL=[((255,255,235),(255,206,84),(214,112,24)),((250,238,255),(176,98,255),(84,44,214))]   # dawn, dusk
TARGET=np.array([0,0,-44.])
# ---- weapon as textured points
def model(form):
    m=json.load(open(P.MODEL.format(form))); d=m['display']['thirdperson_righthand']; out=[]
    tex={k:np.array(Image.open('kubejs/assets/'+v.replace(':','/textures/')+'.png').convert('RGBA')) for k,v in m['textures'].items() if k!='particle'}
    for e in m['elements']:
        a,b=np.array(e['from'],float),np.array(e['to'],float)
        for side,f in e['faces'].items():
            t=tex[f['texture'][1:]]; H,Wd=t.shape[:2]; u0,v0,u1,v1=f['uv']
            ax={'north':(0,1,2,0),'south':(0,1,2,1),'west':(2,1,0,0),'east':(2,1,0,1),'up':(0,2,1,1),'down':(0,2,1,0)}[side]
            nu=max(2,int(abs(b-a)[ax[0]]*20)); nv=max(2,int(abs(b-a)[ax[1]]*20))
            q,r=np.meshgrid((np.arange(nu)+.5)/nu,(np.arange(nv)+.5)/nv); q=q.ravel(); r=r.ravel()
            p=np.zeros((len(q),3)); p[:,ax[0]]=a[ax[0]]+(b-a)[ax[0]]*q; p[:,ax[1]]=b[ax[1]]-(b-a)[ax[1]]*r; p[:,ax[2]]=(b if ax[3] else a)[ax[2]]
            if side in('north','east'): q=1-q
            c=t[np.clip(((v0+(v1-v0)*r)*H/16).astype(int),0,H-1),np.clip(((u0+(u1-u0)*q)*Wd/16).astype(int),0,Wd-1)]
            if 'rotation' in e:
                R=e['rotation']; o=np.array(R['origin'],float); g=math.radians(R['angle']); p=(p-o)@{'x':P.rx,'y':P.ry,'z':P.rz}[R['axis']](g).T+o
            keep=c[:,3]>20; out.append((p[keep],c[keep],np.full(keep.sum(),f['texture'] in('#1','#3'))))
    p,c,l=(np.concatenate(x) for x in zip(*out))
    return (SEE[0],(p-8)*d['scale'][0]@SEE[0].T+d['translation']),c,l
GUN=[model('twin'),model('twin_dusk')]
def boxpts(lo,hi,n=110):
    g=np.linspace(0,1,n); q,r=(x.ravel() for x in np.meshgrid(g,g)); lo,hi=np.array(lo,float),np.array(hi,float); out=[]
    for ax in range(3):
        o=[i for i in range(3) if i!=ax]
        for s,lum in ((lo,.8),(hi,.95)):
            p=np.zeros((n*n,3)); p[:,o[0]]=lo[o[0]]+(hi-lo)[o[0]]*q; p[:,o[1]]=lo[o[1]]+(hi-lo)[o[1]]*r; p[:,ax]=s[ax]
            out.append((p,np.full(n*n,(1.1 if s is lo else .5) if ax==1 else lum*(.85 if ax==0 else 1))))
    return [np.concatenate(x) for x in zip(*out)]
B={**P.BOXES,'rightArm':((-3,-2,-2),(1,10,2)),'leftArm':((-1,-2,-2),(3,10,2))}
SKIN={'torso':(70,78,112),'head':(120,84,60),'leftLeg':(48,50,74),'rightLeg':(48,50,74),'leftArm':(84,92,130),'rightArm':(84,92,130)}
BODY={k:boxpts(*B[k],240 if 'Arm' in k else 110) for k in SKIN}
DUMMY=[(boxpts((-4,0,-2),(4,12,2)),(120,92,60)),(boxpts((-4,-8,-4),(4,0,4)),(176,142,92)),(boxpts((-1.5,12,-1.5),(1.5,24,1.5)),(92,68,44)),(boxpts((-10,2,-1.5),(10,5,1.5)),(104,78,50))]
# ---- cameras: x to the player's left, y down, -z ahead
def cam(eye,at,fov):
    f=P.unit(np.array(at,float)-eye); r=P.unit(np.cross([0,1,0],f)); d=np.cross(f,r); return np.array(eye,float),np.stack([r,d,f]),M/2/math.tan(math.radians(fov/2))
CAMS=[cam((-26,-24,58),(-2,2,-14),62),cam((0,-2,0),(0,2.4,-20),70)]
def project(c,p):
    q=(p-c[0])@c[1].T; z=q[:,2]; ok=z>2.5; zz=np.where(ok,z,1)
    x=(M/2+q[:,0]/zz*c[2]).astype(int); y=(M/2+q[:,1]/zz*c[2]).astype(int); return x,y,z,ok&(x>=0)&(x<M)&(y>=0)&(y<M)
def ground(c,adv=0):
    y,x=np.mgrid[0:M,0:M]; ray=np.stack([(x-M/2)/c[2],(y-M/2)/c[2],np.ones((M,M))],-1)@c[1]
    k=np.where(ray[...,1]>1e-3,(24-c[0][1])/np.maximum(ray[...,1],1e-3),1e9); w=c[0]+ray*k[...,None]-[0,0,adv]
    chk=(np.floor(w[...,0]/16)+np.floor(w[...,2]/16))%2; pix=((np.floor(w[...,0]/2)*7+np.floor(w[...,2]/2)*13)%5)/5
    fog=np.clip(k*np.linalg.norm(ray,axis=-1)/330,0,1)[...,None]; sky=np.array([30,34,54.])
    g=np.stack([34+7*chk+5*pix,46+9*chk+6*pix,44+6*chk+4*pix],-1); return np.where(k[...,None]>1e8,sky,g*(1-fog)+sky*fog),np.where(k>1e8,1e9,k)
def ahead(t):
    return 16*sum(v*(1-.546**max(0,t-s))/(1-.546) for s,v in ((8,.2),(26,.12),(44,.12)))
def solid(img,zb,c,p,col,size=1):
    x,y,z,ok=project(c,p); x,y,z,col=x[ok],y[ok],z[ok],col[ok]
    for dx in range(size):
        for dy in range(size):
            X_,Y_=np.minimum(x+dx,M-1),np.minimum(y+dy,M-1); o=np.argsort(-z); X_,Y_,Z,C=X_[o],Y_[o],z[o],col[o]; k=Z<zb[Y_,X_]; X_,Y_,Z,C=X_[k],Y_[k],Z[k],C[k]; zb[Y_,X_]=Z; img[Y_,X_]=C
# ---- the slash: 64x16 texels, as a real texture would be
TU,TV=64,16; rng=np.random.default_rng(7)
def noise(su,sv,seed):
    r=np.random.default_rng(seed); a=np.zeros((TV,TU))
    for su,sv,w in ((su,sv,.6),(su//2,max(1,sv//2),.4)):
        g=r.random((TV//sv+2,TU//su+2)); v,u=np.mgrid[0:TV,0:TU]; i,j=v//sv,u//su; fu=(u%su)/su; a+=w*(g[i,j]*(1-fu)+g[i,j+1]*fu)
    s=np.argsort(np.argsort(a.ravel())); return (s/s.max()).reshape(TV,TU)
STREAK=[noise(12,1,20+k) for k in range(16)]; WIND=[noise(20,1,90+k) for k in range(16)]
def frame(k,age,wind=False):
    """colour (premultiplied) of every texel at this age, in ticks from the start of the swing"""
    v,u=np.mgrid[0:TV,0:TU]; u=(u+.5)/TU; v=(v+.5)/TV
    head=np.clip(age/2,0,1); back=(head-u)
    fat=np.clip(1-back*.95,0,1)**.8 if head<1 else np.clip(.12+u*.95,0,1)**.8      # the tail is thin, the head is wide
    inner=1-fat*(.9 if not wind else 1); a=(back>=0)*(v>inner)
    if wind:
        a=a*(WIND[k]>.55+.4*np.clip(age/4,0,1))*.30; c=np.array(PAL[k%2][1],float); return a[...,None]*c
    die=np.clip((age-1.6+1.5*(1-u)**1.5)/3.3,0,1)*(age>.9); a=a*(STREAK[k]>die*1.02)
    lead=np.clip((v-inner)/(1-inner+1e-6),0,1); hot,mid,deep=(np.array(q,float) for q in PAL[k%2])
    c=np.where((v>.84)[...,None],hot,np.where((lead>.45)[...,None],mid,deep)); c=np.where(((back<.07)&(back>=0)&(head<1))[...,None],hot,c)
    bright=np.where(v>.84,1,np.where(lead>.45,.85,.5))*(1-.45*die); return (a*bright)[...,None]*c
def ribbon(k):
    ts=np.linspace(HITS[k]-1,HITS[k]+1,49); big=1.18 if k==15 else 1
    e=[P.held(P.sample(D,t),SEE)[k%2] for t in ts]; b=np.array([q[0] for q in e]); tip=np.array([q[1] for q in e]); return b,b+(tip-b)*1.12*big
RIB=[ribbon(k) for k in range(16)]
GU,GV=1300,300; gu,gv=(x.ravel() for x in np.meshgrid((np.arange(GU)+.5)/GU,(np.arange(GV)+.5)/GV))
def surface(k,v0,v1,step=1):
    b,t=RIB[k]; s=gu[::step]*48; i=s.astype(int); f=(s-i)[:,None]; bb=b[i]*(1-f)+b[i+1]*f; tt=t[i]*(1-f)+t[i+1]*f; return bb+(tt-bb)*(v0+(v1-v0)*gv[::step])[:,None]
SURF=[(surface(k,.22,1.0),surface(k,.75,1.32,2)) for k in range(16)]
TI=(gv*TV).astype(int)*TU+(gu*TU).astype(int); TW=TI[::2]
def glow(img,zb,c,p,col,size=1):
    x,y,z,ok=project(c,p); ok&=col.max(1)>0; x,y,z,col=x[ok],y[ok],z[ok],col[ok]; k=z<zb[y,x]+.4; x,y,col=x[k],y[k],col[k]
    if not len(x): return
    lay=np.zeros((M,M,3)); o=np.argsort(col.sum(1))
    for dx in range(size):
        for dy in range(size): lay[np.minimum(y[o]+dy,M-1),np.minimum(x[o]+dx,M-1)]=col[o]
    img+=lay
SPARK=[(np.random.default_rng(300+k).random((14 if k<15 else 34,5))) for k in range(16)]
def scene(t,view,fx=True):
    c=CAMS[view]; adv=ahead(t); g,gz=ground(c,adv); img=g.copy(); zb=gz.copy(); L=P.sample(D,min(t,61))
    for n,(p,l) in BODY.items():
        if view==1 and sys.argv[1]!='feet' and n not in('leftArm','rightArm'): continue
        at,r=L[n]; solid(img,zb,c,p@r.T+at,np.array(SKIN[n])*l[:,None],2 if view==0 else 5)
    last=[h for h in HITS if h<=t]; since=t-last[-1] if last and t<=57 else 99; shake=math.sin(since*3)*max(0,1.2-since*.5) if since<2.4 else 0
    for (p,l),col in DUMMY:
        cc=np.array(col)*l[:,None]
        if fx and since<.7: cc=cc*.5+np.array([190,70,60])*.6
        solid(img,zb,c,p+TARGET+[shake,0,adv],cc,2)
    for h,(w,col,lit) in enumerate(GUN):
        pts=P.held(L,w)[h]; solid(img,zb,c,pts[~lit],col[~lit,:3].astype(float),2 if view==0 else 5)
        glow(img,zb,c,pts[lit],col[lit,:3]*(col[lit,3:]/255.)*.6,2 if view==0 else 5)
    if fx:
        for k,h in enumerate(HITS):
            age=t-(h-1)
            if not 0<age<6.5: continue
            dim=1 if view==0 else .62                       # thinner to look through in first person
            if age<4.8: glow(img,zb,c,SURF[k][0],frame(k,age).reshape(-1,3)[TI]*dim)
            if age<5: glow(img,zb,c,SURF[k][1],frame(k,age,True).reshape(-1,3)[TW]*dim)
            b,tp=RIB[k]
            for a,bv,cv,dv,ev in SPARK[k]:
                born=.3+a*1.7; q=age-born
                if not 0<q<1.6+2*cv: continue
                i=min(47,int(born/2*48)); p0=b[i]+(tp[i]-b[i])*(.75+.3*bv); vel=P.unit(tp[i+1]-tp[i])*(2+4*dv)+np.array([0,(ev-.6)*1.6,0])
                g=np.linspace(-.35,.35,5); s=.32*(1-q/(3.8)); cube=np.array([[x,y,0] for x in g for y in g])*s*2.4
                pos=p0+vel*(1-math.exp(-q*.8))/.8+[0,.12*q*q,0]; glow(img,zb,c,pos+cube@np.stack([c[1][0],c[1][1],c[1][2]]),np.tile(np.array(PAL[k%2][0 if q<.8 else 1],float),(25,1)),2 if view==0 else 3)
            q=t-h                                            # impact line on the target
            if 0<=q<1.6:
                ln=(17 if k<15 else 30)*(1-math.exp(-q*3)); th=(1.0 if k<15 else 1.7)*(1-q/1.6); u=np.linspace(-1,1,900); w=np.linspace(-1,1,40); uu,ww=(x.ravel() for x in np.meshgrid(u,w)); tilt=math.radians((-45,45)[k%2])
                keep=abs(ww)<=1-abs(uu); uu,ww=uu[keep],ww[keep]; r,dn=c[1][0],c[1][1]; dr=r*math.cos(tilt)+dn*math.sin(tilt); nr=-r*math.sin(tilt)+dn*math.cos(tilt)
                p=TARGET+[0,1,6+adv]+uu[:,None]*ln*dr+ww[:,None]*th*nr; hot,mid=(np.array(PAL[k%2][i],float) for i in(0,1)); glow(img,zb,c,p,np.where((abs(ww)<.5*(1-abs(uu)))[:,None],hot,mid)*.9,2)
    im=np.clip(img,0,255).astype(np.uint8).reshape(N,SS,N,SS,3).mean((1,3)).astype(np.uint8); return Image.fromarray(im)
F=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',17)
def full(a):
    t,note=a; im=Image.new('RGB',(N*2+4,N+30),(14,15,24)); pen=ImageDraw.Draw(im)
    for v,name in enumerate(('第三人稱','第一人稱')): im.paste(scene(t,v),(v*(N+4),30)); pen.text((v*(N+4)+10,5),name,font=F,fill=(235,235,245))
    pen.text((N*2-150,5),note,font=F,fill=(255,214,110)); return im
def save(name,ts,ms,note):
    with Pool(5 if sys.argv[1] in('real','slow') else 9) as p: fr=p.map(full,[(t,note) for t in ts],1)
    q=fr[len(fr)//2].quantize(200,method=Image.Quantize.MEDIANCUT)
    pal=Image.new('RGB',(fr[0].width,fr[0].height*4)); [pal.paste(fr[int(len(fr)*x)],(0,i*fr[0].height)) for i,x in enumerate((.25,.45,.6,.85))]; pal=pal.quantize(250)
    out=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in fr]; out[0].save(S+name,save_all=True,append_images=out[1:],duration=ms,loop=0,optimize=False); return fr
if sys.argv[1]=='feet': CAMS[1]=cam((-62,6,-6),(0,10,-6),50)
if __name__=='__main__':
    if sys.argv[1] in('sheet','feet'):
        ts=[float(x) for x in sys.argv[2:]]
        with Pool(5 if sys.argv[1] in('real','slow') else 9) as p: fr=p.map(full,[(t,f'tick {t:g}') for t in ts],1)
        sh=Image.new('RGB',(fr[0].width*2,fr[0].height*((len(fr)+1)//2)))
        for i,f in enumerate(fr): sh.paste(f,(i%2*f.width,i//2*f.height))
        sh.save(S+'x_'+sys.argv[1]+'.png')
    else:
        if sys.argv[1]!='slow': save('x_real.gif',np.arange(1,66,.8),40,'原速')
        if sys.argv[1]!='real': save('x_slow.gif',np.arange(8.6,29,.25),50,'慢放 4 倍')
