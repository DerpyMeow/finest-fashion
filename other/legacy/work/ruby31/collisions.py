import numpy as np
from pathlib import Path
def edges(v):
 a=np.concatenate((v[:,[0,1,2]],v[:,[2,3,0]]))
 return a[:,0],a[:,1]-a[:,0],a[:,2]-a[:,0]
def test(path):
 v=np.fromfile(path,'>f4').reshape(-1,4,3).astype(float)
 cloth=v[:-698];legs=v[-698:]
 # Visible front and side fabric only, ignore interior dark lining.
 select=np.arange(len(cloth))
 inner=(select<16*84)&((select%84)>=60)
 pick=(cloth[:,:,1].max(1)>17.35)&(cloth[:,:,2].min(1)<2.5)&(np.min(abs(cloth[:,:,0]),1)<3.8)&~inner
 inds=select[pick]
 if not len(inds):return 0,0
 cloth=cloth[pick]
 legs=legs[legs[:,:,1].max(1)>17.2]
 a,b=np.where(((cloth.min(1)[:,None,:]<=legs.max(1)[None,:,:])&(cloth.max(1)[:,None,:]>=legs.min(1)[None,:,:])).all(2))
 if not len(a):return 0,0
 def hit(x,y):
  o,e,f=edges(x)
  p,q,r=edges(y)
  total=0
  for t,d in [(p,q),(p,r),(p+q,r-q)]:
   h=np.cross(d,f);det=np.sum(e*h,axis=-1);inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1e-9)
   u=np.sum((t-o)*h,axis=-1)*inv;k=np.cross(t-o,e)
   w=np.sum(d*k,axis=1)*inv;z=np.sum(f*k,axis=1)*inv
   total+=np.sum((u>=0)&(w>=0)&(u+w<=1)&(z>0)&(z<1))
  return total
 hits=hit(cloth[a],legs[b])+hit(legs[b],cloth[a])
 return int(hits),len(a)
for group in range(3):
 results=[test(p) for p in Path('stride').glob(str(group)+'-*')]
 print(group,len(results),'frames, max crossings & candidate pairs',np.max(results,0),'frames with crossings',sum(n>0 for n,m in results))
