# hand-set medallions made of openwork rosettes and faceted garnets
def cameo(k,x,y,z,r,phase=0,big=False):
 a=np.linspace(0,2*pi,25 if big else 17)
 edge=1+.126*np.cos(8*a+phase)
 def wreath(radii,depth,m,fluted=False):
  rows=[]
  for radius,d in zip(radii,depth):
   radius=radius*r*(edge if fluted else 1)
   rows.append(np.stack([x+radius*np.cos(a),y+radius*np.sin(a),np.full_like(a,z-d*r)],1))
  grid(k,rows,m,sgn=-1,wrap=True)
 wreath([.72,.91,1.02],[.04,.16,.02],gold,True)
 wreath([.36,.56],[.30,.19],gold)
 for j in range(8):
  b=j*pi/4-phase/8
  u,v=cos(b),sin(b)
  pts=[(x+r*(u*d-v*e),y+r*(v*d+u*e),z-r*f,w*r) for d,e,f,w in [(.40,0,.23,.02),(.62,.055,.26,.111),(.95,0,.15,.027)]]
  row=np.array([p[:3] for p in pts])
  delta=np.array([-v,u,0])*r
  grid(k,[[pp-w*delta,pp+w*delta] for pp,w in zip(row,[.03,.115,.028])],gold,sgn=-1)
  if big:
   gem(k,(x+.91*u*r,y+.91*v*r,z-.167*r),(.088*r,.088*r,.074*r),pearl,4,2)
 gem(k,(x,y,z-.255*r),(.405*r,.43*r,.22*r),ruby,7,3)
 gem(k,(x-.115*r,y-.16*r,z-.43*r),(.094*r,.065*r,.041*r),pearl,4,2)
# Collar follows the base of the neck, with scalloped cutout lace and pendant below.
lathe(B,[(.02,2.38,1.824),(.13,3.26,1.95),(.245,4.19,1.946)],dark,36,.56)
# Small overlapping lace arches with a fine quatrefoil around the jewel.
for j in range(-8,9):
 x=j*.349;z=-1.998+.09*(x/2.9)**4
 cord(B,[(x-.195,.188,z),(x-.13,.327,z-.02),(x,.433,z-.035),(x+.13,.327,z-.02),(x+.195,.188,z)],dark,.031,7)
 if j%2==0:
  for sign in [-1,1]:
   lock(B,[(x,.211,z-.024,.008),(x+.062*sign,.292,z-.033,.035),(x,.392,z-.03,.005)],dark,n=4,th=.65)
  gem(B,(x,.453,z-.028),(.032,.045,.033),gold,5,2)
for s in [-1,1]:
 cord(B,[(s*2.80,.21,-1.94),(s*2.22,.75,-2.06),(s*1.11,1.21,-2.17),(0,1.43,-2.21)],gold,.022,12)
jewel(B,0,.61,-2.13,.188,ruby)
gem(B,(0,1.43,-2.30),(.086,.106,.06),pearl,6,3)
# Diagonal from the left shoulder to the pointed waist.
rail=np.array([[2.94,1.87,-2.61],[2.75,2.76,-2.57],[2.65,3.67,-2.49],[2.45,4.60,-2.4],[2.20,5.53,-2.26],[1.85,6.43,-2.12],[1.41,7.28,-2.08],[.82,8.08,-2.2],[0,8.98,-2.48]])
for offset in [-.11,.11]:
 cord(B,[(x+offset,y,z-.028) for x,y,z in rail],gold,.041,28)
for j,(x,y,z) in enumerate(rail[:-1]):
 if j==0:
  for n in range(7):
   a=math.tau*n/7+.3
   lock(B,[(x+cos(a)*r,y+sin(a)*r,z-d,w) for r,d,w in [(.06,.25,.025),(.39,.16,.154),(.58,.22,.126),(.71,.20,.016)]],gold,n=6,th=.47,wide=True)
   gem(B,(x+.485*cos(a),y+.485*sin(a),z-.27),(.092,.09,.044),pearl,6,3)
  jewel(B,x,y,z-.32,.255,ruby)
 else:cam=.40 if j%2==0 else .316;cameo(B,x,y,z-.064,cam,.3*j)
for s in [-1,1]:
 cord(B,[(0,9.06,-2.39),(s*1.32,8.98,-2.26),(s*2.5,8.91,-1.91),(s*3.05,8.86,-1.29)],gold,.042,12)
 for j,(x,y,z) in enumerate([(.84,9.05,-2.44),(1.53,8.98,-2.32),(2.17,8.92,-2.16),(2.77,8.87,-1.86)]):
  cameo(B,s*x,y,z,.283,j*.47)
cameo(B,0,9.12,-2.54,.675,0,True)
jewel(B,0,10.01,-2.71,.175,ruby)
