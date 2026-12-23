# Hand fan. Angular position is stored in x, radius in -y.
K=16
for i in range(16):
 a=np.linspace(-1+i/8,-1+(i+1)/8,7)
 ridge=np.array([-.073,-.031,.033,.075,.033,-.031,-.073])
 def strip(r0,r1,m,z=0,sc=0,whole=False):
  rows=[]
  for r in np.linspace(r0,r1,4 if whole else 2):
   rows.append(np.stack([a,-r+sc*np.linspace(-1,1,7)**2,ridge+z],axis=1))
  grid(K,rows,m,x=(a+1)*.5 if whole else None,sgn=-1)
 strip(1.86,5.01,6,whole=True)
 strip(4.88,5.31,dark,-.023,.147)
 strip(5.18,5.24,gold,-.046,.147)
 strip(4.80,4.85,gold,-.018)
 strip(1.84,2.18,dark,-.02)
 strip(2.15,2.21,gold,-.031)
 # gilded inlay at scalloped black silk edge
 for rr,ww,mat in [(5.04,.011,gold),(5.045,.005,pearl)]:
  grid(K,[[[a[3]-w,-r,-.09],[a[3]+w,-r,-.09]] for w,r in [(.001,rr-.11),(ww,rr),(.001,rr+.11)]],mat,sgn=-1)
for i in range(17):
 t=-1+i/8
 for w,z,mat in [(.010,-.091,dark),(.005,-.101,gold)]:
  grid(K,[[[t-w,-r,z],[t+w,-r,z]] for r in [.03,1.89,5.14]],mat,sgn=-1)
 for s in (-1,1):
  grid(K,[[[t+s*h-w,-r,-.095],[t+s*h+w,-r,-.095]] for h,w,r in [(0,.024,.14),(.021,.009,1.04),(.014,.006,1.50),(.032,.006,1.91)]],gold,sgn=-1)
for s in (-1,1):
 for w,z,mat in [(.023,-.131,gold),(.016,-.143,deep)]:
  grid(K,[[[s-w,-r,z],[s+w,-r,z]] for r in [.42,3.54,5.20]],mat,sgn=-1)
jewel(17,0,0,-.16,.246,ruby)
lock(17,[(0,.01,0,.13),(0,.55,.32,.14),(0,1.28,.88,.12),(0,1.72,1.26,.09)],gold,n=6,th=.9)
# Thick gathered velvet. Custom weights for elbow, ends and back.
weights=[]
def velvet(rows,weight,side,wrap=False):
 grid(18,rows,0,sgn=side,wrap=wrap)
 weights.extend(np.asarray(weight).reshape(-1,3))
def elbow(s,v,a):
 # front of wrap is open on the inner arm
 b=sin(pi*v)
 r=1.74+.105*v**4+.91*b**.68+.135*sin(4*pi*v+.57*cos(a*3))*b+.10*b*cos(3*a+v)
 return np.array([s*(5.95+r*cos(a)),3.56+2.93*v+.19*cos(2*a+.41)-.20*sin(a),-r*sin(a)])
# soft cowl descends below the long curls and sweeps behind the waist
rows=[];w=[]
for v in np.linspace(0,1,19):
 row=[];wt=[]
 for t in np.linspace(-1,1,65):
  f=abs(t);s=1 if t>=0 else -1
  d=max(0,cos(pi*t/2))
  p=elbow(s,v,0)
  x=p[0]*sin(pi*f/2)*(1+.061*sin(pi*f)**2)
  y=p[1]+(5.54+1.15*v)*d**1.90+.18*sin(3*pi*f)**2*d
  z=(8.86+1.86*v+.24*sin(4*pi*v+.7*t)+.1*sin(7*pi*v))*d**.395
  row.append([x,y,z]);wt.append([smooth((f-.46)/.54),0,d])
 rows.append(row);w.append(wt)
velvet(rows,w,-1)
for s in (-1,1):
 rows=[];w=[]
 for v in np.linspace(0,1,19):
  row=[];wt=[]
  for a in np.linspace(0,2.23-.75*smooth((v-.43)/.57),25):
   row.append(elbow(s,v,a));wt.append([1,0,0])
  rows.append(row);w.append(wt)
 velvet(rows,w,-s)
 # rolled upper and lower edges
 for v in [0,1]:
  ring=np.asarray(rows[0 if v==0 else -1])
  center=np.array([5.95*s,0,0]);rr=[]
  for k in np.linspace(0,1,4):
   line=ring.copy();line[:,[0,2]]=(ring-center)[:,[0,2]]*(1-.08*k)+center[[0,2]]
   line[:,1]+=(2*v-1)*(.089*sin(pi*k)-.18*k)
   rr.append(line)
  velvet(rr,np.tile([1,0,0],(4,25,1)),s if v==0 else -s)
 # gathered, rounded free ends with soft flutes and tucked hem
 rows=[];w=[]
 for t in np.linspace(0,1,29):
  row=[];wt=[]
  for a in np.linspace(0,2*pi,33):
   u=cos(a);f=sin(a)
   width=(1.53+.76*sin(pi*t)+.09*cos(3*pi*t))*(.93+.07*min(1,(1-t)*11)**.54)
   ripple=1+.086*cos(5*a+1.55*t)+.072*sin(8*a-1.9*t)
   cx=7.85+.42*smooth(t*2.3)+.25*t+.48*sin(t*4.3)
   x=s*(cx+width*ripple*u*(1-.23*max(0,-u))+.12*cos(2*a+.34))
   y=4.31+8.44*t+.44*sin(a+.56)*t-.89*u*t+.26*u-.23*cos(a*2)*(1-t)+.38*sin(3*a)*t
   z=-1.23+.61*t+.46*t*t+width*(.71-.38*t)*ripple*f+1.58*u+.36*cos(4*a+1.55*t)+.27*sin(6*a-t)
   # Fold the inner return tightly around the glove, leaving the hand free.
   if x*s<7.52:
    z=min(z,-1.47-1.18*(7.52-abs(x)))
   row.append([x,y,z]);wt.append([1-smooth(t*1.39),t**1.35,0])
  rows.append(row);w.append(wt)
 for n in (0,-1):
  end=np.array(rows[n]);c=end.mean(0)
  end=c+(.21 if n==0 else .87)*(end-c);end[:,1]+=(-.32 if n==0 else -.13)
  if n==0: rows.insert(0,end);w.insert(0,w[0])
  else:
   rows.append(end);w.append(w[-1])
   closing=end.copy();closing[:,2]=-1.23+.61+.46+1.58*(s*closing[:,0]-8.0)/1.4
   closing[:,1]-=.25;rows.append(closing);w.append(w[-1])
 velvet(rows,w,s,True)
# Keep the previous optional braided hair on Outfit I unchanged.
with open('../vv11/out/assets/rudbeckia/crimson.bin','rb') as previous:
 for part in [2,3,4,5,8,12,1,6,7,9,10,13,14,15]:
  n,q=struct.unpack('>ii',previous.read(8));vv=np.fromfile(previous,'>f4',count=n*8).reshape(-1,8).astype(float);ii=np.fromfile(previous,'>u2',count=q*4).reshape(-1,4)
  if part in [1,6,7,15]:
   vv[:,:3]*=16;P[{1:19,6:20,7:21,15:22}[part]]=[(vv,ii)]
