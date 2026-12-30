"""Draws meshes without the game: a small rasterizer for looking at a design while it is still being shaped.

It uses the points, normals, texture places and textures that an asset holds, so shapes, seams and cloths are the real ones. The light is not that of
the game. light='game' follows the two lamps of vanilla entities. light='studio' adds one shadow, soft contact shade and a cool fill, close to what a
shader pack does. Movement, fitting, dyes and shaders can only be judged in the game (look_at.py).

    from sketch import View,draw
    draw([(texture,vertices,faces),...],View(yaw=30,at=(0,4,0),far=60),700,1100,'studio')  ->  picture of 8 bit colors

Model pixels, Y down, -Z forward. yaw 0 looks at her face, 90 at her left side."""
from dataclasses import dataclass
import numpy as np
F=np.float32
@dataclass
class View:
    yaw:float=0.;pitch:float=4.;at:tuple=(0,8,0);far:float=60.;fov:float=24.;level:object=None
    def frame(self):
        a,b=np.radians(self.yaw),np.radians(self.pitch);out=np.array([np.sin(a)*np.cos(b),-np.sin(b),-np.cos(a)*np.cos(b)]);eye=np.array(self.at,float)+out*self.far
        ahead=-out;right=np.cross([0,1.,0],ahead);right/=np.linalg.norm(right);down=np.cross(ahead,right);return eye,right,down,ahead
def unit(a):return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))

def engine():
    """Compiles Sketch.java once after a change."""
    import subprocess,sys
    from pathlib import Path
    here=Path(__file__).resolve().parent;sys.path[:0]=[str(here.parents[2]/'instruct/showcase')]
    import showcase
    out=here.parent/'build/sketch';c=out/'Sketch.class';s=here/'Sketch.java'
    if not c.exists() or c.stat().st_mtime<s.stat().st_mtime:out.mkdir(parents=True,exist_ok=True);subprocess.run([showcase.java(17,'javac'),'-nowarn','-d',str(out),str(s)],check=True)
    return [showcase.java(17,'java'),'-Xmx900m','-cp',str(out),'Sketch']
def draw(parts,views,w=700,h=1000,light='studio',over=2,floor=None,back=(.115,.105,.125),sun=(-.55,-1.05,-.95),exposure=1.,threads=3):
    """parts: (texture as rows x columns x 4 of 8 bit colors, vertices, faces). views: one View or several, drawn beside each other. floor: height of a ground plane, or None."""
    import struct,subprocess
    many=isinstance(views,(list,tuple));views=views if many else [views];V=[];T=[];tex=[];mat=[];base=0
    for k,(t,v,f) in enumerate(parts):
        t=np.asarray(t,np.uint32);t=np.dstack([t,np.full(t.shape[:2],255,np.uint32)]) if t.shape[2]==3 else t;V.append(np.asarray(v,F));f=np.asarray(f,np.int64)+base;T.append(np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]));mat.append(np.full(len(f)*2,k));tex.append(t[...,3]<<24|t[...,0]<<16|t[...,1]<<8|t[...,2]);base+=len(v)
    V=np.concatenate(V);T=np.concatenate(T);mat=np.concatenate(mat);out=[struct.pack('>iii',len(tex),len(V),len(T))]
    for t in tex:out+=[struct.pack('>ii',*t.shape),t.astype('>u4').tobytes()]
    out+=[V.astype('>f4').tobytes(),T.astype('>i4').tobytes(),mat.astype('>i4').tobytes(),struct.pack('>i',len(views))]
    for q in views:e,r,d,a=q.frame();out.append(struct.pack('>iii24f',w,h,over,light=='studio',*e,*r,*d,*a,q.fov,floor or 0,floor is not None,*sun,back[0],back[1],exposure,back[2],0))
    r=subprocess.run([*engine(),str(threads)],input=b''.join(out),capture_output=True)
    if r.returncode or len(r.stdout)!=w*h*3*len(views):raise RuntimeError(r.stderr.decode()[-3000:])
    return np.concatenate(np.frombuffer(r.stdout,np.uint8).reshape(len(views),h,w,3),1)
def save(file,img):
    import zlib,struct
    a=np.dstack([img,np.full(img.shape[:2],255,np.uint8)]) if img.shape[2]==3 else img
    def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    raw=b''.join(b'\0'+r.tobytes() for r in a);open(file,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',a.shape[1],a.shape[0],8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
