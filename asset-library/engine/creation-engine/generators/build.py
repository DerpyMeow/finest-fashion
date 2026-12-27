from pathlib import Path
from zipfile import ZipFile
from dataclasses import dataclass
import re,json,struct,math
from importlib import import_module
import numpy as np
from .core import obj,join,Mesh
from .patterns import patterns
from .materials import atlas
from .surfaces import letters
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[2]
BASE=ROOT/'baseline/Rudbeckia-VV1.4-Forge-1.20.1.jar'
BONES=dict(face=0,head=1,body=2,left=3,right=4,skirt=5,fringe=6,hair=7,overskirt=8,capelet=9,boots=12,fan=16,handle=17,rope=18,hood=19,handbag=20,umbrella=21)
# 64 is the fan, which is no part of a recipe's defaults. extra is one more optional piece of an outfit.
FLAGS=dict(grand=1,hair=2,gloves=4,outer=8,hat=16,veil=32,extra=128)
# Couture entries read the same mask byte as two three-way selectors and four accessories.
# Plain train and raised hood are the zero values. A selector never holds both of its bits.
COUTURE=dict(extended=1,runway=2,lowered=4,removed=8,gloves=16,tears=32,necklace=64,earrings=128)
TAILORED=('sapphire','porcelain','rosempress','reverie','rosarium','nocturne','verdant','mourning','winterwear','coiffure','salonstyles','suits','soiree','bridal')
def states(couture):
    return [s for s in range(256) if s&3!=3 and s&12!=12] if couture else [s for s in range(256) if not s&64]
def read(p):
    return json.loads(Path(p).read_text(encoding='utf8'))
def character(who):
    """A person by name. Those of outfits that rest are found too."""
    from . import RESTING
    p=ROOT/"characters"/(valid(who)+".json");return p if p.is_file() else RESTING/"characters"/p.name
def valid(name):
    if not re.fullmatch('[a-z][a-z0-9_]{0,39}',name):raise ValueError('Bad id '+str(name))
    return name
def mask(keys,flags=FLAGS):
    return sum(flags[k] for k in set(keys))
def templates():
    with ZipFile(BASE) as jar:data=jar.read('assets/rudbeckia/crimson.bin')
    result={};pos=0
    for slot in (2,3,4,5,8,12,1,6,7,9,10,13,14,15,16,17,18,19,20,21,22):
        n,q=struct.unpack_from('>ii',data,pos);pos+=8
        v=np.frombuffer(data,'>f4',n*8,pos).reshape(-1,8).astype(float);pos+=n*32
        f=np.frombuffer(data,'>u2',q*4,pos).reshape(-1,4).astype(int);pos+=q*8
        if slot==18:pos+=12*n
        v[:,:3]*=16;v[:,3:5]=(v[:,3:5]*4)%1
        result[slot]=Mesh(v,f)
    if pos!=len(data):raise ValueError('Unknown VV1.4 asset layout')
    return result

@dataclass
class Panel:
    id:str
    bone:int
    mesh:Mesh
    on:int
    off:int
    transparent:bool
    motion:list
    effect:int=0
    def encode(self,grid=False):
        v=self.mesh.vertices.copy();v[:,:3]/=16
        # Even steps instead of noise in the last digits halve the file. The largest shift is 0.0003 model pixels and 1/64 texel.
        if grid:
            step=np.array([32768.]*3+[65536.]*2+[1024.]*3);v=np.round(v*step)/step+0.
        return (struct.pack('>BBBB7fii',self.bone|self.effect,self.on,self.off,int(self.transparent),
                *self.motion,len(v),len(self.mesh.faces))+v.astype('>f4').tobytes()+self.mesh.faces.astype('>u2').tobytes())

def load(file):
    """A recipe with its character filled in."""
    spec=read(file)
    if "character" in spec:
        who=valid(spec.pop("character"))
        profile=read(character(who))
        # Character owns the face and both hairstyles. The end tiles are a blink pair.
        if "hairstyle" in spec:
            hair=read(character(spec.pop("hairstyle")))
            # A profile that names its hair materials keeps its whole foundation. Hair is only added.
            allowed=profile.get("hair",("berry","wine"))
            for key, material in hair.get("materials",{}).items():
                if key not in allowed or key not in profile["materials"]:raise ValueError("Invalid hair material "+key)
                profile["materials"][key]=material
            profile["pieces"]=[p for p in profile["pieces"] if "hair" in profile or p["bone"]=="face"]+hair["pieces"]
        mats=profile["materials"].copy()
        blink=mats.pop("blink")
        if set(mats).intersection(spec["materials"]) or "blink" in spec["materials"]: raise ValueError("Character material collision")
        spec["materials"]={**mats,**spec["materials"],"blink":blink}
        spec["pieces"]=profile["pieces"]+spec["pieces"]
        spec["replace"]=list(dict.fromkeys(profile["replace"]+spec["replace"]))
        spec["profiles"]=profile["profiles"]|spec.get("profiles",{})
        if len(spec["materials"])!=16 or next(iter(mats))!="portrait":raise ValueError("Face profile requires a 4x4 atlas")
    return spec

def fabrics(file):
    spec=load(file)
    return letters(spec['materials'],spec.get('surfaces'))

def make(file):
    file=Path(file).resolve()
    spec=load(file);name=valid(spec['id'])
    controls=spec.pop('controls',None)
    if controls not in (None,'couture'):raise ValueError('Unknown controls '+str(controls))
    couture=controls=='couture';flags=COUTURE if couture else FLAGS
    unknown=spec.keys()-{'id','materials','tile','replace','defaults','profiles','anchors','pieces','fur_grip','budget','grid','notes','surfaces'}
    if unknown:raise ValueError('Unknown outfit keys '+str(unknown))
    png,uv=atlas(spec['materials'],spec.get('tile',256))
    profiles=read(ROOT/'presets/motion.json')|spec.get('profiles',{})
    anchors=read(ROOT/'presets/anchors.json')|spec.get('anchors',{})
    replaced=set(spec.get('replace',[]));default=mask(spec.get('defaults',[]),flags)
    if default not in states(couture):raise ValueError('Conflicting defaults')
    if 'handle' in replaced and 'fan' not in replaced:raise ValueError('A handle requires a fan')
    ids=set();panels=[];source=None
    for piece in spec['pieces']:
        args=piece.copy()
        ident=valid(args.pop('id'))
        if ident in ids:raise ValueError('Repeated id '+ident)
        ids.add(ident)
        try:
            kind=args.pop('kind')
            anchor=args.pop('anchor',None)
            bone,x,y,z=anchors[anchor] if anchor else (None,0,0,0)
            slot=BONES[args.pop('bone',bone)]
            offset=np.array([x,y,z])+np.array(args.pop('offset',[0,0,0]))
            scale=np.broadcast_to(np.asarray(args.pop('resize',1.),float),3)
            if not np.all(scale>0):raise ValueError('Positive scale required')
            yaw=math.radians(args.pop('yaw',0.))
            c,s=math.cos(yaw),math.sin(yaw)
            rot=np.array([[c,0,s],[0,1,0],[-s,0,c]])
            on=mask(args.pop('require',[]),flags);off=mask(args.pop('exclude',[]),flags)
            if on&off:raise ValueError('Conflicting requirements')
            profile=args.pop('motion','silk' if slot in (5,8) else 'hair' if slot in (6,7) else 'fixed')
            mass,k,drag,flex,flutter=profiles[profile]
            start,end=args.pop('span',[-3,10] if slot in (6,7) else [9.6,23.4] if slot in (5,8) else [0,8])
            motion=[mass,k,drag,flex,flutter,start,end]
            if not all(math.isfinite(v) for v in motion) or not (.25<=mass<=5 and 0<k/mass<=.75 and 0<=drag<=.88 and 0<=flex<=2 and 0<=flutter<=3 and end>start):raise ValueError('Unsafe motion range')
            effect={"none":0,"twinkle":128,"streamer":64}[args.pop("effect","none")]
            if effect==64 and slot not in (3,4):raise ValueError("Streamer needs an arm")
            if effect==128 and slot not in (2,5,8):raise ValueError("Stars need torso or skirt")
            if slot==19 and not couture:raise ValueError('Hood panels need couture controls')
            if kind in ('anok','obsidian'):
                if kind=='anok':from .anok import parts
                else:from .obsidian import parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind in TAILORED or kind not in patterns and kind not in ('template','obj','couturiere','empress','accused','celestial','penelope','emerald','rose','winter'):
                # Any module of this folder with a table called parts can be named as a kind.
                parts=import_module('.'+kind,__package__).parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind=='couturiere':
                from .couturiere import parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind=='empress':
                from .empress import parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind=='accused':
                from .accused import parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind=='celestial':
                from .celestial import parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind=='obj':
                path=(file.parent/args.pop('file')).resolve()
                if not path.is_relative_to(file.parent):raise ValueError('OBJ must be local')
                chunks=[(args.pop('material'),obj(path))]
            elif kind in ("penelope","emerald"):
                if kind=="penelope":from .penelope import parts
                else:from .emerald import parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind=="rose":
                from .rose import parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind=="winter":
                from .winter import parts
                chunks=parts[args.pop("part")](**args);args={}
            elif kind=='template':
                if source is None:source=templates()
                m=source[args.pop('slot')]
                chunks=[(args.pop('material'),Mesh(m.vertices.copy(),m.faces.copy()))]
            else:
                chunks=patterns[kind](kind,**args);args={}
            if args:raise ValueError('Unknown options '+str(list(args)))
            groups={}
            for material,m in chunks:
                origin,size,alpha=uv[material]
                v=m.check().vertices
                v[:,:3]=(v[:,:3]*scale)@rot.T+offset
                norm=(v[:,5:]/scale)@rot.T
                v[:,5:]=norm/np.linalg.norm(norm,axis=1,keepdims=True)
                v[:,3:5]=origin+size*v[:,3:5]
                groups.setdefault(alpha,[]).append(m)
            if slot==0 and (True in groups or flex!=0):raise ValueError("Faces use fixed, opaque panels")
            if slot==16 and True in groups and False in groups:
                groups[True].extend(groups.pop(False))
            if not groups:raise ValueError('No geometry')
            if effect==128 and any(len(m.faces)!=4 for group in groups.values() for m in group):
                raise ValueError("Twinkle inlays must have four quads each")
            for alpha,parts in groups.items():
                panels.append(Panel(ident,slot,join(parts).check(),on,off,alpha,motion,effect))
        except Exception as e:raise ValueError(f'{name}/{ident} ({piece.get("kind")}): {e}') from e
    if not 0<len(panels)<=512:raise ValueError('Panel count out of bounds')
    replace=sum(1<<BONES[k] for k in replaced)
    if any(12<=p.bone<18 and not (replace>>p.bone&1) for p in panels):raise ValueError('Fan, handle and boot meshes require replacement')
    worst=0
    for state in states(couture):
        visible=[p for p in panels if state&p.on==p.on and not state&p.off]
        for key in replaced:
            active=[p for p in visible if p.bone==BONES[key]]
            if not active and key not in ('hair','fringe','overskirt','hood'):raise ValueError(f'Missing replacement for {key}, mask {state}')
            if key in ('boots','fan','handle') and (len(active)!=1 or (key!='fan' and active[0].transparent)):raise ValueError('Use one panel (opaque except for fan) for '+key)
        worst=max(worst,sum(len(p.mesh.faces) for p in visible))
    if worst>min(250000,spec.get('budget',80000)):raise ValueError(f"{spec.get('id')}: {worst} quads exceed budget")
    total=sum(len(p.mesh.vertices) for p in panels)
    if total>520000:raise ValueError('Split the asset or reduce tessellation (520,000 vertices per entry)')
    result=struct.pack('>4sIBBH',b'RW01',replace,default,2 if couture else int(bool(spec.get('fur_grip',False))),len(panels))
    result+=b''.join(p.encode(spec.get('grid',False)) for p in panels)
    return name,result,png,panels,worst

def export(file,directory):
    name,data,png,panels,worst=make(file)
    directory=Path(directory)/name;directory.mkdir(exist_ok=True,parents=True)
    (directory/'panels.bin').write_bytes(data);(directory/'atlas.png').write_bytes(png)
    (directory/'cloth.mtl').write_text('newmtl fabric\nKd 1 1 1\nmap_Kd atlas.png\n')
    with (directory/'parts.obj').open('w') as f:
        f.write('mtllib cloth.mtl\nusemtl fabric\n')
        offset=1
        for i,p in enumerate(panels):
            f.write(f'o {p.id}_{i}\n')
            for x,y,z,u,w,a,b,c in p.mesh.vertices:
                f.write(f'v {x:.6f} {-y:.6f} {-z:.6f}\nvt {u:.6f} {1-w:.6f}\nvn {a:.6f} {-b:.6f} {-c:.6f}\n')
            for q in p.mesh.faces+offset:
                f.write('f '+' '.join(f'{v}/{v}/{v}' for v in q)+'\n')
            offset+=len(p.mesh.vertices)
    return directory
