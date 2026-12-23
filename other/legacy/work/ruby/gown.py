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
 gem(k,(x,y,z),(r,r*1.19,r*.43),gold,10)
 gem(k,(x,y,z-.22*r),(r*.76,r*.94,r*.46),gemcol,10)
 gem(k,(x-.26*r,y-.4*r,z-.61*r),(r*.16,r*.19,r*.09),pearl,5,3)
# soft bevels around the square head
H='head';B='body';D='skirt';T='train';F='fringe'
levels=[(-7.8,3.39,3.21),(-7.5,3.82,3.71),(-6,3.92,3.89),(-3.4,3.92,3.94),(-1,3.81,3.92),(-.31,3.66,3.86),(-.08,3.49,3.71)]
a=np.array([-1,-.92,-.77,-.54,0,.54,.77,.92,1])
grid('portrait',[[[x*w,y,-d+.34*abs(x)**9] for x in a] for y,w,d in levels],face,(a+1)/2,[(y+7.8)/7.72 for y,w,d in levels])
grid(H,[[[x*w,y,z*(d-.34)] for x,z in [(1,-1),(1,.9),(.94,1),(-.94,1),(-1,.9),(-1,-1)]] for y,w,d in levels],skin)
grid(H,[[[x*3.49,-.08,z+.34*abs(x)**9*(z<0)] for x in a] for z in [-3.71,3.38]],skin,sgn=1)
lathe(H,[(-8.51,.1,.1),(-8.45,2.44,2.63),(-8.16,3.67,3.59),(-7.51,4.15,4.03),(-6.4,4.22,4.11),(-5.7,4.12,4)],flax,32,.5,pleat=.01)
lathe(H,[(-7.78,4,3.86),(-5.66,4.22,4.2),(-2,4.21,4.26),(-.28,4.02,4.21)],wheat,24,.45,start=.82,end=2*pi-.82,pleat=.018)
# arched gold kokoshnik behind bangs
def band(s,t):
 a=s*1.48
 return [(4.48+.33*t)*sin(a),-3.51-(5.38+1.13*t)*cos(a),-2.89+2.55*t+.58*cos(a)]
grid(H,[[band(s,t) for s in np.linspace(-1,1,31)] for t in np.linspace(0,1,8)],diadem,sgn=-1)
for t in [0,.95]:
 pts=[band(s,t) for s in np.linspace(-1,1,12)]
 cord(H,pts,gold,.09,30)
 for s in np.linspace(-1,1,27 if t==0 else 23):
  x,y,z=band(s,t);gem(H,(x,y-.065,z-.064),(.12,.137,.129) if t==0 else (.15,.17,.15),pearl,6,3)
# lightly split fringe
for i,(root,end,low,w) in enumerate([(-2.9,-3.96,-3.23,.74),(-2.5,-3.39,-4.26,.79),(-1.8,-2.83,-4.68,.8),(-1.18,-2.18,-4.39,.88),(-.55,-1.36,-4.17,.69),(-.07,-.56,-4.51,.66),(.35,.16,-4.24,.7),(1,.88,-4.54,.76),(1.62,1.77,-4.79,.85),(2.3,2.68,-4.4,.82),(2.95,3.71,-3.1,.74)]):
 x=root*.6+end*.4;z=-4.31+.04*sin(i*3)
 lock(H,[(root*.67,-8.51,-2.29,.25),(root*.85,-8.36,-3.38,w*.72),(x,-7.61,z+.17,w),(x*.53+end*.47+.23*sin(i*.62),-6.15,z,w*.9),(end,-5.05 if low<-4 else -4.61,z+.02,w*.48),(end-.26+.25*sin(i*2),low,-4.16,.012)],flax if i%4!=1 else wheat,n=10,th=.32,wide=True)
for s in [-1,1]:
 pts=[band(s*t,.95) for t in np.linspace(0,1,10)]
 for f in [.28,.48,.68,.85]:
  x,y,z=band(s*f,.52)
  jewel(H,x,y+.015,z-.06,.21,pearl)
 for j in range(4):
  z=-3.32+j*1.73
  lock(H,[(2.8,-8.05,z*.69,.28),(4,-7.33,z*.91,.85),(4.22,-5.15,z,1.04),(4.15,-2.29,z+.21,1.03),(4.19,.54+j*.44,z+.82,.48),(4.18,1.3+j*.52,z+1.23,.015)],flax if j%3 else wheat,s,10,.33,(1,0,0),wide=True)
 # temple rosette and dangling tassel
 x=s*4.31
 for i in range(7):
  ang=i*2*pi/7
  gem(H,(x+.33*cos(ang),-3.89+.37*sin(ang),-3.76),(.204,.22,.14),gold,6,3)
 jewel(H,x,-3.89,-3.91,.31)
 cord(H,[(x,-3.68,-3.72),(x+s*.16,-2.59,-3.87),(x+s*.19,-1.94,-3.94)],gold,.048,5)
 for j in range(3):gem(H,(x+s*.16,-3.16+j*.49,-3.91),(.13,.19,.12),gold if j!=1 else jet,6,3)
 lathe(H,[(-1.99,.14,.12),(-1.73,.21,.18),(-.81,.34,.21),(-.74,.22,.11)],jet,12,1,x+s*.16,-3.94,.12,5)
 gem(H,(x+s*.16,-1.86,-3.95),(.23,.13,.22),gold,8,3)
 lock(H,[(2.59,-7.48,-3.38,.43),(3.46,-5.3,-4.04,.49),(3.57,-3.05,-4.05,.29),(3.58,-1.34,-4,.018)],flax,s,10,.5,wide=True)
 # long face framing curl
 lock(F,[(3.77,-3.05,-3.39,.24),(3.71,-.67,-3.74,.46),(3.99,1.55,-3.08,.45),(3.49+.2*s,3.37,-3.16,.44),(3.09+.14*s,5.19+.41*s,-3.13,.37),(3.38,6.98+.41*s,-2.77,.23),(3.1,8.15+.52*s,-2.66,.14),(2.75,8.64+.62*s,-2.67,.012)],flax,s,17,.61,roll=(-15,56),wide=True)
 for j in range(4):
  end=11.9-.92*j+.59*s+.54*sin(j*6+s)
  x=.56+j*1.14
  lock(T,[(x*.62,-6.45,3.74,.57),(x,-3.63,4.09,1.05),(x+.27,-.45,4.22,1.04),(x+.91,2.66,4.32,1.05),(x+.11,5.74,4.6,.91),(x+.38,8.05,4.93,.85),(x+1.18,end,5.46,.49),(x+.56,end+1.22,5.45,.012)],flax if j%2==0 else wheat,s,18,.56,roll=(-4*s,48),wide=True)
 for j in range(3):
  x=.36+1.54*j
  lock(T,[(.47*x,-8.34,1.27,.35),(x*.78,-7.9,3.5,1.23),(x,-5.27,4.53,1.11),(x+.09,-2.12,4.72,1),(x+.79+.37*s,1.54,4.92,1.12),(x+.51+.39*s,3.72,5.25,.85),(x-.13-.28*s,6.23,5.44,.66),(x+.82+.47*s,9.82-j+.53*s,5.56,.37),(x+.45+.49*s,11.12-j+.62*s,5.29,.013)],flax,s,21,.45,roll=(0,36),wide=True)
 lock(T,[(3.3,-6.1,2.21,.21),(4.14,-3.21,3.21,.76),(4.87,1.36,3.75,.76),(5.16,3.4,3.8,.74),(4.58,6.76,3.74,.56),(4.91,8.31,3.92,.41),(5.25,9.7,4.12,.12),(4.92,10,4.1,.01)],flax,s,16,.65,roll=(36,-35),wide=True)
lock(T,[(0,-6,3.94,.79),(0,-1,4.5,1.38),(0,4.5,4.85,1.4),(.69,8.6,5.36,.87),(.03,12.31,5.25,.02)],wheat,n=16,th=.45,wide=True)
for s in [-1,1]:
 lock(T,[(3,-6,3.88,.23),(3.75,-2.52,4.99,.37),(4.73,1.37,5.06,.32),(3.56,5.62,5.96,.39),(3.63,8.85,5.85,.16),(4.75,10.35,5.11,.01)],flax,s,14,.64)
 lock(F,[(3.72,-2.17,-3.77,.08),(3.83,1,-3.35,.12),(3.57,2.63,-3.28,.12),(2.58+.13*s,4.58,-3.24,.09),(2.91,6.25,-3.01,.017)],flax,s,14,.78)
# neck and torso
lathe(B,[(.12,2.08,1.71),(.36,3.26,1.81),(.89,4.19,1.98),(2.36,4.08,1.94),(5.3,3.59,2.14)],lace,28,.56,reps=4)
lathe(B,[(-.6,2.08,1.71),(.15,2.41,2.12),(1.27,2.52,2.12),(1.7,2.26,1.87)],lace,24,.66,reps=3)
lathe(B,[(.81,2.38,2.04),(1.45,3.76,2.23),(3.67,3.96,2.44),(4.72,3.79,2.4),(6.01,3.42,2.19),(8.92,3.04,1.99),(10.35,3.58,2.32)],satin,32,.55,pleat=.012)
lathe(B,[(5.63,3.51,2.31),(6.7,3.45,2.23),(8.95,3.12,2.1),(10.18,3.57,2.4)],mauve,32,.56)
for s in [-1,1]:
 # embroidered stays
 rows=[(1.12,2.19,3.45,1.97),(2.59,2.55,3.88,2.43),(4.43,2.48,3.91,2.52),(6.3,2.15,3.49,2.34),(8.95,1.82,3.18,2.16),(10.15,1.62,3.57,2.45)]
 grid(B,[[[s*(x+(w-x)*u),y,-z+.7*u**3] for u in np.linspace(0,1,6)] for y,x,w,z in rows],lace,sgn=s)
 cord(B,[(x,y,-z-.045) for y,x,w,z in rows],gold,.069,12,s)
 cord(B,[(.05,3.49,-2.53),(1.3,3.32,-2.55),(2.51,3.52,-2.49)],gold,.052,8,s)
 for i in range(6):
  x=(i+.5)*.395;y=3.55-.15*sin(x*1.46)
  lock(B,[(x-.05,y-.28,-2.52,.026),(x,y,-2.55,.246),(x*.72,y+.41,-2.525,.156),(x*.33,5.68,-2.41,.028)],satin,s,6,.29)
 for i in range(8):
  a=i*pi*.25;gem(B,(s*(1.54+.34*cos(a)),4.13+.37*sin(a),-2.61),(.16,.162,.095),gold,6,3)
 jewel(B,s*1.54,4.13,-2.69,.23,pearl)
 cord(B,[(2.22,5.64,-2.38),(1.24,5.82,-2.39),(0,5.91,-2.39)],gold,.076,7,s)
 cord(B,[(.03,3.54,-2.62),(.46,4.43,-2.62),(.03,5.73,-2.49)],gold,.046,6,s)
 # lattice ribbons on waist
 for i in range(-1,3):
  path=[]
  for y in np.linspace(5.86,9.76,20):
   x=(y-5.86)*1.05-1.99+1.35*i
   if abs(x)<2.11-.105*(y-5.86):
    path.append((x,y,-2.43+.077*(y-5.86)-.27*max(0,y-8.89)))
  if len(path)>1: cord(B,path,gold,.053,5,s)
 for i in range(5):
  y=5.93+i*.81
  gem(B,(s*(2.05-.11*(y-5.86)),y,-2.43+.077*(y-5.86)-.27*max(0,y-8.89)),(.105,.11,.105),pearl,6,3)
 cord(B,[(2.3,.94,-1.92),(1.21,1.32,-2.28),(.01,1.61,-2.39)],gold,.064,8,s)
jewel(B,0,1.65,-2.46,.61)
gem(B,(0,2.6,-2.55),(.17,.32,.13),pearl)
# double gathered sleeves
for s,k in [(-1,'right'),(1,'left')]:
 x=s*5.95
 for j in range(2):
  u=j*3.03
  prof=[(.21,1.33,1.27),(.58,1.99,1.89),(1.23,2.35,2.24),(2.23,2.38,2.28),(2.94,1.95,2.03),(3.31,1.57,1.6)]
  if j:prof=[(y,xr*.9,zr*.89) for y,xr,zr in prof]
  rows=[]
  for i,(y,xr,zr) in enumerate(prof):
   a=np.linspace(-pi,pi,41)+pi/10+.12*sin(y*1.46)*s*(-1)**j;d=1+.075*np.cos(10*a-1.2*sin(y*1.46)*s*(-1)**j)
   rows.append(np.stack([x+xr*np.sin(a)*d,0*a+y+u,-zr*np.cos(a)*d],axis=1))
  for i in range(10):grid(k,np.array(rows)[:,4*i:4*i+5],satin if i%2==0 else puff)
  lathe(k,[(3.04+u,1.82,1.85),(3.24+u,1.84,1.84),(3.42+u,1.72,1.74)],lace,20,.78,x,reps=2)
 lathe(k,[(.04,.1,.1),(.15,1.63,1.51),(.64,2.17,2.03),(.93,2.35,2.22)],lace,24,.86,x,reps=3)
 lathe(k,[(6.23,1.76,1.72),(7.36,1.63,1.64),(9.91,1.39,1.48),(10.47,1.55,1.51)],mauve,16,.56,x)
 lathe(k,[(9.28,1.51,1.56),(10.25,1.6,1.61)],lace,20,.66,x,reps=4)
 for j in range(2):
  y=7.49+.55*j
  lathe(k,[(y-.41,1.69,1.67),(y-.16,1.92,1.81),(y+.21,1.89,1.81),(y+.35,1.72,1.67)],satin,24,.74,x,pleat=.065,f=8)
  lathe(k,[(y+.16,1.91,1.84),(y+.27,1.87,1.76)],gold,24,.74,x,pleat=.065,f=8)
 lathe(k,[(10.07,1.4,1.39),(10.48,1.49,1.51),(11.69,1.49,1.47),(11.96,1.29,1.28),(11.97,.01,.01)],skin,16,.38,x)
 jewel(k,x,9.83,-1.64,.2)
# deep pleats, contrasting front gore, raised swags, back bow
profile=[(9.16,3.18,2.11,0),(10.18,3.79,2.63,.12),(11.24,5.25,3.57,.24),(12.66,6.56,4.65,.44),(14.7,7.84,5.7,.62),(17.65,8.99,6.65,.85),(20.36,9.61,7.38,.94),(22.31,10.06,7.71,.94),(23.35,10.15,7.92,.97)]
def skirt(a,i,extra=0):
 y,w,z,b=profile[i];t=i/8;ang=a+.028*sin(a*4)*t
 fold=(.034+.037*t)*(cos(16*a+.51*t)+.42*cos(8*a-.32*t)+.2*cos(32*a+.71*t))
 return np.array([(w*(1+fold)+extra)*sin(ang),y+.14*t*cos(8*a)+.14*t*cos(a),b-(z*(1+fold)+extra)*cos(ang)])
def panel(a,b,n,m,first=0,last=8,extra=0):
 grid(D,[[skirt(t,i,extra) for t in np.linspace(a,b,n+1)] for i in range(first,last+1)],m)
for i in range(-8,8):
 a,b=i*pi/8,(i+1)*pi/8
 for row0,row1 in [(0,3),(3,5),(5,7)]:panel(a,b,6,cocoa if -2<=i<2 else wine,row0,row1)
 panel(a,b,6,hem,7,8)
 grid(D,[[skirt(t,8)*[r,1,r]+[0,h,0] for t in np.linspace(a,b,7)] for r,h in [(1,0),(.99,.19),(.94,.25),(.91,-.12),(.19,-1)]],wine)
for s in [-1,1]:
 for j in range(3):
  # small floral clasps down the center
  y=[11.55,13.6,16.09][j];z=[-4.04,-5.29,-6.43][j]
  if s==1:
   for i in range(6):
    a=i*pi/3
    gem(D,(.23*cos(a),y+.26*sin(a),z-.07*sin(a)),(.12,.15,.086),gold,5,3)
   jewel(D,0,y,z-.07,.18,pearl)
 for a in [pi/4,.18]:
  pts=[skirt(a,i,.12) for i in range(1,9)]
  cord(D,pts,gold,.062,15,s)
  if a==pi/4:
   grid(D,[[skirt(s*t,i,.125) for t in np.linspace(a-.075,a+.075,5)] for i in range(1,9)],lace,sgn=s)
   cord(D,[skirt(a+.086,i,.17) for i in range(1,9)],gold,.067,15,s)
   for i in range(2,8):gem(D,skirt(s*a,i,.165),(.132,.148,.127),pearl,6,3)
 # ruched overdress drape
 for j in range(2):
  surface=[]
  for u in np.linspace(0,1,6):
   row=[]
   for t in np.linspace(0,1,37):
    a=.84+2.25*t
    idx=1.1+(1.4+2.83*sin(pi*t)**.8)*u+j*.98
    ii=int(idx);v=idx-ii
    off=.16+.35*(1-j)+.23*sin(pi*u)+.086*cos(5*pi*u)
    pt=skirt(s*a,ii,off)*(1-v)+skirt(s*a,ii+1,off)*v
    row.append(pt)
   surface.append(row)
  grid(D,surface,cocoa if j else wine,sgn=s)
  cord(D,surface[-1],gold,.084,30,axis=(0,1,0))
 lock(D,[(0,10.27,3.35,.31),(1.62,9.74,3.71,1.03),(3.28,9.41,3.21,1.38),(3.76,10.11,3.15,1.22),(2.39,10.74,3.79,.91),(.06,10.3,3.78,.51)],wine,s,11,.52,wide=True)
 lock(D,[(.02,10.14,3.82,.33),(1.26,12.36,5.59,.91),(2.04,14.63,6.91,1.16),(1.87,17.58,8.14,1.06),(3.1,19.51,8.62,.96),(3.24,20.71,8.6,.07)],wine,s,14,.29,wide=True)
lathe(D,[(8.95,3.26,2.24),(9.48,3.51,2.41),(10.16,4.07,2.74)],lace,32,.62,reps=4,lift=.41)
jewel(D,0,10.04,-2.81,.48)
gem(D,(0,10.18,3.87),(.96,.91,.62),lace)
def save():
 with open('out/assets/rudbeckia/vespers.bin','wb') as stream,open('model.bin','wb') as check:
  for key in ['portrait',H,B,'left','right',D,F,T]:
   vertices=[];quads=[];n=0
   for v,q in P[key]:
    vertices.append(v);quads.append(q+n);n+=len(v)
   v=np.vstack(vertices);q=np.vstack(quads)
   print(key,len(v),len(q))
   assert np.all(np.isfinite(v)) and q.max()<len(v) and np.all((v[:,3:5]>=0)&(v[:,3:5]<=1))
   assert np.min(np.linalg.norm(v[:,5:],axis=1))>.99,key
   check.write(struct.pack('>iii',n,len(q),1)+v.astype('>f4').tobytes()+q.astype('>i4').tobytes())
   v[:,:3]/=16
   stream.write(struct.pack('>ii',n,len(q))+v.astype('>f4').tobytes()+q.astype('>u2').tobytes())
save()
