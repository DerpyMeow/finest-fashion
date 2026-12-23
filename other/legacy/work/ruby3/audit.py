import zipfile,struct,io,json
def assets(version,n):
 with zipfile.ZipFile('../../Rudbeckia-%d.0.0-Forge-1.20.1.jar'%version) as z:
  a=io.BytesIO(z.read('assets/rudbeckia/vespers.bin'));parts=[]
  for i in range(n):
   nv,nq=struct.unpack('>ii',a.read(8));q=a.read(nv*32+nq*8);assert len(q)==nv*32+nq*8
   assert max(struct.unpack('>%dH'%(nq*4),q[nv*32:]))<nv
   parts.append(q)
  assert not a.read()
  return parts,z.read('assets/rudbeckia/textures/vespers.png'),json.loads(z.read('assets/rudbeckia/lang/en_us.json'))
a,t,k=assets(2,11);b,u,l=assets(3,12)
assert u==t and k.items()<=l.items() and 'key.rudbeckia.stole' in l
assert [i for i in range(11) if a[i]!=b[i]]==[3,4,5]
print('Unchanged V2 texture, face, head, bodice, hair, outer skirt, fan & pin. Indices valid.')
