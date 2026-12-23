from pathlib import Path
import zipfile,hashlib
src=Path('../../ronova-1.14.0-ap-Celestial-2.0.jar')
dst=Path('../../ronova-1.14.0-ap-Celestial-2.1.jar')
patch={f.relative_to('build').as_posix():f.read_bytes() for f in Path('build').rglob('*') if f.is_file()}
assert len(patch)==12 and all(k.startswith('dev/mian/ronova/client/look/') or k=='dev/mian/ronova/port/VertexConsumer$Builder.class' for k in patch),list(patch)
with zipfile.ZipFile(src) as z:
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
  for name in z.namelist():w.writestr(name,patch.get(name,z.read(name)))
  for name,data in patch.items():
   if name not in z.namelist():w.writestr(name,data)
 with zipfile.ZipFile(dst) as v:
  assert not v.testzip() and len(v.namelist())==len(set(v.namelist()))
  assert all(v.read(name)==data for name,data in patch.items())
  changed=[k for k in z.namelist() if v.read(k)!=z.read(k)]
  assert set(changed)<=set(patch) and len(changed)==8
  print(len(z.namelist())-len(changed),'unchanged;',len(changed),'modified;',len(v.namelist())-len(z.namelist()),'new')
print(dst,dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest())
