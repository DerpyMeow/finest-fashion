import zipfile,json,pathlib,hashlib
from pathlib import Path
src=Path('../../ronova-1.14.0-ap-Celestial-Face.jar')
dst=Path('../../ronova-1.14.0-ap-Celestial-2.0.jar')
patch={f.relative_to(root).as_posix():f.read_bytes() for root in [Path('build'),Path('effects')] for f in root.rglob('*') if f.is_file()}
assert len(patch)==14 and all(k.startswith(('dev/mian/ronova/client/','assets/ronova/')) for k in patch)
with zipfile.ZipFile(src) as z:
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
  for info in z.infolist():
   name=info.filename
   w.writestr(name,patch.get(name,z.read(name)))
  for name,data in patch.items():
   if name not in z.namelist():w.writestr(name,data)
 with zipfile.ZipFile(dst) as v:
  assert not v.testzip() and len(v.namelist())==len(set(v.namelist()))
  assert all(v.read(name)==data for name,data in patch.items())
  changed=[k for k in z.namelist() if v.read(k)!=z.read(k)]
  assert set(changed)<=set(patch)
  sounds='assets/ronova/sounds.json'
  a=json.loads(v.read(sounds));assert a.pop('celestial_unfold') and a==json.loads(z.read(sounds))
  print(len(z.namelist())-len(changed),'unchanged;',len(changed),'modified;',len(v.namelist())-len(z.namelist()),'new')
print(dst,dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest())
