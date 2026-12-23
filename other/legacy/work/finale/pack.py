from pathlib import Path
import zipfile,json
src=Path('src.jar')
dst=Path('../../ronova-1.14.0-ap-Celestial-3.0-Final.jar')
patch={p.relative_to('build').as_posix():p.read_bytes() for p in Path('build').rglob('*.class')}
assert len(patch)==5 and all(n.startswith('dev/mian/ronova/') for n in patch)
with zipfile.ZipFile(src) as z:
 key="assets/ronova/lang/en_us.json";data=json.loads(z.read(key));data["key.ronova.final_silence"]="The Final Silence / Release";data["key.ronova.reversal"]="Reversal of Fate (Uses One Soul)";patch[key]=json.dumps(data,ensure_ascii=False,indent=2).encode()
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
  for key in z.namelist(): w.writestr(key,patch.get(key,z.read(key)))
  for key,v in patch.items():
   if key not in z.namelist():w.writestr(key,v)
 with zipfile.ZipFile(dst) as v:
  assert not v.testzip() and len(v.namelist())==len(set(v.namelist()))
  assert all(v.read(k)==value for k,value in patch.items())
  changed=[k for k in z.namelist() if v.read(k)!=z.read(k)]
  assert 4<=len(changed)<=7 and set(changed)<=set(patch)
  print('Changed',changed, 'Added',set(v.namelist())-set(z.namelist()))
print(dst,dst.stat().st_size)
