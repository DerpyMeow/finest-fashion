"""Compare a finished JAR with the real Forge libraries. The offline build only knows stand-ins from tests/stubs.

The sources are compiled a second time against the game's own libraries. Every outside class, field and
method that the JAR names must then be named in exactly the same way. A stand-in with a wrong parameter
type passes all offline checks and would still stop the game. Constants are copied into the classes, so
the compiled bytes are compared as well.

Libraries are only read. The game's own version files say which ones belong to the newest installed Forge 47,
so other versions of Minecraft on the same computer do no harm. Set FINEST_FASHION_LIBRARIES to another libraries folder if needed.
"""
import json,os,struct,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
root=Path(__file__).resolve().parents[3]
def folder():return Path(os.getenv('FINEST_FASHION_LIBRARIES') or Path(os.getenv('APPDATA','.'))/'.minecraft/libraries')
def forges():
    """Installed versions of Forge 47 with their version files, the newest last."""
    where=folder().parent/'versions'
    names=[p.parent.name for p in where.glob('1.20.1-forge-47.*/*.json') if p.stem==p.parent.name]
    return sorted((n.removeprefix('1.20.1-forge-') for n in names),key=lambda v:[int(x) if x.isdigit() else 0 for x in v.split('.')])
def listed(name):
    """What the launcher loads for a version and for the one it builds on."""
    j=json.loads((folder().parent/'versions'/name/f'{name}.json').read_text(encoding='utf8'))
    own=[folder()/l['downloads']['artifact']['path'] for l in j['libraries'] if 'artifact' in l.get('downloads',{})]
    return own+(listed(j['inheritsFrom']) if 'inheritsFrom' in j else [])
def libraries(forge=None):
    where=folder();found=[]
    if not where.is_dir():return []
    for v in [forge] if forge else forges()[::-1]:
        # Forge finds its own parts and the renamed game by itself, so the version file does not name all of them.
        own=sorted(where.glob(f'net/minecraftforge/*/1.20.1-{v}/*.jar'));game=sorted(where.glob('net/minecraft/client/1.20.1-*/*-srg.jar'))
        try:rest=listed('1.20.1-forge-'+v)
        except (OSError,ValueError,KeyError):continue
        if any(p.name.endswith('-client.jar') for p in own) and game:return list(dict.fromkeys(p for p in own+game+rest if p.is_file()))
    # Without version files, for example in a folder of its own, everything that may belong to 1.20.1 is taken.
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
def check(jar):
    libs=libraries()
    if not libs:return None
    java=os.getenv('WARDROBE_JAVA','java')
    with tempfile.TemporaryDirectory() as t:
        args=Path(t)/'args';out=Path(t)/'classes'
        args.write_text('-proc:none -nowarn -encoding UTF-8 --release 17 -d "%s" -cp "%s"\n'%(out.as_posix(),os.pathsep.join(map(str,libs)).replace('\\','/')),encoding='utf8')
        sources=sorted((root/'source/src/main/java').rglob('*.java'))
        r=subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','@'+str(args),*map(str,sources)],capture_output=True,text=True)
        if r.returncode:raise ValueError('The sources do not compile against Forge\n'+(r.stdout+r.stderr)[-3000:])
        code={p.relative_to(out).as_posix():p.read_bytes() for p in out.rglob('*.class')}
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
