"""Inspect shipped geometry without Minecraft. OBJ groups are undeformed bind geometry."""
from pathlib import Path
import argparse,struct,csv
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
CRIMSON=[2,3,4,5,8,12,1,6,7,9,10,13,14,15,16,17,18,19,20,21,22]
names=['vespers','crimson','winter','rose','emerald','celestial']
def parts(buf,name):
    p=0
    if name in names[:2]:
        slots=range(16) if name=='vespers' else CRIMSON
    else:
        tag,replace,flags,fur,n=struct.unpack_from('>4sIBBH',buf)
        if tag!=b'RW01':raise ValueError(tag)
        p=12
        slots=[None]*n
    for i,slot in enumerate(slots):
        on=off=alpha=effect=0
        if slot is None:
            code,on,off,alpha,*motion=struct.unpack_from('>BBBB7f',buf,p)
            slot=code&63
            effect=code&192
            p+=32
        n,f=struct.unpack_from('>ii',buf,p)
        p+=8
        v=np.frombuffer(buf,'>f4',n*8,p).reshape(n,8)
        p+=32*n
        q=np.frombuffer(buf,'>u2',f*4,p).reshape(f,4)
        p+=8*f
        if (name,slot) in [('vespers',11),('crimson',18)]:p+=12*n
        if not np.isfinite(v).all() or q.max()>=n:raise ValueError((name,i))
        yield i,slot,on,off,alpha,effect,v,q
    if p!=len(buf):raise ValueError((name,p,len(buf)))
def report(path,obj):
    with (path/'inventory.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('entry panel slot require exclude translucent effect vertices quads minX minY minZ maxX maxY maxZ'.split())
        for name in names:
            data=ROOT/'source/extracted/assets/rudbeckia'
            if name not in names[:2]:data=data/'wardrobe'
            off=1
            out=(path/(name+'.obj')).open('w') if obj else None
            for i,slot,on,no,alpha,effect,v,q in parts((data/(name+'.bin')).read_bytes(),name):
                xyz=v[:,:3]*16
                w.writerow([name,i,slot,on,no,alpha,effect,len(v),len(q),*xyz.min(0),*xyz.max(0)])
                if out:
                    out.write(f'o {name}_{i}_slot_{slot}\n')
                    for (x,y,z),(_,_,_,u,t,a,b,c) in zip(xyz,v):
                        out.write(f'v {x} {-y} {-z}\nvt {u} {1-t}\nvn {a} {-b} {-c}\n')
                    for face in q.astype(int)+off:out.write('f '+' '.join(f'{k}/{k}/{k}' for k in face)+'\n')
                    off+=len(v)
            if out:out.close()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--obj',action='store_true')
    p.add_argument('-o',type=Path,default=ROOT/'asset-library/engine/build/inspection')
    args=p.parse_args()
    args.o.mkdir(exist_ok=True,parents=True)
    report(args.o,args.obj)
