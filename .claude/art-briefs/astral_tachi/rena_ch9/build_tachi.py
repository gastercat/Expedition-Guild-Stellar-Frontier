"""Rena | 星界太刀・星漢 Ch9。Python 3.10+ 標準庫，從任意目錄執行 python3 build_tachi.py。
OBJ 面皆為三角形，座標 x 左右、+y 刀背、-z 刀尖。UV 原點左下。
共用 tachi.png，tachi_glow.png 為透明底自發光層。所有輸出寫在腳本旁。
"""
from pathlib import Path
from math import cos, exp, sin, pi, sqrt
import struct, zlib

OUT = Path(__file__).resolve().parent
N = 256
base = bytearray(bytes((16,24,39,255))*N*N)
glow = bytearray(N*N*4)
regions = {}

def png(name, pixels, width=N, height=N):
    def u(n): return struct.pack('>I', n)
    def chunk(tag,data): return u(len(data))+tag+data+u(zlib.crc32(tag+data))
    scan = b''.join(b'\0'+pixels[i:i+4*width] for i in range(0,len(pixels),4*width))
    data = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',u(width)+u(height)+bytes([8,6,0,0,0]))+
            chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b''))
    (OUT/name).write_bytes(data)

def mix(a,b,t):
    t=max(0,min(1,t))
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))

def col(s): return tuple(bytes.fromhex(s))

def tile(key,x,y,w,h,shader,lit=False):
    # Two texels of edge padding around each island. Sample at texel centres.
    regions[key]=(x+.5,y+.5,w-1,h-1)
    for j in range(-2,h+2):
        for i in range(-2,w+2):
            u=max(0,min(1,i/(w-1)))
            v=max(0,min(1,j/(h-1)))
            rgb=bytes(shader(u,v)) + b'\xff'
            k=4*((y+j)*N+x+i)
            base[k:k+4]=rgb
            if lit: glow[k:k+4]=rgb

def metal(a,b,c,repeat=2,tilt=.15):
    lo,mid,hi=map(col,(a,b,c))
    def paint(u,v):
        d=(u*repeat+tilt*v+.11)%1
        q=.54+.19*sin((d-.18)*2*pi)+.22*v
        body=mix(lo,mid,q-.31*exp(-((d-.66)/.064)**2))
        return mix(body,hi,.89*exp(-((d-.48)/.13)**2)+.16*v*v)
    return paint

def braid(u,v):
    # Two opposite diagonals cross over the dark ray-skin diamonds.
    d=(u*9)%1
    a=(d+.58*(v-.5)+.5)%1-.5
    b=(d-.58*(v-.5)+.5)%1-.5
    upper,lower=(a,b) if v>.5 else (b,a)
    if abs(upper)>.219 and abs(lower)>.219:
        return mix(col('0e1120'),col('313147'),v)
    over=abs(upper)<=.219
    t=(upper if over else lower)/.219
    w=(.61+.26*(1-abs(t))+.13*t)*(.74+.23*v)
    if not over: w*=min(1,.5+5*(abs(upper)-.219))
    w*=.54 if abs(t)>.87 else 1
    if abs(t+.68)<.08: w+=.115
    return mix(col('230e20'),col('bd5362'),w)

# First 28 rows belong exclusively to the two transparent blade flats.
def sky(u,v):
    d=v-.5-.26*sin(10*u)
    m=.34+.34*sin(14*u+v*4)+.25*cos(25*u-7*v)
    hue=mix(col('125696'),col('684ac4'),m)
    return mix(col('040e2b'),hue,.14+.53*exp(-7*d*d)*(.77+.21*sin(27*u+v*3)))

def glass(u,v):
    d=v-.5-.15*sin(12*u+v*2)
    haze=exp(-10*d*d)*(.63+.21*cos(23*u+2*v))
    return mix(sky(u,v),mix(col('0b327e'),col('563695'),.5+.5*sin(12*u+v*3)),.34+.47*haze)
tile('flat',2,2,252,24,glass)
tile('steel',2,242,124,12,metal('657892','c7d8ee','ffffff'))
# Separate narrow ribbon samples from the unchanged guard and halo UVs.
def cobalt(u,v):
    return mix(mix(col('112574'),col('2852c0'),.22+.58*v),col('c1deff'),v**18)
tile('rim',130,242,36,12,cobalt,True)
for name,x,shade in [('strand_c',170,'5ec6ff'),('strand_v',214,'b394ff')]:
    tile(name,x,242,40,12,lambda u,v:mix(col('122960'),col(shade),exp(-((v-.5)*5.9)**2)),True)
tile('edge',2,30,252,12,metal('9bb0d1','e6f9ff','ffffff',2,.06))
tile('navy',2,46,252,32,sky)
tile('wrap',2,82,124,48,braid)
tile('shell',130,82,124,48,metal('52617a','d6e4f4','ffffff',1,.38))
tile('black',2,134,124,24,metal('080e1a','233148','405670',1,.28))
tile('gun',130,134,124,24,metal('202939','485871','92a9c6',1,.24))
tile('gold',2,162,80,24,metal('975625','ecaa43','ffedaf',1,.25))
tile('blue',86,162,80,24,metal('102a58','253975','819deb',1,.33))
tile('lip',170,162,84,24,metal('40556e','869ebc','cce5ff',1,.36))
tile('violet',130,190,124,16,lambda u,v:mix(col('6838fa'),col('e5abff'),1-abs(2*v-1)),True)
tile('line',2,190,124,16,lambda u,v:mix(col('12bdff'),col('d6ffff'),1-abs(2*v-1)),True)
for n,(k,c) in enumerate([('void','070e1d'),('garnet','592138'),('ink','090c23'),
                        ('light','56eafa'),('ice','eaffff'),('aqua','169fde'),('ocean','2b62c5'),('sun','ffd989')]):
    tile(k,2+32*n,210,28,28,lambda u,v:col(c),k in ('light','ice','aqua','ocean','sun'))

# Sparse constellations embedded in the lacquer and transparent glass.
from random import Random
rng=Random(709)
glass_stars=set()
for start,rows in [(2,24),(46,32)]:
    for i in range(154):
        x,y=rng.randrange(3,253),rng.randrange(start+1,start+rows-1)
        for dx,dy in ([(0,1),(0,-1),(-1,0),(1,0),(0,0)] if i<7 else [(0,0)]):
            n=4*((y+dy)*N+x+dx)
            c=col('ecffff') if i<7 and not(dx or dy) else mix(col('4557a8'),col('bbfaff'),rng.random())
            base[n:n+3]=bytes(c)
            if start==2: glass_stars.add(n)
            if i<27:glow[n:n+4]=bytes((*c,255))

def uv(key,u,v):
    x,y,w,h=regions[key]
    return ((x+w*u)/N,1-(y+h*(1-v))/N)

def normal(p,q,r):
    a,b=[[t-s for s,t in zip(p,l)] for l in (q,r)]
    c=[a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3)]
    m=sqrt(sum(x*x for x in c))
    assert m>1e-8
    return tuple(x/m for x in c)

class Mesh:
    def __init__(self):
        self.lines=['# EGSF Xinghan | tachi.png + tachi_glow.png']
        self.v={}; self.t={}; self.n={}; self.count=0
    def obj(self,name): self.lines.append('o '+name)
    def add(self,table,key,values):
        values=tuple(round(x,7) for x in values)
        if values not in table:
            table[values]=len(table)+1
            self.lines.append(key+' '+' '.join(f'{x:.7f}' for x in values))
        return table[values]
    def face(self,points,mat,coords=None):
        if getattr(self,'actuator',False):
            points=[(x,y*1.22,z) for x,y,z in points]
        if coords is None: coords=[(0,0),(0,1),(1,1),(1,0)]
        vi=[self.add(self.v,'v',p) for p in points]
        ti=[self.add(self.t,'vt',uv(mat,*t)) for t in coords[:len(points)]]
        for j in range(1,len(points)-1):
            ids=[0,j,j+1]
            ni=self.add(self.n,'vn',normal(*(points[i] for i in ids)))
            self.lines.append('f '+' '.join(f'{vi[i]}/{ti[i]}/{ni}' for i in ids))
            self.count+=1
    def save(self,name):
        (OUT/name).write_text('\n'.join(self.lines)+'\n',encoding='ascii')
        print(name,self.count,'triangles')
        return self.count

def rim(x,y,b,z,cx=0,cy=0):
    return [(cx+a,cy+d,z) for a,d in [(x,-y+b),(x,y-b),(x-b,y),(-x+b,y),
         (-x,y-b),(-x,-y+b),(-x+b,-y),(x-b,-y)]]

def join(a,b,mat,u=0,v=1,inside=False):
    for i in range(len(a)):
        j=(i+1)%len(a)
        pts=[a[i],a[j],b[j],b[i]]
        tex=[(u,0),(u,1),(v,1),(v,0)]
        if inside: pts.reverse();tex.reverse()
        M.face(pts,mat if isinstance(mat,str) else mat[i],tex)

def cap(loop,front,mat):
    M.face(loop if front else loop[::-1],mat,[(.5+.46*sin(2*pi*i/len(loop)),.5+.46*sin(2*pi*i/len(loop)+pi/2)) for i in range(len(loop))])

def facets(side,bevel='lip',top='steel',bottom='black'):
    return [side,bevel,top,bevel,side,bevel,bottom,bevel]

def solid(z0,z1,x,y,b,mat,cx=0,cy=0,end='gun'):
    a=rim(x,y,b,z0,cx,cy); d=rim(x,y,b,z1,cx,cy)
    join(a,d,mat);cap(a,False,end);cap(d,True,end)

# Extrude convex profiles expressed in (-z,y), counterclockwise.
def plate(profile,x0,x1,side,wall='gun'):
    area=sum(a*d-b*c for (a,b),(c,d) in zip(profile,profile[1:]+profile[:1]))
    if area<0: profile=profile[::-1]
    a=[(x0,y,-s) for s,y in profile]; b=[(x1,y,-s) for s,y in profile]
    join(a,b,wall)
    ss,yy=zip(*profile)
    st=[((s-min(ss))/(max(ss)-min(ss)),(y-min(yy))/(max(yy)-min(yy))) for s,y in profile]
    M.face(a[::-1],side,st[::-1]); M.face(b,side,st)

M=Mesh(); M.obj('hilt')
# Solid gold guard; the wings stay entirely behind the sheath mouth.
solid(0,.9,1.07,1.82,.39,facets('gun','gold','gold','gold'),end='gold')
def sparkle(side,s,y,w,h,x,peak,mats):
    ring=[(side*x,y+b*h,-s-a*w) for a,b in
          [(1,0),(.25,.26),(0,1),(-.25,.26),(-1,0),(-.25,-.26),(0,-1),(.25,-.26)]]
    for j in range(8):
        M.face([ring[j],ring[(j+1)%8],(side*peak,y,-s)][::side],mats[j%len(mats)])

for side in (-1,1):
    for direction in (-1,1):
        def wing(points,x0,x1,mat):
            plate([(s,y*direction) for s,y in points],*sorted((x0*side,x1*side)),mat,'gold')
        wing([(-3.55,.41),(-1.93,.93),(-.68,2.61),(-.5,.40)],.66,.965,'ink')
        wing([(-3.40,.47),(-1.96,1.18),(-.70,2.58),(-1.69,1.05)],.962,1.013,'lip')
        wing([(-1.82,.64),(-.81,2.1),(.11,1.54),(1.12,.48)],.955,1.09,'gun')
    # Forward ray clears the mouth (ends before z=-1.3).
    for j,(w,h,x,k) in enumerate([(1.96,2.92,1.10,'gold'),(1.42,1.96,1.19,'black'),(.92,1.34,1.24,'line')]):
        sparkle(side,-.81,0,w,h,x,x+.048,[k,'sun' if j==0 else ('ice' if j==2 else 'gun')])
solid(-1.15,-.97,.459,1.415,.14,'gun')
solid(.88,1.24,.69,.94,.2,facets('lip','edge'))
solid(1.21,15.4,.61,.82,.2,facets('wrap','garnet','black','black'))
solid(15.38,16.8,.64,.89,.19,facets('gun','lip','steel'))
solid(15.47,15.61,.66,.903,.18,'gold')
solid(16.37,16.78,.657,.912,.19,facets('shell','edge'))
# All blade additions beyond the mouth fit inside the 0.32 half bore.

half=[(.035,-1.30),(.26,-.695),(.26,1.09),(.16,1.30)]
section=half+[(-x,y) for x,y in reversed(half)]
tip=[(x,y,-43-2*y/1.30) for x,y in section]
bevel=[(x,y,z+.48) for x,y,z in tip]
root=[(x,y,-1.16) for x,y in section]
collar=rim(.44,1.4,.14,-1.16)
# Match the first ring vertex to the cutting edge on the +X side.
collar=collar[-1:]+collar[:-1]
back=[(x,y,.01) for x,y,z in collar]
join(root,collar,'lip')
join(collar,back,facets('lip','shell','edge'))
cap(back,True,'gun')

def flank(i,mat):
    j=(i+1)%8
    v0,v1=(0,1) if i<4 else (1,0)
    if i in (0,6): v0,v1=v1,v0
    M.face([bevel[i],bevel[j],root[j],root[i]],mat,
           [(0,v0),(0,v1),(1,v1),(1,v0)])

# Bilateral shoulder fittings.
def cheek(sign,points,inside,outside,material,wall='gun'):
    # Only outward-facing skins. Both sides have independent armour;
    # an inner wall facing across the transparent flat would show through.
    area=sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    if sign*area<0: points=points[::-1]
    edge=[(sign*outside,y,-s) for s,y in points]
    floor=[(sign*inside,y,-s) for s,y in points]
    join(floor,edge,wall)
    ss,yy=zip(*points)
    M.face(edge,material,[((s-min(ss))/(max(ss)-min(ss)),(y-min(yy))/(max(yy)-min(yy))) for s,y in points])

for sign in (-1,1):
    cheek(sign,[(1.16,.42),(2.63,.42),(4.77,1.07),(1.16,1.07)],.254,.294,'gold')
    cheek(sign,[(1.16,.6),(2.49,.6),(4.14,1.04),(1.16,1.04)],.29,.304,'steel')

M.obj('shell')
for i in (1,5): flank(i,'flat')

def trace(sign,points,width,offset,mat='line',tip_cut=False):
    # A single strip per path, shared corners at each bend.
    pairs=[]
    for i,(s,y) in enumerate(points):
        pair=[]
        for h in (y-width/2,y+width/2):
            d=42.52+2*h/1.3 if tip_cut and i==len(points)-1 else s
            if tip_cut: assert -.695<h<1.09
            pair.append((offset*sign,h,-d))
        pairs.append(pair)
    for (a,b),(c,d) in zip(pairs,pairs[1:]):
        q=[a,c,d,b]
        M.face(q[::sign],mat,[(0,0),(1,0),(1,1),(0,1)][::sign])

M.obj('core')
for i in (0,2,3,4,6,7): flank(i,'rim')
for i in range(8):
    j=(i+1)%8
    M.face([tip[i],tip[j],bevel[j],bevel[i]],'rim',[(0,1),(1,1),(1,0),(0,0)])
for i in range(3):
    M.face([tip[-1-i],tip[-2-i],tip[i+1],tip[i]],'rim')
# Arc swells between the three energy nodes; no ambient trails.
NODES=(10,23,36)
for sign in (-1,1):
    for phase,mat,x,w in [(1,'strand_c',.278,.26),(-1,'strand_v',.270,.206)]:
        samples=[(1.16+i*(42.24-1.16)/33,.16+phase*.60*sin(pi*(1.16+i*(42.24-1.16)/33-10)/13))
                 for i in range(34)]
        trace(sign,samples,w,x,mat,True)
    for s in NODES:
        sparkle(sign,s,.16,.92,.838,.285,.302,['ice','light'])
count=M.save('blade.obj')

M=Mesh(); M.obj('star')
# Two faceted inserts in opposing shallow windows, parent to sheath.
star=[(.81,0),(.194,.206),(0,1),(-.194,.206),(-.81,0),(-.194,-.206),(0,-1),(.194,-.206)]
for side in (-1,1):
    outer=[(side*.57,y,-24-s) for s,y in star]
    inner=[(side*.735,y*.54,-24-s*.54) for s,y in star]
    for i in range(8):
        j=(i+1)%8
        for pts,k in [([outer[i],outer[j],inner[j],inner[i]],['light','aqua','light','ocean','aqua','light','aqua','ocean'][i]),
                      ([inner[i],inner[j],(side*.843,0,-24)],'ice' if i%2 else 'light'),
                      ([outer[j],outer[i],(side*.44,0,-24)],'aqua')]:
            M.face(pts if side==1 else pts[::-1],k)
count+=M.save('star.obj')
M=Mesh();M.obj('sheath')
# Hollow sleeve. Bore remains clear throughout the stroke.
stations=[(-47,.32,.81,.16),(-46.37,.53,1.59,.21),(-45.52,.53,1.59,.21),
          (-45.35,.50,1.55,.19),(-27,.50,1.55,.19),(-26.4,.36,1.55,.09),
          (-21.6,.36,1.55,.09),(-21,.50,1.55,.19),(-9,.50,1.55,.19),
          (-8.55,.59,1.65,.22),(-1.57,.59,1.65,.22),(-1.3,.63,1.69,.23)]
rings=[rim(x,y,b,z) for z,x,y,b in stations]
navy=facets('navy','blue','blue','ink')
for a,b,m in zip(rings,rings[1:],[facets('gun'),facets('shell','edge'), 'black',
        navy,'gun','void','gun',navy,'gun',facets('black','gun','lip'),'lip']):
    join(a,b,m)
cap(rings[0],False,'gun')
inner=rim(.32,1.43,.025,-1.3)
bottom=rim(.32,1.43,.025,-45.65)
join(bottom,inner,'void',inside=True)
join(rings[-1],inner,'steel')
cap(bottom,True,'void')

# Octagonal bezel. Local u=-z, v=y; recessed back plate is the sleeve
# itself at |x|=.36. Each aperture is genuinely open to its crystal.
def window(x,u,v,b):
    return [(x,y,-24-z) for z,y,_ in rim(u,v,b,0)]
for side in (-1,1):
    frame=[window(side*x,u,v,b) for x,u,v,b in [
        (.35,3,1.75,.53),(.77,3,1.75,.53),(.9,2.84,1.62,.5),
        (.9,2.03,1.18,.54),(.73,1.80,1.105,.49),(.35,1.80,1.105,.49)]]
    for a,b,k in zip(frame,frame[1:]+frame[:1],
            ['gun','gold',facets('gold','steel','gold','gold'),'gold','ink','black']):
        join(a,b,k,inside=side<0)
    for z in (21.54,26.46):
        solid(-z-.075,-z+.075,.021,.59,.015,'gold',cx=side*.9)
# Gold boughs with a highlight ridge, sweeping from the star towards each end.
for side in (-1,1):
    for start,end,phase in [(8.65,21.15,1),(26.85,45.38,-1)]:
        for twig in (0,1):
            pts=[]
            for j in range(13):
                u=j/12
                s=start+(end-start)*u
                y=phase*(.82*sin(2*pi*u)+.06)
                if twig: y=phase*(-.67*sin(pi*u)+.09)
                pts.append((s,y))
            trace(side,pts,.25 if not twig else .128,.56-.034*twig,'gold')
            if not twig: trace(side,[(s,y+.087) for s,y in pts],.044,.568,'sun')
    for s in (14.94,36.14):
        sparkle(side,s,0,.54,.49,.58,.62,['gold','sun'])
    for points in [[(8.89,1.38),(13.63,1.38),(11.94,.83),(9.18,.81)],
                   [(29.91,1.43),(35.83,1.43),(33.1,.79),(31.67,.79)],
                   [(40.20,1.41),(45.39,1.41),(45.39,.46),(42.25,.71)]]:
        cheek(side,points,.486,.652,'gold')
        cheek(side,[(s,.95*y+.11) for s,y in points],.636,.675,'shell')
M.actuator=True
# Mirrored linear actuator covers. Exterior clearance for the slide.
for sign in (-1,1):
    def panel(points,x0,x1,mat,wall='gun'):
        plate(points,*sorted((sign*x0,sign*x1)),mat,wall)
    panel([(1.34,-.87),(1.34,.87),(1.89,1.3),(4.63,1.3),(3.67,.28),(3.67,-1.3),(1.91,-1.3)],.571,.822,'shell','lip')
    panel([(1.95,-.54),(2.16,-.76),(3.34,-.76),(3.34,-.31),(2.16,-.31)],.81,.857,'black')
    panel([(2.14,-.53),(2.26,-.64),(3.14,-.64),(3.14,-.42),(2.26,-.42)],.851,.864,'light','aqua')
    panel([(6.76,-1.28),(7.71,.53),(8.98,1.23),(8.98,-.8),(8.5,-1.28)],.54,.774,'shell','lip')
    panel([(7.14,1.27),(9.0,1.27),(8.1,.47),(7.62,.47)],.553,.785,'gun')
    panel([(3.66,-1.26),(3.66,-.78),(7.13,-.78),(6.88,-1.26)],.56,.739,'lip')
    panel([(4.46,1.24),(4.12,.87),(7.39,.87),(7.17,1.24)],.56,.735,'steel')
    for y in (-.45,.52):
        solid(-7.58,-3.65,.098,.099,.035,facets('lip','edge','edge'),sign*.67,y)
    solid(-7.52,-3.7,.032,.057,.025,'blue',sign*.599,.028)
# Release pivot with a visible bearing on either side.
solid(-4.64,-3.41,.38,.231,.08,'gun',cy=-1.48)
for sign in (-1,1):
    panel([(3.7,-1.48),(3.88,-1.66),(4.11,-1.66),(4.29,-1.48),(4.11,-1.30),(3.88,-1.30)],.37,.43,'gold')
M.obj('slide')
for sign in (-1,1):
    panel([(5.12,-.35),(4.88,-.05),(4.88,.41),(6.76,.41),(7.04,.08),(7.04,-.35)],.604,.865,'gold','lip')
    for x in (5.37,5.87,6.37):
        panel([(x,-.24),(x+.105,.25),(x+.18,.25),(x+.075,-.24)],.862,.878,'gun')
M.obj('trigger')
plate([(3.79,-1.56),(4.12,-1.55),(5.26,-1.89),(5.0,-2.11),(4.19,-1.96)],-.206,.206,'gold','lip')
plate([(4.97,-2.11),(5.24,-1.87),(5.95,-1.72),(5.67,-2.02)],-.194,.194,'gold','lip')
count+=M.save('sheath.obj')
assert count<=2500
# Straight alpha on the flats alone; all lit materials are opaque.
# Star texels are opaque, sky is translucent. Keep all sheath texels intact.
for y in range(28):
    for x in range(N):
        n=4*(y*N+x)
        star=n in glass_stars
        base[n+3]=255 if star else 150
        if star:glow[n:n+4]=base[n:n+4]
# Fade the two ribbons into the translucent field outside their narrow spine.
for y in range(240,256):
    t=abs(max(0,min(1,(y-242)/11))-.5)
    for x in range(168,256):
        k=4*(y*N+x)
        base[k+3]=round(48+207*exp(-(t/.245)**2))
        glow[k+3]=round(255*exp(-(t/.175)**2)) if t<.36 else 0
png('tachi.png',base)
png('tachi_glow.png',glow)
print('Total:',count)


# Single planes: enable two-sided rendering on the ring material.
# Local (u,v) maps to (-Z,Y) for +X and (X,Y) for +Z.
def halo(name,axis,z,old,extent,phase):
    # Extent is measured to the outermost star tip. Size ornaments by
    # the original radius so they don't get scaled a second time.
    H=Mesh()
    H.obj(name)
    def point(u,v):return (0,v,z-u) if axis=='x' else (u,v,z)
    def polar(a,t):return point(t*cos(a),t*sin(a))
    def arc(a,b,n,rad,width,k):
        for i in range(n):
            x=a+(b-a)*i/n
            y=a+(b-a)*(i+1)/n
            H.face([polar(x,rad-width),polar(x,rad),polar(y,rad),polar(y,rad-width)],k)

    star_r=.222*old
    star_t=.294*old
    center=extent-star_r
    r=center-star_r-.02*old
    arc(0,2*pi,56,r,.1075*old,'violet')
    for i in range(4):
        a=phase+i*pi/2
        # Leave angular space between the star rays and each tick.
        delta=.056*1.064*old/(r+.12*old)
        shift=max(.29,star_t/center+delta+.045)
        for j in (-1,1):
            t=a+j*shift
            arc(t-delta,t+delta,1,r+.208*old,.176*old,'ice')
        def local(u,v):
            return point(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a))
        pts=[local(center+star_r*u,star_t*v) for u,v in
             [(1,0),(.28,.28),(0,1),(-.28,.28),(-1,0),(-.28,-.28),(0,-1),(.28,-.28)]]
        for j in range(8):
            H.face([local(center,0),pts[j],pts[(j+1)%8]],'sun' if j%2 else 'ice')
        q=a+pi/4
        d=r+.128*old
        H.face([point(d*cos(q)+old*.082*cos(j*pi/4),d*sin(q)+old*.082*sin(j*pi/4)) for j in range(8)],
               'light',[(.5+.45*cos(j*pi/4),.5+.45*sin(j*pi/4)) for j in range(8)])
    assert H.save(name+'.obj')<=300

halo('ring_guard','x',.45,3.87,3.87*1.233*1.2,pi/4)
halo('ring_blade','z',0,2.43,4.5,0)
halo('ring_sheath','x',-24,3.33,3.33*1.233,pi/4)

# Original procedural sword trail. Straight RGBA; +U is the leading edge.
def star_trail():
    rng=Random(918)
    W,H=256,64
    data=bytearray(W*H*4)
    def clamp(x):return min(1,max(0,x))
    def bell(d,w):return exp(-(d/w)**2)
    def ramp(t):
        t=clamp(t)
        return t*t*(3-2*t)
    stars=[(191,14,5.7),(145,39,3.7),(232,33,3.0)]
    streaks=[(rng.uniform(4,61),rng.uniform(.25,.75),rng.uniform(.11,.38),
              rng.uniform(1,6),rng.uniform(.27,.65)) for _ in range(24)]
    for y in range(H):
        for x in range(W):
            u=x/(W-1)
            v=y/(H-1)
            k=(y*W+x)*4
            t=v+.055*sin(7*u+v*2)-.064*(1-u)
            band=bell(t-.32,.15)
            rim=bell(t-.31,.031)
            start=.17+.29*v+.12*sin(31*v)+.065*sin(63*v)+.035*cos(79*v)
            a=ramp((u-start)/.37)*(.62+.145*u)*ramp(1.04-v**7)*ramp((1-v)*8+.1)
            a*=.92+.08*sin(67*t+u*6)
            blue=mix(col('090f3a'),col('183c97'),u*.45+band*.55)
            c=mix(blue,col('5432af'),.7*bell(t-.66,.18)+.31*rim)
            c=mix(c,col('5179ef'),.38*band+.15*rim)
            def add(rgb,m):
                nonlocal a,c
                m=clamp(m)
                b=m+a*(1-m)
                if b>0: c=mix(c,rgb,m/b)
                a=b
            for h,pos,length,drift,sw in streaks:
                yy=h+drift*sin(u*4+h*.18)
                if abs(y-yy)<2.1:
                    val=bell(y-yy,sw)*bell(u-pos,length)*(.47+.23*sin(x*.083+h))
                    add(col('558cef') if h<36 else col('8266ff'),val)
            # Two fine curved filaments break into dust towards the tail.
            for height,amp,phase in [(8,5,.4),(45,7,2.1)]:
                yy=height+amp*sin(phase+u*4.6)
                add(col('84bdff'),.73*bell(y-yy,.53)*ramp(u*6)*(.66+.34*sin(18*u)))
            d=255-x
            add(col('275cfb'),.58*bell(d,10))
            add(col('73bbff'),.88*bell(d,2.9))
            add(col('ebfaff'),bell(d,.99))
            add(col('97dbff'),.91*bell(y-.23,.95)*ramp((u-.13)*1.25))
            for sx,sy,r in stars:
                dx=abs(x-sx);dy=abs(y-sy)
                add(col('6696ff'),.48*bell(dx+dy,r))
                add(col('edffff'),clamp(1.3-(dx*dy*.94+(dx+.73*dy)/r)))
            data[k:k+4]=bytes((*c,round(255*a*ramp(x/51))))
    for _ in range(240):
        x=rng.randrange(6,253);y=rng.randrange(2,H-1)
        k=4*(y*W+x)
        m=rng.random()
        c=mix(col('658cfb'),col('f3ffff'),m)
        data[k:k+4]=bytes((*c,max(data[k+3],round(255*(.37+.63*m)*ramp(x/65)))))
    png('star_trail.png',data,W,H)
star_trail()
