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
# Pale neckline and bare upper shoulders, then an actual folded off-shoulder collar.
lathe(B,[(-.56,2.02,1.56),(-.25,2.07,1.65),(.03,2.37,1.74),(.28,3.2,1.82),(.83,4.17,1.99),(1.71,4.08,2.12),(2.8,3.98,2.39),(4.1,3.79,2.38)],skin,48,.56,reps=2)
# Scallop-edge velvet choker hugs the narrow neck, visible below the head.
lathe(B,[(-.12,2.17,1.73),(.01,2.35,1.775),(.15,2.81,1.83)],dark,40,.57,reps=2)
# Shaped corset: elongated central silk panels, shadowed velvet sides, pointed waist.
prof=np.array([(2.02,4.06,2.37),(2.7,4.02,2.54),(3.35,3.98,2.60),(4.25,3.80,2.47),(5.36,3.54,2.29),(6.8,3.29,2.09),(8.10,3.12,2.04),(8.91,3.17,2.1),(9.43,3.47,2.31),(10,3.63,2.45)])
cur=PchipInterpolator(prof[:,0],prof[:,1:],axis=0)
def torso(a,v,off=0):
 x,z=cur(v)
 front=max(0,cos(a));top=smooth((4.3-v)/2.28)
 # W-shaped neckline, softened at the shoulders.
 down=(.62*np.exp(-(a/.32)**2)-.12*np.exp(-((abs(a)-.62)/.40)**2))*front*top
 up=-.78*abs(sin(a))**2*top
 return np.array([(x+off)*sp(sin(a),.60),v+down+up,-(z+off)*sp(cos(a),.66)])
for i in range(12):
 a,b=-pi+i*pi/6,-pi+(i+1)*pi/6
 rows=np.array([[torso(t,y) for t in np.linspace(a,b,8)] for y in np.linspace(2.02,10,19)])
 grid(B,rows,red if i in (5,6) else scarlet if i in (4,7) else deep)
# Swept, sculpted velvet band merges seamlessly into the sleeve tops.
a=np.linspace(-pi,pi,97)
rows=[]
for v in np.linspace(0,1,11):
 row=[]
 for t in a:
  y=2.02+.70*v
  pt=torso(t,y,.11+.13*sin(pi*v))
  pt[1]-=.58*(1-v)+.08*sin(8*t)*sin(pi*v)
  # top edge folds inward to touch skin, lower edge rests on corset
  pt[0]*=.98+.035*sin(pi*v)
  pt[2]*=.95+.035*sin(pi*v)
  row.append(pt)
 rows.append(row)
rows=np.asarray(rows)
for j in range(8):grid(B,rows[:,j*12:j*12+13],dark)
# Subtle soft rolled seam rather than metallic collar.
for j in range(8):
 cord(B,rows[1,j*12:j*12+13:2],dark,.066,10,axis=(0,1,0))
 cord(B,rows[-2,j*12:j*12+13:2],dark,.045,10,axis=(0,1,0))
# Curved princess seams, double edge stitch. Follow the surface exactly.
for side in [-1,1]:
 for aa in [.29,.61,1.01]:
  def seam(y):return side*(aa+.075*sin((y-2.7)*.68)-.035*smooth((y-6)/2.9))
  cord(B,[torso(seam(y),y,.044) for y in np.linspace(2.69,8.86,16)],deep,.046,17)
  cord(B,[torso(seam(y)+side*.019,y,.046) for y in np.linspace(2.77,8.76,16)],scarlet,.021,17)
# Draped waist cincher as a pointed V, embroidered on velvet.
aa=np.linspace(-pi,pi,65)
rows=[]
for v in np.linspace(0,1,7):
 row=[]
 for a in aa:
  y=8.64+.72*v+.24*max(cos(a),0)**7
  row.append(torso(a,y,.095+.055*sin(pi*v)))
 rows.append(row)
rows=np.array(rows)
for j in range(8):grid(B,rows[:,j*8:j*8+9],belt)
for j in range(4):
 for k in [0,-1]:
  cord(B,rows[k,j*16:j*16+17:2],deep,.035,13,axis=(0,1,0))
# Small integrated beaded rose motifs. Avoid bulky jewelry before next phase.
for y,a,r in [(3.05,.12,.105),(3.55,.155,.08),(4.15,.11,.075),(5.0,.06,.07),(8.95,0,.17),(8.85,.19,.09),(8.85,-.19,.09)]:
 pt=torso(a,y,.12)
 gem(B,pt,(r,r*1.2,r*.57),gold,6,3)
 pt[2]-=r*.32
 gem(B,pt,(r*.62,r*.78,r*.36),pearl,6,3)
# Raised embroidered sprays with fine metallic thread on the front corset.
for side in [-1,1]:
 for branch in range(2):
  # a delicate line from near waist, diagonally rising and spreading out
  yy=np.linspace(8.66,5.30 if branch==0 else 6.45,19)
  aa=side*(.10+(.48 if branch==0 else .68)*np.linspace(0,1,19)+.055*np.sin(np.linspace(0,pi,19)))
  pts=[torso(a,y,.075) for a,y in zip(aa,yy)]
  cord(B,pts,gold,.035,18)
  for j in [4,8,12,16]:
   a,y=aa[j],yy[j]
   p0=torso(a,y,.080);p1=torso(a+side*.06,y-.20,.086);p2=torso(a+side*.097,y-.36,.070)
   lock(B,[(*p0,.012),(*p1,.058),(*p2,.006)],gold,n=5,th=.40)
   if j in (8,16):
    px=torso(a,y,.105);gem(B,px,(.06,.07,.045),pearl,5,3)
# Small integrated satin applique at the asymmetric neckline, not a new necklace.
for j in range(7):
 y=2.97+j*.23;a=.67-.025*j
 pt=torso(a,y,.09)
 gem(B,pt,(.062,.075,.049),gold,5,3)
# Thin cap sleeves follow bare shoulder, with silk gathered into diagonal pleats.
for s,k in [(1,A),(-1,R)]:
 center=s*5.62
 lathe(k,[(-.5,.04,.04),(-.39,.67,.67),(-.12,1.17,1.13),(.29,1.26,1.23),(.72,1.14,1.10),(1.13,1.04,1.02),(2.12,1.01,.99),(2.63,1.095,1.065),(2.82,1.12,1.08),(3.06,1.13,1.10)],skin,32,.70,center,reps=2)
 # Temporary fitted opera sleeve; independent glove toggle is planned later.
 lathe(k,[(2.80,1.135,1.11),(3.01,1.15,1.11),(3.33,1.13,1.105),(4.83,1.19,1.15),(6.2,1.18,1.14),(8.55,1.065,1.05),(9.91,1.02,1.05)],dark,32,.73,center,reps=4,pleat=.012)
 # Broad, low, sloping cap. Continuous folded fabric, not a sphere-shaped shoulder pad.
 a=np.linspace(-pi,pi,65);rows=[]
 for t in np.linspace(0,1,17):
  row=[]
  for b in a:
   outer=s*sin(b)
   y=.48+1.98*t+.27*outer+.06*cos(b)*t
   r=1.34+.20*sin(pi*t)**.8-.10*t
   r+=.084*sin(pi*t)**.55*cos(5*b-.75*t)+.032*sin(4*pi*t+.75*b)*sin(pi*t)
   row.append([center+r*sin(b),y+.09*sin(5*b-.9*t)*sin(pi*t),-r*.97*cos(b)])
  rows.append(row)
 rows=np.asarray(rows)
 for j in range(8):grid(k,rows[:,j*8:j*8+9],cap)
 for j in range(4):
  cord(k,rows[-1,j*16:j*16+17:2],deep,.044,12,axis=(0,1,0))
 # Small velvet cuff and hairline edging.
 lathe(k,[(9.55,1.07,1.09),(9.71,1.081,1.105),(9.88,1.06,1.07)],belt,32,.75,center,reps=2)
 lathe(k,[(9.9,1.062,1.058),(9.95,1.052,1.045)],gold,32,.75,center,reps=2)
 lathe(k,[(9.94,1.03,1.05),(10.49,1.10,1.06),(11.45,1.08,.99),(11.86,.92,.92),(11.97,.015,.015)],skin,24,.53,center,reps=2)
 for idx,(vs,qs) in enumerate(P[k]):
  vs=vs.copy();vs[:,0]+=s*.33
  P[k][idx]=(vs,qs)
# Full length skirt, wider toward ground with real irregular vertical folds.
profiles=np.array([(9.14,3.36,2.18,.02),(10.07,3.73,2.48,.02),(11.4,4.29,3.14,.15),(13,5.77,3.97,.27),(15.6,7.22,5.02,.48),(18.5,7.97,5.91,.75),(21.35,8.69,6.62,1.00),(23.55,9.33,7.23,1.17)])
curve=PchipInterpolator(profiles[:,0],profiles[:,1:],axis=0)
def skirt(a,y,extra=0,upper=False):
 x,z,c=curve(y);d=(y-9.14)/14.41
 u=a+.073*d*sin(3*a+.17)
 f=.015+.031*smooth((y-11.6)/3.1)+.050*d
 rib=f*(cos(11*u+.24*d)+.33*cos(22*u-.77*d)+.20*sin(17*u+.14))
 yy=y+.105*d*d*cos(11*u)-.095*d*d*cos(2*u)
 return np.array([(x*(1+rib)+extra)*sin(u)*(1-.045*smooth((y-9.8)/1.0)*(1-smooth((y-11.8)/1.55))*sin(u)**2),yy,c-(z*(1+rib)+extra)*cos(u)])
for p in range(18):
 a=-pi+2*pi*p/18;b=a+2*pi/18
 # Patterned lower hem, varying panel shade, less saturation on the velvet troughs.
 mat=15
 rows=np.array([[skirt(t,y) for t in np.linspace(a,b,9)] for y in np.linspace(9.14,23.55,24)])
 grid(D,rows,mat)
 ring=rows[-1]
 grid(D,[ring,ring*[.992,1,.992]+[0,.075,0],ring*[.97,1,.97]+[0,-.065,0],ring*[.89,1,.89]+[0,-.86,0]],deep)
# Two genuinely distinct overskirts over the full-length foundation.
# Open at center front, continuous around the back. Coordinated but varying drape.
for layer in (0,1):
 # longer middle skirt first, short silk peplum last
 a0=.22 if layer==0 else .31
 angles=np.linspace(a0,2*pi-a0,109)
 rows=[]
 for v in np.linspace(0,1,22 if layer==0 else 21):
  row=[]
  for a in angles:
   b=min(a,2*pi-a)
   # front panels hang lower at their outer corners; rear forms a broad drape.
   hem_y=(18.65+1.45*math.exp(-((b-.68)/.37)**2)+1.70*smooth((b-1.37)/1.70)+.20*sin(4*b) if layer==0 else
          14.43+1.75*math.exp(-((b-.65)/.43)**2)+2.03*smooth((b-1.25)/1.70)+.22*sin(4*b))
   y=9.38+(hem_y-9.38)*v+.085*v*v*cos(a*11)
   side=abs(sin(a))
   # Keep wrists clear at waist level; allow the fabric to open under hips.
   opening=smooth((y-10.80)/3.0)
   ext=(.085 if layer==0 else .175)+( .39 if layer==0 else .81)*opening+.10*v
   ext+=opening*(.13*cos(9*a-.40*v)+.065*cos(16*a+.31*v))*(.26+.74*v)
   # sculpted thicker hem roll
   ext+=.15*smooth((v-.83)/.17)*opening
   slit=.22*v*v*math.exp(-((b-a0)/.54)**2)
   pt=skirt(a+(slit if a<pi else -slit),y,ext)
   pt[2]+=.22*opening*max(-cos(a),0)
   row.append(pt)
  rows.append(row)
 rows=np.asarray(rows)
 # continuous geometry with independent UV panel repeats, no repeated overlapping flaps
 for j in range(12):
  lo=j*9;hi=lo+10
  grid(T,rows[:,lo:hi],7 if layer==0 else brocade)
  outer=rows[-1,lo:hi];inner=outer.copy()
  inner[:,1]-=.16;inner[:,0]*=.982;inner[:,2]*=.982
  grid(T,[outer,inner],deep)
 # Turn-under on the front slit edges.
 for ix in (0,-1):
  outer=rows[:,ix];inner=outer.copy();inner[:,0]*=.965;inner[:,2]*=.985;inner[:,1]+=.04
  grid(T,np.stack([outer,inner],axis=1),deep,sgn=(1 if ix==0 else -1))
 # Beaded embroidery along selected front peplum panels, restrained and non-emissive.
 if layer==1:
  for idx in [4,9,14,20,30,78,88,94,99,104]:
   for j in [16,18,19]:
    pt=rows[j,idx].copy()
    rad=unit(np.array([pt[0],0,pt[2]-.4]))
    pt+=rad*.065
    size=.045+.018*((idx+j)%3)
    gem(T,pt,(size,size*.91,size*.90),pearl if j%2==0 else gold,6,3)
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
