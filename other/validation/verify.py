"""Offline integrity check of an untouched kit. Uses only Python standard library."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,sys
base=Path(__file__).resolve().parents[2]
def checksum(f):return hashlib.sha256(f.read_bytes()).hexdigest()
if __name__=='__main__':
    jar=base/'latest-jar/Finest-Fashion.jar'
    snap=base/'source/extracted'
    errors=[]
    if '--kit' in sys.argv:
        for line in Path(__file__).with_name('SHA256SUMS').read_text(encoding='utf8').splitlines():
            sha,name=line.split('  ',1)
            f=base/name
            if not f.is_file() or checksum(f)!=sha:errors.append(name)
    with ZipFile(jar) as z:
        if z.testzip():raise ValueError('Corrupt JAR')
        old={p.relative_to(snap).as_posix() for p in snap.rglob('*') if p.is_file()}
        new=set(z.namelist())
        for k in sorted(old|new):
            if k not in new or k not in old or (snap/k).read_bytes()!=z.read(k):errors.append(k)
    if errors:raise SystemExit('Changed or missing relative to export day:\n'+'\n'.join(errors))
    print('JAR matches expanded export snapshot.',checksum(jar))
