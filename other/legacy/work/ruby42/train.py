from math import pi,sin,cos,exp
import numpy as np,struct,io
from scipy.interpolate import PchipInterpolator as Interp
from pathlib import Path
from collections import defaultdict
path=Path('out/assets/rudbeckia/vespers.bin')
orig=Path('../ruby31',path).read_bytes()
pieces=defaultdict(list)
def unit(v):return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def curve(xs,ys):
 f=Interp(xs,ys)
 return lambda arg: float(f(arg))
def mesh(slot,P,tile,side=1,rep=1,shading=None,reverse=False):
 p=np.array(P)
 x,y,z=p.transpose(2,0,1)
 def ease(t):
  t=t.clip(0,1)
  return t*t*(3-2*t)
 # Keep the belt and wrists clear, compress gathers over the lining only at the waist.
 x*=1-(.22*ease((y-9.5)/1.16)+.08)*ease((14.33-y)/2.58)*ease((3.6-z)/3.3)
 z-=ease(z/3.1)*ease((17.92-y)/4.29)*(.94-.51*ease((abs(x)-1.9)/5))*np.maximum(z-(3.27+.122*(y-10)),0)*.92
 # Let the top fabric fully cover the rear gathering and leave a channel for the stole.
 if slot==14:
  x*=1-.055*ease((15.7-y)/2.74)*ease((y-9.4)/1.7)
 z-=({13:.66,14:.49,15:0}[slot])*ease(z/3)*ease((y-9.55)/1.77)*ease((17.5-y)/2.31)
 x*=1-.039*ease((abs(x)-7.3)/2)*ease((y-11.8)/2.5)*ease((19.3-y)/2.7)
 p[:,:,0]*=side
 n,m=p.shape[:2]
 norm=side*unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
 if reverse:norm=-norm
 for c in range(rep):
  l=c*(m-1)//rep;r=(c+1)*(m-1)//rep
  xyz=p[:,l:r+1]
  w=r-l+1
  U,V=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,n))
  # Tailor UVs to the actual arc of each hem. Keep the border narrow even on shorter gathers.
  if n>2:
   across=np.linalg.norm(np.diff(xyz[-1],axis=0),axis=1)
   U[:]=np.r_[0,np.cumsum(across)]/across.sum()
   length=np.linalg.norm(np.diff(xyz,axis=0),axis=2)
   drop=np.vstack((np.zeros(w),np.cumsum(length[::-1],axis=0)))[::-1]
   V=1-drop/max(8.3,drop.max())
  if tile==0: V=.022+.978*V
  coords=np.stack([(.002+U*.996+tile%2)/2,(.002+V*.996+tile//2)/2],axis=2)
  v=np.concatenate([xyz/16,coords,norm[:,l:r+1]],axis=2).reshape(-1,8)
  ix=np.arange(n*w).reshape(n,w)[:-1,:-1].flatten()
  q=np.stack([ix,ix+w,ix+w+1,ix+1],axis=1)
  if (side<0)^reverse:q=q[:,::-1]
  pieces[slot].append((v,q))
def finish(slot,F,tile,side,rep=1,lip=.127):
 mesh(slot,F,tile,side,rep)
 if lip:
  # narrow underturn visible from the back of each fabric edge
  e=F[-1].copy()
  n=unit(np.cross(F[-1]-F[-2],np.gradient(e,axis=0)))
  b=e-lip*n;b[:,1]+=lip*.35
  b[:,0]=np.where(abs(e[:,0])<1.e-3,0,b[:,0])
  mesh(slot,[e,b],0,side,1)
# Volumes sampled above the classic lining. All measurements in player model units.
h=[9.55,10.3,11.35,12.7,14.8,17.6,20.5,22.35,23.45]
rad=curve(h,[3.44,4.32,5.99,7.41,8.77,10.02,10.86,11.21,11.48])
front=curve(h,[2.38,3.01,4.08,5.06,6.38,7.48,8.45,8.73,9.02])
# Continuous skirts in one piece across the spine. Arc coordinate t is independent of the hem ripple.
rear=curve(h,[2.61,3.52,4.61,6.02,8.32,10.92,14.63,17.92,21.05])
def ramp(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def point(k,u,v):
 # u spans both hips. Interleave the gathers to vary the overlapping lengths.
 b=abs(u)
 a=(2.124+.074*k-.12*v)*u-.105*sin(pi*u)*v
 c=cos(a);s=sin(a)
 r=max(c,0)
 q=1-b
 if k==0:
  low=23.4
 elif k==1:
  low=21.9-7.46*b**2.23+.59*sin(5.6*u+.73)+.24*sin(11*u+1.8)
 elif k==2:
  low=19.93-6.42*b**1.94+1.05*sin(5.81*u+3.4)+.19*sin(13*u-.71)
 else:
  low=17.12-4.87*b**1.74+.83*sin(5.73*u+.27)+.34*sin(9.82*u+.5)
 y=9.6+(low-9.6)*v
 d=(y-9.6)/13.8
 f=8.21*a+.72*sin(3.6*a-.51)+.72*u+1.4*u*d+.31*sin(4*a+4*d)
 # Flowing pleats gather at waist, relax toward the floor.
 rib=(.16+.32*d)*(.78*cos(f)+.45*cos(2*f+.69)+.28*sin(4.93*a-.9))
 rib+=.19*sin(12*a+1.54*d)*r
 lift=(.13*sin(f+.85*k)+.08*cos(4*a))*v**3
 fwd=ramp((1-b)*5)
 ext=[0,.58,1.11,1.58][k]*ramp((y-9.62)/4.9)*(.39+.61*fwd)
 if k:
  # bias folds run diagonally towards the rear. The turn-under dims the edges.
  ext+=fwd*v**1.45*(.26*sin(11*v+4.3*b+k)+.13*cos(21*v+3*b+.27*k))
  ext+=.11*sin(pi*v)*ramp(q*6)
  ext-=.12*ramp((v-.91)/.09)
 x=(rad(y)+rib+ext)*s*(1+.08*r*d)
 z=.88*d+((rear(y) if c>0 else front(y))+rib+ext)*c
 # Round the train behind the lining without exaggerating the points on the edge.
 z+=r*v**2.55*[.79,.99,1.42,1.18][k]
 if k==0:z-=.83*v**4*r**3*rib
 if k:
  # curved folds sweep out of the gathered hip
  g=.47*sin(3.75*a+.3*k)+.27*cos(6.4*a+.4)-.5*u
  billow=(.29*cos(13*v+g*4+.15*k)+.12*sin(v*22+7*g))*sin(pi*v)**.74
  z+=r*billow*.68
  x+=s*billow*.75
 if k:
  # Tuck the edge down as the silk rolls back over the layer beneath.
  y+=.19*r*ramp((v-.88)/.12)
  z-=.28*r*ramp((v-.87)/.13)
 y+=lift
 return [x,y,z]
for k,(slot,mat,width,height) in enumerate([(13,0,80,17),(14,3,72,14),(14,2,68,12),(15,1,64,11)]):
 rows=np.array([[point(k,u,v) for u in np.linspace(1,-1,width+1)] for v in np.linspace(0,1,height+1)])
 finish(slot,rows,mat,1,2,.068)
# Low gathered fold at belt
rows=[]
for v in np.linspace(0,1,6):
 row=[]
 for u in np.linspace(1,-1,49):
  a=2.16*u
  y=9.57+(.98+.46*cos(5.2*u-.56)+.35*sin(3*u)**2)*v+.23*cos(6*u)**2
  extra=.29+.57*sin(.86*pi*v)+.18*sin(8*u+.63)
  row.append([(rad(y)+extra)*sin(a),y,(rear(y)+extra)*cos(a)])
 rows.append(row)
finish(15,np.array(rows),3,1,2,.06)
# Raised jewelry is embedded in the cloth mesh, with the same transformations and light.
def stone(slot,p,n,across,size,pearl):
 across=unit(across-n*np.dot(n,across))
 down=unit(np.cross(across,n))
 parts=[]
 def add(a,b,c,d,color,norm):
  uv=[(color+.5)/16,.005]
  for x in [a,b,c,d]:parts.append([*(x/16),*uv,*norm])
 depth=1.0 if pearl else 1.28
 up=p+.014*n
 for j in range(4):
  def radial(t):
   return size*(cos(t)*across+sin(t)*down*depth)
  a=radial(j*pi/2);b=radial((j+1)*pi/2)
  normal=unit(n*.63+unit(a+b)*.74)
  a1=up+a*.76+n*size*.30;b1=up+b*.76+n*size*.30
  add(up+a,up+b,b1,a1,1 if j>1 else 0,normal)
  top=up+n*size*.99
  add(a1,b1,top,top,[6,7,5,7][j] if pearl else [3,2,5,4][j],unit(n+.82*unit(a+b)))
 pieces[slot].append((np.array(parts),np.arange(len(parts)).reshape(-1,4)))
for slot,chunk,cols in [(13,0,41),(14,0,37),(14,3,35),(15,0,33)]:
 for panel in range(2):
  v=pieces[slot][chunk+panel][0].reshape(-1,cols,8)
  # stitching just above the finished hems
  for j in range(2,cols-2,4):
   a=v[-1,j];b=v[-2,j]
   delta=b[:3]-a[:3]
   u=min(.57,.23/(16*np.linalg.norm(delta)))
   x=a*(1-u)+b*u
   if abs(x[0])<.18 and x[2]<0:continue
   pearl=(j//4+panel)%3==1
   stone(slot,x[:3]*16,unit(x[5:]),v[-1,j+1,:3]-v[-1,j-1,:3],.113 if pearl else .128,pearl)
  if slot==15:
   # Anchor each brooch at the actual position of the upper strand's rosette.
   for U in [1/3,2/3]:
    uu=v[0,:,3]*2-1; j=np.searchsorted(uu,U)-1
    t=(U-uu[j])/(uu[j+1]-uu[j])
    strip=v[:,j]*(1-t)+v[:,j+1]*t
    vv=strip[:,4]*2
    k=np.clip(np.searchsorted(vv,.704),1,len(strip)-1)
    w=np.clip((.704-vv[k-1])/(vv[k]-vv[k-1]),0,1)
    x=strip[k-1]*(1-w)+strip[k]*w
    stone(slot,x[:3]*16,unit(x[5:]),v[k,j+1,:3]-v[k,j,:3],.198,False)
out=io.BytesIO()
for key in [13,14,15]:
 n=0;verts=[];qs=[]
 for v,q in pieces[key]:
  verts.append(v);qs.append(q+n);n+=len(v)
 v=np.vstack(verts);q=np.vstack(qs)
 assert n<65535 and np.min(np.linalg.norm(v[:,5:],axis=1))>.99 and np.isfinite(v).all()
 print(key,n,len(q),np.round(v[:,:3].min(0)*16,2),np.round(v[:,:3].max(0)*16,2))
 out.write(struct.pack('>ii',len(v),len(q))+v.astype('>f4').tobytes()+q.astype('>u2').tobytes())
path.write_bytes(orig+out.getvalue())
