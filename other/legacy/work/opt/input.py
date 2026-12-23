import glob,zipfile,json,numpy as np,struct,pathlib
z=zipfile.ZipFile(glob.glob('../../*2.0.jar')[0])
for tag,prefix in [('C',''),('S','celestial/')]:
 for k in ['veil','dress','wing_mesh','armor']:
  if tag=='C' and k=='armor':continue
  data=json.loads(z.read('assets/ronova/meshes/'+prefix+'custom_'+k+'.json'))
  if k in ('veil','dress'):
   p=data[k]
   v=np.array(p['v']).reshape(-1,8)
   with open(tag+k+'.bin','wb') as f:
    f.write(struct.pack('>ii',len(v),len(data['bones'])))
    f.write((v[:,:3]*16).astype('>f4').tobytes()); f.write(v[:,5:].astype('>f4').tobytes())
    for b in data['bones']:f.write(struct.pack('>i3f',b['parent'],*b['head']))
    for w in p['w']:f.write(struct.pack('>i'+'f'*len(w),len(w),*w))
  for k,m in data.items():
   if type(m)!=dict or 'v' not in m:continue
   np.array(m['v'],dtype='>f4').tofile(tag+k+'.v')
   np.array(m['q'],dtype='>i4').tofile(tag+k+'.q')
   if tag=='S' and k in ['armL','legR','body','armL_glow']:
    q=np.array(m['q']).reshape(-1,4); print(k,'triangles',sum(len(set(r))<4 for r in q),q[200:204].tolist(),q[1200:1204].tolist())
