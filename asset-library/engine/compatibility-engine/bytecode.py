"""Length of all methods of the mod.

Java never compiles a method of more than 8000 bytes of bytecode. It stays interpreted, about ten times slower, and nothing
says so. In 2.1 that happened to Dress.pose and cost thirty milliseconds a frame. Every build looks at the lengths.

python asset-library/engine/compatibility-engine/bytecode.py [jar]
"""
from pathlib import Path
import struct, sys, zipfile
LIMIT=7500

def methods(b):
    n=struct.unpack('>H',b[8:10])[0];p=10;pool={};i=1
    while i<n:
        t=b[p]
        if t==1:l=struct.unpack('>H',b[p+1:p+3])[0];pool[i]=b[p+3:p+3+l];p+=3+l
        elif t in(5,6):p+=9;i+=1
        elif t in(7,8,16,19,20):p+=3
        elif t==15:p+=4
        else:p+=5
        i+=1
    p+=6;k=struct.unpack('>H',b[p:p+2])[0];p+=2+2*k
    for kind in(0,1):
        c=struct.unpack('>H',b[p:p+2])[0];p+=2
        for _ in range(c):
            _,name,_,a=struct.unpack('>4H',b[p:p+8]);p+=8
            for _ in range(a):
                an,l=struct.unpack('>HI',b[p:p+6]);p+=6
                if kind and pool[an]==b'Code':yield pool[name].decode(),struct.unpack('>I',b[p+4:p+8])[0]
                p+=l
def lengths(files):
    """files: pairs of a class name and its bytes. The longest methods come first."""
    return sorted(((size,name.split('/')[-1].removesuffix('.class')+'.'+method) for name,data in files for method,size in methods(data)),reverse=True)
def check(folder):
    found=lengths((f.relative_to(folder).as_posix(),f.read_bytes()) for f in Path(folder).rglob('*.class'))
    long=[f'{name} has {size}' for size,name in found if size>LIMIT]
    if long:raise ValueError(f'Java does not compile methods of more than 8000 bytes, and {LIMIT} is the limit here. Split '+', '.join(long))
    return found[0]
if __name__=='__main__':
    jar=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[3]/'latest-jar/Finest-Fashion.jar'
    with zipfile.ZipFile(jar) as z:
        for size,name in lengths((n,z.read(n)) for n in z.namelist() if n.endswith('.class'))[:12]:print(f'{size:6d} {name}')
