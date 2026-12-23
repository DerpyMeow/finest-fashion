exec(open('inspect_mesh.py').read().split("for f in ['redstill'")[0])
from scipy.spatial import cKDTree
for f in ['redrun','classicrun','reditem','barerun']:
 a,b,c=readout(f);g=a[counts[2]:-counts[15]].reshape(-1,3)
 tree=cKDTree(g)
 for sign in [-1,1]:
  hand=c[:-698].reshape(-1,3);hand=hand[(hand[:,0]*sign>0)&(hand[:,1]>8)]
  d,i=tree.query(hand);j=d.argmin()
  print(f,sign,'distance',d[j].round(3),'closest hand',hand[j].round(3),'gown',g[i[j]].round(3))
