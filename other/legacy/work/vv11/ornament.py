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
lathe(B,[(-.14,2.2,1.91),(.1,2.75,1.98),(.36,3.39,2.045),(.48,3.64,2.08)],dark,36,.54)
for j in range(13):
 x=(j-6)*.455
 z=-2.1+.2*(x/2.9)**4
 cord(B,[(x-.245,.40,z),(x,.73,z-.036),(x+.245,.40,z)],dark,.052,5)
 gem(B,(x,.694,z-.06),(.044,.064,.04),gold,5,2)
for s in [-1,1]:
 cord(B,[(s*3,.32,-1.82),(s*2.22,.89,-2.08),(s*1.11,1.32,-2.18),(0,1.49,-2.25)],gold,.029,12)
jewel(B,0,.86,-2.22,.25,ruby)
gem(B,(0,1.48,-2.32),(.099,.122,.063),pearl,6,3)
# Diagonal from the left shoulder to the pointed waist.
rail=np.array([[2.94,1.87,-2.61],[2.75,2.76,-2.57],[2.65,3.67,-2.49],[2.45,4.60,-2.4],[2.20,5.53,-2.26],[1.85,6.43,-2.12],[1.41,7.28,-2.08],[.82,8.08,-2.2],[0,8.98,-2.48]])
for offset in [-.11,.11]:
 cord(B,[(x+offset,y,z-.028) for x,y,z in rail],gold,.041,28)
for j,(x,y,z) in enumerate(rail[:-1]):
 cameo(B,x,y,z-.064,.63 if j==0 else .409 if j%2==0 else .324,.3*j,j==0)
for s in [-1,1]:
 cord(B,[(0,9.06,-2.39),(s*1.32,8.98,-2.26),(s*2.5,8.91,-1.91),(s*3.05,8.86,-1.29)],gold,.042,12)
 for j,(x,y,z) in enumerate([(.84,9.05,-2.44),(1.53,8.98,-2.32),(2.17,8.92,-2.16),(2.77,8.87,-1.86)]):
  cameo(B,s*x,y,z,.283,j*.47)
cameo(B,0,9.12,-2.54,.675,0,True)
jewel(B,0,10.01,-2.71,.175,ruby)
