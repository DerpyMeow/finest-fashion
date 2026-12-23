import numpy as np, struct,glob,pathlib,collections
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def tri(a):
 r=list(dict.fromkeys(a))
 return r if len(r)==3 else None
def pair(Q):
 # Preserve the original two triangles, orientation and diagonal 0-2.
 edges={};parts=[]
 for r in Q.tolist():
  t=tri(r)
  if t is None:parts.append(r);continue
  a,b,c=t
  for x,y,w in [(a,b,c),(b,c,a),(c,a,b)]:
   if (y,x) in edges:
    i,d=edges[y,x]
    if len(parts[i])==3 and d!=w:
     parts[i]=[y,w,x,d]
     # first triangle was y,x,d, second was x,y,w
     assert set([y,w,x])==set(t)
     break
  else:
   for e in [(a,b,c),(b,c,a),(c,a,b)]:edges[e[:2]]=(len(parts),e[2])
   parts.append(t)
 return np.array([x if len(x)==4 else x+[x[-1]] for x in parts])
def verify(q):
 out=collections.Counter()
 for a,b,c,d in q.tolist():
  for f in [(a,b,c),(a,c,d)]:
   if len(set(f))==3:out[min(f,f[1:]+f[:1],f[2:]+f[:2])]+=1
 return out
def simplify(V,Q,k):
 # Identify complete rectangular strips. Keep the topology of every other island.
 graph=coo_matrix((np.ones(Q.size),(Q.flatten(),np.roll(Q,1,axis=1).flatten())),shape=(len(V),len(V)))
 n,labels=connected_components(graph,directed=False)
 idx=labels[Q[:,0]]
 buckets=[[] for _ in range(n)]
 for i,b in enumerate(idx):buckets[b].append(i)
 grids=[]; keep=np.ones(len(Q),bool)
 for rows in buckets:
  if len(rows)<6:continue
  q=Q[rows];s=q.min();w=int(np.max(q[0])-np.min(q[0])-1)
  if w<3:continue
  h=len(q)//(w-1)+1
  if (w-1)*(h-1)!=len(q) or s+w*h-1!=q.max():continue
  ids=np.arange(s,s+w*h).reshape(h,w)
  base=ids[:-1,:-1].reshape(-1,1)
  delta=q[0]-s
  if not np.array_equal(q,base+delta) or sorted(delta)!=[0,1,w,w+1]:continue
  if k=='clip' and (s<90 or 3104<=s<3194 or s>=11745):continue
  if k in ['head','head_glow']:continue
  keep[rows]=False
  grids.append((rows[0],ids,delta))
 # Mask matching front/back row boundaries identically.
 result=[{} for i in range(4)]
 for a,ids,delta in grids:
  h,w=ids.shape;pts=V[ids,:3]*16
  # Both outside edges define the taper and curvature.
  edge=pts[:,[0,-1]]
  # Adjacent surfaces with shared boundary use identical selections.
  for level,(tol,stride) in enumerate([(.047,3),(.103,5),(.22,7),(.4,10)]):
   if k=='clip':tol*=.67
   if w>=9 and k=='clip':tol*=.75
   def choose(x,limit,step):
    cuts={0,len(x)-1}; pending=[(0,len(x)-1)]
    while pending:
     l,r=pending.pop()
     if r-l<2:continue
     t=np.arange(1,r-l)[:,None,None]/(r-l)
     d=x[l+1:r]-((1-t)*x[l]+t*x[r])
     errs=(d*d).sum(axis=2).max(axis=1)
     if errs.max()<=limit*limit:
      if r-l<=step:continue
      mid=(l+r)//2
     else:mid=l+1+int(errs.argmax())
     cuts.add(mid);pending.extend([(l,mid),(mid,r)])
    return sorted(cuts)
   rows=choose(edge if w<=5 else pts,tol,stride)
   cols=list(range(w))
   if w>8:cols=choose(pts.transpose(1,0,2),tol,stride)
   sub=ids[np.ix_(rows,cols)]
   corners={0:sub[:-1,:-1],w:sub[1:,:-1],w+1:sub[1:,1:],1:sub[:-1,1:]}
   result[level][a]=np.stack([corners[t] for t in delta],axis=2).reshape(-1,4)
 ordered=[]
 for i in range(4):
  q=np.concatenate([result[i].get(j,Q[j:j+1]) for j in range(len(Q)) if keep[j] or j in result[i]])
  merged=pair(q)
  assert verify(q)==verify(merged)
  assert merged.min()>=0 and merged.max()<len(V)
  if k=='clip':
   for l,r in [(0,90),(3104,3194),(11745,11787)]:
    mask=lambda qs:qs[((qs>=l)&(qs<r)).any(axis=1)]
    assert np.array_equal(mask(Q),mask(merged))
  ordered.append(merged)
 return ordered
files=sorted(glob.glob('S*.q'))
dest=pathlib.Path('build/dev/mian/ronova/client/look');dest.mkdir(exist_ok=True,parents=True)
total=np.zeros(5,int)
with open(dest/'celestial21.bin','wb') as f:
 f.write(struct.pack('>ii',21001,len(files)))
 for path in files:
  k=path[1:-2];q=np.fromfile(path,dtype='>i4').astype(int).reshape(-1,4)
  v=np.fromfile(path[:-1]+'v',dtype='>f4').reshape(-1,8)
  variants=[q]+simplify(v,q,k)
  sizes=np.array(list(map(len,variants)))
  print(k,*sizes,'verts',len(v),len(np.unique(variants[1])))
  total+=sizes
  f.write(struct.pack('>i',len(v)))
  for qq in variants:
   f.write(struct.pack('>i',qq.size));f.write(qq.astype('>u2').tobytes())
print('total',total)
