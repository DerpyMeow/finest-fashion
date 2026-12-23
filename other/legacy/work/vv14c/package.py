from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,struct,json,tomllib
jar=Path('../../Rudbeckia-VV1.4-Part3-Forge-1.20.1.jar')
files=sorted(f for f in Path('out').rglob('*') if f.is_file())
assert len(files)==17,files
with ZipFile(jar,'w',ZIP_DEFLATED,compresslevel=7) as z:
 for p in files:z.write(p,p.relative_to('out'))
with ZipFile(jar) as z:
 assert not z.testzip()
 for f in z.namelist():
  b=z.read(f)
  if f.endswith('class'):
   assert f.startswith('dev/rubydress/') and b[:8]==bytes.fromhex('cafebabe0000003d')
   assert b'ronova' not in b and b'net/minecraft/server/' not in b
  if f.endswith(('.json','.mcmeta')):json.loads(b)
  if f.endswith('toml'):assert tomllib.loads(b.decode())['mods'][0]['modId']=='rudbeckia'
 print(z.namelist())
print(jar,jar.stat().st_size,hashlib.sha256(jar.read_bytes()).hexdigest())
