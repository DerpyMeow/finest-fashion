from pathlib import Path
import zipfile,json
src=Path('src.jar')
dst=Path('../../ronova-1.14.0-ap-Celestial-3.0-Part-2.jar')
patch={p.relative_to('build').as_posix():p.read_bytes() for p in Path('build').rglob('*.class')}
assert len(patch)==6 and all(n.startswith('dev/mian/ronova/') for n in patch)
with zipfile.ZipFile(src) as z:
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
  for key in z.namelist(): w.writestr(key,patch.get(key,z.read(key)))
  for key,v in patch.items():
   if key not in z.namelist():w.writestr(key,v)
 with zipfile.ZipFile(dst) as v:
  assert not v.testzip() and len(v.namelist())==len(set(v.namelist()))
  assert all(v.read(k)==value for k,value in patch.items())
  changed=[k for k in z.namelist() if v.read(k)!=z.read(k)]
  assert len(changed)==5 and set(changed)<=set(patch)
  print('Changed',changed, 'Added',set(v.namelist())-set(z.namelist()))
print(dst,dst.stat().st_size)
