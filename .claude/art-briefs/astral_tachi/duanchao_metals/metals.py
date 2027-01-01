'''斷潮第一版金屬。執行 python3 metals.py 生成原尺寸 PNG。
用 python3 metals.py 1024 128 在指定尺寸重新計算各色反光。
預設尺寸逐像素對應 ead9d545 的 rena_round3/tachi.png。
flat 刀面鋼、edge 刃口、navy 深藍鞘、shell 銀殼、black 黑鋼、
gun 槍灰、gold 金、blue 藍鋼、lip 鋼邊。原貼圖座標由左上起算。
'''
from pathlib import Path
from math import exp, sin, pi
import struct, zlib, sys

OUT = Path(__file__).resolve().parent
def png(name, pixels, w, h):
    def u(n): return struct.pack('>I', n)
    def chunk(tag,data): return u(len(data))+tag+data+u(zlib.crc32(tag+data))
    scan = b''.join(b'\0'+pixels[i:i+4*w] for i in range(0,len(pixels),4*w))
    data = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',u(w)+u(h)+bytes([8,6,0,0,0]))+
            chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b''))
    (OUT/name).write_bytes(data)

def mix(a,b,t):
    t=max(0,min(1,t))
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))

def col(s): return tuple(bytes.fromhex(s))

def metal(a,b,c,repeat=2,tilt=.15):
    lo,mid,hi=map(col,(a,b,c))
    def paint(u,v):
        d=(u*repeat+tilt*v+.11)%1
        q=.54+.19*sin((d-.18)*2*pi)+.22*v
        body=mix(lo,mid,q-.31*exp(-((d-.66)/.064)**2))
        return mix(body,hi,.89*exp(-((d-.48)/.13)**2)+.16*v*v)
    return paint


def tile(key,x,y,w,h,shader):
    if len(sys.argv)==3:
        w,h=map(int,sys.argv[1:])
    if min(w,h)<2:
        raise ValueError('Each dimension must be at least 2')
    pixels=bytearray()
    for j in range(h):
        for i in range(w):
            pixels.extend(shader(i/(w-1),j/(h-1)))
            pixels.append(255)
    png(key+'.png',pixels,w,h)

if __name__=='__main__':
    if len(sys.argv) not in (1,3):
        sys.exit('python3 metals.py [width height]')
    tile('flat',2,2,252,24,metal('657892','c7d8ee','ffffff'))
    tile('edge',2,30,252,12,metal('9bb0d1','e6f9ff','ffffff',2,.06))
    tile('navy',2,46,252,32,metal('061127','143568','4776ab',2,.23))
    tile('shell',130,82,124,48,metal('52617a','d6e4f4','ffffff',1,.38))
    tile('black',2,134,124,24,metal('080e1a','233148','405670',1,.28))
    tile('gun',130,134,124,24,metal('202939','485871','92a9c6',1,.24))
    tile('gold',2,162,80,24,metal('975625','ecaa43','ffedaf',1,.25))
    tile('blue',86,162,80,24,metal('0a1b34','214476','5998ce',1,.33))
    tile('lip',170,162,84,24,metal('40556e','869ebc','cce5ff',1,.36))
