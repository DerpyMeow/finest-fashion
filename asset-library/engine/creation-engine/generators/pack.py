"""Smaller files for the JAR. Meshes and pictures are only stored differently: unpacked they are bit for bit the same.

RW02 keeps every RW01 header. Vertices and faces follow channel by channel, as steps between neighbours, sorted by byte."""
import struct,zlib
import numpy as np

def planes(a,bits):
    """a: (entries, channels), unsigned. Steps wrap round, so nothing is lost."""
    d=np.diff(a,axis=0,prepend=np.zeros((1,a.shape[1]),a.dtype));return d.T.astype(f'>u{bits//8}').copy().view('u1').reshape(a.shape[1],len(a),bits//8).transpose(0,2,1).tobytes()
def back(b,count,channels,bits):
    k=bits//8;d=np.frombuffer(b,'u1').reshape(channels,k,count).transpose(0,2,1).copy().view(f'>u{k}')[...,0].astype(f'u{k}');return np.cumsum(d,axis=1,dtype=f'u{k}').T
def _walk(data):
    count=struct.unpack('>4sIBBH',data[:12])[4];at=12;out=[]
    for _ in range(count):
        head=data[at:at+40];n,q=struct.unpack('>ii',head[32:]);at+=40;v=data[at:at+32*n];at+=32*n;f=data[at:at+8*q];at+=8*q;out.append((head,n,q,v,f))
    if at!=len(data):raise ValueError('Trailing mesh data')
    return out
def mesh(data):
    if data[:4]!=b'RW01':raise ValueError('Not an RW01 mesh')
    out=[b'RW02'+data[4:12]]
    for head,n,q,v,f in _walk(data):
        out+=[head,planes(np.frombuffer(v,'>u4').reshape(n,8).astype('u4'),32),planes(np.frombuffer(f,'>u2').reshape(q,4).astype('u2'),16)]
    out=b''.join(out)
    if unmesh(out)!=data:raise ValueError('Packing changed a mesh')
    return out
def unmesh(data):
    out=[b'RW01'+data[4:12]]
    for head,n,q,v,f in _walk(data):out+=[head,back(v,n,8,32).astype('>u4').tobytes(),back(f,q,4,16).astype('>u2').tobytes()]
    return b''.join(out)

def _chunks(png):
    i=8
    while i<len(png):
        n=struct.unpack('>I',png[i:i+4])[0];yield png[i+4:i+8],png[i+8:i+8+n];i+=12+n
def pixels(png):
    """The unfiltered bytes of an 8 bit PNG: rows, bytes a row, bytes a pixel."""
    head=body=b''
    for t,d in _chunks(png):
        if t==b'IHDR':head=d
        elif t==b'IDAT':body+=d
    w,h,depth,kind,_,_,lace=struct.unpack('>IIBBBBB',head)
    if depth!=8 or lace or kind not in(2,6):return None
    k={2:3,6:4}[kind];raw=np.frombuffer(zlib.decompress(body),'u1').reshape(h,1+w*k);o=np.zeros((h,w,k),'u1');up=np.zeros((w,k),'u1')
    for y in range(h):
        t=raw[y,0];r=raw[y,1:].reshape(w,k)
        if t==0:up=r
        elif t==1:up=np.cumsum(r,axis=0,dtype='u1')
        elif t==2:up=r+up
        else:
            line=bytearray(r.tobytes());p=up.tobytes()
            for i in range(len(line)):
                a=line[i-k] if i>=k else 0;b=p[i];c=p[i-k] if i>=k else 0
                if t==3:z=(a+b)//2
                else:
                    e=a+b-c;x,y_,s=abs(e-a),abs(e-b),abs(e-c);z=a if x<=y_ and x<=s else b if y_<=s else c
                line[i]=line[i]+z&255
            up=np.frombuffer(bytes(line),'u1').reshape(w,k)
        o[y]=up
    return head,o
def rows(p,*sets):
    """The rows of a picture behind the filter that suits each one, as PNG stores them: once for every set of allowed filters.
    A strip at a time, because a whole picture in five filters needs more than a gigabyte."""
    h,w,k=p.shape;out=[np.empty((h,1+w*k),'u1') for _ in sets];zero=np.zeros((1,w,k),'u1');step=max(1,min(h,(1<<18)//(w*k)))
    for y in range(0,h,step):
        q=p[y:y+step];n=len(q);b=np.concatenate((zero if y==0 else p[y-1:y],q[:-1]));a=np.zeros_like(q);a[:,1:]=q[:,:-1];F=[q,q-a,q-b]
        if max(map(max,sets))>2:
            c=np.zeros_like(q);c[:,1:]=b[:,:-1];A,B,C=(x.astype('i2') for x in(a,b,c));d,e=B-C,A-C;x,y_,z=abs(d),abs(e),abs(d+e);F+=[q-((A+B)>>1).astype('u1'),q-np.where((x<=y_)&(x<=z),a,np.where(y_<=z,b,c))]
        F=np.stack(F).reshape(len(F),n,w*k);cost=np.minimum(F,0-F).sum(2,dtype='i8');line=np.arange(n)
        for o,s in zip(out,sets):best=cost[list(s)].argmin(0);o[y:y+n,0]=best;o[y:y+n,1:]=F[best,line]
    return out
def wrap(head,body):
    """A PNG file. head: what stands in IHDR."""
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d));return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',head)+ch(b'IDAT',body)+ch(b'IEND',b'')
def squeeze(lines,level=9):
    q=zlib.compressobj(level,zlib.DEFLATED,15,9,zlib.Z_FILTERED);return q.compress(lines)+q.flush()
SIMPLE,EVERY=(0,1,2),(0,1,2,3,4)
def solid(p):return p[...,:3] if p.shape[2]==4 and (p[...,3]==255).all() else p
def head(p):return struct.pack('>IIBBBBB',p.shape[1],p.shape[0],8,{3:2,4:6}[p.shape[2]],0,0,0)
def smallest(p):
    """The PNG of a picture for the JAR: with all five filters, or with the three simple ones where that is smaller."""
    from concurrent.futures import ThreadPoolExecutor
    p=solid(p);h=head(p)
    # zlib works beside the interpreter, so both are tried at once.
    with ThreadPoolExecutor(2) as pool:simple,every=(wrap(h,b) for b in pool.map(squeeze,rows(p,SIMPLE,EVERY)))
    return every if len(every)<len(simple) else simple
def picture(png,level=9):
    """The same pixels behind the row filter that suits each row. Returns the smaller file."""
    r=pixels(png)
    if r is None:return png
    out=wrap(r[0],squeeze(rows(r[1],EVERY)[0],level));return out if len(out)<len(png) else png
