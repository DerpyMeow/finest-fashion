"""Everything that is done to single assets: make, look at, refine, check, approve, retire and make again.

python asset-library/engine/creation-engine/asset.py <command> ...

  list [TYPE] [--all]            assets of a type such as 5-2 or skirt. --all: also those that rest or are in work
  info ID                        name, panels, cloths, versions and who wears it
  new TYPE "Name" [--like ID]    takes the next number and opens a folder in pending. --like: starts as a copy
  edit ID                        opens an approved asset again, for its next version
  export ID[-VERSION] [-o DIR]   OBJ, MTL, pictures and panels.json for a 3D program. Pending ones go to their work folder
  import ID [DIR]                reads such a folder back into a pending asset
  recipe ID FILE                 makes a pending asset with the generators from a recipe
  check ID                       what is wrong with it, and what to look at
  fit ID --why TEXT [--beside ID|TYPE] [--move X Y Z] [--size X Y Z] [--turn X Y Z]
                                 a change of place and size beside another asset. Without numbers the rule is taken out
  approve ID --note TEXT         gives a pending asset its next version and moves it to storage
  drop ID                        closes the work on a next version. The approved one stays as it is
  retire ID --heir ID --note TEXT   takes an approved asset out of the game. Saved looks get the heir
  restore ID                     brings an asset that rests back to storage
  measures                       writes reference-material/asset-creation/measures.md from the approved assets
  reproduce ID|all               makes it again from its recipe and compares. With --all also what rests

Coordinates are model pixels, 16 to a block. In the OBJ file y points up and she looks towards positive z, as 3D programs expect."""
from pathlib import Path
import argparse,datetime,shutil,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'other-engine'))
from assetlib import *
import library_check
SPARE='work'

def say(*x):print(*x,flush=True)
def stop(x):raise SystemExit(x)
def kind_of(text):
    if text in TYPES:return text
    for k,v in TYPES.items():
        if text.lower() in (v['slot'],v['type']):return k
    stop(f'{text} is no type. Types: '+', '.join(f"{k} {v['type']}" for k,v in TYPES.items()))
def entry(r,ident,*states):
    k,n,_=parse(ident);i=f'{k}-{n}'
    if i not in r['assets']:stop(f'The registry does not know {i}')
    e=r['assets'][i]
    if states and e['status'] not in states:stop(f"{i} is {e['status']}, not {' or '.join(states)}")
    return i,e
def store(r):
    r['assets']={k:r['assets'][k] for k in sorted(r['assets'],key=order)};write_json(REGISTRY,r)
def work_folder(ident):return place(ident,PENDING)
def draft(asset):
    """Writes a pending asset. It has no version yet."""
    folder=work_folder(asset.id);folder.mkdir(parents=True,exist_ok=True)
    for f in folder.glob(asset.id+'*'):
        if f.is_file():f.unlink()
    asset.facts.pop('version',None)
    for n,b in files(asset,asset.id).items():(folder/n).write_bytes(b)

# ---------------------------------------------------------------------- 3D programs
def export(asset,folder):
    """One object for each panel, one material for each cloth, quads. What OBJ cannot say stands in panels.json."""
    folder.mkdir(parents=True,exist_ok=True);lines=['mtllib asset.mtl'];at=1
    for p in asset.panels:
        lines.append('o '+p.name);v=p.vertices.astype(float)
        lines+=['v %.7g %.7g %.7g'%(x,-y,-z) for x,y,z in v[:,:3]]+['vt %.8g %.8g'%(u,1-w) for u,w in v[:,3:5]]+['vn %.6g %.6g %.6g'%(a,-b,-c) for a,b,c in v[:,5:]];last=None
        for q in p.faces.astype(int):
            c=asset.cloths[p.cloth[q[0]]].name
            if c!=last:lines.append('usemtl '+c);last=c
            q=list(dict.fromkeys(q.tolist()));lines.append('f '+' '.join('%d/%d/%d'%((i+at,)*3) for i in q))
        at+=len(v)
    (folder/'asset.obj').write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    (folder/'asset.mtl').write_text(''.join(f'newmtl {c.name}\nKd 1 1 1\nmap_Kd {c.name}.png\n'+(f'map_d {c.name}.png\n' if (c.pixels[...,3]<255).any() else '') for c in asset.cloths),encoding='utf8',newline='\n')
    for c in asset.cloths:(folder/(c.name+'.png')).write_bytes(png(c.pixels))
    write_json(folder/'panels.json',dict(panels=[{k:v for k,v in dict(name=p.name,bone=BONE_NAMES[p.bone],see_through=p.alpha,motion=dict(zip(MOTION,(round(x,6) for x in p.motion))),effect={128:'twinkle',64:'streamer'}.get(p.effect),worn=p.when or None).items() if v is not None} for p in asset.panels],
        cloths=[dict(name=c.name,fabric=c.fabric) for c in asset.cloths]))
def tones(pixels):
    """Typical and light color of a cloth, for the swatches of the salon."""
    n=pixels.shape[0];m=max(1,n//64);t=pixels[m:n-m,m:-m].reshape(-1,4).astype(float);t=t[t[:,3]>127] if (t[:,3]>127).any() else t;y=t[:,:3]@[.299,.587,.114];lo,mid,hi=np.quantile(y,[.35,.65,.93])
    h=lambda c:'%02x%02x%02x'%tuple(int(x+.5) for x in c);return h(t[(y>=lo)&(y<=mid),:3].mean(0)),h(t[y>=hi,:3].mean(0))
def cloth_of(name,pixels,fabric,quarters=False):
    """fabric: one letter, or four for a cloth that is sewn from quarters. Each quarter is dyed by itself, also if all four are the same fabric (quarters)."""
    if len(set(fabric))==1 and quarters:s=pixels.shape[0]//2;return Cloth(name,pixels,fabric[0],[[100+q,f'{name}_{q+1}',*tones(pixels[q//2*s:q//2*s+s,q%2*s:q%2*s+s])] for q in range(4)])
    if len(set(fabric))==1:return Cloth(name,pixels,fabric[0],[[0,name,*tones(pixels)]])
    s=pixels.shape[0]//2;return Cloth(name,pixels,fabric,[[100+q,f'{name}_{q+1}',*tones(pixels[q//2*s:q//2*s+s,q%2*s:q%2*s+s])] for q in range(4)])
def motion_of(m):
    """Seven numbers, or the name of a motion in presets/motion.json with the heights between which it grows."""
    if isinstance(m,dict) and 'like' in m:
        named=json.loads((CREATION/'presets/motion.json').read_text(encoding='utf8'));return [*named[m['like']],m['start'],m['end']]
    return [m[k] for k in MOTION]
def bring(ident,name,folder):
    """Reads asset.obj, panels.json and the pictures."""
    facts=json.loads((folder/'panels.json').read_text(encoding='utf8'));P=[];T=[];N=[];panels={};at=None;cloth=None
    for number,line in enumerate((folder/'asset.obj').read_text(encoding='utf8').splitlines(),1):
        a=line.partition('#')[0].split()
        if not a:continue
        if a[0]=='v':P.append([float(x) for x in a[1:4]])
        elif a[0]=='vt':T.append([float(x) for x in a[1:3]])
        elif a[0]=='vn':N.append([float(x) for x in a[1:4]])
        elif a[0]=='o' or a[0]=='g' and at is None:at=re.sub(r'\.\d+$','',a[1]);panels.setdefault(at,dict(v=[],f=[],c=[],seen={}))
        elif a[0]=='usemtl':cloth=re.sub(r'\.\d+$','',a[1])
        elif a[0]=='f':
            if len(a) not in(4,5):stop(f'asset.obj line {number}: a face with {len(a)-1} corners. Only triangles and quads are possible')
            if at is None:at='panel';panels[at]=dict(v=[],f=[],c=[],seen={})
            q=panels[at];face=[]
            for corner in a[1:]:
                i=[int(x) if x else 0 for x in corner.split('/')]+[0,0];pick=lambda l,k:l[k-1] if k>0 else l[k] if k<0 else None;p,t,n=pick(P,i[0]),pick(T,i[1]),pick(N,i[2])
                if t is None:stop(f'asset.obj line {number}: no place on the cloth. Unwrap the panel {at} first')
                key=(tuple(p),tuple(t),tuple(n) if n else len(q['v']),cloth)
                if key not in q['seen']:q['seen'][key]=len(q['v']);q['v'].append([p[0],-p[1],-p[2],t[0],1-t[1],*([n[0],-n[1],-n[2]] if n else [0,0,0])]);q['c'].append(cloth)
                face.append(q['seen'][key])
            q['f'].append((face+face[-1:])[:4])
    known={p['name']:p for p in facts['panels']};names=[c['name'] for c in facts['cloths']];out=[]
    if set(panels)!=set(known):stop(f'asset.obj has the objects {sorted(panels)}, panels.json names {sorted(known)}. Both must be the same')
    for n,d in known.items():
        q=panels[n];v=np.array(q['v'],float);f=np.array(q['f'],int);bad=sorted({str(c) for c in q['c']}-set(names))
        if bad:stop(f'The panel {n} uses {", ".join(bad)}, which panels.json does not name as a cloth')
        # Corners without a normal get the one of their faces.
        flat=np.linalg.norm(v[:,5:],axis=1)<.5
        if flat.any():
            w=np.cross(v[f[:,2],:3]-v[f[:,0],:3],v[f[:,3],:3]-v[f[:,1],:3]);t=f[:,2]==f[:,3];w[t]=np.cross(v[f[t,1],:3]-v[f[t,0],:3],v[f[t,2],:3]-v[f[t,0],:3]);s=np.zeros((len(v),3))
            for k in range(4):np.add.at(s,f[:,k],w)
            v[flat,5:]=s[flat]
        v[:,5:]/=np.maximum(np.linalg.norm(v[:,5:],axis=1,keepdims=True),1e-9)
        out.append(Panel(n,BONES[d['bone']],v,f,[names.index(c) for c in q['c']],d.get('see_through',False),motion_of(d['motion']),{'twinkle':128,'streamer':64}.get(d.get('effect'),0),d.get('worn')))
    cloths=[cloth_of(c['name'],pixels((folder/(c['name']+'.png')).read_bytes()),c['fabric']) for c in facts['cloths']];return Asset(ident,name,out,cloths)
def figure(ident,name,spec):
    """Another figure: the body of the one it is made from, carried by its measures. See generators/figures.py."""
    from generators import figures
    a=load(spec['figure']);return Asset(ident,name,[Panel(p.name,p.bone,figures.carried(spec['measures'],p.bone,p.vertices),p.faces,p.cloth,p.alpha,p.motion,p.effect,p.when) for p in a.panels],a.cloths,measures=spec['measures'],traits=spec.get('traits',[]))
def dented(p,dents):
    """Cloth of the lower body laid closer to it where a layer above would be pierced. Each dent: direction in degrees (0 is in front, 90 at x>0), height,
    half width in degrees, half height and depth in pixels. compatibility-engine/layers.py finds them. Front and lining go together, so cloth stays as thick."""
    if not dents:return p
    p=np.array(p,float);r=np.hypot(p[:,0],p[:,2]);a=np.degrees(np.arctan2(p[:,0],-p[:,2]));go=np.zeros(len(p))
    for at,y,wide,high,deep in dents:
        d=np.hypot(((a-at+180)%360-180)/wide,(p[:,1]-y)/high);k=np.clip(2-d,0,1);go=np.maximum(go,deep*k*k*(3-2*k))
    k=np.maximum(.2,1-go/np.maximum(r,1e-6));p[:,0]*=k;p[:,2]*=k;return p
def carried(got,spec):
    """What a recipe does with finished panels, as [(name, vertices)]. 'shift' carries a panel elsewhere: outwards on both sides, down and back, in pixels.
    A fourth number is its size, seen from its top."""
    for n,v in got:
        d=spec.get('shift',{}).get(n)
        if not d:continue
        if len(d)>3:
            top=v[:,1].min();side=np.sign(v[:,0]);mid=[np.mean((np.abs(v[:,k]) if k==0 else v[:,k])[v[:,1]<top+.3]) for k in(0,2)]
            v[:,0]=side*(mid[0]+(np.abs(v[:,0])-mid[0])*d[3]);v[:,1]=top+(v[:,1]-top)*d[3];v[:,2]=mid[1]+(v[:,2]-mid[1])*d[3]
        v[:,0]+=np.sign(v[:,0])*d[0];v[:,1]+=d[1];v[:,2]+=d[2]
def recut(panels,cloths,spec):
    """'recloth' gives the quads of one cloth above a height another one: [[from, to, height]]. It must be in the asset already. A cloth nobody uses then goes."""
    names=[c.name for c in cloths]
    for old,new,low in spec.get('recloth',[]):
        for p in panels:
            f=np.array(p.faces).astype(int);c=np.array(p.cloth);m=(c[f[:,0]]==names.index(old))&(p.vertices[f][:,:,1].mean(1)<low)
            if not m.any():continue
            own,at=np.unique(f[m],return_inverse=True);f[m]=len(c)+at.reshape(-1,4);v=np.concatenate([p.vertices,p.vertices[own]]);c=np.concatenate([c,np.full(len(own),names.index(new),c.dtype)])
            used,at=np.unique(f,return_inverse=True);p.vertices=v[used];p.cloth=c[used];p.faces=at.reshape(-1,4).astype(np.asarray(p.faces).dtype)
    worn=sorted({int(k) for p in panels for k in np.unique(p.cloth)})
    if spec.get('recloth'):
        for p in panels:p.cloth=np.searchsorted(worn,p.cloth)
        cloths[:]=[cloths[k] for k in worn]
    return panels
def changed(ident,name,spec):
    """An approved version with a change that needs no generator. 'base' names the version, as in 4-1-2-1."""
    a=load(spec['base']);a.id=ident;a.name=name
    for p in a.panels:p.vertices=np.array(p.vertices)
    carried([(p.name,p.vertices) for p in a.panels],spec);recut(a.panels,a.cloths,spec);return Asset(ident,name,a.panels,a.cloths)
def baked(ident,name,spec):
    """An asset from pieces of a recipe: pieces, materials and profiles as in engine/creation-engine/outfits."""
    if 'figure' in spec:return figure(ident,name,spec)
    if 'base' in spec:return changed(ident,name,spec)
    import tempfile
    from generators import build
    bones={p.get('bone') or 'body' for p in spec['pieces']};full=dict(id='one_asset',materials={k:{a:b for a,b in m.items() if a!='like'} for k,m in spec['materials'].items()},tile=spec.get('tile',512),grid=spec.get('grid',True),replace=sorted(bones&{'boots','fan','handle'}),profiles=spec.get('profiles',{}),pieces=spec['pieces'],budget=250000,**({'surfaces':spec['surfaces']} if spec.get('surfaces') else {}))
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'one_asset.json'
        for p in full['pieces']:
            if 'file' in p:shutil.copy(CREATION/Path(spec['recipe']).parent/p['file'],t)
        f.write_text(json.dumps(full),encoding='utf8');spec_=build.load(f);_,data,sheet,parts,_=build.make(f);letters=build.fabrics(f)
    _,ps=read_container(data);sheet=pixels(sheet);mats=list(spec_['materials']);side=4 if len(mats)>4 else 2 if len(mats)>1 else 1;s=sheet.shape[0]//side;out=[];used=set();got=[]
    for p,q in zip(parts,ps):v,t=to_local(q['v'],side);got.append((p.id,q,v,t));used|=set(np.unique(t).tolist())
    # Closed eyes lie on no panel. The mod takes them from the picture when a wearer blinks.
    used=sorted(used)+[t for t,m in enumerate(mats) if m in('blink','closed_eyes') and t not in used];cloths=[]
    for t in used:
        x,y=t%side,t//side;fabric=''.join(letters[int((y+(b+.5)/2)*8/side)*8+int((x+(a+.5)/2)*8/side)] for b in(0,1) for a in(0,1)) if len(letters)==64 else letters
        # 'like' takes the cloth of another asset as it is, so both share one place in the file of an outfit.
        like=spec['materials'][mats[t]].get('like')
        cloths.append(Cloth(mats[t],*(lambda c:(c.pixels,c.fabric,c.colors))(next(c for c in load(like[0]).cloths if c.name==like[1]))) if like else cloth_of(mats[t],sheet[y*s:y*s+s,x*s:x*s+s],fabric,'cells' in spec['materials'][mats[t]]))
    for n,q,v,t in got:v[:,:3]=dented(v[:,:3],spec.get('dents',{}).get(n,[]))
    carried([(n,v) for n,_,v,_ in got],spec)
    seen={}
    for n,q,v,t in got:
        seen[n]=seen.get(n,0)+1;out.append(Panel(n if seen[n]==1 else f'{n}_{seen[n]}',q['bone'],v,q['f'],np.array([used.index(i) for i in np.asarray(t).ravel()]).reshape(np.shape(t)),q['alpha'],q['motion'],q['effect'],spec.get('worn',{}).get(n)))
    return Asset(ident,name,recut(out,cloths,spec),cloths)

# ---------------------------------------------------------------------- what to look at
def region(kind):
    """The room the approved assets of a type take, for each bone: lowest and highest x, y and z in model pixels."""
    out={}
    for i,e in registry()['assets'].items():
        if e['status']!='approved' or parse(i)[0]!=kind:continue
        with np.load(home(i)/(i+'.npz')) as z:
            for p in json.loads((home(i)/(i+'.json')).read_text(encoding='utf8'))['panels']:
                v=z[p['name']+'.vertices'][:,:3];a,b=out.get(p['bone'],(v.min(0),v.max(0)));out[p['bone']]=np.minimum(a,v.min(0)),np.maximum(b,v.max(0))
    return out
def remarks(a):
    """Nothing here is an error. It is what differs from the approved assets of the same type."""
    out=[];room=region(a.kind);quads=sum(len(p.faces) for p in a.panels)
    for p in a.panels:
        b=BONE_NAMES[p.bone]
        if not room:continue
        if b not in room:out.append(f'{p.name} hangs on the bone {b}. Approved ones use {", ".join(sorted(room))}');continue
        lo,hi=room[b];v=p.vertices[:,:3]
        for k,n in enumerate('xyz'):
            if v[:,k].min()<lo[k]-.5 or v[:,k].max()>hi[k]+.5:out.append(f'{p.name} reaches from {v[:,k].min():.1f} to {v[:,k].max():.1f} in {n}. Approved ones stay between {lo[k]:.1f} and {hi[k]:.1f}')
        e=np.sort(p.faces.astype(int),axis=1);lone=int((e[:,0]==e[:,2]).sum()+(e[:,1]==e[:,3]).sum())
        if lone:out.append(f'{p.name} has {lone} faces without area')
        w=np.cross(v[p.faces[:,2]]-v[p.faces[:,0]],v[p.faces[:,3]]-v[p.faces[:,1]]);n=p.vertices[p.faces][:,:,5:].mean(1);against=float(((w*n).sum(1)<0).mean())
        if against>.5:out.append(f'{p.name}: {against:.0%} of the faces look against their normals. Check that they point outward')
    arms={p.bone for p in a.panels}&{3,4}
    if len(arms)==1:out.append('Only one arm is covered')
    if quads>30000:out.append(f'{quads:,} quads. A whole outfit has 40,000 to 60,000')
    for c in a.cloths:
        if c.pixels.shape[0]<512:out.append(f'The cloth {c.name} is only {c.pixels.shape[0]} pixels wide. 512 is usual')
        if (c.pixels[...,3]<255).any() and not any(p.alpha for p in a.panels if (p.cloth==[x.name for x in a.cloths].index(c.name)).any()) and c.fabric not in '.o':out.append(f'The cloth {c.name} has holes, but no panel is see_through')
    return out
# ---------------------------------------------------------------------- commands
README='''# {id} {name}

{status}

Say here what it is, which picture or idea it follows, which parts are seen on the reference and which are your own additions, and how it was made. Whoever refines it later has only this and the files.
'''
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('command');p.add_argument('what',nargs='*');p.add_argument('--all',action='store_true')
    for n in('like','note','why','heir'):p.add_argument('--'+n)
    p.add_argument('--beside',default='*');p.add_argument('-o','--output',type=Path)
    for n in('move','size','turn'):p.add_argument('--'+n,nargs=3,type=float)
    o=p.parse_args();r=registry();A=r['assets'];w=o.what;today=datetime.date.today().isoformat();c=o.command
    need=dict(info=1,new=2,edit=1,export=1,recipe=2,check=1,fit=1,approve=1,drop=1,retire=1,restore=1,reproduce=1);need['import']=1
    if c not in('list','measures') and c not in need:stop(__doc__)
    if len(w)<need.get(c,0):stop(f'{c} needs more words. See --help')
    if c=='list':
        only=kind_of(w[0]) if w else None
        for i,e in A.items():
            if (only is None or parse(i)[0]==only) and (o.all or e['status']=='approved'):say(f"{i:10} {e['name']:44} {'' if e['status']=='approved' else e['status']+' '}{', '.join(e['presets'])}")
    elif c=='measures':measures()
    elif c=='info':
        i,e=entry(r,w[0]);say(dumps(dict(id=i,**e)));a=load(i) if (home(i)/(i+'.json')).is_file() else stop('It has no files.');say(home(i).relative_to(ROOT).as_posix())
        for q in a.panels:say(f'  panel {q.name:22} on {BONE_NAMES[q.bone]:9} {len(q.faces):6} quads{"  see-through" if q.alpha else ""}{"  worn "+str(q.when) if q.when else ""}')
        for q in a.cloths:say(f'  cloth {q.name:22} fabric {q.fabric}  {q.pixels.shape[1]} pixels')
    elif c=='new':
        k=kind_of(w[0]);n=r['next'].setdefault(k,1);i=f'{k}-{n}'
        if any(parse(j)[0]==k and e['name']==w[1] and e['status']!='unintegrated' for j,e in A.items()):stop(f'There is already a {TYPES[k]["type"]} called {w[1]}')
        r['next'][k]=n+1;A[i]=dict(name=w[1],version=0,status='pending',source=TYPES[k]['slot'],form='',presets=[]);folder=place(i,PENDING);(folder/SPARE).mkdir(parents=True);(folder/'reproduce').mkdir()
        write_json(folder/'specific-fittings/fittings.json',dict(asset=i,rules=[],panels=[]));(folder/'reproduce/README.md').write_text(README.format(id=i,name=w[1],status='In work.'),encoding='utf8',newline='\n')
        if o.like:a=load(o.like);a.id=i;a.name=w[1];a.facts=dict(like=o.like);draft(a);export(a,folder/SPARE)
        store(r);say(i,'is reserved:',folder.relative_to(ROOT).as_posix())
    elif c=='edit':
        i,e=entry(r,w[0],'approved');folder=place(i,PENDING)
        if folder.exists():stop(f'{i} is in work already: {folder}')
        a=load(i);a.facts['next']=e['version']+1;draft(a);shutil.copytree(home(i)/'reproduce',folder/'reproduce');shutil.copytree(home(i)/'specific-fittings',folder/'specific-fittings');export(a,folder/SPARE);say('Version',e['version']+1,'of',i,'can be made in',folder.relative_to(ROOT).as_posix())
    elif c=='export':
        a=load(w[0],PENDING if place(w[0],PENDING).is_dir() and parse(w[0])[2] is None else None);f=o.output or (place(w[0],PENDING)/SPARE if place(w[0],PENDING).is_dir() else LIBRARY/'engine/build/export'/w[0]);export(a,f);say(f)
    elif c in('import','recipe'):
        i,e=entry(r,w[0]);folder=place(i,PENDING)
        if not folder.is_dir():stop(f'{i} is not in work. Begin with new or edit')
        old=load(i,PENDING).facts if (folder/(i+'.json')).is_file() else {}
        if c=='import':a=bring(i,e['name'],Path(w[1]) if len(w)>1 else folder/SPARE)
        else:spec=json.loads(Path(w[1]).read_text(encoding='utf8'));a=baked(i,e['name'],spec);write_json(folder/'reproduce/recipe.json',spec)
        a.facts={k:v for k,v in old.items() if k in('switch','origin','traits','like','next')}|({'measures':spec['measures']} if c=='recipe' and 'measures' in spec else {})
        # What the mod must know about a piece, such as the height of its heels, may be named in its recipe.
        if c=='recipe' and 'traits' in spec:a.facts.pop('traits',None);a.facts.update({'traits':spec['traits']} if spec['traits'] else {})
        faults=library_check.shape(a)
        if faults:stop(f'{i} was not changed:\n'+'\n'.join(faults))
        draft(a);say(i,'was read:',len(a.panels),'panels,',sum(len(q.faces) for q in a.panels),'quads')
        for x in remarks(a):say('  look at',x)
    elif c=='check':
        i,e=entry(r,w[0]);root=PENDING if place(i,PENDING).is_dir() else None;a=load(i,root);bad=library_check.shape(a);say(f'{i} {a.name}: {len(a.panels)} panels, {sum(len(q.faces) for q in a.panels):,} quads, {len(a.cloths)} cloths{", the version in work" if root else ""}')
        for x in bad:say('  WRONG  ',x)
        for x in remarks(a):say('  look at',x)
        if bad:raise SystemExit(1)
        say('  It can be used.')
    elif c=='fit':
        i,e=entry(r,w[0],'approved','pending');f=(place(i,PENDING) if place(i,PENDING).is_dir() else home(i))/'specific-fittings/fittings.json';d=json.loads(f.read_text(encoding='utf8'));d['rules']=[x for x in d['rules'] if x.get('beside','*')!=o.beside];new={k:getattr(o,k) for k in('move','size','turn') if getattr(o,k)}
        if o.beside!='*' and o.beside not in TYPES and o.beside not in A:stop(f'{o.beside} is no asset and no type')
        if new:
            if not o.why:stop('Say with --why what the rule solves')
            d['rules'].append(dict(beside=o.beside,**new,why=o.why))
        write_json(f,d);say(dumps(d['rules']))
    elif c=='approve':
        i,e=entry(r,w[0],'pending','approved');folder=place(i,PENDING);o.note or stop('Say with --note what this version is or changes')
        if not (folder/(i+'.json')).is_file():stop(f'There is nothing in {folder}')
        a=load(i,PENDING);bad=library_check.shape(a)
        if bad:stop('It cannot be approved:\n'+'\n'.join(bad))
        v=e['version']+1;a.facts={k:x for k,x in a.facts.items() if k!='next'};save(a,v);target=place(i)
        for n in('reproduce','specific-fittings'):
            if (target/n).is_dir():shutil.rmtree(target/n)
            shutil.copytree(folder/n,target/n)
        e.update(version=v,status='approved');e.setdefault('history',{})[str(v)]=f'{today}: {o.note}';shutil.rmtree(folder);store(r);say(f'{i}-{v} is approved. Build the JAR and look at it in the game')
    elif c=='drop':
        i,e=entry(r,w[0],'approved');folder=place(i,PENDING);folder.is_dir() or stop(f'{i} is not in work');shutil.rmtree(folder);say('The work on',i,'is closed')
    elif c=='retire':
        i,e=entry(r,w[0],'approved');h,he=entry(r,o.heir or stop('Name who takes its place with --heir'),'approved');o.note or stop('Say with --note why')
        if e['presets']:stop(f"{', '.join(e['presets'])} still wear it")
        if parse(h)[0]!=parse(i)[0]:stop('The heir must be of the same type')
        target=place(i,UNINTEGRATED);target.parent.mkdir(parents=True,exist_ok=True);shutil.move(place(i),target);e['status']='unintegrated';e.setdefault('history',{})['rests']=f'{today}: {o.note}'
        f=OTHERS/'retired.json';d=json.loads(f.read_text(encoding='utf8'));import assemble;source=next((q['id'] for q in assemble.presets() if h in [x for y in q['wears'].values() for x in y.values()]),assemble.key_of(h));d+=[dict(id=x,title=e['name'],heirs=[source]) for x in(i,assemble.key_of(i))]
        f.write_text('[\n'+',\n'.join(' '+json.dumps(x,ensure_ascii=False) for x in d)+'\n]\n',encoding='utf8',newline='\n');store(r);say(i,'rests now. Its number is never given again')
    elif c=='restore':
        i,e=entry(r,w[0],'unintegrated');target=place(i);target.parent.mkdir(parents=True,exist_ok=True);shutil.move(place(i,UNINTEGRATED),target);e['status']='approved';store(r)
        f=OTHERS/'retired.json';d=[x for x in json.loads(f.read_text(encoding='utf8')) if x['id'] not in(i,'a'+i.replace('-','_'))];f.write_text('[\n'+',\n'.join(' '+json.dumps(x,ensure_ascii=False) for x in d)+'\n]\n',encoding='utf8',newline='\n');say(i,'is back in storage')
    elif c=='reproduce':
        if w[0]!='all':raise SystemExit(0 if again(w[0]) else 1)
        from concurrent.futures import ProcessPoolExecutor
        ids=[i for i,e in A.items() if (o.all or e['status']=='approved') and e['source']!='slender' and (home(i)/'reproduce/recipe.json').is_file()]
        with ProcessPoolExecutor(6) as pool:done=dict(zip(ids,pool.map(quietly,ids)))
        for x in done.values():
            if 'the same again' not in x:say(x)
        n=sum('the same again' in x for x in done.values());say(f'{n} of {len(ids)} assets with a recipe are made the same again');raise SystemExit(0 if n==len(ids) else 1)
def measures():
    """How large the approved assets are, for whoever designs the next one."""
    out=['# Measures of the approved assets','','Written by `asset.py measures`. Do not edit it by hand.','','Model pixels, 16 to a block. x grows to her left, y downward, z backward. The top of the head is at y -8, the shoulders are at 0, the waist is near 9.5 and the ground is at 24. Each line is the room that all approved assets of a type take together on one bone, so a new one that stays inside it has a place that is known to work. The left and right arm have their own bones, and their coordinates already include the shoulder.','','| Type | Bone | x | y | z | Assets | Quads: middle, most | Cloths, most | Picture |','|---|---|---|---|---|---|---|---|---|'];rows={}
    for i,e in registry()['assets'].items():
        if e['status']!='approved':continue
        d=json.loads((home(i)/(i+'.json')).read_text(encoding='utf8'))
        with np.load(home(i)/(i+'.npz')) as z:
            for p in d['panels']:
                v=z[p['name']+'.vertices'][:,:3];r=rows.setdefault((parse(i)[0],p['bone']),dict(lo=v.min(0),hi=v.max(0),n={}));r['lo']=np.minimum(r['lo'],v.min(0));r['hi']=np.maximum(r['hi'],v.max(0));r['n'][i]=r['n'].get(i,0)+len(z[p['name']+'.faces'])
        t=rows.setdefault(('cloth',parse(i)[0]),dict(n=0,s=set()));t['n']=max(t['n'],len(d['cloths']))
        for c in d['cloths']:
            with open(home(i)/f"{i}_{c['name']}.png",'rb') as f:t['s'].add(int.from_bytes(f.read(20)[16:20],'big'))
    for k in TYPES:
        for (a,b),r in sorted((x for x in rows.items() if x[0][0]==k),key=lambda x:x[0]):
            n=sorted(r['n'].values());c=rows['cloth',k];s=sorted(c['s']);out.append(f"| {k} {TYPES[k]['type'].replace('-',' ')} | {b} | "+' | '.join(f"{r['lo'][q]:.1f} to {r['hi'][q]:.1f}" for q in range(3))+f" | {len(n)} | {n[len(n)//2]:,}, {n[-1]:,} | {c['n']} | {s[0]}{'' if len(s)==1 else f' to {s[-1]}'} |")
    out+=['','Jackets have no line, because the three of 2.1 rest in `unintegrated`. Their files show the room of a jacket.','','Named points for recipes stand in `engine/creation-engine/presets/anchors.json`:','','| Anchor | Bone | x, y, z |','|---|---|---|']+[f"| {k} | {v[0]} | {', '.join('%g'%x for x in v[1:])} |" for k,v in json.loads((CREATION/'presets/anchors.json').read_text(encoding='utf8')).items()]
    f=LIBRARY/'reference-material/asset-creation/measures.md';f.write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n');say(f)
def quietly(ident):
    import contextlib,io
    with contextlib.redirect_stdout(io.StringIO()) as t:
        try:again(ident)
        except BaseException as e:print(ident,'FAILED',type(e).__name__,e)
    return t.getvalue().strip()
def again(ident):
    """Bakes the recipe of an asset and compares it with what is stored."""
    f=home(ident)/'reproduce/recipe.json'
    if not f.is_file():say(ident,'has no recipe. Read its reproduce/README.md');return None
    a=load(ident);b=baked(a.id,a.name,json.loads(f.read_text(encoding='utf8')));mine={}
    for p in b.panels:mine.setdefault((len(p.vertices),len(p.faces),p.bone),[]).append(p)
    worst=0;missing=[]
    for p in a.panels:
        near=[np.abs(p.vertices[:,:3]-q.vertices[:,:3]).max() for q in mine.get((len(p.vertices),len(p.faces),p.bone),[]) if (q.faces==p.faces).all()]
        if near:worst=max(worst,float(min(near)))
        else:missing.append(p.name)
    cloth={c.digest() for c in b.cloths};other=[c.name for c in a.cloths if c.digest() not in cloth and c.name not in('blink','closed_eyes')]
    good=not missing and worst<2e-3 and not other
    say(f'{ident} {a.name}: '+('the same again' if good else 'DIFFERENT')+f', largest distance {worst:.5f} pixels'+(f', panels not found: {missing}' if missing else '')+(f', other cloth: {other}' if other else ''));return good
if __name__=='__main__':main()
