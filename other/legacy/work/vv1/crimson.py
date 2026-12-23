import numpy as np, struct, math
from math import sin,cos,pi
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation
from collections import defaultdict
from pathlib import Path
P=defaultdict(list)
face,skin,flax,wheat,wine,cocoa,satin,mauve,gold,pearl,jet,lace,hem,puff,diadem=range(15)
def unit(a):return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def grid(key,p,mat,x=None,y=None,sgn=1,wrap=False):
 p=np.asarray(p,dtype=float)
 h,w=p.shape[:2]
 du=np.gradient(p,axis=1);dv=np.gradient(p,axis=0)
 if wrap:du[:,0]=du[:,-1]=(du[:,1]*0+p[:,1]-p[:,-2])/2
 normal=unit(np.cross(dv,du))*sgn
 tx=np.linspace(0,1,w) if x is None else np.array(x)
 ty=np.linspace(0,1,h) if y is None else np.array(y)
 u,v=np.meshgrid(tx,ty)
 a=np.arange(h*w).reshape(h,w)[:-1,:-1].flatten()
 q=np.column_stack((a,a+w,a+w+1,a+1))
 if sgn<0:q=q[:,::-1]
 vert=np.column_stack((p.reshape(-1,3),((mat%4+.005+.99*u)/4).ravel(),((mat//4+.005+.99*v)/4).ravel(),normal.reshape(-1,3)))
 P[key].append((vert,q))
def sp(a,r):return np.sign(a)*np.abs(a)**r
def lathe(key,prof,mat,N=24,r=.8,dx=0,dz=0,pleat=0,f=12,reps=1,start=-pi,end=pi,sag=0,lift=0):
 a=np.linspace(start,end,N+1)
 rows=[]
 for i,line in enumerate(prof):
  y,x,z,*extra=line;t=i/(len(prof)-1);b=extra[0] if extra else 0
  d=1+pleat*(np.cos(f*a+.28*t)+.27*np.cos(2*f*a-.6*t))
  rows.append(np.stack([dx+x*sp(np.sin(a),r)*d, y+sag*np.sin(a)**2+lift*np.cos(a),dz+b-z*sp(np.cos(a),r)*d],axis=1))
 rows=np.array(rows)
 for j in range(reps):
  lo=N*j//reps;hi=N*(j+1)//reps
  grid(key,rows[:,lo:hi+1],mat,wrap=reps==1 and end-start>6.28)
def gem(k,c,size,m,N=8,n=4):
 x,y,z=c;a,b,d=size
 lathe(k,[(y+sin(i)*b,max(.002,cos(i)*a),max(.002,cos(i)*d)) for i in np.linspace(-1.555,1.555,n+1)],m,N,1,x,z)
def lock(k,pts,m,side=1,n=10,th=.45,axis=(0,0,1),roll=0,wide=False):
 a=np.array(pts);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:3],axis=0),axis=1))];t/=t[-1]
 curve=CubicSpline(t,a[:,:3],bc_type='natural');u=np.linspace(0,1,n+1)
 pos=curve(u);tan=unit(curve(u,1));w=PchipInterpolator(t,a[:,3])(u)
 right=unit(np.cross(axis,tan));right=Rotation.from_rotvec(tan*np.deg2rad(np.broadcast_to(np.linspace(*roll,n+1) if isinstance(roll,tuple) else roll,(n+1,)))[:,None]).apply(right)
 normal=np.cross(tan,right)
 for sign in [1,-1]:
  ang=np.linspace(-pi/2,pi/2,5 if wide else 3)
  p=pos[:,None]+w[:,None,None]*(np.sin(ang)[None,:,None]*right[:,None]+sign*th*np.cos(ang)[None,:,None]*normal[:,None])
  grid(k,p*[side,1,1],m,x=.5+.5*np.sin(ang),sgn=side*sign)
def cord(k,pts,m=gold,w=.054,n=7,side=1,axis=(0,0,1)):
 lock(k,[(*p,w) for p in pts],m,side,n,.97,axis)
def jewel(k,x,y,z,r,gemcol=jet):
 gem(k,(x,y,z),(r,r*1.26,r*.24),gold,10)
 gem(k,(x,y,z-.15*r),(r*.78,r*.99,r*.26),gemcol,10)
 gem(k,(x-.26*r,y-.4*r,z-.36*r),(r*.115,r*.14,r*.05),pearl,5,3)
# Materials from our new atlas. Keep garment meshes and reusable footwear in distinct slots.
red=2; scarlet=3; deep=4; dark=5; cuff=6; gold=8; pearl=9; ruby=10; brocade=11; hem=12; cap=13; belt=14
B=2;A=3;R=4;D=5;T=8;L=12
def smooth(v):v=np.clip(v,0,1);return v*v*(3-2*v)
# A fitted dark yoke following the shoulders, with a very fine ivory neckline.
lathe(B,[(-.56,2.02,1.56),(-.25,2.07,1.65),(.03,2.37,1.74),(.28,3.2,1.82),(.83,4.17,1.99),(1.71,4.08,2.12),(2.8,3.98,2.39),(4.1,3.79,2.38)],dark,44,.56,reps=2)
lathe(B,[(-.4,2.065,1.618),(-.22,2.085,1.665),(-.11,2.18,1.72)],cuff,32,.64,reps=2)
lathe(B,[(-.57,2.03,1.59),(-.43,2.061,1.65)],dark,32,.64,reps=2)
# Crimson fitted corset, red sweetheart opening over the black yoke.
prof=np.array([(2.55,3.94,2.49),(3.14,3.99,2.57),(3.88,3.9,2.54),(4.76,3.67,2.40),(5.82,3.46,2.19),(7.18,3.23,2.02),(8.87,3.13,2.05),(9.47,3.45,2.27),(10.0,3.63,2.46)])
cur=PchipInterpolator(prof[:,0],prof[:,1:],axis=0)
def torso(a,v,off=0):
 x,z=cur(v)
 front=max(0,cos(a));t=smooth((4-v)/1.45)
 down=(.57*np.exp(-((a)/.235)**2)-.50*np.exp(-((abs(a)-.48)/.29)**2))*front*t
 up=-.42*(abs(sin(a))**2)*t
 return np.array([(x+off)*sp(sin(a),.62),v+down+up,-(z+off)*sp(cos(a),.65)])
for i in range(12):
 a,b=-pi+i*pi/6,-pi+(i+1)*pi/6
 rows=np.array([[torso(t,y) for t in np.linspace(a,b,11)] for y in np.linspace(2.55,10,22)])
 grid(B,rows,red if i in (5,6) else scarlet if i in (4,7) else deep)
 # Thin seam curving with the fabric.
 if i in (4,5,7,8):
  cord(B,[torso(a,y,.036) for y in np.linspace(2.59,9.6,14)],deep,.043,16)
 # Fine dark/satin piping follows opening.
 cord(B,[torso(t,2.55,.047) for t in np.linspace(a,b,10)],deep,.078,12,axis=(0,1,0))
 if i in (4,5,6,7):
  cord(B,[torso(t,2.66,.067) for t in np.linspace(a,b,10)],gold,.026,12,axis=(0,1,0))
for side in [-1,1]:
 for aa in [.27,.57]:
  cord(B,[torso(side*(aa+.046*sin((y-3)*.58)),y,.068) for y in np.linspace(2.72,8.85,17)],deep,.041,20)
  cord(B,[torso(side*(aa+.046*sin((y-3)*.58)+.018),y,.067) for y in np.linspace(2.72,8.85,17)],scarlet,.024,20)
# Waist sash and a soft inset edge around the waist.
lathe(B,[(8.74,3.18,2.12),(8.84,3.24,2.17),(9.18,3.31,2.22),(9.36,3.43,2.29)],belt,56,.64,reps=4)
for y,x,z in [(8.83,3.245,2.185),(9.27,3.40,2.285)]:
 lathe(B,[(y-.045,x,z),(y+.045,x,z)],gold,48,.64,reps=4)
# Restrained bodice ornament: small floral thread/stone centers, jewelry layer reserved.
for i in range(5):
 y=3.28+1.08*i; zz=-float(cur(y)[1])-.095
 gem(B,(0,y,zz),(.115,.14,.08),gold,6,3)
 gem(B,(0,y,zz-.047),(.075,.09,.058),ruby,6,3)
# Single short gathered crimson capped sleeve; fitted dark sleeve and delicate cuff.
for s,k in [(1,A),(-1,R)]:
 center=s*5.62
 # smaller dimensions than Outfit I
 lathe(k,[(-.50,.055,.055),(-.40,.69,.67),(-.13,1.17,1.13),(.51,1.38,1.29),(1.24,1.36,1.30),(2.12,1.24,1.18),(2.82,1.14,1.10),(3.15,1.13,1.10),(4.83,1.19,1.15),(6.2,1.18,1.14),(8.55,1.06,1.05),(9.91,1.02,1.05)],dark,40,.73,center,reps=4,pleat=.012)
 # Ruched satin cap across the upper arm. The angled hem leaves an elegant narrow neck of dark fabric.
 capshape=[(.36,.93),(.54,1.25),(.85,1.53),(1.39,1.62),(1.91,1.54),(2.34,1.27),(2.48,1.15)]
 rows=[]
 for i,(y,r) in enumerate(capshape):
  t=i/(len(capshape)-1); a=np.linspace(-pi,pi,49)
  d=r*(1+.075*np.cos(a*7+.40*t)+.029*np.cos(a*14))
  rows.append(np.stack([center+d*np.sin(a),y+.20*np.sin(a)*s*t+.085*np.cos(a*5),-d*.97*np.cos(a)],1))
 for i in range(6):grid(k,np.array(rows)[:,i*8:i*8+9],cap if i%2==0 else scarlet)
 for i in range(8):
  b=i*6
  cord(k,[row[b] for row in rows],scarlet,.038,8)
 # narrow flesh-tone peek between red cap and black lower sleeve as in reference
 lathe(k,[(2.53,1.161,1.135),(2.75,1.15,1.13),(2.88,1.14,1.112)],skin,32,.82,center,reps=2)
 lathe(k,[(9.58,1.06,1.085),(9.74,1.085,1.105),(9.93,1.06,1.07)],belt,32,.75,center,reps=2)
 lathe(k,[(9.89,1.06,1.055),(10.0,1.051,1.045)],gold,32,.75,center,reps=2)
 lathe(k,[(9.94,1.03,1.05),(10.49,1.10,1.06),(11.45,1.08,.99),(11.86,.92,.92),(11.97,.015,.015)],skin,24,.53,center,reps=2)
 # match original shoulder pivot conventions
 for idx,(vs,qs) in enumerate(P[k]):
  vs=vs.copy();vs[:,0]+=s*.33
  P[k][idx]=(vs,qs)
# Floor-length six-gore skirt. Follows the waist closely, falling in lengthwise folds.
profiles=np.array([(9.14,3.36,2.18,.02),(10.07,3.77,2.47,.02),(11.4,4.38,3.14,.14),(13,5.76,3.93,.25),(15.6,7.06,4.86,.41),(18.5,7.65,5.65,.58),(21.35,8.16,6.25,.77),(23.55,8.62,6.71,.99)])
curve=PchipInterpolator(profiles[:,0],profiles[:,1:],axis=0)
def skirt(a,y,extra=0,upper=False):
 x,z,c=curve(y);d=(y-9.14)/14.41
 # alternating deep vertical fold troughs, with subtle diagonal release at the hip
 u=a+.066*d*sin(3*a+.17)
 f=.015+.035*smooth((y-11.6)/3.1)+.047*d
 rib=f*(cos(11*u+.25*d)+.40*cos(22*u-.77*d)+.18*sin(17*u+.14))
 if upper:rib*=.6
 yy=y+.105*d*d*cos(11*u)-.095*d*d*cos(2*u)
 return np.array([(x*(1+rib)+extra)*sin(u),yy,c-(z*(1+rib)+extra)*cos(u)])
for p in range(18):
 a=-pi+2*pi*p/18;b=a+2*pi/18
 mat=scarlet if p in (4,5,6,8,9,11,12,13) else 15 if p in (3,7,10,14) else deep
 rows=np.array([[skirt(t,y) for t in np.linspace(a,b,9)] for y in np.linspace(9.14,23.55,25)])
 grid(D,rows,mat)
 # Soft rolled lower hem, and a folded lining with no single flat disc.
 ring=rows[-1]
 grid(D,[ring,ring*[.992,1,.992]+[0,.075,0],ring*[.97,1,.97]+[0,-.065,0],ring*[.89,1,.89]+[0,-.86,0]],deep)
# Four cut overskirt falls, each contour longer at the rear. Open center reveals folds.
for side in [-1,1]:
 for layer,(first,last,ends,material) in enumerate([(0.25,2.20,[14.0,15.7,17.05,17.3,16.7,15.9],brocade),(1.82,pi,[15.45,17.55,18.05,17.65,16.85,16.77],scarlet)]):
  a0=np.linspace(first,last,25)
  hm=PchipInterpolator(np.linspace(0,1,len(ends)),ends)
  rows=[]
  for v in np.linspace(0,1,19):
   row=[]
   for i,t in enumerate(np.linspace(0,1,len(a0))):
    a=a0[i]+.063*v*sin(pi*t)+.03*v*sin(2*pi*t)
    y=9.42+(hm(t)-9.42)*v+.12*v*v*sin(5*pi*t)
    ext=(.14+.93*smooth(v)*(1-.43*v))*(.54+.46*sin(pi*t)**.65) + (.23 if layer==0 else .13)
    # Pleats gather along the waist and relax towards the rounded hem.
    ext+=.15*sin(pi*v)*cos(6*pi*t+.53*v)+.14*v*sin(pi*t)**2 +.19*smooth((y-10.6)/1.6)*(1-smooth((y-14.3)/2.6))
    pt=skirt(a,y,ext,True)
    pt[0]*=1-.054*smooth((y-9.85)/1.2)*(1-smooth((y-11.55)/1.42))*sin(a)**2
    pt[0]*=side
    pt[2]+=.29*v*v*max(-cos(a),0)
    row.append(pt)
   rows.append(row)
  rows=np.array(rows)
  grid(T,rows,material,sgn=side)
  # Fine satin edge rolled under, not a thick border.
  outer=rows[-1];inner=outer.copy();inner[:,1]-=.15;inner[:,0]*=.983;inner[:,2]*=.983
  grid(T,[outer,inner],deep,sgn=side)
# Keep existing shoe model, recolor to matching burgundy/dark footwear.
f=open('../ruby422/out/assets/rudbeckia/vespers.bin','rb')
for slot in range(13):
 n,q=struct.unpack('>ii',f.read(8));v=np.fromfile(f,'>f4',count=8*n).reshape(-1,8).astype(float);ix=np.fromfile(f,'>u2',count=4*q).reshape(-1,4)
 if slot==11:f.read(12*n)
tile=(v[:,3:5]*4).astype(int)
for old,new in [(4,deep),(6,dark),(8,gold),(9,pearl),(11,dark)]:
 mask=tile[:,0]+4*tile[:,1]==old
 v[mask,3:5]=(v[mask,3:5]*4-tile[mask]+[new%4,new//4])/4
v[:,:3]*=16;P[L]=[(v,ix)]
# Preserve the original archive byte-for-byte, new wardrobe mesh file only.
with open('out/assets/rudbeckia/crimson.bin','wb') as f:
 for k in [B,A,R,D,T,L]:
  verts=[];q=[];n=0
  for v,ix in P[k]:
   verts.append(v);q.append(ix+n);n+=len(v)
  vs=np.vstack(verts);qs=np.vstack(q)
  assert n<65536 and np.isfinite(vs).all() and (np.linalg.norm(vs[:,5:],axis=1)>.99).all()
  assert qs.max()<n
  vs[:,:3]/=16
  print(k,n,len(qs),vs[:,:3].min(0)*16,vs[:,:3].max(0)*16)
  f.write(struct.pack('>ii',n,len(qs))+vs.astype('>f4').tobytes()+qs.astype('>u2').tobytes())
