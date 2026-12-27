#!/usr/bin/env python3
"""Finest Fashion development commands. No network access required."""
import argparse, hashlib, json, os, struct, subprocess, tempfile, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from generators.build import ROOT,BASE,BONES,make,export,fabrics,load
from generators import pack
import bytecode,foundation,components
SHA='7b87a6ebb50a1e9671de2ce42e1f1cacb8f47703d5866cfb162bfc9044dff0f9'
GALA=('sapphire','porcelain','rosempress')
COUTURE=('reverie','rosarium','nocturne','verdant','mourning')
WINTER=('woodland','burgundy','sovereign','frost','blossom')
MODERN=tuple(n for n in ('maison','olive','ermine','peony','camellia','glacier','gobelin','chapel','swan','organza') if (ROOT/f'outfits/ad1/{n}.json').exists())
API=ROOT/'tests/api.jar'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_base():
    if digest(BASE)!=SHA:raise ValueError('Restore the untouched VV1.4 JAR in baseline')
def java(*args,cwd):
    subprocess.run([os.getenv('WARDROBE_JAVA','java'),*map(str,args)],cwd=cwd,check=True)
def javac(target,classpath,sources,work):
    target.mkdir();args=work/(target.name+'.args')
    args.write_text('-proc:none -encoding UTF-8 --release 17 -Xlint:-options -d "%s" -cp "%s"\n'%(target.as_posix(),os.pathsep.join(map(str,classpath)).replace('\\','/'))+''.join(f'"{Path(p).as_posix()}"\n' for p in sources),encoding='utf8')
    java('-m','jdk.compiler/com.sun.tools.javac.Main','@'+str(args),cwd=work)
    return target
def compile_sources(work,legacy=False):
    """The mod is compiled against tests/api.jar, which only names the parts of the game it uses. The checks run on working stand-ins."""
    stubs=sorted((ROOT/'tests/stubs').rglob('*.java'))
    if not legacy:
        mod=javac(work/'classes',[API],sorted((ROOT.parent/'source/src/main/java').rglob('*.java')),work)
        bytecode.check(mod)
        javac(work/'checks',[mod,API],stubs+sorted((ROOT/'tests').glob('*.java')),work)
        return mod
    # VV1.4 predates the FinestFashion class and package. Give its tests the original names.
    folder=work/'legacy_source';folder.mkdir();renamed=[]
    for name in ('Check','VVCheck','Compare','FlowCheck'):
        copy=folder/(name+'.java');renamed.append(copy)
        copy.write_text((ROOT/f'tests/{name}.java').read_text(encoding='utf8').replace('FinestFashion','Rudbeckia').replace('dev.finestfashion','dev.rubydress'),encoding='utf8')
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
    name,data=item
    return name,pack.mesh(data) if name.endswith('.bin') else pack.picture(data)
_slim={}
def slim(entries):
    """Store outfit meshes and all large pictures in less space. The unpacked bytes stay the same, and pack.py checks each mesh."""
    todo=[(k,v) for k,v in entries.items() if (k.startswith('assets/finest_fashion/wardrobe/') and k.endswith(('.bin','.png')) or k.startswith('assets/finest_fashion/textures/') and k.endswith('.png')) and v not in _slim]
    if todo:
        with ProcessPoolExecutor(min(6,len(todo))) as pool:
            for (k,v),(_,small) in zip(todo,pool.map(smaller,todo)):_slim[v]=small
    return {k:_slim.get(v,v) for k,v in entries.items()}

def package(content,classes,dest,frozen=False):
    dest=Path(dest).resolve()
    if dest.parent == (ROOT.parent/'latest-jar').resolve():raise ValueError('Use source/build.py to publish')
    if dest.suffix.lower()!='.jar' or dest.is_relative_to(ROOT/'baseline'):raise ValueError('Choose a new JAR path outside baseline')
    if dest.exists() and digest(dest)==SHA:raise ValueError('Refusing to overwrite VV1.4')
    resources=ROOT.parent/'source/src/main/resources'
    entries={p.relative_to(resources).as_posix():p.read_bytes() for p in resources.rglob('*') if p.is_file() and not p.name.startswith('.')}
    if frozen:
        # Motion is compared on the untouched meshes. foundation.check covers the additions.
        for name in foundation.LAYOUT:entries[f'assets/finest_fashion/{name}.bin']=foundation.original(name)
    if any(k.endswith('.class') or k.startswith('assets/finest_fashion/wardrobe/') for k in entries):
        raise ValueError('Generated wardrobe and compiled classes must stay outside resources')
    for f in classes.rglob('*.class'):
        assert f.read_bytes()[:8]==bytes.fromhex('cafebabe0000003d')
        entries[f.relative_to(classes).as_posix()]=f.read_bytes()
    directory='assets/finest_fashion/wardrobe/'
    entries[directory+'index.txt']=''.join(i+'\n' for i in content).encode()
    entries[directory+'surfaces.txt']=''.join(f'{cloth} {name}\n' for name,(_,_,cloth,_) in content.items()).encode()
    entries[directory+'components.txt']=(components.classic(ROOT.parent/'source/src/main/resources/assets/finest_fashion/textures')+components.listing({k:v[3] for k,v in content.items()})).encode()
    from generators import armory,chamber,figure,handbags,materials,renewal,timber
    shape,names=figure.encode();entries[directory+'figure.bin']=shape;entries[directory+'figure.png']=materials.encoded(figure.sheet())
    entries[directory+'surfaces.txt']+=(figure.letters()+' figure\n').encode();entries[directory+'components.txt']+=figure.listing(names).encode()
    # Handbags belong to no outfit. Their cloths can be dyed like any other.
    entries[directory+'handbags.bin'],names=handbags.encode();entries[directory+'handbags.png']=picture=materials.encoded(handbags.sheet());letters=handbags.letters()
    entries[directory+'surfaces.txt']+=(letters+' handbags\n').encode();entries[directory+'components.txt']+=handbags.listing(names,components.tiles(picture,handbags.MATERIALS,letters)).encode()
    # New work on the two oldest gowns. It lies on their own pictures.
    entries[directory+'renewal.bin'],names=renewal.encode();entries[directory+'components.txt']+=renewal.listing(names).encode()
    entries.update(chamber.files(content))
    entries['assets/finest_fashion/armor/wood.png']=materials.encoded(timber.sheet())
    entries['assets/finest_fashion/textures/item/mannequin.png']=materials.encoded(timber.icon())
    for name,image in armory.pictures().items():entries['assets/finest_fashion/armor/'+name]=materials.encoded(image)
    for name,(data,png,_,_) in content.items():
        entries[directory+name+'.bin']=data
        entries[directory+name+'.png']=png
    entries=slim(entries)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        jar=Path(tmp)/'working.jar'
        with ZipFile(jar,'w',compression=ZIP_DEFLATED) as z:
            for key,value in sorted(entries.items()):
                info=ZipInfo(key,(2026,12,22,0,0,0))
                z.writestr(info,value,compress_type=ZIP_DEFLATED,compresslevel=6)
        with ZipFile(jar) as z:
            if z.testzip() or any(z.read(k)!=v for k,v in entries.items()):raise ValueError('Corrupt output')
            required=[p.stem+'.class' for p in (ROOT.parent/'source/src/main/java/dev/finestfashion').glob('*.java')]+['Wardrobe$Part.class']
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
def together(jobs):
    """Independent checks, each in its own folder. The first failure still stops the release."""
    with ThreadPoolExecutor(4) as pool:
        return [f.result() for f in [pool.submit(*job) for job in jobs]]
# Corners of both shoes, of the fan with its cord, and of the fingers that close round it.
SHOES,FAN,GRIP=2792,4476,1420
def corners(file,plain):
    """All corners of one pose with their cloth. The files of Check have one head for everything, the others one for each cloth."""
    data=file.read_bytes();at=0;out=[]
    while at<len(data):
        n,_,cloth=struct.unpack_from('>iii',data,at);at+=24 if plain else 12
        out+=[(cloth,data[at+32*k:at+32*k+32]) for k in range(n)];at+=36*n
    return out
def same_but_shoes(a,b):
    """The gown, the hair, the face and the body are where they always were. Three things may differ: the shoes, because 2.1 stands and walks anew (in a crouch the old JAR has none), and since 2.1.1 the fan and the hand closed round it.
    The new wrists turn the hands by another path, which rounds the last digit differently, so a hundredth of a pixel counts as the same place."""
    if len(b)-len(a) not in (0,SHOES):return False
    u,v=(np.frombuffer(b''.join(d for _,d in q),'>f4').reshape(-1,8) for q in (a,b));ca,cb=(np.array([c for c,_ in q]) for q in (a,b))
    far=lambda p,q:np.abs(p[:,:3]-q[:,:3]).max(1)>.01
    if len(a)<len(b):
        # The shoes were put in where the rest starts to match from behind.
        n=len(a);other=np.where(far(u,v[-n:]))[0];k=other[-1]+1 if len(other) else 0;v=np.concatenate((v[:k],v[k+SHOES:]));cb=np.concatenate((cb[:k],cb[k+SHOES:]))
    if (ca!=cb).any():return False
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

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(required=True,dest='action')
    for name in ['build','validate','export']:
        p=commands.add_parser(name);p.add_argument('files',nargs='*' if name=='build' else '+',type=Path)
        if name=='build':p.add_argument('--quick',action='store_true',help='only the checks that take seconds')
        if name!='validate':p.add_argument('-o','--output',type=Path,default=ROOT/'build'/('candidate.jar' if name=='build' else 'export'))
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
            foundation.check()
            cl=compile_sources(work)
            demo=package(collect([ROOT/'examples/fit.json',ROOT/'examples/pin.json']),cl,work/'sample.jar')
            launch(demo,cl,work/'sample','WardrobeCheck')
            compare(work,cl,package({},cl,work/'empty.jar',frozen=True))
            print('All offline checks passed.')
        else:
            foundation.check()
            cl=compile_sources(work)
            content=collect(args.files or [ROOT/"outfits/vv2/winter.json",ROOT/"outfits/vv3/rose.json",ROOT/"outfits/pe1/emerald.json",ROOT/"outfits/pv2/celestial.json",ROOT/"outfits/pv3/accused.json",ROOT/"outfits/sv1/empress.json",ROOT/"outfits/rc1/couturiere.json",*(ROOT/f"outfits/to1/{n}.json" for n in GALA),*(ROOT/f"outfits/cw1/{n}.json" for n in COUTURE+WINTER),*(ROOT/f"outfits/ad1/{n}.json" for n in MODERN)])
            jar=package(content,cl,work/'candidate.jar')
            if args.quick:
                # Whoever only wants the JAR has no use for the long pose comparisons. A release runs them all.
                together([(launch,jar,cl,work/'probe','WardrobeCheck','-Dprobe=true'),(launch,jar,cl,work/'server','ServerCheck'),(launch,jar,cl,work/'timber','TimberCheck')])
                package(content,cl,args.output);return
            jobs=[(launch,jar,cl,work/'probe','WardrobeCheck','-Dprobe=true'),(launch,jar,cl,work/'arm','ArmCheck'),(launch,jar,cl,work/'look','LookCheck','-Dgame=.'),(launch,jar,cl,work/'timber','TimberCheck'),(launch,jar,cl,work/'server','ServerCheck')]
            jobs+=[(launch,jar,cl,work/f'hair{i}','HairCheck',f'-Dshare={i}',f'-Dof=6') for i in range(6)]
            jobs+=[(launch,jar,cl,work/f'gait{i}','GaitCheck',f'-Dshare={i}',f'-Dof=6') for i in range(6)]
            jobs+=[(launch,jar,cl,work/f'armor{i}','ArmorCheck',f'-Dshare={i}',f'-Dof=6') for i in range(6)]
            jobs+=[(launch,jar,cl,work/f'knee{i}','KneeCheck',f'-Dshare={i}',f'-Dof=6') for i in range(6)]
            jobs+=[(launch,jar,cl,work/f'bag{i}','HandbagCheck',f'-Dshare={i}',f'-Dof=6') for i in range(6)]
            jobs+=[(launch,jar,cl,work/f'atelier{i}','AtelierCheck',f'-Dshare={i}/4') for i in range(4)]
            if 'winter' in content:jobs.append((launch,jar,cl,work/'winter','WinterWardrobeTest'))
            if 'rose' in content:jobs.append((launch,jar,cl,work/'rose','RoseCheck'))
            if 'emerald' in content:jobs.append((launch,jar,cl,work/'emerald','PenelopeCheck'))
            if 'celestial' in content:jobs.append((launch,jar,cl,work/'celestial','CelestialCheck'))
            if 'accused' in content:jobs.append((launch,jar,cl,work/'accused','AccusedCheck'))
            if 'empress' in content:jobs.append((launch,jar,cl,work/'empress','EmpressCheck'))
            if 'couturiere' in content:jobs.append((launch,jar,cl,work/'couturiere','CouturiereCheck'))
            jobs+=[(launch,jar,cl,work/n,'GalaCheck','-Dlook='+n) for n in GALA+COUTURE+WINTER if n in content]
            jobs+=[(launch,jar,cl,work/n,'ModernCheck','-Dlook='+n) for n in MODERN if n in content]
            # Obsidian Couture is archived. Build its recipe by path to restore and check it.
            if 'obsidian' in content:jobs.append((launch,jar,cl,work/'obsidian','ObsidianCheck'))
            together(jobs)
            package(content,cl,args.output)
    check_base()
if __name__=='__main__':
    # The compiler or the check has already said what is wrong.
    try:main()
    except subprocess.CalledProcessError as e:sys.exit(e.returncode or 1)
