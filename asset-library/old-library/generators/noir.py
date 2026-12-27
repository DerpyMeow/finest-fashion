"""Bake the black version of Ruby's fur. Only the color changes: every hair keeps its place in the original tile.

Run from the library folder: python -m generators.noir"""
from pathlib import Path
import struct,zlib
import numpy as np
TEXTURES=Path(__file__).resolve().parents[2]/'source/src/main/resources/assets/finest_fashion/textures'

def decode(data):
    """Plain 8-bit RGB or RGBA PNG to an array."""
    w,h,depth,kind=struct.unpack('>IIBB',data[16:26]);n={2:3,6:4}[kind];assert depth==8 and data[28]==0
    body=b'';i=8
    while i<len(data):
        size=struct.unpack('>I',data[i:i+4])[0]
        if data[i+4:i+8]==b'IDAT':body+=data[i+8:i+8+size]
        i+=12+size
    raw=np.frombuffer(zlib.decompress(body),'uint8').reshape(h,1+w*n);out=np.zeros((h,w*n),'uint8');last=np.zeros(w*n,int)
    for y in range(h):
        f=raw[y,0];line=raw[y,1:].astype(int)
        if f==1:
            line=np.cumsum(line.reshape(w,n),0).reshape(-1)&255
        elif f==2:line=(line+last)&255
        elif f in (3,4):
            line=line.tolist();up=last.tolist()
            for x in range(w*n):
                a=line[x-n] if x>=n else 0;b=up[x]
                if f==3:q=(a+b)//2
                else:
                    c=up[x-n] if x>=n else 0;p=a+b-c;d=(abs(p-a),abs(p-b),abs(p-c));q=a if d[0]<=d[1] and d[0]<=d[2] else b if d[1]<=d[2] else c
                line[x]=(line[x]+q)&255
            line=np.array(line)
        out[y]=line;last=line
    return out.reshape(h,w,n)

def encode(px):
    def chunk(tag,b):return struct.pack('>I',len(b))+tag+b+struct.pack('>I',zlib.crc32(tag+b))
    h,w,n=px.shape
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{3:2,4:6}[n],0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r.tobytes() for r in px),9))+chunk(b'IEND',b'')

def bake():
    fur=decode((TEXTURES/'crimson.png').read_bytes())[:512,:512,:3].astype(float)
    light=fur@np.array([.30,.55,.15])
    # Deep neutral recesses, soft charcoal on the raised hairs.
    level=6+.72*np.clip(light-12,0,None)+.0022*np.clip(light-38,0,None)**2
    return np.stack([level*c for c in (.99,.97,1.03)],-1).clip(0,255).astype('uint8')
if __name__=='__main__':
    (TEXTURES/'noir_fur.png').write_bytes(encode(bake()));print('Baked',TEXTURES/'noir_fur.png')
