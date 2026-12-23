from pathlib import Path
s=Path('../ruby4/train.py').read_text()
s=s[:s.index('  coords=np.stack')] + '''  # Tailor UVs to the actual arc of each hem. Keep the border narrow even on shorter gathers.
  if n>2:
   across=np.linalg.norm(np.diff(xyz[-1],axis=0),axis=1)
   U[:]=np.r_[0,np.cumsum(across)]/across.sum()
   length=np.linalg.norm(np.diff(xyz,axis=0),axis=2)
   drop=np.vstack((np.zeros(w),np.cumsum(length[::-1],axis=0)))[::-1]
   V=1-drop/max(8.3,drop.max())
''' +s[s.index('  coords=np.stack'):]
s=s[:s.index('rear=curve')] + '''# Continuous skirts in one piece across the spine. Arc coordinate t is independent of the hem ripple.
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
  low=22.25-6.87*b**2.21+.44*sin(6.7*u+.32)+.21*sin(11*u+1.83)
 elif k==2:
  low=20.06-6.89*b**2.06+.92*sin(6.4*u+2.31)+.32*sin(11*u)
 else:
  low=17.58-5.84*b**1.87+.81*sin(7.8*u-.59)+.30*sin(14.3*u+1.1)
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
 z+=r*v**2.65*[.23,1.04,1.62,1.81][k]
 if k==0:z+=.20*v**4*sin(10*a)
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
''' +s[s.index('out=io.BytesIO()'):]
Path('train.py').write_text(s)
