# Crown, temples and curls. The portrait (0) stays attached to both hairsets.
H=1; F=6; M=7
src=Path('../ruby31/gown.py').read_text()
exec(src[src.index('levels='):src.index('# arched gold')])
# A swept widow's peak, with staggered lights across the combed sections.
for s in [-1,1]:
 for i in range(3):
  h=i*.59+.085*s
  lock(H,[(-.11*s,-7.27-h*.53,-4.015+h*.61,.24),(.66-.12*s,-7.40-h*.52,-4.16+h*.27,.66),(1.65,-7.28-h*.73,-4.19+h*.23,.84),(2.89,-6.61-h*.79+.105*s,-4.06+h*.25,.83),(3.91,-5.98-h*.72,-3.32+h*.47,.71),(4.23,-5.66-h*.58,-1.99+h*.39,.54),(4.19,-5.92,-.29,.1)],flax if i!=1 else wheat,s,21,.33,axis=(0,-.55,-1),roll=(-9,33),wide=True)
 # combed-back crown follows the skull
 for j in range(5):
  z=-2.87+j*1.44
  lock(H,[(.01,-8.51+.065*z*z,z*.9,.40),(1.73,-8.65+.051*z*z,z+.11,1.13),(3.13,-8.26+.066*z*z,z+.38,1.25),(4.12,-7.22+.035*z*z,z+.67,1.15),(4.13,-5.71,z+1.08,.91),(4.09,-3.8,z+1.44,.58),(3.87,-2.6,z+1.49,.046)],flax if j!=2 else wheat,s,17,.27,axis=(.80,-1,0),roll=(0,8),wide=True)
 # comb crown into rear knot to bridge the part
 for j in range(3):
  x=.49+1.23*j
  lock(H,[(x*.37,-8.51,1.14,.58),(x*.68,-8.48,2.64,1.01),(x,-8.10+.11*j,3.62,1.13),(x*1.05,-7.07,4.36,1.02),(x*.76,-5.74,4.86,.80),(.18*x,-4.33,5.08,.31)],flax if j!=2 else wheat,s,12,.35,axis=(0,-.72,1),wide=True)
 # a broad curved sweep under the braid conceals individual temple roots
 lock(H,[(3.62,-6.29,-3.5,.17),(4.20,-5.69,-2.95,.70),(4.40,-5.32,-1.43,.82),(4.44,-4.82,.22,.79),(4.4,-4.24,1.91,.77),(3.85,-3.75,3.48,.5),(3.36,-3.58,4.08,.08)],flax,s,19,.29,axis=(1,0,0),wide=True)
 # lift at the temples, curling away to reveal the earrings
 for i in range(3):
  z=-3.13+1.43*i
  lock(H,[(3.08,-7.28,z*.90,.32),(4.11,-5.3,z,.99),(4.15,-3.71,z+.62,.93),(4.13,-1.64,z+1.62,.8),(4.12,.35,z+2.72,.58),(4.37,1.53,z+3.70,.031)],flax,s,12,.38,axis=(1,0,0),wide=True)
 # fine centre part
 lock(H,[(-.1*s,-7.12,-4.12,.085),(.38-.11*s,-6.81+.045*s,-4.31,.245),(1.24,-6.29+.13*s,-4.34,.41),(2.68,-5.89,-4.19,.57),(3.61,-5.36,-4.10,.41),(4.14,-4.6,-3.52,.27),(4.22,-4.02,-2.60,.01)],flax,s,21,.41,roll=(-12,28),wide=True)
 # side pieces comb back over the shoulder rather than stopping above the arm
 lock(H,[(3.72,-5.87,-3.16,.38),(4.24,-4.84,-2.87,.87),(4.44,-3.64,-2.05,1.16),(4.47,-2.53,-.36,1.10),(4.41,-1.96,1.5,1.01),(4.16,-1.04,3.50,.32)],flax,s,16,.38,(1,0,0),wide=True)
 lock(H,[(4.1,-4.06,-2.92,.11),(4.65,-3.24,-2.05,.19),(4.77,-2.39,-.74,.24),(4.55,-1.98,1.45,.16),(4.38,-1.56,2.37,.02)],flax,s,11,.62,(1,0,0))
 # Swept braid over the temples, joined into a half-up knot at the back.
 path=np.array([[2.82,-7.15,-3.93],[4.16,-6.5,-3.01],[4.53,-6.04,-.25],[4.47,-5.55,2.19],[3.74,-5.12,3.94],[2.08,-4.53,4.62],[0,-4.22,4.94]])
 ts=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];ts/=ts[-1]
 spline=CubicSpline(ts,path,bc_type='natural')
 for j in range(3):
  t=np.linspace(0,1,75);p=spline(t)
  tan=unit(spline(t,1));rgt=unit(np.cross((0,1,0),tan));up=np.cross(tan,rgt)
  ph=t*math.tau*5.0+j*math.tau/3
  amp=(.255+.091*np.sin(pi*t))*np.minimum(1,.16+14*t)
  p+=(amp*np.sin(ph))[:,None]*up+(.175*np.cos(2*ph))[:,None]*rgt
  lock(H,[(*a,.218+.035*sin(pi*b)) for a,b in zip(p,t)],wheat if j==2 else flax,s,72,.86,axis=(0,1,0))
 # Thin pieces behind the cheeks. Keep the front of the bodice open.
 lock(F,[(3.08,-5.82,-3.93,.18),(3.55,-4.49,-4.07,.29),(3.4,-2.89,-4.06,.235),(3.54,-1.45,-4.03,.21),(3.77,.19,-3.74,.29),(3.51,1.53,-3.31,.275),(3.3,2.63,-3.16,.21),(3.75,3.95+.31*s,-3.2,.19),(3.43,4.91+.25*s,-3.09,.117),(3.09,5.09+.25*s,-3.07,.012)],flax,s,26,.65,roll=(-10,35),wide=True)
 lock(F,[(3.42,-3.16,-4.08,.06),(3.66,-.97,-4.05,.09),(3.96,.67,-3.44,.094),(3.36,2.45,-3.28,.078),(3.43,3.41,-3.12,.012)],wheat,s,14,.72)
 # underlayer and outer ringlets. Stagger tips and curvature to prevent row-like ends.
 for j in range(4):
  x=.55+j*1.13;end=13.30-.64*j+.38*s+.54*sin(2*j+s)
  lock(M,[(x*.71,-6.6,3.72,.73),(x,-3.96,4.13,1.12),(x+.18,-1.40,4.11,1.24),(x+1.1,1.94,4.20,1.26),(x+.27,5.17,4.38,1.22),(x+.73,7.84,4.81,.97),(x+1.28,end-2.27,5.25,.78),(x+.41,end-.72,5.80,.42),(x+.78,end,6.21,.012)],wheat if j%2 else flax,s,20,.55,roll=(-7,57),wide=True)
 for j in range(4):
  x=.35+1.18*j; end=13.72-.81*j+.92*sin(2*j-s)
  phi=.95*j+.31*s
  pts=[(.59*x,-7.73,3.21,.66),(x*.73,-5.83,4.21,1.05),(x*.81,-3.65,4.75,1.03)]
  for t in np.linspace(0,1,26):
   ang=t*math.tau*(1.74+.14*j)+phi
   w=(1.13-.28*t)*min(1,(1-t)*3.27+.018)
   pts.append((x*(.83+.39*min(1,3*t))+.45+(.62+.51*t)*sin(ang),-2.35+(end+2.35)*t,5.06+.90*t+.62*cos(ang)+.67*t**4,w))
  lock(M,pts,flax if j!=2 else wheat,s,28,.47,roll=(4,85 if j%2 else -61),wide=True)
  if j in (1,3):
   lock(M,[(x+.35,y,z+.54,w*.21) for x,y,z,w in pts[3:]],flax,s,25,.75)
 # Broad spiral falling in front of the back cascade, seen in profile
 lock(M,[(3.73,-5,1.58,.3),(4.38,-2.68,2.57,.98),(4.45,-.03,3.41,1.08),(5.35,2.21,3.46,.94),(5.02,4.43,3.21,.91),(4.09,5.89,3.85,.83),(4.41,7.85,4.72,.72),(5.61,9.31,4.49,.51),(5.14,10.72,4.83,.31),(4.56,11.25,5.06,.015)],flax,s,26,.58,roll=(40,-50),wide=True)
 # Matching ruby drops, mounted clear of the jaw.
 x=s*4.15
 gem(15,(x,-2.91,-3.68),(.16,.16,.13),gold,8,3)
 gem(15,(x,-2.91,-3.79),(.105,.105,.08),pearl,6,3)
 for t in [-1,1]:
  cord(15,[(x,-2.83,-3.74),(x+.25*t,-2.23,-3.82),(x,-1.86,-3.84)],gold,.034,8)
 jewel(15,x,-1.48,-3.85,.232,jet)
 gem(15,(x,-1.07,-3.84),(.08,.117,.06),pearl,6,3)
for j in range(3):
 a=np.linspace(-pi*.25,pi*1.75,20)
 lock(H,[(.84*cos(t+j*2),-4.13+.61*sin(t+j*2),5.01+.30*cos(2*t),.29) for t in a],flax if j!=2 else wheat,n=20,th=.86)
