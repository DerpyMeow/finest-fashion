"""Puts the files of the mod together from the asset library.

The mod reads one mesh file and one picture for each outfit, as it always did. A plan in other/assembly says which panel of which asset
goes where, so the newest version of every asset is used without touching a preset. An asset that is in no preset gets a file of its own.
Every file is a job of its own. Jobs run side by side, and shelf.py keeps what they made until something they read has changed.

python asset-library/engine/other-engine/assemble.py            says what would go into the JAR
python asset-library/engine/other-engine/assemble.py compare X  compares the result with the wardrobe of a released JAR"""
import os,sys,zipfile
from concurrent.futures import ThreadPoolExecutor
import shelf,shop
from assetlib import *
# What pack.py is now, not after somebody has changed it while a build runs.
shelf.code(pack.__file__)
ASSEMBLY=OTHERS/'assembly';W='assets/finest_fashion/wardrobe/';T='assets/finest_fashion/'
class Library:
    """pending: also what is in work, to look at it in the game. Such a JAR is never released."""
    def __init__(self,pending=False):
        self.registry=registry();self.assets=self.registry['assets'];self._got={};self._brief={};self.pending=set();self.wip=pending
        if pending:
            self.pending={i for i in self.assets if (place(i,PENDING)/(i+'.json')).is_file()}
            for i in self.pending:self.assets[i]['status']='approved'
    def folder(self,ident):return place(ident,PENDING) if ident in self.pending else home(ident)
    def get(self,ident):
        READ.add('asset '+ident)
        if ident not in self._got:self._got[ident]=load(ident,PENDING if ident in self.pending else None)
        return self._got[ident]
    def facts(self,ident):
        """What stands in the JSON of an asset. Needs neither its panels nor its pictures."""
        if ident not in self._brief:self._brief[ident]=json.loads((self.folder(ident)/f'{parse(ident)[0]}-{parse(ident)[1]}.json').read_text(encoding='utf8'))
        return self._brief[ident]
    def digest(self,what):
        """Checksum of something a job read, see READ."""
        kind,name=what.split(' ',1)
        if kind=='file':return shelf.content(LIBRARY/name)
        if kind=='folder':return shelf.sha(repr([(f.name,shelf.content(f)) for f in files_in(LIBRARY/name)]).encode())
        e=self.assets.get(name,{})
        try:folder=self.folder(name)
        except FileNotFoundError:return 'none'
        return shelf.sha(repr([(f.name,shelf.content(f)) for f in files_in(folder)]+[e.get(k) for k in('name','source','form')]).encode())
    def live(self):return [k for k,v in self.assets.items() if v['status']=='approved']
# What the job that runs just now has read: 'asset 1-3-4', 'file other/...' or 'folder other/...'. Everything a job opens has to be noted here.
READ=set()
def note(path,kind='file'):READ.add(f'{kind} {Path(path).relative_to(LIBRARY).as_posix()}');return path
def files_in(folder):return sorted(Path(e.path) for e in os.scandir(folder) if e.is_file()) if Path(folder).is_dir() else []
def plan(name):return json.loads(note(ASSEMBLY/(name+'.json')).read_text(encoding='utf8'))
PENDING_PRESETS=LIBRARY/'pending/pending-outfit-presets'
def presets(pending=False):
    """Every preset in the order of the wardrobe. Those in work come last. One in work with the id of an approved preset stands in for it, to look at a change."""
    read=lambda f:{p.stem:json.loads(p.read_text(encoding='utf8')) for p in sorted(f.glob('*.json'))}
    d=read(PRESET_DATA);work=read(PENDING_PRESETS) if pending else {}
    return [work.pop(k,d[k]) for k in json.loads((OTHERS/'wardrobe-order.json').read_text(encoding='utf8')) if k in d]+list(work.values())
def rest(box):return read_files(ASSEMBLY/'rest'/box,box) if note(ASSEMBLY/'rest'/box,'folder').is_dir() else None
def at_last(cloths,side):
    """The mod looks for closed eyes in the last place. A picture without a plan of its own puts them there."""
    i=next((i for i,c in enumerate(cloths) if c.get('name') in('blink','closed_eyes')),None);last=side*side-1
    if side==1 or i is None or i==last or any('spare' in c for c in cloths) or len(cloths)>last:return cloths
    rest=cloths[:i]+cloths[i+1:];return rest+[None]*(last-len(rest))+[cloths[i]]
def sheet(lib,name,cloths,side=None):
    """The picture of a file, and where each cloth of each asset lies on it. Cloths that differ since a new version get a free place."""
    side=side or (1 if len(cloths)==1 else 4);cloths=at_last(cloths,side);at={};tiles=[None]*side*side;facts=[None]*side*side;free=[i for i,c in enumerate(cloths) if c is None or 'spare' in c]+list(range(len(cloths),side*side));late=[]
    for i,c in enumerate(cloths):
        if c is None:continue
        if 'spare' in c:tiles[i]=pixels(note(ASSEMBLY/'spares'/c['spare']).read_bytes());facts[i]=(c['name'],c.get('fabric','.'),c.get('colors',()));continue
        for ident,n in c['of']:
            x=next((x for x in lib.get(ident).cloths if x.name==n),None)
            if x is None:continue
            if tiles[i] is None:tiles[i]=x.pixels;facts[i]=(c['name'],x.fabric,x.colors)
            if x.pixels.shape==tiles[i].shape and np.array_equal(x.pixels,tiles[i]):at[ident,n]=i
            else:late.append((ident,x))
    for ident in dict.fromkeys(i for c in cloths if c for i,_ in c.get('of',())):
        for x in lib.get(ident).cloths:
            if (ident,x.name) not in at and all(q is not x for _,q in late):late.append((ident,x))
    # A cloth that no asset has any more leaves its place to the new ones.
    free+=[i for i,c in enumerate(cloths) if c and 'spare' not in c and tiles[i] is None and i not in free]
    for ident,x in late:
        same=next((i for i,t in enumerate(tiles) if t is not None and t.shape==x.pixels.shape and np.array_equal(t,x.pixels) and i not in free),None)
        if same is None:
            if not free:raise ValueError(f'{name}: the new cloth {x.name} of {ident} finds no place. A file holds sixteen cloths, see KNOWN-LIMITS in reference-material/other')
            same=free.pop(0);tiles[same]=x.pixels;facts[same]=(x.name,x.fabric,x.colors)
        at[ident,x.name]=same
    if side==1:return tiles[0],side,at,facts
    size=max(t.shape[0] for t in tiles if t is not None);full=np.zeros((side*size,side*size,4),'u1')
    for i,t in enumerate(tiles):
        if t is None:continue
        if t.shape[0]!=size:t=np.repeat(np.repeat(t,size//t.shape[0],0),size//t.shape[0],1)
        full[i//side*size:(i//side+1)*size,i%side*size:(i%side+1)*size]=t
    return full,side,at,facts
def panel(lib,ident,name):
    a=lib.get(ident);p=next((p for p in a.panels if p.name==name),None);return a,p
def placed(a,ident,p,side,at,scale=None):
    t=np.array([at[ident,c.name] if (ident,c.name) in at else 0 for c in a.cloths])[p.cloth];return to_atlas(p.vertices,t,side)
def letters(facts,side):
    if side==1:return facts[0][1]
    g=[['.']*8 for _ in range(8)]
    for i,f in enumerate(facts):
        if f:
            for q in range(4):g[i//4*2+q//2][i%4*2+q%2]=(f[1]*4 if len(f[1])==1 else f[1])[q]
    return ''.join(''.join(r) for r in g)
def swatches(facts,whole=False):
    out=[]
    for i,f in enumerate(facts):
        if f:
            for n,name,a,b in f[2]:out.append('t %d %s %s %s %s'%(99 if whole else 4*i+n if n>=100 else i,name,(f[1]*4 if len(f[1])==1 else f[1])[n-100 if n>=100 else 0],a,b))
    return out
def shared(lib,x,what):
    """The panel of an entry. Forms that share a panel must bring the same one."""
    first=None
    for ident,n in x['of']:
        a,p=panel(lib,ident,n)
        if p is None:continue
        if first is None:first=(a,ident,p)
        elif p.vertices.shape!=first[2].vertices.shape or np.abs(p.vertices-first[2].vertices).max()>2e-3:raise ValueError(f'{what}: {ident} and {first[1]} share the panel {n}, but it differs now. Give both forms their new version together, or give the panel another name in one of them')
    return first
def firsts(p):
    """Which hairstyle of an outfit is the first one, by the panels that belong to one of them only."""
    out={}
    for x in p['panels']:
        if x.get('place')=='hair' and len(x.get('of',()))==1:
            if x['on']&2:out[x['of'][0][0]]=True
            elif x['off']&2:out[x['of'][0][0]]=False
    return out
def box(lib,name):
    """Mesh file, picture, letters and listing of one outfit, of the figure or of the bags."""
    p=plan(name);full,side,at,facts=sheet(lib,name,p['cloths']);left=rest(name);out=[];lines=[('sheet ' if name in('figure','handbags') else 'outfit ')+name];known=set()
    def put(x,v,q):
        out.append(dict(bone=q.bone,effect=q.effect,on=x['on'],off=x['off'],alpha=q.alpha,motion=q.motion,v=v,f=q.faces));lines.append(f"p {len(out)-1} {x['place']} {x['name']}")
    forms={};first=firsts(p)
    def apart(x):
        """Two hairstyles of one outfit may share a panel. Once a new version changes it in one of them, or leaves it out, each brings its own."""
        a=[(h[0],panel(lib,*h)[1]) for h in x['of']];q=[p for _,p in a]
        if len(a)!=2 or x['place']!='hair' or len({i for i,_ in a}&set(first))!=2 or all(p is None for p in q) or all(p is not None for p in q) and q[0].vertices.shape==q[1].vertices.shape and np.abs(q[0].vertices-q[1].vertices).max()<=2e-3:return [x]
        return [dict(x,of=[h],on=x['on']|(2 if first[h[0]] else 0),off=x['off']|(0 if first[h[0]] else 2)) for h,p in zip(x['of'],q) if p is not None]
    for x in [y for x in p['panels'] for y in ([x] if 'rest' in x else apart(x))]:
        if 'rest' in x:
            q=next(q for q in left.panels if q.name==x['rest']);put(x,to_atlas(q.vertices,np.array(left.facts['tiles'])[q.cloth],side),q);continue
        got=shared(lib,x,name)
        for h in x['of']:known.add(tuple(h));forms.setdefault(h[0],[]).append(x)
        if got:a,ident,q=got;put(x,to_atlas(q.vertices,np.full(len(q.vertices),x['tile']),side) if 'tile' in x else placed(a,ident,q,side,at),q)
    # A new version may have more panels than the first one. They are worn like the rest of the asset.
    for ident,xs in forms.items():
        for q in lib.get(ident).panels:
            if (ident,q.name) in known or lib.assets[ident]['source'] in('hosiery','nails'):continue
            on=off=255
            for x in xs:on&=x['on'];off&=x['off']
            more=bits(q.when);on|=more[0];off|=more[1]
            put(dict(on=on,off=off,place=xs[0]['place'],name=q.name),placed(lib.get(ident),ident,q,side,at),q)
    return write_container(p['head'],out),full,letters(facts,side),lines+swatches(facts)
def old(lib,name):
    """The mesh file of the two oldest gowns."""
    out=[];left=rest(name)
    for x in plan(name)['meshes']:
        if 'rest' in x:q=next(q for q in left.panels if q.name==x['rest']);v=to_atlas(q.vertices,np.array(left.facts['tiles'])[q.cloth],4)
        else:
            a,ident,q=shared(lib,x,name);key={'2-3-1':'crimson'}.get(ident,None)
            v=to_atlas(q.vertices,lib.seat(ident)[q.cloth],lib.side(ident))
        tail=b'' if q.extra is None else q.extra.astype('>f4').tobytes();out.append(struct.pack('>ii',len(v),len(q.faces))+v.tobytes()+bent(q.vertices,q.faces).astype('>u2').tobytes()+tail)
    return b''.join(out)
def bits(when):
    on=off=0;name={'stole':8,'headwear':16,'jewelry':32,'extra':128,'gloves':4,'first hairstyle':2,'grand':1}
    for k in when.get('with',[]):on|=name[k]
    for k in when.get('without',[]):off|=name[k]
    return on,off
def single(lib,ident):
    """A file for an asset that belongs to no outfit file."""
    a=lib.get(ident);key=key_of(ident)
    if len(a.cloths)>16:raise ValueError(f'{ident} has {len(a.cloths)} cloths, sixteen fit')
    # The mod knows pictures of one cloth and of sixteen places. More than one always takes sixteen.
    full,side,at,facts=sheet(lib,key,[dict(name=c.name,of=[[ident,c.name]]) for c in a.cloths],4);slot=TYPES[a.kind]['slot'];out=[];lines=['outfit '+key]
    for p in a.panels:
        on,off=bits(p.when);out.append(dict(bone=p.bone,effect=p.effect,on=on|HABIT.get(slot,0),off=off,alpha=p.alpha,motion=p.motion,v=placed(a,ident,p,side,at),f=p.faces));lines.append(f'p {len(out)-1} {slot} {p.name}')
    return write_container(dict(replace=0,defaults=2,style=0),out),full,letters(facts,side),lines+swatches(facts)
HABIT={'gloves':4,'headwear':16,'veil':16,'earrings':32,'necklace':32,'stole':8,'handpiece':8,'jacket':8}
def settled():
    """Assets that were released with a file of their own. They keep it whoever wears them later, because saved looks name the file and count its cloths."""
    f=OTHERS/'own-files.json';return set(json.loads(f.read_text(encoding='utf8'))) if f.is_file() else set()
def exclusive(lib,p,alone,whole,own=()):
    """The assets only this preset wears, with the switches of their form: [(asset, on, off)]. What finds no place among sixteen cloths stays in a file of its own.
    A place takes all its forms from one file. Forms that no other outfit has together are therefore put in as well. whole: the forms every planned outfit has.
    lib.looks: the checksums of the cloths of every asset, by which equal cloths are known."""
    out=[];seen=[];mark={'grand':(1,0),'day':(0,1),'style1':(2,0),'style0':(0,2),'gloved':(4,0),'bare':(0,4)}
    for kind,full in sorted(p['wears'].items(),key=lambda x:order(x[0])):
        forms={f:i for f,i in full.items() if i not in own}
        if not forms or not all(i in alone for i in forms.values()) and (len(set(full.values()))<2 or (kind,full) in whole):continue
        more=list(seen)
        for i in dict.fromkeys(forms.values()):more+=[c for c in lib.looks[i] if c not in more]
        if len(more)>16:continue
        seen=more
        for form,ident in forms.items():
            on=off=0
            for part in form.split('_'):a,b=mark.get(part,(0,0));on|=a;off|=b
            out.append((ident,on|HABIT.get(TYPES[kind]['slot'],0),off))
    return out
def partly(lib,p,worn):
    """The file of a preset without a plan: only what no other outfit wears. The mod takes the rest from the files of the others."""
    key=p['id'];cloths=[]
    for ident in dict.fromkeys(i for i,_,_ in worn):
        for c in lib.get(ident).cloths:
            same=next((d for d in cloths if d['x'].pixels.shape==c.pixels.shape and np.array_equal(d['x'].pixels,c.pixels)),None)
            if same:same['of'].append([ident,c.name])
            else:cloths.append(dict(name=c.name,x=c,of=[[ident,c.name]]))
    for n in{c['name'] for c in cloths}:
        # Two different cloths may have the same name in two assets.
        for i,c in enumerate([c for c in cloths if c['name']==n][1:],2):c['name']=f'{n}{i}'
    full,side,at,facts=sheet(lib,key,cloths,4);out=[];lines=['outfit '+key+' partial']
    for ident,on,off in worn:
        a=lib.get(ident)
        for q in a.panels:
            x,y=bits(q.when);out.append(dict(bone=q.bone,effect=q.effect,on=on|x,off=off|y,alpha=q.alpha,motion=q.motion,v=placed(a,ident,q,side,at),f=q.faces));lines.append(f"p {len(out)-1} {TYPES[a.kind]['slot']} {q.name}")
    return write_container(dict(replace=0,defaults=p['defaults'],style=0),out),full,letters(facts,side),lines+swatches(facts)
def offered(e):
    """Pieces that go by a name in the mod. The first five handbags share one file, all later ones are files of their own."""
    return e['source'] in('hosiery','nails') or e['source']=='handbag' and bool(e['form'])
def key_of(ident):return 'a'+ident.replace('-','_')
# ---------------------------------------------------------------------- the jobs
HERE=Path(__file__).resolve();GENERATORS=CREATION/'generators'
def made_by(job):
    """The Python that decides how a file of the wardrobe looks, and for an outfit its light copy on the rack."""
    return shelf.code(HERE,alone=[GENERATORS/f'{n}.py' for n in('racks','core','materials') if job[2].get('rack')],without=[HERE.with_name('shop.py'),HERE.with_name('shelf.py'),GENERATORS/'racks.py'])
def rack(data,full):
    """The light copy for the salon."""
    from generators import racks
    r,p=racks.copy(list(racks.panels(data)),full);b=io.BytesIO();np.savez(b,a=r[0],b=r[1],c=r[2],p=p);return shelf.piece(b.getvalue())
def drawn(full):
    """The PNG of a picture. To pack it takes ten times as long as everything else, so it is found again by its pixels, even when the job itself has to run anew."""
    job=['png',list(full.shape),hashlib.sha256(full.tobytes()).hexdigest()];by=shelf.code(pack.__file__);found=shelf.lookup(job,by,None)
    if found:return found[0]['png']
    p=shelf.piece(pack.smallest(full));shelf.keep(job,by,{},dict(png=p),None);return p
def make(lib,kind,name,given):
    """One job: the pieces it makes, and what else is known then."""
    pieces={};told={}
    if kind=='cloths':
        told['cloths']=[hashlib.sha256(repr(c.pixels.shape).encode()+c.pixels.tobytes()).hexdigest() for c in lib.get(name).cloths]
    elif kind=='picture':
        p=plan('pictures')[name];full,side,at,facts=sheet(lib,name,p['cloths']);pieces['png']=drawn(full)
        told=dict(lines=[('sheet ' if side==1 else 'outfit ')+name]+swatches(facts,side==1),seat=[[i,n,t,side] for (i,n),t in at.items()])
    elif kind=='old':
        seated(lib,given);pieces['bin']=shelf.piece(old(lib,name))
    elif kind=='renewal':
        seated(lib,given);r=plan('renewal');out=[];li=['sheet renewal']
        for x in r['panels']:
            a,ident,q=shared(lib,x,'renewal');out.append(dict(bone=q.bone,effect=q.effect,on=x['on'],off=x['off'],alpha=q.alpha,motion=q.motion,v=to_atlas(q.vertices,lib.seat(ident)[q.cloth],4),f=q.faces));li.append(f"p {len(out)-1} {x['place']} {x['name']}")
        pieces['bin']=shelf.piece(pack.mesh(write_container(r['head'],out)));told['lines']=li
    else:
        data,full,l,li=box(lib,name) if kind=='box' else single(lib,name) if kind=='single' else partly(lib,given['p'],given['worn'])
        with ThreadPoolExecutor(2) as pool:
            picture=pool.submit(drawn,full);pieces['bin']=shelf.piece(pack.mesh(data))
            if given.get('rack'):pieces['rack']=rack(data,full)
            pieces['png']=picture.result()
        told=dict(letters=l,lines=li)
    return pieces,told
def seated(lib,seat):
    lib.seat=lambda i:np.array([seat[i][c.name][0] for c in lib.get(i).cloths]);lib.side=lambda i:next(iter(seat[i].values()))[1]
_library={}
def work(job):
    """Runs in a process of its own and keeps its library for the next job."""
    kind,name,given,pending=job
    if pending not in _library:_library[pending]=Library(pending)
    lib=_library[pending];READ.clear()
    # The outfits share few assets, so a library that keeps them all would only fill the memory.
    if len(lib._got)>60:lib._got.clear()
    pieces,told=make(lib,kind,name,given);return {k:p.facts() for k,p in pieces.items()},told,sorted(READ)
def build(lib=None,only=None,pending=False):
    """name in the JAR -> finished file, as bytes or as a piece of the shelf, and the light copies of the outfits for the racks of the salon.
    only: the outfits to put in. An empty one leaves what all outfits share."""
    lib=lib or Library(pending);pics=plan('pictures');order_=presets(pending);files={};letters_=[];lines=[];content={};desk=shop.Shop(lib,made_by,work)
    # One look at every file decides what has to be made. Reading them side by side saves most of the time.
    shelf.contents([f for i in lib.live() for f in files_in(lib.folder(i))]+[f for f in ASSEMBLY.rglob('*') if f.is_file()])
    old_two=('violet','crimson');planned_=lambda p:p['id'] not in old_two and (ASSEMBLY/(p['id']+'.json')).is_file()
    ids=[p['id'] for p in order_ if planned_(p) and (only is None or p['id'] in only)]
    mixed=sorted({i for p in order_ if not planned_(p) and p['id'] not in old_two for f in p['wears'].values() for i in f.values()},key=order) if only is None else []
    flat=desk.ask([('picture',k,{}) for k in pics]);looks=desk.ask([('cloths',i,{}) for i in mixed]);boxes=desk.ask([('box',n,{'rack':n in ids}) for n in ids+['figure','handbags']])
    def put(n,pieces,told,hung=False):
        files[W+n+'.bin']=pieces['bin'];files[W+n+'.png']=pieces['png'];letters_.append(f"{told['letters']} {n}");lines.extend(told['lines'])
        if hung:content[n]=pieces['rack']
    seat={}
    for (key,p),(pieces,told) in zip(pics.items(),flat()):
        files[T+'textures/'+p['file']]=pieces['png'];lines+=told['lines']
        for ident,n,t,side in told['seat']:seat.setdefault(ident,{})[n]=(t,side)
    lib.looks={i:told['cloths'] for i,(_,told) in zip(mixed,looks())}
    sat=lambda name,key:{i:seat[i] for i in sorted({h[0] for x in plan(name)[key] for h in x.get('of',())}) if i in seat}
    seats=desk.ask([('old',n,sat(n,'meshes')) for n in('vespers','crimson')]+[('renewal','renewal',sat('renewal','panels'))])
    # Mixed presets have no plan. What only they wear lies in files of its own.
    planned={*ids,'renewal','vespers','crimson','figure','handbags'};plans=[json.loads(f.read_text(encoding='utf8')) for f in ASSEMBLY.glob('*.json') if f.stem in planned];inside={h[0] for d in plans for x in d.get('panels',[])+d.get('meshes',[]) for h in x.get('of',())}|{i for p in order_ if p['id'] in planned or p['id'] in('violet','crimson') for f in p['wears'].values() for i in f.values() if i not in lib.pending}
    dressed={i for p in order_ for f in p['wears'].values() for i in f.values()};own=settled()|{k for k in inside if k not in dressed and lib.assets[k]['status']=='approved' and not offered(lib.assets[k])};alone=[k for k in lib.live() if (k in own or k not in inside) and lib.assets[k]['source']!='body' and not offered(lib.assets[k])]
    if only is not None:alone=[]
    many={i for i in alone if len({(k,*sorted(f.items())) for q in order_ for k,f in q['wears'].items() if i in f.values()})>1};habits={};whole=[(k,f) for q in order_ if q['id'] in planned or q['id'] in('violet','crimson') for k,f in q['wears'].items()];mix=[]
    for p in order_:
        if p['id'] in planned or p['id'] in('violet','crimson') or not alone:continue
        worn=exclusive(lib,p,[i for i in alone if i not in many and i not in own],whole,own)
        if not worn:continue
        n=p['id'];mix.append(('partly',n,dict(p=dict(id=n,defaults=p['defaults']),worn=[list(x) for x in worn],rack=True)));taken={i for i,_,_ in worn};alone=[i for i in alone if i not in taken or i in own]
        # Another preset that wears the same in the same forms borrows it from this file.
        whole+=[(k,f) for k,f in p['wears'].items() if set(f.values())<=taken]
        habits[n]={t for i in taken for t in lib.facts(i).get('traits',[])}
    mixes=desk.ask(mix);singles=desk.ask([('single',i,{}) for i in alone]);boxed=boxes()
    for n,(pieces,told) in zip(ids,boxed):put(n,pieces,told,True)
    for (_,n,_),(pieces,told) in zip(mix,mixes()):put(n,pieces,told,True)
    for ident,(pieces,told) in zip(alone,singles()):put(key_of(ident),pieces,told)
    for n,(pieces,told) in zip(('figure','handbags'),boxed[len(ids):]):put(n,pieces,told)
    a,b,(pieces,told)=seats();files[T+'vespers.bin']=a[0]['bin'];files[T+'crimson.bin']=b[0]['bin'];files[W+'renewal.bin']=pieces['bin'];lines+=told['lines']
    desk.close();print(f'{desk.kept} files of the wardrobe are as they were, {desk.new} made anew',flush=True)
    files[W+'index.txt']=''.join(n+'\n' for n in ids).encode();files[W+'surfaces.txt']=''.join(l+'\n' for l in letters_).encode();files[W+'components.txt']=('\n'.join(lines)+'\n').encode()
    files[W+'presets.txt']=''.join('|'.join([p['id'],str(p['person']),p['title'],str(p['defaults']),*p['hair'],p['mood'],' '.join(dict.fromkeys([*p.get('traits',[]),*sorted(habits.get(p['id'],()))])),*([tints(p)] if p.get('dyes') else [])])+'\n' for p in order_).encode()
    rows=[];lone=set(alone)
    for p in order_:
        for kind,forms in sorted(p['wears'].items(),key=lambda x:order(x[0])):
            for form,ident in forms.items():rows.append(f"{ident}|{p['id']}|{TYPES[kind]['slot']}|{form}|{lib.assets[ident]['name']}"+(f"||{key_of(ident)}" if ident in lone else f"||{p['lent'][ident]}" if ident in p.get('lent',{}) else ''))
    for k,v in lib.assets.items():
        if v['status']=='approved' and offered(v):rows.append(f"{k}|{v['form']}|{v['source']}||{v['name']}")
    for ident in alone:rows.append(f"{ident}|{key_of(ident)}|{TYPES[parse(ident)[0]]['slot']}||{lib.assets[ident]['name']}|{' '.join(lib.facts(ident).get('traits',[]))}")
    files[W+'figures.txt']=figures(lib);files[W+'assets.txt']=('\n'.join(rows)+'\n').encode();files[W+'fittings.txt']=fittings(lib,order_);files[W+'retired.txt']=''.join('|'.join((r['id'],r['title'],' '.join(r['heirs'])))+'\n' for r in json.loads((OTHERS/'retired.json').read_text(encoding='utf8'))).encode()
    return files,content
def tints(p):return ';'.join(k+':'+','.join(f"{n}={c.lstrip('#')}" for n,c in d.items()) for k,d in p['dyes'].items())
def figures(lib):
    """One line for each figure: asset | name | habits | seven measures | body | arm | leg. All but the first are a map from it, see Stature."""
    out=[];row=lambda r:' '.join('%g'%x for x in r)
    for i in sorted((i for i in lib.live() if parse(i)[0]=='1-1'),key=order):
        f=lib.facts(i);m=f.get('measures');line=[i,lib.assets[i]['name'],' '.join(f.get('traits',[]))]
        if m:line+=[row(m[k] for k in('axis','limb','head','neck','out','foot','tall'))]+[','.join(map(row,m[k])) for k in('body','arm','leg')]
        out.append('|'.join(line))
    return ''.join(l+'\n' for l in out).encode()
def fittings(lib,order_=()):
    """One line for each rule: asset | other | move | size | turn. The other is an asset, a type or an outfit."""
    out=[]
    def line(ident,r):return '|'.join([ident,r.get('beside','*'),*(' '.join('%g'%v for v in r.get(k,d)) for k,d in(('move',(0,0,0)),('size',(1,1,1)),('turn',(0,0,0))))])
    for ident in lib.live():
        f=lib.folder(ident)/'specific-fittings/fittings.json'
        if f.is_file():out+=[line(ident,r) for r in json.loads(f.read_text(encoding='utf8'))['rules']]
    for p in order_:out+=[line(r['asset'],dict(r,beside='preset '+p['id'])) for r in p['adjustments']]
    return ''.join(l+'\n' for l in out).encode()
def listed(a,c):
    """Lines that are new or gone, without those of the outfits that were set aside."""
    gone={p.stem for p in (LIBRARY/'unintegrated/preset-data').glob('*.json')};keep=[];on=True
    for l in a:
        w=l.split()
        if w and w[0] in('outfit','sheet'):on=w[1] not in gone
        if w and on and w[-1] not in gone:keep.append(l)
    A,C=set(a),set(c);return ['new '+l for l in c if l not in A]+['gone '+l for l in keep if l not in C]
def compare(jar):
    """Every mesh, picture and list of the approved outfits against a released JAR."""
    z=zipfile.ZipFile(jar);files,_=build();wrong=[];exact=0
    for n,b in files.items():
        if n.endswith(('presets.txt','assets.txt','fittings.txt','retired.txt','figures.txt')):continue
        o=z.read(n);b=b if isinstance(b,bytes) else b.bytes()
        if o==b:exact+=1;continue
        if n.endswith('.bin'):
            o,b=(pack.unmesh(x) if x[:4]==b'RW02' else x for x in(o,b))
            if o==b:exact+=1;continue
            if n.startswith(W):
                (h,a),(k,c)=read_container(o),read_container(b);d=[max(np.abs(x['v']-y['v']).max() if x['v'].shape==y['v'].shape else 9,0 if np.array_equal(x['f'],y['f']) and all(x[i]==y[i] for i in('bone','effect','on','off','alpha','motion')) else 9) for x,y in zip(a,c)];wrong.append((n,h==k,len(a)==len(c),float(max(d)),sum(x>0 for x in d)))
            else:wrong.append((n,'differs'))
        elif n.endswith('.png'):
            p,b=pixels(o),pixels(b)
            if np.array_equal(p,b):exact+=1
            else:wrong.append((n,'picture',p.shape,b.shape,int((p!=b).any(2).sum()) if p.shape==b.shape else -1))
        else:
            a,c=[x.decode().splitlines() for x in(o,b)];miss=listed(a,c)
            if miss:wrong.append((n,len(miss),miss[:6]))
            else:exact+=1
    return exact,wrong
if __name__=='__main__':
    if sys.argv[1:2]==['compare']:
        e,w=compare(sys.argv[2]);print(e,'files the same');[print('differs',*x) for x in w]
    else:
        f,_=build();print(len(f),'files')
