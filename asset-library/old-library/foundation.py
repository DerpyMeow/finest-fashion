#!/usr/bin/env python3
"""Close the open necks and shoulders of Violet and Crimson.

The frozen VV1.4 meshes stay the source. Closures are appended to them, so every
original vertex and face keeps its place. Run this file to rewrite the resources."""
import struct
from zipfile import ZipFile
import numpy as np
from generators.build import ROOT,BASE
from generators.core import Mesh,seal
RESOURCES=ROOT.parent/'source/src/main/resources/assets/finest_fashion'
# File order of the slots, the slot followed by three extra floats per vertex, then
# the closures as slot -> (rim height, dome height, rings).
LAYOUT={
    'vespers':(tuple(range(16)),11,{2:(-.6,.95,6)}),
    'crimson':((2,3,4,5,8,12,1,6,7,9,10,13,14,15,16,17,18,19,20,21,22),18,
               {2:(-.56,.95,6),**{s:(-.11,.02,2) for s in (3,4,9,10)}}),
}
SKIN=(.375,.125)  # Middle of the plain skin tile, shared by both atlases.

def original(name):
    with ZipFile(BASE) as jar:return jar.read(f'assets/rudbeckia/{name}.bin')

def slots(name,data):
    order,extra,_=LAYOUT[name];pos=0;result={}
    for slot in order:
        n,q=struct.unpack_from('>ii',data,pos);pos+=8
        v=np.frombuffer(data,'>f4',n*8,pos).reshape(-1,8);pos+=n*32
        f=np.frombuffer(data,'>u2',q*4,pos).reshape(-1,4);pos+=q*8
        tail=data[pos:pos+12*n] if slot==extra else b'';pos+=len(tail)
        result[slot]=v,f,tail
    if pos!=len(data):raise ValueError('Unknown mesh layout in '+name)
    return result

def closure(v,f,height,dome,rings):
    """Seal the open boundary at one height. Works from geometry, not vertex order."""
    p=v[:,:3].astype(float)*16
    _,weld=np.unique(p.round(3),axis=0,return_inverse=True);weld=weld.ravel()
    edges={}
    for face in weld[f.astype(int)]:
        for a,b in zip(face,np.roll(face,1)):
            if a!=b:edges[min(a,b),max(a,b)]=edges.get((min(a,b),max(a,b)),0)+1
    loose={i for edge,count in edges.items() if count==1 for i in edge}
    first={}
    for i,k in enumerate(weld):
        if k in loose and abs(p[i,1]-height)<.012:first.setdefault(k,i)
    ring=np.array(list(first.values()))
    if len(ring)<12:raise ValueError('No open rim at '+str(height))
    middle=(p[ring].min(0)+p[ring].max(0))/2
    a=np.arctan2(p[ring,0]-middle[0],middle[2]-p[ring,2])
    ring=ring[np.argsort(a)];ring=np.append(ring,ring[0])
    rim=v[ring].astype(float);rim[:,:3]*=16
    cap=seal(Mesh(rim,None),len(ring)-1,dome,rings).check()
    cap.vertices[:,3:5]=SKIN
    cap.vertices[:,:3]/=16
    return cap

def patch(name):
    data=original(name);parts=slots(name,data);out=[]
    for slot,(v,f,tail) in parts.items():
        if slot in LAYOUT[name][2]:
            cap=closure(v,f,*LAYOUT[name][2][slot])
            f=np.vstack([f,(cap.faces+len(v)).astype('>u2')]).astype('>u2')
            v=np.vstack([v,cap.vertices.astype('>f4')]).astype('>f4')
        out.append(struct.pack('>ii',len(v),len(f))+v.tobytes()+f.tobytes()+tail)
    return b''.join(out)

def check():
    """Shipped meshes must be the frozen ones plus the current closures, nothing else."""
    for name in LAYOUT:
        shipped=slots(name,(RESOURCES/(name+'.bin')).read_bytes());fresh=slots(name,patch(name))
        for slot,(v,f,tail) in slots(name,original(name)).items():
            sv,sf,st=shipped[slot]
            if sv[:len(v)].tobytes()!=v.tobytes() or sf[:len(f)].tobytes()!=f.tobytes() or st!=tail:
                raise ValueError(f'{name} slot {slot} changed an original vertex or face')
            if sv.shape!=fresh[slot][0].shape or not np.allclose(sv,fresh[slot][0],atol=1e-6) or (sf!=fresh[slot][1]).any():
                raise ValueError(f'{name} slot {slot} is stale. Run library/foundation.py')
    print('Violet and Crimson keep every frozen vertex. Closures are current.')

if __name__=='__main__':
    for name in LAYOUT:(RESOURCES/(name+'.bin')).write_bytes(patch(name))
    check()
