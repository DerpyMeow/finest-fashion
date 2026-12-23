import os,struct,json,subprocess,sys
import numpy as np
from pathlib import Path
folder=Path('assets/ronova/meshes')
out=open('model.bin','wb')
def mesh(points,faces,texture):
    out.write(struct.pack('>iii',len(points),len(faces),texture))
    out.write(np.array(points,dtype='>f4').tobytes())
    out.write(np.array(faces,dtype='>i4').tobytes())
limbs=[]
for label in ['custom_wing_mesh','custom_dress','custom_veil']:
    d=json.loads((folder/(label+'.json')).read_text())
    for name,group in d.items():
        if name=='bones':continue
        p=np.array(group['v']).reshape(-1,8)
        p[:,:3]*=16
        print(name,len(p))
        faces=np.array(group['q']).reshape(-1,4)
        if name.startswith(('sleeve','boot')):
            side=1 if name.endswith("L") else -1
            p[:,:3]+=[5*side,2.,0] if name.startswith("sleeve") else [1.9*side,12.,0]
            limbs.append((p,faces,1))
            continue
        mesh(p,faces,2 if name in ('wing_glow','eye_core') else 1)
for layer in limbs:mesh(*layer)
def box(x,y,z,w,h,d,u,v):
    # Minecraft's cuboid texture layout, in model pixels.
    verts=[];faces=[]
    for pos,dx,dy,tx,ty,tw,th,norm in [
        ((x,y,z),(w,0,0),(0,h,0),u+d,v+d,w,h,(0,0,-1)),
        ((x+w,y,z+d),(-w,0,0),(0,h,0),u+2*d+w,v+d,w,h,(0,0,1)),
        ((x,y,z+d),(0,0,-d),(0,h,0),u,v+d,d,h,(-1,0,0)),
        ((x+w,y,z),(0,0,d),(0,h,0),u+d+w,v+d,d,h,(1,0,0)),
        ((x,y,z+d),(w,0,0),(0,0,-d),u+d,v,w,d,(0,-1,0)),
        ((x,y+h,z),(w,0,0),(0,0,d),u+d+w,v,w,d,(0,1,0))]:
        i=len(verts)
        faces.append([i,i+3,i+2,i+1])
        for a,b in [(0,0),(1,0),(1,1),(0,1)]:
            point=np.array(pos)+a*np.array(dx)+b*np.array(dy)
            verts.append([*point,(tx+a*tw)/64,(ty+b*th)/64,*norm])
    mesh(verts,faces,0)
box(-4,-8,-4,8,8,8,0,0)
box(-4,0,-2,8,12,4,16,16)
box(-7,0,-2,3,12,4,40,16)
box(4,0,-2,3,12,4,32,48)
box(-3.9,12,-2,4,12,4,0,16)
box(-.1,12,-2,4,12,4,16,48)
out.close()
