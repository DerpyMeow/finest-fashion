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
# Smooth square arch measured against the side locks and fringe roots
arch=CubicSpline([0,.21,.39,.55,.72,.87,1],np.array([[0,-8.81],[1.84,-8.77],[3.34,-8.52],[4.24,-7.88],[4.62,-6.88],[4.71,-5.49],[4.67,-4.02]]),bc_type=((1,[9,0]),(1,[-.64,10])))
def band(s,t):
 x,y=arch(abs(s))
 return [np.sign(s)*(x+.078*t*abs(s)),y-.79*t*(1-abs(s)**2)-.44*(abs(s)**7)*(2*t-1)**2,-2.78+2.11*t+.39*(1-s*s)]
grid(H,[[band(s,t) for s in np.linspace(-1,1,31)] for t in np.linspace(0,1,8)],diadem,sgn=-1)
for t in [0,.95]:
 pts=[band(s,t) for s in np.linspace(-1,1,12)]
 cord(H,pts,gold,.09,30)
 for s in np.linspace(-1,1,27 if t==0 else 23):
  x,y,z=band(s,t);gem(H,(x,y-.065,z-.064),(.092,.097,.092) if t==0 else (.11,.12,.11),pearl,6,3)
# rounded tip, setting and pearl on the visible end of the arch
for ss in [-1,1]:
 pts=[band(ss,t) for t in np.linspace(0,1,11)]
 cord(H,pts,gold,.061,11,axis=(1,0,0))
 for i in range(6):
  a=i*pi/3
  gem(H,(4.77*ss,-4.57+.24*sin(a),-1.73+.24*cos(a)),(.063,.128,.115),gold,6,3)
 gem(H,(4.8*ss,-4.57,-1.73),(.091,.18,.18),pearl,7,4)
 gem(H,(4.78*ss,-4.02,-1.73),(.083,.146,.09),pearl,6,3)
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
  gem(H,(x+.33*cos(ang),-3.89+.37*sin(ang),-3.76),(.153,.161,.103),gold,6,3)
 jewel(H,x,-3.89,-3.91,.225)
 cord(H,[(x,-3.68,-3.72),(x+s*.16,-2.59,-3.87),(x+s*.19,-1.94,-3.94)],gold,.028,5)
 for j in range(3):gem(H,(x+s*.16,-3.16+j*.49,-3.91),(.088,.132,.08),gold if j!=1 else jet,6,3)
 for d in [-1,1]:
  cord(H,[(x+s*.15,-2.13,-3.94),(x+s*.16+d*.205,-1.58,-3.955),(x+s*.16,-1.15,-3.94)],gold,.034,7)
 jewel(H,x+s*.16,-1.52,-3.96,.119)
 gem(H,(x+s*.16,-.98,-3.94),(.097,.175,.091),pearl,6,3)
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
 cord(B,[(x,y,-z-.045) for y,x,w,z in rows],gold,.046,12,s)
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
  if len(path)>1: cord(B,path,gold,.041,5,s)
 for i in range(5):
  y=5.93+i*.81
  gem(B,(s*(2.05-.11*(y-5.86)),y,-2.43+.077*(y-5.86)-.27*max(0,y-8.89)),(.105,.11,.105),pearl,6,3)
 cord(B,[(2.3,.94,-1.92),(1.21,1.32,-2.28),(.01,1.61,-2.39)],gold,.039,8,s)
 for h in range(2):
  cord(B,[(.03,1.28+h*.77,-2.44),(.47,1.46+h*.4,-2.46),(.72,1.65,-2.43),(.93,1.51,-2.39)],gold,.031,9,s)
 gem(B,(s*.53,1.64,-2.48),(.081,.09,.05),pearl,6,3)
jewel(B,0,1.65,-2.47,.366)
gem(B,(0,2.31,-2.57),(.094,.188,.075),pearl)
# shirred upper silk and long glove sleeves
for s,k in [(-1,'right'),(1,'left')]:
 x=s*5.95
 a=np.linspace(-pi,pi,49)
 for j,prof in enumerate([[(-.26,.96),(.04,1.47),(.63,1.86),(1.38,2.12),(2.11,2.09),(2.68,1.92),(3.07,1.58),(3.19,1.54)],[(3.11,1.55),(3.48,1.72),(4.03,1.82),(4.48,1.8),(5.17,1.62),(5.58,1.42),(5.73,1.4)]]):
  rows=[]
  for i,(y,r) in enumerate(prof):
   t=i/(len(prof)-1);u=sin(t*pi)
   theta=a+.125*u*s*(1-2*j)+.022*np.sin(6*a)
   d=r*(1+(.035+.03*u)*np.cos(a*12)+.032*u*np.cos(5*a+.22*y))
   rows.append(np.stack([x+d*np.sin(theta),y+.115*u*np.sin(4*a)+.07*np.cos(2*a),-d*np.cos(theta)*.966],axis=1))
  if j==0:
   # Build the shoulder cap from the same rim as the fabric.
   rim=rows[1]
   top=[]
   for h,vv in [(.006,-.51),(.47,-.42),(.78,-.245),(1,.04)]:
    top.append(np.stack([x+(rim[:,0]-x)*h,vv+(rim[:,1]-.04)*h**2,rim[:,2]*h],axis=1))
   for i in range(3):grid(k,np.array(top)[:,16*i:16*i+17],lace)
   rows=rows[1:]
  for i in range(6):grid(k,np.array(rows)[:,8*i:8*i+9],mauve if i%2 else satin)
  for l in range(6):
   t=8*l+4
   cord(k,[(p[t,0]+.02*sin(a[t]),p[t,1],p[t,2]-.02*cos(a[t])) for p in rows],satin if l%2 else gold,.032 if l%2 else .022,7)
  y,r=prof[-1]
  lathe(k,[(y-.163,r+.148,r+.106),(y-.068,r+.132,r+.101),(y+.01,r+.09,r+.09)],diadem,24,1,x,reps=3)
 lathe(k,[(5.54,1.47,1.45),(6.4,1.49,1.45),(8.61,1.31,1.32),(10.26,1.22,1.26)],puff,24,.7,x,reps=3)
 lathe(k,[(9.38,1.35,1.38),(9.55,1.34,1.36)],diadem,24,.69,x,reps=3)
 rows=[]
 for u in [0,.45,.8,1]:
  r=1.33+.22*u+.07*u*np.cos(12*a)
  rows.append(np.stack([x+sp(np.sin(a),.71)*r,9.54+u*(.88+.156*np.cos(12*a)),-sp(np.cos(a),.71)*r],axis=1))
 for i in range(4):grid(k,np.array(rows)[:,12*i:12*i+13],satin)
 for i in range(12):
  sl=rows[-1][4*i:4*i+5]
  cord(k,sl,pearl,.046,4,axis=(0,1,0))
 lathe(k,[(9.91,1.18,1.16),(10.56,1.25,1.19),(11.68,1.24,1.11),(11.96,1.04,1.02),(11.97,.01,.01)],skin,16,.42,x)
 jewel(k,x,9.48,-1.4,.141,pearl)
# deep pleats, contrasting front gore, raised swags, back bow
profile=[(9.16,3.18,2.11,0),(10.18,3.79,2.63,.12),(11.24,5.25,3.57,.24),(12.66,6.56,4.65,.44),(14.7,7.84,5.7,.62),(17.65,8.99,6.65,.85),(20.36,9.61,7.38,.94),(22.31,10.06,7.71,.94),(23.35,10.15,7.92,.97)]
def skirt(a,i,extra=0):
 y,w,z,b=profile[i];t=i/8;ang=a+.028*sin(a*4)*t
 fold=(.031+.05*t)*(cos(16*a+.51*t)+.42*cos(8*a-.32*t)+.2*cos(32*a+.71*t))
 return np.array([(w*(1+fold)+extra)*sin(ang),y+.19*t*cos(8*a)-.21*t*cos(a)-.135*t*t*sin(5*a),b-(z*(1+fold)+extra)*cos(ang)])
def panel(a,b,n,m,first=0,last=8,extra=0):
 grid(D,[[skirt(t,i,extra) for t in np.linspace(a,b,n+1)] for i in range(first,last+1)],m)
for i in range(-8,8):
 a,b=i*pi/8,(i+1)*pi/8
 for row0,row1 in [(0,3),(3,5),(5,7)]:panel(a,b,6,cocoa if -2<=i<2 else wine,row0,row1)
 panel(a,b,6,hem,7,8)
 grid(D,[[skirt(t,8)*[r,1,r]+[0,h,0] for t in np.linspace(a,b,7)] for r,h in [(1,0),(.99,.19),(.94,.25),(.923,-.43),(.916,-1.69),(.866,-3.19),(.8,-4.5)]],wine)
for s in [-1,1]:
 for j in range(3):
  # small floral clasps down the center
  y=[11.55,13.6,16.09][j];points=np.array([skirt(0,i) for i in range(9)])
  z=np.interp(y,points[:,1],points[:,2])-.071
  slope=(np.interp(y+.27,points[:,1],points[:,2])-np.interp(y-.27,points[:,1],points[:,2]))*.5
  if s==1:
   for i in range(6):
    a=i*pi/3
    gem(D,(.23*cos(a),y+.26*sin(a),z+slope*sin(a)),(.12,.15,.086),gold,5,3)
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
    off=.15+.21*(1-j)+.17*sin(pi*u)+.048*cos(5*pi*u)
    pt=skirt(s*a,ii,off)*(1-v)+skirt(s*a,ii+1,off)*v
    row.append(pt)
   surface.append(row)
  grid("mantle",surface,cocoa if j else wine,sgn=s)
  lip=np.array(surface[-1])
  inset=lip.copy();inset[:,0]*=.93;inset[:,2]*=.93;inset[:,1]-=.14
  grid("mantle",[lip,inset],cocoa if j else wine,sgn=s)
  cord("mantle",surface[-1],gold,.06,30,axis=(0,1,0))
 lock("mantle",[(0,10.27,3.35,.31),(1.62,9.74,3.71,1.03),(3.28,9.41,3.21,1.38),(3.76,10.11,3.15,1.22),(2.39,10.74,3.79,.91),(.06,10.3,3.78,.51)],wine,s,11,.52,wide=True)
 lock("mantle",[(.02,10.14,3.82,.33),(1.26,12.36,5.59,.91),(2.04,14.63,6.91,1.16),(1.87,17.58,7.72,1.06),(3.1,19.51,8.21,.96),(3.24,20.71,8.39,.07)],wine,s,14,.29,wide=True)
lathe(D,[(8.95,3.26,2.24),(9.48,3.51,2.41),(10.16,4.07,2.74)],lace,32,.62,reps=4,lift=.41)
jewel(D,0,10.04,-2.81,.26)
for s in [1,-1]:
 cord(D,[(.17,10,-2.83),(.57,9.84,-2.86),(.84,10,-2.88),(.51,10.24,-2.92),(.25,10.1,-2.86)],gold,.033,9,s)
 gem(D,(.53*s,10.03,-2.94),(.072,.066,.047),pearl,6,3)
gem(D,(0,10.18,3.87),(.96,.91,.62),lace)
# Hinged fan, angle across the folds in x, radial distance in -y
K='fan'
for i in range(16):
 t=np.linspace(-1+i/8,-1+(i+1)/8,5)
 ridge=np.array([-.075,.0,.079,.0,-.075])
 def strip(r0,r1,m,z=0,sc=0):
  grid(K,[np.stack([t,-r+sc*abs(np.linspace(-1,1,5))**2,ridge+z],axis=1) for r in [r0,r1]],m,sgn=-1)
 strip(1.97,5.04,hem)
 # champagne leaf embroidery
 for sign in [-1,1]:
  grid(K,[[[t[2]+sign*o-width,-r,-.111],[t[2]+sign*o+width,-r,-.111]] for r,o,width in [(3.02,0,.002),(3.38,.023,.009),(3.66,.029,.002)]],gold,sgn=-1)
 grid(K,[[[t[2]-h,-r,-.11],[t[2]+h,-r,-.11]] for r,h in [(3.45,.001),(3.86,.012),(4.29,.001)]],diadem,sgn=-1)
 strip(4.95,5.25,puff,-.012,.155)
 strip(4.77,4.83,gold,-.033)
 strip(2.12,2.18,gold,-.032)
for i in range(17):
 t=-1+i/8; w=.008 if i not in [0,16] else .016
 grid(K,[[[t-w,-r,-.102],[t+w,-r,-.102]] for r in [.04,2,5.14]],gold,sgn=-1)
 # cutwork sticks
 grid(K,[[[t-h,-r,-.092],[t+h,-r,-.092]] for h,r in [(.052,.06),(.04,1.01),(.016,1.49),(.029,1.95)]],diadem,sgn=-1)
for edge in [-1,1]:
 for width,z,mat in [(.024,-.13,gold),(.014,-.149,jet)]:
  grid(K,[[[edge-width,-r,z],[edge+width,-r,z]] for r in [1.12,3.36,5.17]],mat,sgn=-1)
jewel("pin",0,0,-.15,.205,pearl)
lock("pin",[(0,.01,0,.13),(0,.55,.32,.14),(0,1.28,.88,.12),(0,1.72,1.26,.09)],gold,n=6,th=.9)
W='stole'
# A single alpha fabric, with the embroidery and cutwork in the weave.
wrapWeights=[]
def lacePanel(rows,weights,repeat,flip=1):
 rows=np.array(rows)
 seg=rows.shape[1]-1
 for j in range(repeat):
  a,b=seg*j//repeat,seg*(j+1)//repeat
  grid(W,rows[:,a:b+1],0,sgn=flip)
  vertices,_=P[W][-1]
  vertices[:,3:5]=(vertices[:,3:5]*4-.005)/.99
  wrapWeights.extend(np.array(weights)[:,a:b+1].reshape(-1,3))
def sleeve(s,v,a):
 r=1.66-.047*v+.033*cos(5*pi*v)
 return np.array([(5.95+r*cos(a))*s,3.81+1.18*v+.067*cos(3*a)-.09*sin(a),-r*sin(a)])
rows=[];weights=[]
for v in np.linspace(0,1,11):
 row=[];w=[]
 for t in np.linspace(-1,1,57):
  f=abs(t);s=1 if t>=0 else -1
  # high clearance under the waves at the nape, no cape over the bodice
  d=max(0,cos(pi*t/2))**1.1
  x=sleeve(1,v,0)[0]*sin(pi*t/2)
  y=sleeve(s,v,0)[1]+(6.56+2.15*v)*d**1.36+1.32*sin(pi*f)**2
  z=(7.72+1.35*v+.125*sin(4*pi*v+1.1*t)+.055*cos(7*pi*v))*d**.44
  follow=np.clip((f-.53)/.47,0,1)
  follow=follow*follow*(3-2*follow)
  row.append([x,y,z]);w.append([follow,0,d])
 rows.append(row);weights.append(w)
lacePanel(rows,weights,5,-1)
for side in [-1,1]:
 rows=[];weights=[]
 for v in np.linspace(0,1,11):
  row=[];w=[]
  for a in np.linspace(0,2.78,21):
   row.append(sleeve(side,v,a));w.append([1,0,0])
  rows.append(row);weights.append(w)
 lacePanel(rows,weights,2,-side)
 # Each loose end is stitched to the outer arc and falls independently.
 rows=[];weights=[]
 for v in np.linspace(0,1,13):
  row=[];w=[]
  for t in np.linspace(0,1,25):
   a=1.03-1.03*v;u=2*v-1
   pt=sleeve(side,.81,a);f=t**.83
   target=np.array([side*(7.95+1.04*t+.24*sin(4.23*t)+u*(.38+1.41*t)+.2*sin(4*pi*v+2*t)),pt[1]+12.26*t+1.13*u*t-.45*t*u*u, -1.37+3.62*t+1.57*t*t+u*(1.03+1.22*t)+.62*sin(4*t)+.31*cos(3*pi*v+.64*t)])
   pos=pt+(target-pt)*min(1,5.45*f);pos[1]=target[1]
   row.append(pos);w.append([(1-t)**2,t,0])
  rows.append(row);weights.append(w)
 lacePanel(rows,weights,2,side)
# One shoe-and-stocking mesh, repeated on the two strides
L='leg'
lathe(L,[(11.83,1.25,1.31),(15.4,1.27,1.33),(17.6,1.08,1.12),(19.51,1.14,1.18),(21.65,.889,.94),(22.88,.86,.88)],satin,14,.71)
lathe(L,[(21.78,.92,.98),(21.95,.943,1.01)],wine,14,.75)
lathe(L,[(21.95,.935,1.013),(22.015,.93,1.007)],gold,14,.75)
lathe(L,[(22.37,.91,.93,.03),(22.59,1.03,1.32,-.29),(22.85,1.17,1.74,-.67),(23.16,1.26,1.96,-.87),(23.56,1.22,1.94,-.89),(23.72,1.15,1.9,-.87)],wine,18,.77)
lathe(L,[(23.52,1.24,1.97,-.88),(23.59,1.235,1.971,-.88)],gold,18,.77)
lathe(L,[(23.59,1.244,1.97,-.88),(23.8,1.18,1.895,-.88),(23.87,1.06,1.82,-.88),(23.88,.012,.01,-.88)],lace,18,.77)
lathe(L,[(23.82,.84,.69,.31),(24,.8,.64,.31),(24,.01,.01,.31)],wine,10,.6)
for s in [-1,1]:
 cord(L,[(0,22.91,-2.44),(.49,22.89,-2.21),(.62,22.96,-2.19),(.27,23.09,-2.6),(0,23.05,-2.7)],gold,.045,6,s)
gem(L,(0,22.98,-2.565),(.16,.136,.15),pearl,7,3)

def save():
 with open('out/assets/rudbeckia/vespers.bin','wb') as stream,open('model.bin','wb') as check:
  for key in ['portrait',H,B,'left','right',D,F,T,"mantle","fan","pin",W,L]:
   vertices=[];quads=[];n=0
   for v,q in P[key]:
    vertices.append(v);quads.append(q+n);n+=len(v)
   v=np.vstack(vertices);q=np.vstack(quads)
   if key in ('left','right'):
    side=1 if key=='left' else -1
    v=v.copy()
    # Reduce both puff radii. Preserve the V2 cuffs and unchanged forearm below the seam.
    y=v[:,1]
    k=np.interp(y,[-1,1.4,2.6,3.25,4.18,4.82,5.36,5.55,6.0],[.86,.81,.795,.775,.724,.768,.874,.95,1])
    center=5.95*side
    v[:,0]=center+(v[:,0]-center)*k
    v[:,2]*=k
    u=np.clip((2.81-v[:,1])/3.21,0,1)**1.6
    v[:,0]-=side*.79*u
    v[:,1]+=.14*(side*v[:,0]-5.36)*u
    v[:,5]-=side*.14*v[:,6]*u
    v[:,5:]=unit(v[:,5:])
   if key==W:
    assert len(wrapWeights)==len(v)
    v[:,3:5]=np.clip(v[:,3:5],0,1)
   print(key,len(v),len(q))
   assert np.all(np.isfinite(v)) and q.max()<len(v) and np.all((v[:,3:5]>=0)&(v[:,3:5]<=1))
   assert np.min(np.linalg.norm(v[:,5:],axis=1))>.99,key
   if key not in ("fan","pin"):check.write(struct.pack('>iii',n,len(q),1)+v.astype('>f4').tobytes()+q.astype('>i4').tobytes())
   v[:,:3]/=16
   stream.write(struct.pack('>ii',n,len(q))+v.astype('>f4').tobytes()+q.astype('>u2').tobytes())
   if key==W:stream.write(np.array(wrapWeights,dtype='>f4').tobytes())
save()