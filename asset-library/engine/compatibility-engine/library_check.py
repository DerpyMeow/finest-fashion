"""Whether the asset library is whole. Takes a few seconds and runs before every build.

python asset-library/engine/compatibility-engine/library_check.py [ID ...]"""
import os,sys
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'other-engine'))
from assetlib import *
import shelf
ROOTS=dict(approved=STORAGE,unintegrated=UNINTEGRATED,pending=PENDING)
def look(job):
    """Everything about one asset that can be seen without the others."""
    ident,entry=job;bad=[];say=lambda *x:bad.append(ident+': '+' '.join(map(str,x)))
    if entry.get('nothing_stored') or entry['source']=='slender':return bad
    folder=place(ident,ROOTS[entry['status']])
    for root in ROOTS.values():
        if (place(ident,root).is_dir())!=(root==ROOTS[entry['status']]) and not (root==PENDING and entry['status']=='approved'):say('lies in the wrong place, or twice',root.name)
    if not (folder/f'{ident}.json').is_file():
        if entry['status']!='pending':say('has no files')
        return bad
    for n in('reproduce','specific-fittings/fittings.json')+(('versions',) if entry['status']!='pending' else ()):
        if not (folder/n).exists():say('misses',n)
    try:a=load(ident,ROOTS[entry['status']])
    except Exception as e:say('cannot be read:',e);return bad
    if a.name!=entry['name']:say('is called',a.name,'in its file and',entry['name'],'in the registry')
    if not re.fullmatch(r'[a-z0-9][a-z0-9_.]*',' '.join(p.name for p in a.panels).replace(' ','')):say('has a panel with a bad name')
    bad+=[f'{ident}: {x}' for x in shape(a)]
    if entry['status']!='pending':
        # The current files are the newest version, byte for byte apart from the name.
        v=entry['version'];kept=folder/'versions'/f'{ident}-{v}'
        have=sorted(int(p.name.rsplit('-',1)[1]) for p in (folder/'versions').iterdir())
        if have!=list(range(1,v+1)):say('has the versions',have,'and the registry says',v)
        for f in folder.glob(ident+'*'):
            if not f.is_file() or f.suffix=='.json':continue
            g=kept/f.name.replace(ident,f'{ident}-{v}',1)
            if not g.is_file() or g.read_bytes()!=f.read_bytes():say(f.name,'differs from version',v)
    rules=json.loads((folder/'specific-fittings/fittings.json').read_text(encoding='utf8')) if (folder/'specific-fittings/fittings.json').is_file() else dict(rules=[])
    for r in rules['rules']:
        b=r.get('beside','*')
        if b!='*' and b not in TYPES and not IDENTITY.fullmatch(b):say('has a fitting beside',b)
        if any(abs(x)>3 for x in r.get('move',())) or any(not .6<=x<=1.5 for x in r.get('size',())) or any(abs(x)>45 for x in r.get('turn',())):say('has a fitting beyond the limits: move 3, size 0.6 to 1.5, turn 45')
        if not r.get('why'):say('has a fitting without a reason')
    return bad
def shape(a):
    """What is wrong with the panels and cloths of an asset."""
    out=[];names={c.name for c in a.cloths}
    if not a.panels:out.append('has no panels')
    if len(names)!=len(a.cloths):out.append('has two cloths of one name')
    if len(a.cloths)>16:out.append(f'has {len(a.cloths)} cloths, sixteen fit into one picture')
    for c in a.cloths:
        h,w,k=c.pixels.shape
        # A cloth that lies alone on its picture may be larger and need not be square.
        alone=len(a.cloths)==1;most=2048 if alone else 1024
        if h!=w and not alone or w&(w-1) or h&(h-1) or not 16<=min(w,h)<=max(w,h)<=most or k!=4:out.append(f'cloth {c.name} is {w} by {h}. It must be square, a power of two and at most {most}')
        if len(c.fabric) not in(1,4) or set(c.fabric)-set('.svthmpgkfuolc'):out.append(f'cloth {c.name} has the unknown fabric {c.fabric}')
    for p in a.panels:
        v,f=p.vertices,p.faces;say=lambda x:out.append(f'panel {p.name} {x}')
        if not len(v) or not len(f):say('is empty');continue
        if len(v)>65535:say('has more than 65535 vertices');continue
        if f.max()>=len(v):say('names a vertex that does not exist');continue
        if not np.isfinite(v).all():say('has a value that is no number');continue
        if np.abs(v[:,:3]).max()>64:say('reaches further than four blocks. Coordinates are model pixels, 16 to a block')
        if v[:,3:5].min()<-1e-4 or v[:,3:5].max()>1.0001:say('leaves its cloth. Texture coordinates run from 0 to 1')
        if abs(np.linalg.norm(v[:,5:],axis=1)-1).max()>.01:say('has normals that are not one long')
        if p.cloth.max()>=len(a.cloths):say('uses a cloth that does not exist')
        if (p.cloth[f]!=p.cloth[f[:,:1]]).any():say('has a face on two cloths')
        m=dict(zip(MOTION,p.motion))
        if not .25<=m['mass']<=5 or not 0<m['stiffness']/m['mass']<=.75 or not 0<=m['drag']<=.88 or not 0<=m['flex']<=2 or not 0<=m['flutter']<=3 or m['end']<=m['start']:say('has an unsafe motion')
    return out
def together():
    """What only shows between assets, presets and plans."""
    r=registry();bad=[];A=r['assets'];names={}
    for i,e in A.items():
        kind,n,v=parse(i)
        if v or n>=r['next'][kind]:bad.append(f'{i} is not covered by the counter of its type')
        if e['status']!='unintegrated' and names.setdefault((kind,e['name']),i)!=i:bad.append(f"{i} and {names[kind,e['name']]} are both called {e['name']}")
    for root in ROOTS.values():
        for t,x in TYPES.items():
            for p in (root/x['folder']).glob('*-*-*') if (root/x['folder']).is_dir() else ():
                if p.is_dir() and p.name not in A:bad.append(f'{p.name} lies in {root.name}, but the registry does not know it')
    order_=json.loads((OTHERS/'wardrobe-order.json').read_text(encoding='utf8'));have={p.stem for p in PRESET_DATA.glob('*.json')}
    if set(order_)!=have:bad.append(f'wardrobe-order.json and preset-data differ: {sorted(set(order_)^have)}')
    for p in PRESET_DATA.glob('*.json'):
        d=json.loads(p.read_text(encoding='utf8'))
        for kind,forms in d['wears'].items():
            for form,i in forms.items():
                if i not in A or A[i]['status']!='approved' or parse(i)[0]!=kind:bad.append(f"{d['title']} wears {i} ({form or 'one form'}), which is no approved asset of type {kind}")
                elif kind!='1-1' and d['title'] not in A[i]['presets']:bad.append(f"{i} does not know that {d['title']} wears it")
    for x in json.loads((OTHERS/'retired.json').read_text(encoding='utf8')):
        if x['id'] in have or not x['heirs'] or x['heirs'][0] not in have and not IDENTITY.fullmatch(x['id']):bad.append(f"retired.json: {x['id']} still exists or has no heir")
    return bad
def bends():
    """The build bends a lining along the same diagonals as its cloth, whichever way its corners are counted."""
    h,w=5,6;y,x=np.mgrid[0:h,0:w].astype(float);p=np.stack([x,y,.35*np.sin(x*2+y*3)],2);n=np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1));n/=np.linalg.norm(n,axis=2,keepdims=True)
    a=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel();cloth=np.stack([a,a+w,a+w+1,a+1],1);far=(p-.03*n).reshape(-1,3);bad=[]
    for order in(np.arange(h*w),np.arange(h*w).reshape(h,w)[::-1].ravel(),np.arange(h*w).reshape(h,w)[:,::-1].ravel()):
        for turn in range(4):
            back=np.empty(h*w,int);back[order]=np.arange(h*w);f=np.concatenate([cloth,np.roll(back[cloth[:,::-1]],turn,1)+h*w]);g=bent(np.concatenate([p.reshape(-1,3),far[order]]),f)
            one=np.sort(g[:len(a),::2],1);two=np.sort(order[g[len(a):,::2]-h*w],1)
            if (one!=two).any():bad.append('a lining is bent along other diagonals than its cloth')
            if any(tuple(q) not in {tuple(np.roll(k,-i)) for i in range(4)} for q,k in zip(g,f)):bad.append('a face was turned over')
    return sorted(set(bad))
def known(job):
    """One checksum for everything look() sees of an asset: its entry, where it lies, its files, their newest version and which versions there are."""
    ident,e=job;out=[ident,json.dumps(e,sort_keys=True)]
    for name,root in ROOTS.items():
        d=place(ident,root)
        if not d.is_dir():continue
        out+=[name,(d/'reproduce').exists()];v=d/'versions';some=[*d.glob('*'),d/'specific-fittings/fittings.json']
        if v.is_dir():out+=sorted(p.name for p in v.iterdir());some+=(v/f"{ident}-{e['version']}").glob('*') if 'version' in e else ()
        out+=[(f.name,shelf.content(f)) for f in sorted(some) if f.is_file()]
    return shelf.sha(repr(out).encode())
def check(only=None,quiet=False):
    """An asset that was found whole is not opened again as long as every byte of it is the same."""
    A=registry()['assets'];jobs=[(i,A[i]) for i in (only or A)];by=shelf.code(__file__);found=shelf.lookup(['whole'],by,None);whole=set(found[1] if found else ())
    with ThreadPoolExecutor(16) as pool:now=list(pool.map(known,jobs))
    todo=[(j,k) for j,k in zip(jobs,now) if k not in whole];bad=[]
    if todo:
        with ProcessPoolExecutor(max(1,min(16,(os.cpu_count() or 4)*2//3,len(todo)))) as pool:every=list(pool.map(look,[j for j,_ in todo],chunksize=4))
        bad=[x for l in every for x in l];whole|={k for (_,k),l in zip(todo,every) if not l}
    if not only:whole&=set(now)
    if todo:shelf.keep(['whole'],by,{},{},sorted(whole))
    bad+=together()+bends()
    if bad:raise SystemExit('\n'.join(bad[:60])+f'\n{len(bad)} faults in the asset library')
    if not quiet:print('The asset library is whole:',len(jobs),'assets',flush=True)
if __name__=='__main__':check(sys.argv[1:] or None)
