from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
root=Path('Kit');name='Rudbeckia-Wardrobe-Framework-1.0'
files=sorted(p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'build' not in p.parts and p.suffix not in ('.class','.pyc') and p.name!='SHA256SUMS')
(root/'SHA256SUMS').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(root).as_posix()+'\n' for f in files))
with ZipFile(name+'.zip','w',ZIP_DEFLATED,compresslevel=6) as out:
 for f in files+[root/'SHA256SUMS']:out.write(f,name+'/'+f.relative_to(root).as_posix())
with ZipFile(name+'.zip') as z:
 assert z.testzip()==None
 z.extractall('verification')
 print(len(z.namelist()),'files')
