"""Rena | 斷潮 A。Python 3.10+ 標準庫，從任意目錄執行 python3 build_tachi.py。
OBJ 面皆為三角形，座標 x 左右、+y 刀背、-z 刀尖。UV 原點左下。
共用 tachi_1.png / tachi_2.png / tachi_3.png，tachi_glow.png 為透明底自發光層。所有輸出寫在腳本旁。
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
tile('flat',2,2,252,24,metal('657892','c7d8ee','ffffff'))
tile('steel',2,242,124,12,metal('657892','c7d8ee','ffffff'))
tile('rim',130,242,124,12,lambda u,v:mix(col('5ce1e6'),col('efffff'),.36+.64*v),True)
tile('edge',2,30,252,12,metal('9bb0d1','e6f9ff','ffffff',2,.06))
tile('navy',2,46,252,32,metal('061127','143568','4776ab',2,.23))
tile('wrap',2,82,124,48,braid)
tile('shell',130,82,124,48,metal('52617a','d6e4f4','ffffff',1,.38))
tile('black',2,134,124,24,metal('080e1a','233148','405670',1,.28))
tile('gun',130,134,124,24,metal('202939','485871','92a9c6',1,.24))
tile('gold',2,162,80,24,metal('975625','ecaa43','ffedaf',1,.25))
tile('blue',86,162,80,24,metal('0a1b34','214476','5998ce',1,.33))
tile('lip',170,162,84,24,metal('40556e','869ebc','cce5ff',1,.36))
tile('line',2,190,252,16,lambda u,v:mix(col('18c6de'),col('d2ffff'),1-abs(2*v-1)),True)
for n,(k,c) in enumerate([('void','070e1d'),('garnet','592138'),('ink','0b223d'),
                        ('light','5ce1e6'),('ice','ceffff'),('aqua','17b8d2'),('ocean','087794'),('white','eef8ff')]):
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
        self.lines=['# EGSF Undertow | tachi_1.png / tachi_2.png / tachi_3.png + tachi_glow.png']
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
          *sorted((side*1.294,side*1.31)),'gold')

solid(-1.15,-.97,.459,1.415,.14,'gun')
solid(.88,1.24,.69,.94,.2,facets('lip','edge'))
solid(1.21,15.4,.61,.82,.2,facets('wrap','garnet','black','black'))
solid(15.38,16.8,.64,.89,.19,facets('gun','lip','steel'))
solid(15.47,15.61,.66,.903,.18,'gold')
solid(16.37,16.78,.657,.912,.19,facets('shell','edge'))
# Only one core is visible per tier. A 0.26 half-thickness flat leaves
# 0.02 units for raised inlays on each side within the original 0.56.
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

M.obj('shell')
for i in (1,5): flank(i,'flat')

def ribbon(points,width,mat='line',offset=.274,slant=False):
    # Parallel strips on the two exposed flats, normal +X and -X.
    # Each pair defines the low and high limits of a ribbon at one station.
    for sign in (1,-1):
        pairs=[]
        for j,(d,y) in enumerate(points):
            pair=[]
            for yy in (y-width/2,y+width/2):
                end=42.52+2*yy/1.30
                s=end if slant and j==len(points)-1 else d
                assert -.695<yy<1.09 and 1.16<=s<=end+.00001
                pair.append((offset*sign,yy,-s))
            pairs.append(pair)
        for (a,b),(c,d) in zip(pairs,pairs[1:]):
            q=[a,c,d,b]
            uvmap=[(0,0),(1,0),(1,1),(0,1)]
            M.face(q[::sign],mat,uvmap[::sign])

def node(z):
    # Faceted four-point marker standing proud of the orbit.
    for sign in (1,-1):
        ring=[(.278*sign,.17+y,-z-s) for s,y in
              [(.84,0),(.185,.195),(0,.796),(-.185,.195),
               (-.84,0),(-.185,-.195),(0,-.796),(.185,-.195)]]
        for i,p in enumerate(ring):
            q=[p,ring[(i+1)%8],(.28*sign,.17,-z)]
            M.face(q[::sign],'ice' if i%2 else 'light')

for tier in (1,2,3):
    M.obj('core_'+str(tier))
    for i in (0,2,3,4,6,7):
        cutting=i in (0,6,7)
        mat='rim' if tier==3 or (tier==2 and cutting) else ('edge' if cutting else 'steel')
        flank(i,mat)
    endmat='rim' if tier==3 else 'edge'
    join(tip,bevel,endmat)
    for i in range(3):
        M.face([tip[-1-i],tip[-2-i],tip[i+1],tip[i]],endmat)
    if tier==1:
        ribbon([(1.16,.12),(36,.12)],.696,'ink',.265)
        ribbon([(1.16,.12),(35.9,.12)],.4704)
    elif tier==2:
        ribbon([(1.16,.49),(14,.49),(15.55,.32),(43,.32)],.31,slant=True)
        ribbon([(14.25,.47),(16.25,-.384),(43,-.384)],.274,'light',.269,True)
    else:
        ribbon([(1.16,.17),(43,.17)],.276,slant=True)
        for start,end,direction in [(7,26,1),(26,37.4,-1)]:
            arc=[(start+(end-start)*i/12,.17+direction*.688*sin(pi*i/12))
                 for i in range(13)]
            ribbon(arc,.235,'light',.267)
        for z in (7,26,37.4): node(z)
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
assert count<=3000
png('tachi_1.png',base)
# Straight alpha. Keep all emissive islands and the steel fittings unchanged.
for tier,alpha in [(2,128),(3,46)]:
    for j in range(28):
        for i in range(N):
            v=max(0,min(1,(j-2)/23))
            k=4*(j*N+i)
            w=.3+.7*exp(-((i/N+.06*v-.51)/.19)**2)
            color=mix(col('239aad'),col('5ce1e6'),w)
            if tier==2: color=mix(base[k:k+3],color,.48)
            base[k:k+4]=bytes((*color,alpha))
    png(f'tachi_{tier}.png',base)
png('tachi_glow.png',glow)
print('Total:',count)
