import zipfile,struct,io,json
from PIL import Image
import numpy as np
def assets(version,n):
 with zipfile.ZipFile('../../Rudbeckia-%s-Forge-1.20.1.jar'%version) as z:
  a=io.BytesIO(z.read('assets/rudbeckia/vespers.bin'));parts=[]
  for i in range(n):
   nv,nq=struct.unpack('>ii',a.read(8));q=a.read(nv*32+nq*8);assert len(q)==nv*32+nq*8
   assert max(struct.unpack('>%dH'%(nq*4),q[nv*32:]))<nv
   if n==13 and i==11:assert len(a.read(nv*12))==nv*12
   parts.append(q)
  assert not a.read()
  if n==13:
   lace=Image.open(io.BytesIO(z.read('assets/rudbeckia/textures/aubergine.png')))
   assert lace.mode=='RGBA' and lace.getextrema()[3]==(0,255)
  return parts,z.read('assets/rudbeckia/textures/vespers.png'),json.loads(z.read('assets/rudbeckia/lang/en_us.json'))
a,t,k=assets('3.0.0',12);b,u,l=assets('3.1.0',13)
assert u==t and k==l
assert [i for i in range(12) if a[i]!=b[i]]==[1,3,4,5,11]
for i in [3,4]:
 old,new=[np.frombuffer(data[i][:2647*32],dtype='>f4').reshape(-1,8) for data in (a,b)]
 assert np.array_equal(old[old[:,1]>=6/16],new[new[:,1]>=6/16])
print('V3 atlas, controls, portrait, bodice, cuffs, long hair, overskirt and fan identical. Mesh and lace verified.')
