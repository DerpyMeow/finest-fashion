import os,struct,json,subprocess,sys
import numpy as np
from pathlib import Path
folder=Path('assets/ronova/meshes')
out=open('model.bin','wb')
def mesh(points,faces,texture):
    out.write(struct.pack('>iii',len(points),len(faces),texture))
    out.write(np.array(points,dtype='>f4').tobytes())
    out.write(np.array(faces,dtype='>i4').tobytes())
for label in ['custom_wing_mesh','custom_dress','custom_veil']:
    d=json.loads((folder/(label+'.json')).read_text())
    for name,group in d.items():
        if name=='bones':continue
        p=np.array(group['v']).reshape(-1,8)
        p[:,:3]*=16
        if name in ('dress','veil') and 'rest' not in sys.argv:
            p[:,:3]=np.fromfile('sim/'+name+'idle.xyz',dtype='>f4').reshape(-1,3)
        faces=np.array(group['q']).reshape(-1,4)
        mesh(p,faces,2 if name in ('wing_glow','eye_core') else 1)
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
box(-4,12,-2,4,12,4,0,16)
box(0,12,-2,4,12,4,16,48)
out.close()
subprocess.run(['java','-Xmx1g','-Djava.awt.headless=true','Render.java',*sys.argv[1:]],check=True)
