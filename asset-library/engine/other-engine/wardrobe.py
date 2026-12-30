#!/usr/bin/env python3
"""Builds the JAR from the asset library and runs the checks. Needs no network.

python wardrobe.py build -o X.jar            the whole library and every check
python wardrobe.py build --quick -o X.jar    only the checks that take seconds
python wardrobe.py check LookCheck GaitCheck --jar X.jar   some checks on a finished JAR
python wardrobe.py test                      generators, tools and the movement of the oldest gowns against VV1.4
python wardrobe.py validate|export recipe.json"""
import argparse, hashlib, json, os, struct, subprocess, tempfile, sys, threading, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assetlib,assemble
from assetlib import LIBRARY,COMPATIBILITY
from generators.build import ROOT,REPO,BASE,BONES,make,export,fabrics,load
from generators import pack
import bytecode,foundation,components
BUILD=LIBRARY/'engine/build'
SHA='7b87a6ebb50a1e9671de2ce42e1f1cacb8f47703d5866cfb162bfc9044dff0f9'
GALA=('sapphire','porcelain','rosempress')
COUTURE=('reverie','rosarium','nocturne','verdant','mourning')
WINTER=('woodland','burgundy','sovereign','frost','blossom')
TESTS=COMPATIBILITY/'tests'
API=TESTS/'api.jar'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_base():
    if digest(BASE)!=SHA:raise ValueError('Restore the untouched VV1.4 JAR in creation-engine/baseline')
def java(*args,cwd):
    subprocess.run([os.getenv('WARDROBE_JAVA','java'),*map(str,args)],cwd=cwd,check=True)
def javac(target,classpath,sources,work):
    target.mkdir();args=work/(target.name+'.args')
    args.write_text('-proc:none -encoding UTF-8 --release 17 -Xlint:-options -d "%s" -cp "%s"\n'%(target.as_posix(),os.pathsep.join(map(str,classpath)).replace('\\','/'))+''.join(f'"{Path(p).as_posix()}"\n' for p in sources),encoding='utf8')
    java('-m','jdk.compiler/com.sun.tools.javac.Main','@'+str(args),cwd=work)
    return target
def compile_sources(work,legacy=False):
    """The mod is compiled against tests/api.jar, which only names the parts of the game it uses. The checks run on working stand-ins."""
    stubs=sorted((TESTS/'stubs').rglob('*.java'))
    if not legacy:
        mod=javac(work/'classes',[API],sorted((REPO/'source/src/main/java').rglob('*.java')),work)
        bytecode.check(mod)
        javac(work/'checks',[mod,API],stubs+sorted(TESTS.glob('*.java')),work)
        return mod
    # VV1.4 predates the FinestFashion class and package. Give its tests the original names.
    folder=work/'legacy_source';folder.mkdir();renamed=[]
    for name in ('Check','VVCheck','Compare','FlowCheck'):
        copy=folder/(name+'.java');renamed.append(copy)
        copy.write_text((TESTS/f'{name}.java').read_text(encoding='utf8').replace('FinestFashion','Rudbeckia').replace('dev.finestfashion','dev.rubydress'),encoding='utf8')
    return javac(work/'legacy',[BASE,API],stubs+renamed,work)

def baked(file):
    name,data,png,parts,budget=make(file);cloth=fabrics(file);bones={v:k for k,v in BONES.items()}
    return name,data,png,([(p.id,bones[p.bone]) for p in parts],components.tiles(png,load(file)['materials'],cloth)),budget,cloth
def collect(files):
    content={}
    # Recipes are independent and seeded, so they bake side by side in a fixed order.
    with ProcessPoolExecutor(min(4,len(files))) as pool:results=list(pool.map(baked,files))
    for name,data,png,parts,budget,cloth in results:
        if name in content:raise ValueError('Duplicate outfit '+name)
        content[name]=data,png,cloth,parts
        print(f'{name}   {len(parts[0])} panels   up to {budget:,} generated quads before inherited meshes',flush=True)
    return content

def smaller(item):
    """The smallest form of a file, kept beside the temporary files because it takes a while to find."""
    name,data=item;f=Path(tempfile.gettempdir())/'finest-fashion-small'/hashlib.sha256(data+name[-4:].encode()).hexdigest()[:32]
    if not f.is_file():
        f.parent.mkdir(exist_ok=True);t=f.with_name(f'{f.name}.{os.getpid()}');t.write_bytes(pack.mesh(data) if name.endswith('.bin') else pack.picture(data));os.replace(t,f)
    return f.read_bytes()
def slim(entries):
    """Store outfit meshes and all large pictures in less space. The unpacked bytes stay the same, and pack.py checks each mesh."""
    todo=[(k,v) for k,v in entries.items() if k.startswith('assets/finest_fashion/wardrobe/') and k.endswith(('.bin','.png')) or k.startswith('assets/finest_fashion/textures/') and k.endswith('.png')]
    with ProcessPoolExecutor(8) as pool:return entries|dict(zip([k for k,_ in todo],pool.map(smaller,todo,chunksize=2)))
def coded(files):
    """Pictures from the library become PNG files."""
    todo=[(k,v) for k,v in files.items() if not isinstance(v,bytes)]
    with ProcessPoolExecutor(8) as pool:return files|dict(zip([k for k,_ in todo],pool.map(assetlib.png,[v for _,v in todo])))

def package(classes,dest,samples=None,frozen=False,pending=False):
    """Everything in asset-library goes into the JAR, or only what outfits share and some samples made from recipes."""
    dest=Path(dest).resolve()
    if dest.parent==(REPO/'latest-jar').resolve():raise ValueError('Use source/build.py to publish')
    if dest.suffix.lower()!='.jar' or dest.is_relative_to(ROOT/'baseline'):raise ValueError('Choose a new JAR path outside baseline')
    if dest.exists() and digest(dest)==SHA:raise ValueError('Refusing to overwrite VV1.4')
    resources=REPO/'source/src/main/resources'
    entries={p.relative_to(resources).as_posix():p.read_bytes() for p in resources.rglob('*') if p.is_file() and not p.name.startswith('.')}
    if any(k.endswith('.class') or k.startswith('assets/finest_fashion/wardrobe/') for k in entries):raise ValueError('The wardrobe and compiled classes must stay outside resources')
    for f in classes.rglob('*.class'):
        assert f.read_bytes()[:8]==bytes.fromhex('cafebabe0000003d')
        entries[f.relative_to(classes).as_posix()]=f.read_bytes()
    directory='assets/finest_fashion/wardrobe/';files,content=assemble.build(only=None if samples is None else (),pending=pending);files=coded(files);content={n:(d,files[directory+n+'.png']) for n,(d,_) in content.items()}
    if samples is not None:
        content={n:(d,p) for n,(d,p,_,_) in samples.items()}
        for n,(d,p) in content.items():files[directory+n+'.bin']=d;files[directory+n+'.png']=p
        files[directory+'index.txt']=''.join(i+'\n' for i in samples).encode()
        files[directory+'surfaces.txt']+=''.join(f'{v[2]} {n}\n' for n,v in samples.items()).encode();files[directory+'components.txt']+=components.listing({k:v[3] for k,v in samples.items()}).encode()
    if frozen:
        # Motion is compared on the untouched meshes. foundation.check covers the additions.
        for name in foundation.LAYOUT:files[f'assets/finest_fashion/{name}.bin']=foundation.original(name)
    entries.update(files)
    from generators import armory,chamber,materials,timber
    entries.update(chamber.files({n:(d,p,None,None) for n,(d,p) in content.items()}))
    entries['assets/finest_fashion/armor/wood.png']=materials.encoded(timber.sheet())
    entries['assets/finest_fashion/textures/item/mannequin.png']=materials.encoded(timber.icon())
    for name,image in armory.pictures().items():entries['assets/finest_fashion/armor/'+name]=materials.encoded(image)
    entries=slim(entries)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        jar=Path(tmp)/'working.jar'
        with ZipFile(jar,'w',compression=ZIP_DEFLATED) as z:
            for key,value in sorted(entries.items()):
                info=ZipInfo(key,(2026,12,29,0,0,0))
                z.writestr(info,value,compress_type=ZIP_DEFLATED,compresslevel=6)
        with ZipFile(jar) as z:
            if z.testzip() or any(z.read(k)!=v for k,v in entries.items()):raise ValueError('Corrupt output')
            required=[p.stem+'.class' for p in (REPO/'source/src/main/java/dev/finestfashion').glob('*.java')]+['Wardrobe$Part.class']
            for f in required:z.getinfo('dev/finestfashion/'+f)
            for f in ('json','vsh','fsh'):z.getinfo('assets/finest_fashion/shaders/core/fabric.'+f)
        os.replace(jar,dest)
    print('Built',dest,flush=True)
    return dest

def gson():
    """Looks are stored with the JSON library of the game. Its checks need an installed Minecraft, like forge_check."""
    import forge_check
    return [p for p in forge_check.libraries() if p.name.startswith('gson-')][-1:]
def launch(jar,cl,folder,cls,*options):
    folder.mkdir(exist_ok=True)
    # The checks describe the classic path. AtelierCheck compares the other one with it.
    java('-Xverify:all','-ea','-Dfinest_fashion.classic=true',*options,'-cp',os.pathsep.join(map(str,[jar,cl] if cl.name=='legacy' else [jar,cl.parent/'checks',*gson(),API])),('dev.rubydress.' if cl.name=='legacy' else 'dev.finestfashion.')+cls,cwd=folder)
def spare():
    """Free memory in GB. Where it is not known, there is enough for four checks."""
    if os.name!='nt':return None
    import ctypes
    class State(ctypes.Structure):_fields_=[('size',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(k,ctypes.c_uint64) for k in('all','free','page','pagefree','own','ownfree','more')]
    s=State(size=ctypes.sizeof(State));ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s));return min(s.free,s.pagefree)/2**30
def together(jobs):
    """Independent checks, each in its own folder. The first failure still stops the release.
    Eight side by side on a large computer, and a new one waits while less than 9 GB of memory are free and others still run."""
    many=8 if spare() is not None and (os.cpu_count() or 4)>=16 else 4;gate=threading.Lock();tally=threading.Lock();running=[0]
    def go(job):
        with gate:
            if many>4:
                time.sleep(2)
                while running[0] and spare()<9:time.sleep(3)
            with tally:running[0]+=1
        try:return job[0](*job[1:])
        finally:
            with tally:running[0]-=1
    with ThreadPoolExecutor(many) as pool:
        return [f.result() for f in [pool.submit(go,job) for job in jobs]]
# Corners of both shoes, of the fan with its cord, and of the fingers that close round it.
SHOES,FAN,GRIP=2792,4476,1420
def corners(file,plain):
    """All corners of one pose with their cloth. The files of Check have one head for everything, the others one for each cloth."""
    data=file.read_bytes();at=0;out=[]
    while at<len(data):
        n,_,cloth=struct.unpack_from('>iii',data,at);at+=24 if plain else 12
        out+=[(cloth,data[at+32*k:at+32*k+32]) for k in range(n)];at+=36*n
    return out
def turned(u,v):
    """Since 2.7.1 a quad begins at its lowest corner (Mesh.fold). The four corners and their order round the quad are the same, so each quad of v is turned to begin where the one of u does. A mirrored or moved quad stays different."""
    if len(u)!=len(v) or len(u)%4:return v
    p,q=u.reshape(-1,4,u.shape[1]),v.reshape(-1,4,v.shape[1]);ways=np.stack([np.roll(q,-r,1) for r in range(4)])
    best=np.abs(ways[...,:5]-p[None,...,:5]).max((2,3)).argmin(0)
    return ways[best,np.arange(len(p))].reshape(-1,v.shape[1])
def same_but_shoes(a,b):
    """The gown, the hair, the face and the body are where they always were. Three things may differ: the shoes, because 2.1 stands and walks anew (in a crouch the old JAR has none), and since 2.1.1 the fan and the hand closed round it.
    The new wrists turn the hands by another path, which rounds the last digit differently, so a hundredth of a pixel counts as the same place."""
    if len(b)-len(a) not in (0,SHOES):return False
    u,v=(np.frombuffer(b''.join(d for _,d in q),'>f4').reshape(-1,8) for q in (a,b));ca,cb=(np.array([c for c,_ in q]) for q in (a,b))
    far=lambda p,q:np.abs(p[:,:3]-q[:,:3]).max(1)>.01
    if len(a)<len(b):
        # The shoes were put in where the rest starts to match from behind.
        n=len(a);other=np.where(far(u,turned(u,v[-n:])))[0];k=other[-1]+1 if len(other) else 0;v=np.concatenate((v[:k],v[k+SHOES:]));cb=np.concatenate((cb[:k],cb[k+SHOES:]))
    if (ca!=cb).any():return False
    v=turned(u,v)
    moved=np.where(far(u,v))[0];fan=len(moved)-(SHOES if len(a)==len(b) else 0)
    # Coordinates on the cloth belong to a corner for ever, only a new fan or shoe could change them.
    still=np.ones(len(u),bool);still[moved]=False
    return fan<=FAN+GRIP and not (np.abs(u[still,3:5]-v[still,3:5])>1e-6).any()
def compare(work,classes,empty):
    cases=[('Check',[]),('Check',['-Dgrand=true']),('VVCheck',[]),('Compare',[]),('FlowCheck',[])]
    def snapshots(jar,classes,folder):
        folder.mkdir(exist_ok=True)
        together([(launch,jar,classes,folder/str(i),case,'-Dinspect=1',*args) for i,(case,args) in enumerate(cases)])
        return {f.relative_to(folder):f for f in folder.rglob('*.bin')}
    a=snapshots(BASE,compile_sources(work,True),work/'original');b=snapshots(empty,classes,work/'modern')
    if len(a)<30 or a.keys()!=b.keys():raise ValueError('Missing pose streams '+str(set(a)^set(b)))
    wrong=[str(k) for k in sorted(a) if not same_but_shoes(*(corners(f[k],k.parts[0] in '01') for f in (a,b)))]
    if wrong:raise ValueError('Changed pose streams '+', '.join(wrong))
    print('Reference streams identical except for the shoes, the fan and the hand that holds it:',len(a))

def checks(ids):
    """Name, class and options of every check of a release. The long ones are cut into shares that run side by side."""
    jobs=[('WardrobeCheck','-Dprobe=true'),('LoadCheck',),('ArmCheck',),('LookCheck','-Dgame=.'),('OwnerCheck',),('BlinkCheck',),('RestCheck',),('RotationCheck',),('UpdateCheck',),('TimberCheck',),('ServerCheck',),('SwayCheck',),('RuffCheck',),('RuffCheck','-Dneck=true')]
    jobs+=[('FigureCheck',f'-Dshare={i}','-Dof=3') for i in range(3)]
    for n in('HairCheck','GaitCheck','ArmorCheck','KneeCheck','HandbagCheck','UmbrellaCheck'):jobs+=[(n,f'-Dshare={i}','-Dof=6') for i in range(6)]
    jobs+=[('AtelierCheck',f'-Dshare={i}/4') for i in range(4)]
    # Wide gowns on the figures with higher hips, where the hands once sank into the skirt.
    jobs+=[('GaitCheck','-Dlook='+n,'-Dfigure='+f) for n,f in(('rosarium','1-1-3'),('verdant','1-1-4'))]
    own=dict(winter='WinterWardrobeTest',rose='RoseCheck',emerald='PenelopeCheck',celestial='CelestialCheck',accused='AccusedCheck',empress='EmpressCheck',couturiere='CouturiereCheck')
    return jobs+[(own[n],) for n in ids if n in own]+[('GalaCheck','-Dlook='+n) for n in GALA+COUTURE+WINTER if n in ids]
QUICK=('SwayCheck','WardrobeCheck','ServerCheck','TimberCheck','RestCheck','RotationCheck','UpdateCheck')
def run(jar,cl,work,wanted=None):
    with ZipFile(jar) as z:ids=z.read('assets/finest_fashion/wardrobe/index.txt').decode().split()
    jobs=[j for j in checks(ids) if not wanted or j[0] in wanted or j[-1].removeprefix('-Dlook=') in wanted]
    if wanted and not jobs:raise ValueError('No check is called '+' or '.join(wanted))
    # The longest first, so that none of them is left alone at the end.
    long=('HandbagCheck','GaitCheck','ArmorCheck','AtelierCheck','HairCheck','KneeCheck');jobs.sort(key=lambda j:long.index(j[0]) if j[0] in long else len(long))
    together([(launch,jar,cl,work/f'{i}_{j[0]}',*j) for i,j in enumerate(jobs)])
def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    commands=parser.add_subparsers(required=True,dest='action')
    p=commands.add_parser('build');p.add_argument('--quick',action='store_true');p.add_argument('--pending',action='store_true',help='with assets and presets that are in work, only to look at them');p.add_argument('--unchecked',action='store_true',help='only package, to look at something');p.add_argument('-o','--output',type=Path,default=BUILD/'candidate.jar')
    for name in('validate','export'):
        p=commands.add_parser(name);p.add_argument('files',nargs='+',type=Path)
        if name=='export':p.add_argument('-o','--output',type=Path,default=BUILD/'export')
    p=commands.add_parser('check');p.add_argument('names',nargs='*');p.add_argument('--jar',type=Path,default=BUILD/'candidate.jar')
    commands.add_parser('test')
    args=parser.parse_args()
    check_base()
    if args.action=='validate':collect(args.files);return
    if args.action=='export':
        for f in args.files:print(export(f,args.output))
        return
    with tempfile.TemporaryDirectory() as temp:
        work=Path(temp)
        if args.action=='test':
            from tests.pattern_test import test
            test(work)
            import tests.library_test;tests.library_test.test()
            foundation.check()
            cl=compile_sources(work)
            demo=package(cl,work/'sample.jar',collect([ROOT/'examples/fit.json',ROOT/'examples/pin.json']))
            launch(demo,cl,work/'sample','WardrobeCheck')
            compare(work,cl,package(cl,work/'empty.jar',{},frozen=True))
            print('All offline checks passed.')
        elif args.action=='check':run(args.jar.resolve(),compile_sources(work),work,args.names)
        else:
            foundation.check()
            import library_check;library_check.check()
            cl=compile_sources(work)
            jar=package(cl,work/'candidate.jar',pending=args.pending)
            # Whoever only wants the JAR has no use for the long pose comparisons. A release runs them all.
            if not args.unchecked:run(jar,cl,work,QUICK if args.quick else None)
            args.output.parent.mkdir(parents=True,exist_ok=True);import shutil;shutil.copyfile(jar,args.output);print('Written',args.output)
    check_base()
if __name__=='__main__':
    # The compiler or the check has already said what is wrong.
    try:main()
    except subprocess.CalledProcessError as e:sys.exit(e.returncode or 1)
