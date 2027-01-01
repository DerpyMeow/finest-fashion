#!/usr/bin/env python3
"""Builds the JAR from the asset library and runs the checks. Needs no network.

python wardrobe.py build -o X.jar            the whole library and every check
python wardrobe.py build --quick -o X.jar    only the checks that take seconds
python wardrobe.py build --unchecked -o X.jar   no checks: seconds, if little has changed since the last build
python wardrobe.py check LookCheck GaitCheck --jar X.jar   some checks on a finished JAR
python wardrobe.py test                      generators, tools and the movement of the oldest gowns against VV1.4
python wardrobe.py validate|export recipe.json"""
import argparse, hashlib, inspect, json, os, shutil, struct, subprocess, tempfile, sys, threading, time
import numpy as np
from concurrent.futures import Future, ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assetlib,assemble,shelf,shop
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
def compiled(work,name,classpath,sources,after=None,known=()):
    """Classes from the shelf, or from the compiler if a source, a library or Java itself is another one. after: what has to hold for new classes."""
    job=['classes',name,inspect.getsource(javac),[[Path(p).name,shelf.content(p)] for p in [*known,*sources]],java_version()];by=shelf.code(bytecode.__file__);found=shelf.lookup(job,by,None);target=work/name
    if found:
        for f,p in found[0].items():g=target/f;g.parent.mkdir(parents=True,exist_ok=True);g.write_bytes(p.bytes())
        return target
    javac(target,classpath,sources,work)
    if after:after(target)
    shelf.unchanged([*known,*sources],[d for _,d in job[3]])
    shelf.keep(job,by,{},{f.relative_to(target).as_posix():shelf.piece(f.read_bytes()) for f in target.rglob('*') if f.is_file()},None);return target
_java=[]
def java_version():
    if not _java:_java.append(subprocess.run([os.getenv('WARDROBE_JAVA','java'),'-version'],capture_output=True,text=True,check=True).stderr)
    return _java[0]
def compile_sources(work,legacy=False,tests=True):
    """The mod is compiled against tests/api.jar, which only names the parts of the game it uses. The checks run on working stand-ins."""
    stubs=sorted((TESTS/'stubs').rglob('*.java'))
    if not legacy:
        ours=sorted((REPO/'source/src/main/java').rglob('*.java'));mod=compiled(work,'classes',[API],ours,bytecode.check,[API])
        if tests:compiled(work,'checks',[mod,API],stubs+sorted(TESTS.glob('*.java')),None,[API,*ours])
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
    """A mesh or a picture in its smallest form. It holds the same, and pack.py checks each mesh."""
    name,data=item;mesh=name.endswith('.bin');job=['smaller',mesh,shelf.sha(data)];by=shelf.code(pack.__file__);found=shelf.lookup(job,by,None)
    if found:return found[0]['file']
    p=shelf.piece(pack.mesh(data) if mesh else pack.picture(data));shelf.keep(job,by,{},dict(file=p),None);return p
def shelved(entries):
    """Every file of the JAR as a piece. What assemble.py made is one already."""
    slim=lambda k:k.startswith('assets/finest_fashion/wardrobe/') and k.endswith(('.bin','.png')) or k.startswith('assets/finest_fashion/textures/') and k.endswith('.png')
    todo=[(k,v) for k,v in entries.items() if isinstance(v,bytes)]
    with ThreadPoolExecutor(8) as pool:return entries|dict(zip([k for k,_ in todo],pool.map(lambda x:smaller(x) if slim(x[0]) else shelf.piece(x[1]),todo)))
PAINT=shelf.code(pack.__file__,*(ROOT/f'generators/{n}.py' for n in('armory','timber','materials')))
def painted():
    """Armor metals and wood. They are painted from numbers alone, so only their Python counts."""
    job=['painted',inspect.getsource(painted)];by=PAINT;found=shelf.lookup(job,by,None)
    if not found:
        from generators import armory,materials,timber
        made={'armor/wood.png':materials.encoded(timber.sheet()),'textures/item/mannequin.png':pack.picture(materials.encoded(timber.icon())),**{'armor/'+n:materials.encoded(i) for n,i in armory.pictures().items()}};found={k:shelf.piece(v) for k,v in made.items()},None;shelf.keep(job,by,{},*found)
    return {'assets/finest_fashion/'+k:v for k,v in found[0].items()}

def package(classes,dest,samples=None,frozen=False,pending=False):
    """Everything in asset-library goes into the JAR, or only what outfits share and some samples made from recipes. classes: their folder, or the compiler that is still at work."""
    dest=Path(dest).resolve()
    if dest.parent==(REPO/'latest-jar').resolve():raise ValueError('Use source/build.py to publish')
    if dest.suffix.lower()!='.jar' or dest.is_relative_to(ROOT/'baseline'):raise ValueError('Choose a new JAR path outside baseline')
    if dest.exists() and digest(dest)==SHA:raise ValueError('Refusing to overwrite VV1.4')
    resources=REPO/'source/src/main/resources'
    entries={p.relative_to(resources).as_posix():p.read_bytes() for p in resources.rglob('*') if p.is_file() and not p.name.startswith('.')}
    if any(k.endswith('.class') or k.startswith('assets/finest_fashion/wardrobe/') for k in entries):raise ValueError('The wardrobe and compiled classes must stay outside resources')
    directory='assets/finest_fashion/wardrobe/';files,content=assemble.build(only=None if samples is None else (),pending=pending)
    if samples is not None:
        content={n:(d,p) for n,(d,p,_,_) in samples.items()}
        for n,(d,p) in content.items():files[directory+n+'.bin']=d;files[directory+n+'.png']=p
        files[directory+'index.txt']=''.join(i+'\n' for i in samples).encode()
        files[directory+'surfaces.txt']+=''.join(f'{v[2]} {n}\n' for n,v in samples.items()).encode();files[directory+'components.txt']+=components.listing({k:v[3] for k,v in samples.items()}).encode()
    if frozen:
        # Motion is compared on the untouched meshes. foundation.check covers the additions.
        for name in foundation.LAYOUT:files[f'assets/finest_fashion/{name}.bin']=foundation.original(name)
    entries.update(files)
    if isinstance(classes,Future):classes=classes.result()
    for f in classes.rglob('*.class'):
        b=f.read_bytes();assert b[:8]==bytes.fromhex('cafebabe0000003d');entries[f.relative_to(classes).as_posix()]=b
    from generators import chamber
    entries.update(chamber.files(content));entries.update(painted());entries=shelved(entries)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        jar=Path(tmp)/'working.jar'
        shelf.pack(entries,jar,(2026,12,29,0,0,0))
        with ZipFile(jar) as z:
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
# One processor for each Java and its simplest memory manager: the same picture to the last bit for 40% less work, so many more run side by side.
# Java would take a 64th of all memory at once. A check needs a quarter of a gigabyte and may have more when it asks.
ALONE=('-XX:ActiveProcessorCount=1','-XX:+UseSerialGC','-Xms256m','-Xmx4g')
def launch(jar,cl,folder,cls,*options,output=None):
    folder.mkdir(exist_ok=True)
    # The checks describe the classic path. AtelierCheck compares the other one with it.
    command=[os.getenv('WARDROBE_JAVA','java'),'-Xverify:all','-ea','-Dfinest_fashion.classic=true',*options,'-cp',os.pathsep.join(map(str,[jar,cl] if cl.name=='legacy' else [jar,cl.parent/'checks',*gson(),API])),('dev.rubydress.' if cl.name=='legacy' else 'dev.finestfashion.')+cls]
    # The computer stays usable: whatever else runs on it comes first.
    subprocess.run(command,cwd=folder,check=True,stdout=output,stderr=subprocess.STDOUT if output else None,creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0))
def together(jobs):
    """Independent jobs, each in its own folder. As many as there are processors, less four, and a new one waits while memory is short. All of them run to the end, then the first failure is raised."""
    many=max(1,(os.cpu_count() or 4)-4) if shop.spare() else 4;gate=threading.Lock();tally=threading.Lock();running=[0];new=[]
    def room():
        """A check holds about half a GB, but not in its first seconds. 10 GB stay free, because a game beside it can take 5 GB at any moment."""
        free=shop.spare();new[:]=[t for t in new if time.time()-t<20];return free is None or free-.7*len(new)>=10
    def go(job):
        with gate:
            time.sleep(.2)
            while running[0] and not room():time.sleep(1)
            new.append(time.time())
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

# Into how many shares the long checks are cut. No share should take much longer than the longest check that cannot be cut.
# Some gowns take five times as long as others when they walk or wear armor, so every look has its own share there. More looks than shares are still all checked.
SHARES=dict(HandbagCheck=36,GaitCheck=43,UmbrellaCheck=8,ArmorCheck=43,KneeCheck=8,HairCheck=12,FigureCheck=4)
# Seconds of one share beside all the others, for a computer that has not run them yet.
ABOUT=dict(GaitCheck=210,OwnerCheck=280,HandbagCheck=200,ArmorCheck=100,HairCheck=90,KneeCheck=70,UmbrellaCheck=70,TimberCheck=110)
def checks(ids):
    """Name, class and options of every check of a release. The long ones are cut into shares that run side by side."""
    jobs=[('WardrobeCheck','-Dprobe=true'),('LoadCheck',),('ArmCheck',),('LookCheck','-Dgame=.'),('OwnerCheck',),('BlinkCheck',),('RestCheck',),('RotationCheck',),('UpdateCheck',),('TimberCheck',),('ServerCheck',),('SwayCheck',),('RuffCheck',),('RuffCheck','-Dneck=true')]
    for n,of in SHARES.items():jobs+=[(n,f'-Dshare={i}',f'-Dof={of}') for i in range(of)]
    jobs+=[('AtelierCheck',f'-Dshare={i}/4') for i in range(4)]
    # Wide gowns on the figures with higher hips, where the hands once sank into the skirt.
    jobs+=[('GaitCheck','-Dlook='+n,'-Dfigure='+f) for n,f in(('rosarium','1-1-3'),('verdant','1-1-4'))]
    own=dict(winter='WinterWardrobeTest',rose='RoseCheck',emerald='PenelopeCheck',celestial='CelestialCheck',accused='AccusedCheck',empress='EmpressCheck',couturiere='CouturiereCheck')
    return jobs+[(own[n],) for n in ids if n in own]+[('GalaCheck','-Dlook='+n) for n in GALA+COUTURE+WINTER if n in ids]
def java_for(job):
    """One processor for the many. The first share of every long check, and all checks of loading, drawing order and time, have the threads they get in the game."""
    return () if job[0] in('LoadCheck','UpdateCheck','ServerCheck','SwayCheck','AtelierCheck','WardrobeCheck','LookCheck') or '-Dshare=0' in job else ALONE
QUICK=('SwayCheck','WardrobeCheck','ServerCheck','TimberCheck','RestCheck','RotationCheck','UpdateCheck')
def run(jar,cl,work,wanted=None):
    """Runs the checks and says for each what it found and how long it took. Every failure is told, not only the first."""
    with ZipFile(jar) as z:ids=z.read('assets/finest_fashion/wardrobe/index.txt').decode().split()
    jobs=[j for j in checks(ids) if not wanted or j[0] in wanted or j[-1].removeprefix('-Dlook=') in wanted]
    if wanted and not jobs:raise ValueError('No check is called '+' or '.join(wanted))
    # The longest first, as they were last time, so that none of them is left alone at the end.
    found=shelf.lookup(['times'],'',None);times=found[1] if found else {};name=lambda j:' '.join(o.removeprefix('-D') for o in j);jobs.sort(key=lambda j:-times.get(name(j),ABOUT.get(j[0],20)))
    told=threading.Lock();failed=[];t0=time.time();count=[0]
    def one(i,j):
        t=time.time();folder=work/f'{i}_{j[0]}';folder.mkdir(exist_ok=True);good=True
        with open(folder/'told.txt','w+b') as out:
            try:launch(jar,cl,folder,j[0],*java_for(j),*j[1:],output=out)
            except subprocess.CalledProcessError:good=False
        with told:
            count[0]+=1;took=times[name(j)]=round(time.time()-t,1);print(f"{'passed' if good else 'FAILED'}  {name(j)}  {took:.0f} s, {count[0]} of {len(jobs)}");sys.stdout.flush()
            sys.stdout.buffer.write((folder/'told.txt').read_bytes());sys.stdout.flush()
            if not good:failed.append(name(j))
    together([(one,i,j) for i,j in enumerate(jobs)])
    shelf.keep(['times'],'',{},{},times);print(f'{len(jobs)-len(failed)} of {len(jobs)} checks passed in {time.time()-t0:.0f} s',flush=True)
    if failed:print('FAILED: '+', '.join(sorted(failed)),flush=True);raise subprocess.CalledProcessError(1,'checks')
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
            import library_check
            # The compiler needs nothing from the assets, so both work at once.
            with ThreadPoolExecutor(1) as beside:
                classes=beside.submit(compile_sources,work,tests=not args.unchecked);foundation.check();library_check.check()
                # Whoever only wants the JAR has no use for the long pose comparisons. A release runs them all.
                jar=package(classes,args.output if args.unchecked else work/'candidate.jar',pending=args.pending)
            if not args.unchecked:
                run(jar,classes.result(),work,QUICK if args.quick else None)
                args.output.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(jar,args.output)
            print('Written',args.output);shelf.tidy()
    check_base()
if __name__=='__main__':
    # The compiler or the check has already said what is wrong.
    try:main()
    except subprocess.CalledProcessError as e:sys.exit(e.returncode or 1)
