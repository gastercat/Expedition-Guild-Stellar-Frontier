"""Rena | 星界太刀・熒惑 Ch8。Python 3.10+ 標準庫，從任意目錄執行 python3 build_tachi.py。
OBJ 面皆為三角形，座標 x 左右、+y 刀背、-z 刀尖。UV 原點左下。
共用 tachi.png，tachi_glow.png 為透明底自發光層。所有輸出寫在腳本旁。
"""
from pathlib import Path
from math import exp, sin, pi, sqrt
import struct, zlib

OUT = Path(__file__).resolve().parent
N = 256
base = bytearray(bytes((16,24,39,255))*N*N)
glow = bytearray(N*N*4)
regions = {}

def png(name, pixels):
    def u(n): return struct.pack('>I', n)
    def chunk(tag,data): return u(len(data))+tag+data+u(zlib.crc32(tag+data))
    scan = b''.join(b'\0'+pixels[i:i+4*N] for i in range(0,len(pixels),4*N))
    data = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',u(N)+u(N)+bytes([8,6,0,0,0]))+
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
tile('flat',2,2,252,24,metal('580414','ac1123','ee4250'))
tile('steel',2,242,124,12,metal('657892','c7d8ee','ffffff'))
tile('rim',130,242,124,12,lambda u,v:mix(col('ff263d'),col('ffaf9f'),.85*abs(2*v-1)**4),True)
tile('edge',2,30,252,12,metal('9bb0d1','e6f9ff','ffffff',2,.06))
tile('navy',2,46,252,32,metal('170711','660d24','c7354e',2,.23))
tile('wrap',2,82,124,48,braid)
tile('shell',130,82,124,48,metal('52617a','d6e4f4','ffffff',1,.38))
tile('black',2,134,124,24,metal('080e1a','233148','405670',1,.28))
tile('gun',130,134,124,24,metal('202939','485871','92a9c6',1,.24))
tile('gold',2,162,80,24,metal('975625','ecaa43','ffedaf',1,.25))
tile('blue',86,162,80,24,metal('2e0815','86152e','f75971',1,.33))
tile('lip',170,162,84,24,metal('40556e','869ebc','cce5ff',1,.36))
tile('line',2,190,252,16,lambda u,v:mix(col('fa1128'),col('ffb8a1'),1-abs(2*v-1)),True)
for n,(k,c) in enumerate([('void','070e1d'),('garnet','592138'),('ink','34070d'),
                        ('light','ff263d'),('ice','ffe2be'),('aqua','ff5161'),('ocean','bf041c'),('white','eef8ff')]):
    tile(k,2+32*n,210,28,28,lambda u,v:col(c),k in ('light','ice','aqua','ocean'))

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
        self.lines=['# EGSF Yinghuo | tachi.png + tachi_glow.png']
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
# Angular tsuba, bright machined shoulder, full length wrap.
guard=[rim(x,y,b,z) for z,x,y,b in [(0,1.14,2.04,.48),(.15,1.3,2.20,.57),
      (.31,1.3,2.20,.57),(.73,1.3,2.20,.57),(.9,1.13,2.03,.48)]]
for a,b,k in zip(guard,guard[1:],['lip','edge','gun','lip']):
    join(a,b,k)
cap(guard[0],False,'gun')
cap(guard[-1],True,'black')
for side in (-1,1):
    plate([(-.62,-.53),(-.62,.23),(-.40,.53),(-.40,-.23)],
          *sorted((side*1.294,side*1.31)),'light')

solid(-1.15,-.97,.459,1.415,.14,'gun')
solid(.88,1.24,.69,.94,.2,facets('lip','edge'))
solid(1.21,15.4,.61,.82,.2,facets('wrap','garnet','black','black'))
solid(15.38,16.8,.64,.89,.19,facets('gun','lip','steel'))
solid(15.47,15.61,.66,.903,.18,'gold')
solid(16.37,16.78,.657,.912,.19,facets('shell','edge'))
# Mirrored red power contacts between the guard and the throat collar.
for sign in (-1,1):
    plate([(.07,-.86),(.37,-.59),(.37,.59),(.07,.86)],
          *sorted((sign*.44,sign*.54)),'line','ocean')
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
    M.face([bevel[i],bevel[j],root[j],root[i]],mat,
           [(0,v0),(0,v1),(1,v1),(1,v0)])

# Opposed diagonal sleeves. No volume crosses the translucent blade.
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

for side in (-1,1):
    # Upper plate on -x, lower plate on +x.
    def ferrule(points,x0,x1,k):
        cheek(side,[(s,y if side<0 else .06-.70*y) for s,y in points],x0,x1,k)
    ferrule([(1.16,-.14),(2.64,-.14),(4.74,1.03),(1.16,1.03)],.26,.287,'black')
    ferrule([(1.16,-.05),(2.55,-.05),(3.81,.67),(1.16,.67)],.285,.302,'shell')
    ferrule([(1.16,.71),(3.72,.71),(4.42,1.025),(1.16,1.025)],.284,.305,'edge')
    ferrule([(3.42,.39),(5.58,.39),(6.34,.74),(4.05,.74)],.263,.281,'lip')
    ferrule([(3.92,.61),(5.8,.61),(6.34,.74),(4.05,.74)],.28,.292,'steel')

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
join(tip,bevel,'rim')
for i in range(3):
    M.face([tip[-1-i],tip[-2-i],tip[i+1],tip[i]],'rim')
# Rei top (-X): twin paths dropping at one third. Bottom (+X): single rising path.
trace(-1,[(2.13,.12),(13.35,.12),(14.60,-.415),(43,-.415)],.263,.273,tip_cut=True)
trace(-1,[(3.86,.945),(13.5,.945),(14.53,.405),(43,.405)],.204,.271,tip_cut=True)
trace(1,[(2.43,.02),(25.96,.02),(27.46,.693),(43,.693)],.314,.274,tip_cut=True)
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
            ['gun','lip',facets('shell','steel','edge','lip'),'gun','ink','black']):
        join(a,b,k,inside=side<0)
    for z in (21.54,26.46):
        solid(-z-.075,-z+.075,.021,.59,.015,'gold',cx=side*.9)
# Side armour and signal paths clear the central window on both sides.
for side in (-1,1):
    trace(side,[(8.61,-.59),(17.35,-.59),(18.35,.135),(21.17,.135)],.245,.523)
    trace(side,[(26.84,.135),(29.0,.135),(30.12,-.59),(39.13,-.59)],.245,.523)
    trace(side,[(42.55,-.96),(43.68,.31)],.21,.525)
    def trim(points,lo=.491,hi=.602,k='shell'):
        cheek(side,points,lo,hi,k,'lip')
    for a,b in [(18.44,21.26),(26.74,29.56)]:
        trim([(a,-1.48),(b,-1.48),(b-.59,-.81),(a+.59,-.81)])
    trim([(37.33,-1.47),(42.15,-1.47),(43.18,-.39),(38.59,-.39)])
    trim([(41.7,-.42),(42.91,-.42),(44.72,1.36),(43.54,1.36)],.497,.616,'steel')
    trim([(43.03,.65),(45.48,.65),(45.48,1.39),(43.74,1.39)],.497,.632)
    trim([(38.46,-.47),(42.28,-.47),(42.46,-.32),(38.62,-.32)],.595,.627,'edge')
    trim([(8.35,.04),(9.24,.04),(10.53,1.38),(9.62,1.38)],.48,.708)
    for d in (9.60,10.18):
        trim([(d,.29),(d+.26,.29),(d+1.34,1.39),(d+1.08,1.39)],.492,.599,'steel')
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
base[3:28*N*4:4]=bytes([128])*(28*N)
png('tachi.png',base)
png('tachi_glow.png',glow)
print('Total:',count)
