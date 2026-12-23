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
 z-=ease(z/3.1)*ease((16.34-y)/2.2)*np.maximum(z-(3.57+.115*(y-10)),0)*.92
 p[:,:,0]*=side
 n,m=p.shape[:2]
 norm=side*unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
 if reverse:norm=-norm
 for c in range(rep):
  l=c*(m-1)//rep;r=(c+1)*(m-1)//rep
  xyz=p[:,l:r+1]
  w=r-l+1
  U,V=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,n))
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
rear=curve(h,[2.61,3.52,4.61,6.02,7.97,10.89,14.05,16.79,20.51])
def drape(a,y,extra,phase=0,fold=1):
 d=max(0,min(1,(y-9.62)/13.87))
 c=-cos(a);s=sin(a)
 amp=(.13+.47*d**.67)*fold
 ribs=amp*(.77*cos(16*a+.49*d+phase)+.43*cos(8*a-.33*d)+.27*cos(25*a+phase))
 depth=(rear(y) if c>0 else front(y))
 x=(rad(y)+extra+ribs)*s*(1+.09*max(c,0)*d)
 z=.88*d+(depth+ribs+extra)*c
 return [x,y,z]
def end(u,x,y):return curve(x,y)(u)
# contiguous velvet foundation ending in a fanned, slightly scalloped train
for side in [-1,1]:
 rows=[]
 for v in np.linspace(0,1,17):
  row=[]
  for u in np.linspace(0,1,41):
   a=1.04+.122*v+u*(pi-1.04-.122*v)
   drop=23.26+.105*cos(16*a)-.10*cos(7*a)+.057*cos(28*a)
   y=9.64+(drop-9.64)*v
   x,y,z=drape(a,y,0)
   z+=v**6*max(0,-cos(a))*(.37*cos(12*a)+.11*cos(4*a))
   row.append([x,y,z])
  rows.append(row)
 finish(13,np.array(rows),0,side,2,.12)
 # Alternating satin falls: leading ends tucked into the hips, tips sweeping back
 for layer,(first,last,ends,amt,material,seg,stacks) in enumerate([
    (.89,pi,[14.35,16.16,18.57,19.31,21.24,22.45,22.94,22.32,21.49],.71,1,32,12),
    (.86,2.93,[12.84,14.48,15.94,16.35,18.01,19.63,20.55,20.02,18.42],1.21,2,28,11),
    (.91,pi,[11.28,12.24,13.5,14.73,15.5,17.19,17.92,16.53,15.87],1.78,1,28,9)
 ]):
  lo=curve(np.linspace(0,1,len(ends)),ends)
  rows=[]
  for v in np.linspace(0,1,stacks+1):
   row=[]
   for u in np.linspace(0,1,seg+1):
    a=first+u*(last-first)+v**1.38*(.08+(.17+.085*layer)*sin(pi*u))*(1-u)
    y0=9.71+.31*cos(3*pi*u)**2
    y=y0+v*(lo(u)-y0)+(.145*sin(7*pi*u)**2+.10*sin(16*pi*u))*v**2
    offset=(amt+.12*sin(v*pi*3.6+u*pi))*(1-(1-v)**3)*(.56+.44*sin(pi*u)**.55)
    offset+=.115*(2-layer)*v+.16*sin(v*pi*3+1.3*u)*sin(v*pi)
    x,y,z=drape(a,y,offset,0,.82)
    z+=max(0,-cos(a))*v**3*(1.6+1.3*sin(pi*u)**2+layer*1.03*sin(pi*u**1.78)**2)
    row.append([x,y,z])
   rows.append(row)
  finish(14,np.array(rows),material,side,1,.105)
 # Fine organza follows a different scallop between the two outer silk layers
 rows=[]
 hem=curve([0,.12,.25,.4,.57,.73,.86,1],[12.58,13.82,14.83,15.91,16.42,18.09,18.76,16.45])
 for v in np.linspace(0,1,10):
  row=[]
  for u in np.linspace(0,1,29):
   a=.94+1.92*u+.135*v*(1-u)+.22*v*sin(pi*u)
   y=9.86+v*(hem(u)-9.86)+.15*v**3*sin(16*pi*u)
   ext=(1-(1-v)**2.7)*(1.32+.61*sin(pi*u)+.14*sin(5*pi*v))
   x,y,z=drape(a,y,ext,.12,.76)
   z+=2.83*v**3*max(0,-cos(a))
   row.append([x,y,z])
  rows.append(row)
 mesh(15,rows,3,side)
 # crushed silk at the belt, in two folded swags
 for j in [0,1]:
  rows=[]
  for v in np.linspace(0,1,7):
   row=[]
   for u in np.linspace(0,1,25):
    a=.93+(pi-.93)*u
    y=9.58+.25*u+(.6+.72*sin(pi*u)**.71)*(v+j*.64)+.28*sin(2*pi*u)**2
    ext=(.36+.74*sin(.93*pi*v)+j*.28)*(.25+.75*sin(pi*u)**.63)
    row.append(drape(a,y,ext,.15,.66))
   rows.append(row)
  finish(14,np.array(rows),2 if j==0 else 0,side,1,.06)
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
