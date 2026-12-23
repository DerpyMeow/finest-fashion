"""Restore exact historical artifacts, without executing any recovered files."""
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parent
catalog=json.loads((root/'catalog.json').read_text())
def recover(name):
    item=catalog[name]
    buf=bytearray()
    for part,start,length in item['blocks']:
        with (root/f'pack-{part:02d}.dat').open('rb') as f:
            f.seek(start)
            buf.extend(f.read(length))
    if len(buf)!=item['size'] or hashlib.sha256(buf).hexdigest()!=item['sha256']:raise ValueError(name)
    return buf
if __name__=='__main__':
    args=sys.argv[1:]
    if not args:
        for name in catalog:print(name)
    elif args==['--check']:
        for name in catalog:recover(name)
        print('Verified',len(catalog),'archives')
    else:
        for name in args:
            if name not in catalog or Path(name).name!=name:raise ValueError('Use a listed filename')
            buf=recover(name)
            path=root/'restored'/name
            path.parent.mkdir(exist_ok=True)
            with path.open('xb') as f:f.write(buf)
            print(path)
