"""Compare a finished JAR with the real Forge libraries. The offline build only knows stand-ins from tests/stubs.

The sources are compiled a second time against the game's own libraries. Every outside class, field and
method that the JAR names must then be named in exactly the same way. A stand-in with a wrong parameter
type passes all offline checks and would still stop the game. Constants are copied into the classes, so
the compiled bytes are compared as well.

Libraries are only read. Set FINEST_FASHION_LIBRARIES to another libraries folder if needed.
"""
import os,struct,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'asset-library/engine/other-engine'))
import shelf
def folder():return Path(os.getenv('FINEST_FASHION_LIBRARIES') or Path(os.getenv('APPDATA','.'))/'.minecraft/libraries')
def libraries():
    where=folder();found=[]
    if not where.is_dir():return []
    for p in where.rglob('*.jar'):
        s=p.as_posix()
        if any(x in s for x in ('neoforge','1.21')):continue
        # Other versions of the game bring other versions of these.
        if '/org/lwjgl/' in s and '/3.3.1/' not in s:continue
        if 'net/minecraft/client/' in s and 'srg' not in p.name:continue
        if 'net/minecraftforge/' in s and '1.20.1-' in s and '1.20.1-47.' not in s:continue
        found.append(p)
    has=lambda *k:any(all(x in p.as_posix() for x in k) for p in found)
    if not(has('net/minecraft/client/','1.20.1','srg') and has('net/minecraftforge/','1.20.1-47.')):return []
    return sorted(found,key=lambda p:'minecraftforge' not in p.as_posix())
def references(data):
    """Outside members named in the constant pool of a class file."""
    n=struct.unpack('>H',data[8:10])[0];pool=[None]*n;i,p=1,10
    while i<n:
        t=data[p]
        if t==1:
            size=struct.unpack('>H',data[p+1:p+3])[0];pool[i]=data[p+3:p+3+size];p+=3+size
        elif t in (7,8,16,19,20):pool[i]=(t,*struct.unpack('>H',data[p+1:p+3]));p+=3
        elif t in (9,10,11,12,17,18):pool[i]=(t,*struct.unpack('>HH',data[p+1:p+5]));p+=5
        elif t in (3,4):p+=5
        elif t in (5,6):p+=9;i+=1
        elif t==15:p+=4
        else:raise ValueError('Unknown class file entry')
        i+=1
    out=set()
    for e in pool:
        if isinstance(e,tuple) and e[0] in (9,10,11):
            owner=pool[pool[e[1]][1]].decode();name,kind=(pool[k].decode() for k in pool[e[2]][1:])
            if not owner.startswith(('dev/finestfashion/','java/','[')):out.add(f'{"field" if e[0]==9 else "interface" if e[0]==11 else "method"} {owner}.{name} {kind}')
    return out
def compiled():
    """Name and bytes of every class, compiled against the game. They stay on the shelf until a source, a library or Java is another one. None without the game."""
    libs=libraries()
    if not libs:return None
    java=os.getenv('WARDROBE_JAVA','java');sources=sorted((root/'source/src/main/java').rglob('*.java'));version=subprocess.run([java,'-version'],capture_output=True,text=True,check=True).stderr
    job=['against the game',version,[[p.name,d] for p,d in zip([*libs,*sources],shelf.contents([*libs,*sources]))]];by=shelf.code(__file__);found=shelf.lookup(job,by,None)
    if found:return {n:p.bytes() for n,p in found[0].items()}
    with tempfile.TemporaryDirectory() as t:
        args=Path(t)/'args';out=Path(t)/'classes'
        args.write_text('-proc:none -nowarn -encoding UTF-8 --release 17 -d "%s" -cp "%s"\n'%(out.as_posix(),os.pathsep.join(map(str,libs)).replace('\\','/')),encoding='utf8')
        r=subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','@'+str(args),*map(str,sources)],capture_output=True,text=True)
        if r.returncode:raise ValueError('The sources do not compile against Forge\n'+(r.stdout+r.stderr)[-3000:])
        code={p.relative_to(out).as_posix():p.read_bytes() for p in out.rglob('*.class')}
    shelf.unchanged([*libs,*sources],[d for _,d in job[2]])
    shelf.keep(job,by,{},{n:shelf.piece(b) for n,b in code.items()},None);return code
def check(jar,code=None):
    """code: what compiled() gave, if it ran beside the build."""
    code=code or compiled()
    if code is None:return None
    with ZipFile(jar) as z:shipped={n:z.read(n) for n in z.namelist() if n.endswith('.class')}
    real={n:references(b) for n,b in code.items()};built={n:references(b) for n,b in shipped.items()}
    if real.keys()!=built.keys():raise ValueError('Other classes than the Forge build: '+str(real.keys()^built.keys()))
    wrong=[f'{c}: {"only in the JAR" if m in built[c] else "missing"} {m}' for c in sorted(real) for m in sorted(real[c]^built[c])]
    if wrong:raise ValueError('The JAR names members the game does not have:\n'+'\n'.join(wrong))
    wrong=[n for n in code if code[n]!=shipped[n]]
    if wrong:raise ValueError('Compiled differently than against Forge, perhaps a constant: '+', '.join(wrong))
    return sum(map(len,built.values()))
if __name__=='__main__':
    jar=Path(sys.argv[1]) if len(sys.argv)>1 else root/'latest-jar/Finest-Fashion.jar'
    n=check(jar);print('Forge libraries not found, nothing compared' if n is None else f'All {n} outside references match Forge')
