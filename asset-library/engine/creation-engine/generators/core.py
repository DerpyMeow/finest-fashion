"""Grid and spline primitives. Model pixels, Y down, -Z forward."""
from dataclasses import dataclass
import numpy as np
from math import pi
TAU=2*pi

def unit(a):
    return a/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))

def path(points,n):
    """Cubic Hermite interpolation through control points of any dimension."""
    p=np.asarray(points,float)
    if len(p)<2 or n<2: raise ValueError('Need at least two path samples')
    m=np.gradient(p,axis=0)
    t=np.linspace(0,len(p)-1,n)
    i=np.minimum(t.astype(int),len(p)-2)
    s=(t-i)[:,None]
    return p[i]*(1-s)**2*(1+2*s)+p[i+1]*s*s*(3-2*s)+s*(1-s)*((1-s)*m[i]-s*m[i+1])

@dataclass
class Mesh:
    vertices: np.ndarray
    faces: np.ndarray

    def check(self):
        v,f=self.vertices,self.faces
        if v.ndim!=2 or v.shape[1]!=8 or not 3<=len(v)<=65535: raise ValueError('Invalid vertex buffer')
        if f.ndim!=2 or f.shape[1]!=4 or not len(f) or f.min()<0 or f.max()>=len(v): raise ValueError('Bad quad indices')
        if not np.isfinite(v).all() or np.max(np.abs(v[:,:3]))>200: raise ValueError('Bad coordinates')
        if v[:,3:5].min()<0 or v[:,3:5].max()>1: raise ValueError('UV outside tile')
        if np.max(abs(np.linalg.norm(v[:,5:],axis=1)-1))>1e-4: raise ValueError('Bad normal')
        p=v[f,:3]
        if np.any(np.linalg.norm(np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]),axis=1)<1e-10):
            raise ValueError('Collapsed quad')
        return self

def join(parts):
    v=[]; q=[]; offset=0
    for m in parts:
        v.append(m.vertices);q.append(m.faces+offset);offset+=len(m.vertices)
    return Mesh(np.vstack(v),np.vstack(q))

def grid(p,closed=False,reverse=False):
    p=np.asarray(p,float)
    h,w,c=p.shape
    dx=np.gradient(p,axis=1)
    if closed: dx[:,0]=dx[:,-1]=(p[:,1]-p[:,-2])*.5
    normal=unit(np.cross(np.gradient(p,axis=0),dx))
    u,v=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
    a=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
    q=np.stack((a,a+w,a+w+1,a+1),axis=1)
    if reverse: normal=-normal;q=q[:,::-1]
    return Mesh(np.concatenate((p,u[:,:,None],v[:,:,None],normal),axis=2).reshape(-1,8),q)

def tube(points,radius=.12,sides=10,flat=1.,twist=0.,closed=False):
    p=np.array(points,float)
    tang=unit(np.gradient(p,axis=0))
    if closed:tang[0]=tang[-1]=unit(p[1]-p[-2])
    seed=np.eye(3)[np.argmin(abs(tang[0]))]
    frame=[]
    for t in tang:
        seed=unit(seed-np.dot(seed,t)*t)
        frame.append(seed)
    u=np.array(frame);v=np.cross(tang,u)
    if closed:
        twist+=np.arctan2(u[0]@v[-1],u[0]@u[-1])
    a=np.linspace(0,TAU,sides+1)[None,:]+np.linspace(0,twist,len(p))[:,None]
    r=np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,np.size(radius)),np.atleast_1d(radius))
    return grid(p[:,None]+r[:,None,None]*(np.cos(a)[:,:,None]*u[:,None]+flat*np.sin(a)[:,:,None]*v[:,None]),True,True)

def orb(center,size,segments=12,rings=8,faceted=False):
    a,b=np.meshgrid(np.linspace(0,TAU,segments+1),np.linspace(-1.566,1.566,rings+1))
    p=np.stack((np.cos(b)*np.sin(a),np.sin(b),-np.cos(b)*np.cos(a)),axis=2)*size+center
    m=grid(p,True)
    if faceted:
        v=m.vertices[m.faces].copy()
        v[:,:,5:]=unit(np.cross(v[:,2,:3]-v[:,0,:3],v[:,3,:3]-v[:,1,:3]))[:,None]
        m=Mesh(v.reshape(-1,8),np.arange(v.size//8).reshape(-1,4))
    return m

def seal(mesh,columns,height,rings=6):
    """Rounded closure for the open first ring of a lathed grid with the given columns."""
    rim=mesh.vertices[:columns+1]
    center=(rim[:-1,:3].min(0)+rim[:-1,:3].max(0))/2
    t=np.linspace(.002,pi/2,rings+1)[:,None,None]
    p=center+(rim[None,:,:3]-center)*np.sin(t)
    p[:,:,1]-=height*np.cos(t[:,:,0])
    cap=grid(p,True)
    # Share the edge normals so the join has no visible shading seam.
    cap.vertices[-columns-1:,5:]=rim[:,5:]
    return cap

def obj(file):
    """Single-material OBJ with UVs. Triangles use a repeated final corner."""
    pos=[];tex=[];v=[];faces=[]
    for line in file.read_text(encoding='utf8').splitlines():
        row=line.partition('#')[0].split()
        if not row:continue
        if row[0]=='v':pos.append(list(map(float,row[1:4])))
        if row[0]=='vt':tex.append(list(map(float,row[1:3])))
        if row[0]!='f':continue
        if len(row) not in (4,5):raise ValueError('Triangulate OBJ n-gons')
        inds=[]
        for pair in row[1:]:
            p,t=map(int,pair.split('/')[:2])
            if min(p,t)<1:raise ValueError('Use positive OBJ indices')
            inds.append((pos[p-1],tex[t-1]))
        a,b,c=np.array([i[0] for i in inds[:3]])
        normal=unit(np.cross(b-a,c-a))
        face=[]
        for point,(u,w) in inds:
            face.append(len(v));v.append([*point,u,1-w,*normal])
        faces.append((face+[face[-1]])[:4])
    return Mesh(np.array(v),np.array(faces))
