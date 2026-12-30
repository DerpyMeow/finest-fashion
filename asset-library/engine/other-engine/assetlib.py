"""The asset library as files: identities, geometry, cloth, versions and the registry. Everything else in the engine uses this module.

An asset is worn in one of the 29 places of a figure. Its identity is group-type-number, for example 5-2-7, and stays its own for ever.
A version adds a fourth number: 5-2-7-1. In the folder of an asset lie

  5-2-7.json          name, panels, cloths and motion
  5-2-7.npz           the panels: vertices, faces and the cloth of every vertex
  5-2-7_<cloth>.png   one picture for each cloth
  versions/5-2-7-1/   the same files of every version, named with the version
  specific-fittings/  fittings.json: changes of place and size beside certain other assets
  reproduce/          how it was made, and what is needed to make it again

Coordinates are model pixels: 16 to a block, x to her left, y down from the shoulder line, z to her back. Pictures are read from their upper left corner."""
from pathlib import Path
import hashlib,io,json,re,shutil,struct,sys,zlib
import numpy as np
LIBRARY=Path(__file__).resolve().parents[2];ROOT=LIBRARY.parent
CREATION,COMPATIBILITY,OTHER=(LIBRARY/'engine'/n for n in ('creation-engine','compatibility-engine','other-engine'))
for p in (OTHER,COMPATIBILITY,CREATION):
    if str(p) not in sys.path:sys.path.insert(0,str(p))
from generators import pack

STORAGE,PENDING,UNINTEGRATED,OTHERS,FORMAT,PRESETS=(LIBRARY/n for n in ('asset-storage','pending/pending-assets','unintegrated/assets','other','asset-library-formatting','full-outfit-presets'))
REGISTRY=FORMAT/'registry.json';PRESET_DATA=OTHERS/'preset-data'
# Folder of the group, then its types: folder and the name of the place in the mod.
GROUPS=(('character',(('base-model-shape','body'),('face','face'),('hair','hair'))),
    ('headwear',(('hats','headwear'),('veils','veil'),('earrings','earrings'))),
    ('upper-body',(('bodice','bodice'),('collar','collar'),('necklace','necklace'),('waist','waist'),('ornament','ornament'))),
    ('arms',(('sleeves','sleeves'),('gloves','gloves'))),
    ('lower-body',(('underskirt','underskirt'),('skirt','skirt'),('overskirt','overskirt'),('drapery','drapery'))),
    ('outerwear',(('stole','stole'),('jacket','jacket'))),
    ('decorations',(('flourish','flourish'),('bow','bow'),('ribbons','ribbons'))),
    ('handheld',(('handpiece','handpiece'),('fan','fan'),('handbag','handbag'),('umbrella','umbrella'))),
    ('finishing',(('shoes','shoes'),('hosiery','hosiery'),('nails','nails'))))
TYPES={f'{g+1}-{t+1}':dict(folder=f'{group}/{folder}',slot=slot,group=group,type=folder) for g,(group,types) in enumerate(GROUPS) for t,(folder,slot) in enumerate(types)}
BY_SLOT={v['slot']:k for k,v in TYPES.items()}
BONES=dict(face=0,head=1,body=2,left=3,right=4,skirt=5,fringe=6,hair=7,overskirt=8,capelet=9,boots=12,fan=16,handle=17,rope=18,hood=19,handbag=20,umbrella=21)
BONE_NAMES={v:k for k,v in BONES.items()}
MOTION=('mass','stiffness','drag','flex','flutter','start','end')
IDENTITY=re.compile(r'([1-9])-([1-9])-([1-9][0-9]*)(?:-([1-9][0-9]*))?')

def parse(ident):
    """group-type and number and version of an identity. The version is None if it is not named."""
    m=IDENTITY.fullmatch(ident)
    if not m or f'{m[1]}-{m[2]}' not in TYPES:raise ValueError(f'{ident} is no asset ID. It reads group-type-number, or group-type-number-version')
    return f'{m[1]}-{m[2]}',int(m[3]),int(m[4]) if m[4] else None
def order(ident):return tuple(int(x) for x in ident.split('-'))
def place(ident,root=STORAGE):
    kind,number,_=parse(ident);return Path(root)/TYPES[kind]['folder']/f'{kind}-{number}'
def home(ident):
    """Where an asset lies now: in storage, set aside or in work."""
    for root in (STORAGE,UNINTEGRATED,PENDING):
        if place(ident,root).is_dir():return place(ident,root)
    raise FileNotFoundError(f'There is no folder for {ident}')
def registry():return json.loads(REGISTRY.read_text(encoding='utf8'))
def write_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(dumps(data)+'\n',encoding='utf8',newline='\n')
def dumps(data,indent=1):
    """Readable JSON that keeps short lists on one line."""
    s=json.dumps(data,ensure_ascii=False,indent=indent)
    return re.sub(r'\[\s+([^\[\]{}]*?)\s+\]',lambda m:'['+re.sub(r'\s*\n\s*',' ',m[1])+']',s)

class Panel:
    """One mesh of an asset. vertices: x y z in model pixels, u v on its own cloth, normal. cloth: number of the cloth of every vertex."""
    def __init__(self,name,bone,vertices,faces,cloth,alpha=False,motion=(1,.3,.32,0,0,0,8),effect=0,when=None,extra=None):
        self.name,self.bone,self.vertices,self.faces,self.cloth,self.alpha,self.motion,self.effect,self.when,self.extra=name,bone,np.asarray(vertices,'<f4'),np.asarray(faces,'<u2'),np.asarray(cloth,'u1'),bool(alpha),tuple(float(x) for x in motion),effect,when or {},extra
class Cloth:
    """pixels: height, width, 4. fabric: how light falls on it, one letter for each quarter. colors: typical and light, for the swatches."""
    def __init__(self,name,pixels,fabric,colors=()):self.name,self.pixels,self.fabric,self.colors=name,pixels,fabric,tuple(tuple(c) for c in colors)
    def digest(self):return hashlib.sha256(repr(self.pixels.shape).encode()+self.pixels.tobytes()).hexdigest()[:16]
class Asset:
    def __init__(self,ident,name,panels,cloths,**facts):self.id,self.name,self.panels,self.cloths,self.facts=ident,name,panels,cloths,facts
    @property
    def kind(self):return parse(self.id)[0]

_small={}
def png(p):
    """Only the row filters that numpy can undo at once, so the whole library is read in seconds."""
    if p.shape[2]==4 and (p[...,3]==255).all():p=p[...,:3]
    h,w,k=p.shape;a=np.zeros_like(p);a[:,1:]=p[:,:-1];b=np.zeros_like(p);b[1:]=p[:-1];F=[p,p-a,p-b];cost=np.stack([np.minimum(f.astype("i2"),256-f.astype("i2")).sum((1,2)) for f in F]);best=cost.argmin(0)
    rows=b"".join(bytes([t])+F[t][i].tobytes() for i,t in enumerate(best));q=zlib.compressobj(9,zlib.DEFLATED,15,9,zlib.Z_FILTERED);body=q.compress(rows)+q.flush();ch=lambda t,d:struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d))
    return b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,{3:2,4:6}[k],0,0,0))+ch(b"IDAT",body)+ch(b"IEND",b"")
def pixels(data):
    p=pack.pixels(data)[1];return p if p.shape[2]==4 else np.dstack((p,np.full(p.shape[:2],255,"u1")))
def _png(pixels):
    key=hashlib.sha256(repr(pixels.shape).encode()+pixels.tobytes()).digest()
    if key not in _small:_small[key]=png(pixels)
    return _small[key]
def _npz(panels):
    out={}
    for p in panels:
        out[p.name+'.vertices']=p.vertices;out[p.name+'.faces']=p.faces;out[p.name+'.cloth']=p.cloth
        if p.extra is not None:out[p.name+'.extra']=np.asarray(p.extra)
    b=io.BytesIO();np.savez_compressed(b,**out);return b.getvalue()
def files(asset,stem):
    """The files of one version, by name."""
    names=[p.name for p in asset.panels]
    if len(names)!=len(set(names)):raise ValueError(f'{stem}: two panels have the same name')
    panels=[]
    for p in asset.panels:
        d=dict(name=p.name,bone=BONE_NAMES[p.bone],see_through=p.alpha,motion=dict(zip(MOTION,(round(float(x),9) for x in p.motion))),vertices=len(p.vertices),faces=len(p.faces))
        if p.effect:d['effect']={128:'twinkle',64:'streamer'}[p.effect]
        if p.when:d['worn']=p.when
        panels.append(d)
    data=dict(id=stem,name=asset.name,**({} if asset.id is None else dict(type=TYPES[asset.kind]['type'],place=TYPES[asset.kind]['slot'])),**asset.facts,panels=panels,
        cloths=[dict(name=c.name,file=f'{stem}_{c.name}.png',fabric=c.fabric,**({'colors':[list(x) for x in c.colors]} if c.colors else {})) for c in asset.cloths])
    return {stem+'.json':(dumps(data)+'\n').encode(),stem+'.npz':_npz(asset.panels),**{f'{stem}_{c.name}.png':_png(c.pixels) for c in asset.cloths}}
def save(asset,version,root=STORAGE):
    """Writes a version, and makes it the current one. An existing version is never changed."""
    folder=place(asset.id,root);kept=folder/'versions'/f'{asset.id}-{version}'
    if kept.exists():raise FileExistsError(f'{asset.id}-{version} exists. A version is never changed, make the next one')
    kept.mkdir(parents=True)
    for n,b in files(asset,f'{asset.id}-{version}').items():(kept/n).write_bytes(b)
    present(asset.id,folder,asset,version)
def present(ident,folder,asset,version):
    for f in folder.glob(ident+'*'):
        if f.is_file():f.unlink()
    asset.facts['version']=version
    for n,b in files(asset,ident).items():(folder/n).write_bytes(b)
def load(ident,root=None):
    """An asset as it is now, or one version if the identity names it."""
    kind,number,version=parse(ident);base=f'{kind}-{number}';folder=place(ident,root) if root else home(ident)
    return read_files(folder/'versions'/ident if version else folder,ident,base)
def read_files(folder,ident,base=None):
    data=json.loads((folder/(ident+'.json')).read_text(encoding='utf8'));panels=[];cloths=[]
    with np.load(folder/(ident+'.npz')) as z:
        for p in data.pop('panels'):
            n=p['name'];panels.append(Panel(n,BONES[p['bone']],z[n+'.vertices'],z[n+'.faces'],z[n+'.cloth'],p['see_through'],[p['motion'][k] for k in MOTION],{'twinkle':128,'streamer':64}.get(p.get('effect'),0),p.get('worn'),z[n+'.extra'] if n+'.extra' in z else None))
    for c in data.pop('cloths'):cloths.append(Cloth(c['name'],pixels((folder/c["file"]).read_bytes()),c['fabric'],c.get('colors',())))
    data.pop('id');name=data.pop('name');data.pop('type',0);data.pop('place',0);return Asset(base,name,panels,cloths,**data)

# ---------------------------------------------------------------------- the files of the mod
def read_container(data):
    """Header and panels of an RW01 or RW02 file as the mod reads it."""
    if data[:4]==b'RW02':data=pack.unmesh(data)
    head=struct.unpack('>4sIBBH',data[:12]);out=[]
    for h,n,q,v,f in pack._walk(data):
        bone,on,off,alpha,*motion=struct.unpack('>BBBB7f',h[:32]);out.append(dict(bone=bone&63,effect=bone&192,on=on,off=off,alpha=bool(alpha),motion=motion,v=np.frombuffer(v,'>f4').reshape(-1,8),f=np.frombuffer(f,'>u2').reshape(-1,4)))
    return dict(replace=head[1],defaults=head[2],style=head[3]),out
def tiles_of(v,side):
    x,y=(np.clip((v[:,k]*side).astype(int),0,side-1) for k in (3,4));return y*side+x
def to_local(v,side):
    """From an atlas onto the cloths. Exact: a power of two and a whole number are lost nowhere."""
    t=tiles_of(v,side);r=v.astype('<f4');r[:,:3]*=16;r[:,3]=r[:,3]*side-(t%side);r[:,4]=r[:,4]*side-(t//side);return r,t
def to_atlas(v,t,side):
    r=v.astype('<f4');r[:,:3]/=16;r[:,3]=(r[:,3]+(t%side).astype('f4'))/side;r[:,4]=(r[:,4]+(t//side).astype('f4'))/side;return r.astype('>f4')
def bent(v,f):
    """The quads, each begun at the corner it is bent from: the game draws two triangles along the diagonal of the first corner.
    That is the lowest corner. A lining lies a few hundredths of a pixel behind its cloth, and whichever way its corners are counted it has to be bent along
    the same diagonal, or it comes through where the cloth is twisted. v: points in pixels."""
    f=np.asarray(f).astype(np.int64);f=np.take_along_axis(f,(np.arange(4)[None]+f.argmin(1)[:,None])%4,1)
    if len(f)<2:return f
    q=np.asarray(v)[:,:3].astype(float)[f];d=np.stack([q[:,2]-q[:,0],q[:,3]-q[:,1]]);n=np.cross(d[0],d[1]);area=np.linalg.norm(n,axis=1);n/=np.maximum(area,1e-9)[:,None];c=q.mean(1);size=np.sqrt(area/2)
    step=.3;cell=np.floor(c/step).astype(np.int64);cell-=cell.min(0)-1;wide=cell.max(0)+2;key=(cell[:,0]*wide[1]+cell[:,1])*wide[2]+cell[:,2];by=np.argsort(key,kind='stable');line=key[by];pairs=[]
    for x in(-1,0,1):
        for y in(-1,0,1):
            for z in(-1,0,1):
                at=key+(x*wide[1]+y)*wide[2]+z;lo,hi=np.searchsorted(line,at),np.searchsorted(line,at,'right');many=hi-lo;b=np.repeat(np.arange(len(f)),many)
                if not len(b):continue
                a=by[np.arange(len(b))-np.repeat(np.cumsum(many)-many,many)+np.repeat(lo,many)];k=(a<b)&(area[a]>1e-6)&(area[b]>1e-6);a,b=a[k],b[k];k=(n[a]*n[b]).sum(1)<-.8;a,b=a[k],b[k]
                gap=((c[a]-c[b])*n[a]).sum(1);side=np.linalg.norm(c[a]-c[b]-gap[:,None]*n[a],axis=1);small=np.minimum(size[a],size[b]);k=(gap>.004)&(gap<.3)&(side<.2*small)&(np.maximum(size[a],size[b])<1.3*small);pairs.append((a[k],b[k]))
    a,b=(np.concatenate(x) for x in zip(*pairs))
    if not len(a):return f
    u=d/np.maximum(np.linalg.norm(d,axis=2,keepdims=True),1e-9);cross=abs((u[0][a]*u[0][b]).sum(1))<abs((u[0][a]*u[1][b]).sum(1));a,b,cross=np.r_[a,b],np.r_[b,a],np.r_[cross,cross];turn=np.zeros(len(f),bool);first=np.arange(len(f))
    # Cloth, lining and what lies between them follow the first quad of their pile.
    for _ in range(99):
        k=np.flatnonzero(first[a]<first[b])
        if not len(k):break
        k=k[np.lexsort((first[a[k]],b[k]))];k=k[np.r_[True,b[k][1:]!=b[k][:-1]]];turn[b[k]]=turn[a[k]]^cross[k];first[b[k]]=first[a[k]]
    f[turn]=np.roll(f[turn],-1,1);return f
def write_container(head,panels):
    out=[struct.pack('>4sIBBH',b'RW01',head['replace'],head['defaults'],head['style'],len(panels))]
    for p in panels:out.append(struct.pack('>BBBB7fii',p['bone']|p['effect'],p['on'],p['off'],int(p['alpha']),*p['motion'],len(p['v']),len(p['f']))+p['v'].astype('>f4').tobytes()+bent(p['v'][:,:3]*16,p['f']).astype('>u2').tobytes())
    return b''.join(out)
