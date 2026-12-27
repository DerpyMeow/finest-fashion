"""Writes the first version of every asset, the registry and the plans by which the files of the mod are put together again.
It ran once, on December 26 and 27, 2026. Running it again would refuse, because a version is never overwritten."""
import re,sys
from concurrent.futures import ProcessPoolExecutor
from gather import *;from friendly_names import NAMES,FACES,HAIRS
TITLES,CARDS={},{}
for m in re.finditer(r'card\("(\w+)",(\d+),"([^"]+)",(\d+),"([^"]+)","([^"]+)","(\w+)"\)',(ROOT/'source/src/main/java/dev/finestfashion/Catalog.java').read_text(encoding='utf8')):
    TITLES[m[1]]=m[3];CARDS[m[1]]=dict(person=int(m[2]),title=m[3],defaults=int(m[4]),hair=[m[5],m[6]],mood=m[7])
PEOPLE="Rudbeckia Penelope Seraphina Anok Isolde Rosalie Vivienne Amara Marcelle".split()
SWITCH={1:'grand',2:'hair',4:'gloves',8:'outer',16:'hat',32:'veil',64:'fan',128:'extra'}
def title(e,world):
    slot,form,who=e['slot'],e['form'],e['source']
    if slot=='face':return FACES[who]
    if slot=='hair':return HAIRS[who,inherited(e['worn'][0][0],int(form[-1]))[1]]
    n=NAMES[who,slot]
    if form.startswith('grand') and any(x['slot']==slot and x['source']==who and x['form'].startswith('day') for x in ALL):n='Grand '+n
    return n+(' with Gloves' if form.endswith('gloved') else '')
def asset(ident,name,panels,closed=False,**facts):
    """panels: (found, condition). The cloths are numbered in the order of their atlas."""
    sheets=list(dict.fromkeys(p.sheet for p,_ in panels));used=[(s,int(t)) for s in sheets for t in sorted({int(t) for p,_ in panels if p.sheet is s for t in np.unique(p.tiles)})]
    if closed:
        if (sheets[0],15) not in used:used.append((sheets[0],15))
    number={k:i for i,k in enumerate(used)};cloths=[Cloth(s.cloths[t].name,s.cloths[t].pixels,s.cloths[t].fabric,s.cloths[t].colors) for s,t in used];seen={}
    for c in cloths:
        if c.name in seen:c.name+='_2'
        seen[c.name]=1
    out=[];names={}
    for p,when in panels:
        n=p.name;names[n]=names.get(n,0)+1
        if names[n]>1:n+=f'_{names[n]}'
        out.append(Panel(n,p.bone,p.local,p.f,np.vectorize(lambda t:number[p.sheet,int(t)],otypes=['u1'])(p.tiles),p.alpha,p.motion,p.effect,when,p.extra));p.name_in=n
        p.home=getattr(p,'home',[]);p.home.append((ident,n))
    a=Asset(ident,name,out,cloths,**facts);a.seats=[(s.key,t,c.name) for (s,t),c in zip(used,cloths)];return a
def write(job):
    a,root,recipe_,text=job;folder=place(a.id,root);save(a,1,root)
    cond=[dict(panel=p.name,**p.when) for p in a.panels if p.when]
    write_json(folder/'specific-fittings/fittings.json',dict(asset=a.id,rules=[],panels=cond))
    (folder/'reproduce').mkdir(exist_ok=True)
    if recipe_:write_json(folder/'reproduce/recipe.json',recipe_)
    (folder/'reproduce/README.md').write_text(text,encoding='utf8',newline='\n');return a.id
def reproduce(world,e,a):
    who=e['source'];ids=[p.name for p,_ in e['panels']];head=f'# {a.id} {a.name}\n\nFirst made for {TITLES[who]}. '
    if who in CLASSIC or a.panels[0].bone==9 and who=='empress':
        return None,head+f'''It belongs to the two oldest gowns, whose meshes were made by hand before the generators and are kept as they were in `engine/creation-engine/baseline`. `foundation.py` closes their necks and shoulders. {"Laces, bones and flounces were added in 2.1 by `generators/renewal.py`." if any("_" in i and i.startswith(who) for i in ids) else ""}
There is no recipe. To change it, export it with `python asset-library/engine/creation-engine/asset.py export {a.id}`, edit the OBJ and import it as a new version.
How the originals were built is told in `instruct/technical/legacy-outfits.md`.
'''
    r=recipe(world.recipes[who]);pieces=[p for p in r['pieces'] if p['id'] in ids];mats={k:v for k,v in r['materials'].items() if k in {c.name for c in a.cloths}};file=world.recipes[who].relative_to(CREATION).as_posix();raw=json.loads(world.recipes[who].read_text(encoding='utf8'))
    out=dict(outfit=who,recipe=file,**({'character':raw['character']} if 'character' in raw else {}),tile=r.get('tile',256),grid=r.get('grid',False),pieces=pieces,materials=mats,profiles=r.get('profiles',{}),**({'surfaces':s} if (s:={k:v for k,v in (r.get('surfaces') or {}).items() if k in mats}) else {}))
    made=sorted({f"`generators/{p['kind']}.py`, part `{p['part']}`" if 'part' in p else f"pattern `{p['kind']}`" for p in pieces})
    return out,head+f'''It is made by {len(pieces)} pieces of the recipe `engine/creation-engine/{file}`{", together with the character `"+raw["character"]+"`" if "character" in raw else ""}. `recipe.json` beside this file holds only those pieces and their cloths.

Made by:
'''+''.join(f'* {m}\n' for m in made)+f'''
To make it again and compare it with the stored version:

```
python asset-library/engine/creation-engine/asset.py reproduce {a.id}
```
'''
def main():
    global ALL
    w=World(ROOT/'latest-jar/Finest-Fashion.jar');ALL,table=collect(w);entries={};jobs=[];counter={};ids={}
    approved=lambda e:any(o in APPROVED for o,_ in e['worn'])
    def add(ident,a,status,form,source,presets,root,rec,text,**more):
        entries[ident]=dict(name=a.name,version=1,status=status,source=source,form=form,**more,presets=presets);jobs.append((a,root,rec,text))
    for want in (True,False):
        for kind,t in TYPES.items():
            for e in ALL:
                if e['slot']!=t['slot'] or approved(e)!=want:continue
                counter[kind]=counter.get(kind,0)+1;i=f'{kind}-{counter[kind]}';e['id']=i;who=e['source'];name=title(e,w)
                a=asset(i,name,e['panels'],e['slot']=='face',origin=dict(outfit=TITLES[who],form=e['form'],release='2.1.1'),**({'switch':SWITCH[e['switch']]} if e['switch'] in SWITCH else {}))
                e['asset']=a;rec,text=reproduce(w,e,a);wears=[o for o,_ in e['worn'] if (o in APPROVED)==want]
                add(i,a,'approved' if want else 'unintegrated',e['form'],who,[TITLES[o] for o in dict.fromkeys(wears)],STORAGE if want else UNINTEGRATED,rec,text)
            if t['slot']=='jacket' and want:continue
            if want and t['slot'] in('body','hosiery','nails','handbag'):
                fig=w.found['figure'];pick=lambda f:[(p,{}) for p in fig if f(p.name)]
                def cloth(ps,tile):
                    """The same meshes on another cloth of the figure, as the mod wears them."""
                    out=[]
                    for p,c in ps:
                        import copy;q=copy.copy(p);q.tiles=np.full_like(p.tiles,tile);q.home=[];q.derived=True;p.copies=getattr(p,'copies',[]);p.copies.append(q);out.append((q,c))
                    return out
                M=[c.name for c in w.sheets['figure'].cloths];sock=lambda n:n.startswith('stocking');foot=lambda n:n.startswith('stocking_foot')
                lots=dict(body=[('Classic Court Figure','figure',pick(lambda n:not n.startswith(('nails','stocking')) and n not in('tights','studs')))],
                    hosiery=[('Silk Stockings','silk',pick(sock)),('Sheer Tights','sheer',cloth(pick(lambda n:n=='tights'),M.index('sheer'))+cloth(pick(foot),M.index('sheer'))),('Fishnet Stockings','net',cloth(pick(sock),M.index('fishnet'))),('Wool Stockings','wool',cloth(pick(sock),M.index('wool'))),
                        ('Pearl-Dotted Tights','pearl',cloth(pick(lambda n:n=='tights'),M.index('sheer'))+cloth(pick(foot),M.index('sheer'))+pick(lambda n:n=='studs'))],
                    nails=[('Natural Nails','natural',cloth(pick(lambda n:n.startswith('nails')),M.index('gloss'))),('Matte Nails','matte',cloth(pick(lambda n:n.startswith('nails')),M.index('nail'))),('Glossy Nails','gloss',cloth(pick(lambda n:n.startswith('nails')),M.index('gloss'))),('Pearl Nails','pearl',cloth(pick(lambda n:n.startswith('nails')),M.index('pearl')))],
                    handbag=[(n,k,[(p,{}) for p in w.found['handbags'] if p.name.startswith(k)]) for n,k in(('The Vesper Flap','chandelle'),('The Lagoon Flap','coquelle'),('The Minou Bow','channoir'),('The Bouclé Flap','chenille'),('The Birdkin Jardin','birdkin'))])[t['slot']]
                for name,key,ps in lots:
                    counter[kind]=counter.get(kind,0)+1;i=f'{kind}-{counter[kind]}';a=asset(i,name,ps,origin=dict(option=key,release='2.1.1'));gen='handbags.py' if t['slot']=='handbag' else 'figure.py'
                    text=f'# {i} {name}\n\nMade by `generators/{gen}` in `engine/creation-engine`. '+('The function `panels` builds all bags, one after another. A bag is chosen in the salon and belongs to no outfit.\n' if gen=='handbags.py' else 'The function `panels` builds the figure with its linen, stockings and nails. The mod chooses cloth and color for stockings and nails while it dresses her, see `Body.wear`.\n')
                    add(i,a,'approved',key,t['slot'],[],STORAGE,None,text)
    # The second figure is a map in Stature.java and no mesh, so only its place is kept.
    counter['1-1']+=1;entries[f"1-1-{counter['1-1']}"]=dict(name='Slender Figure',version=1,status='unintegrated',source='slender',form='',presets=[])
    bodies=[(j[0],j) for j in jobs]
    # -------------------------------------------------------------- plans
    rest={};plans={}
    def panel_entry(p,box):
        homes=[h for h in getattr(p,'home',[])]
        for e in ALL:
            for seat,(o,f) in zip(e['seats'],e['worn']):
                for (q,_),(first,_) in zip(seat,e['panels']):
                    if q is p and q is not first:homes+=[(e['id'],first.name_in)]
        homes=[list(h) for h in dict.fromkeys(map(tuple,homes))]
        if homes:return dict(of=homes,on=p.on,off=p.off)
        # The figure keeps tights and nails once. Each kind brings its own cloth when she is dressed.
        copies=[list(h) for q in getattr(p,'copies',[]) for h in q.home]
        if copies:return dict(of=copies,tile=int(p.tiles[0]),on=p.on,off=p.off)
        rest.setdefault(box,[]).append(p);p.name_in=f'{p.name}_{len(rest[box])}';return dict(rest=p.name_in,on=p.on,off=p.off)
    seats={}
    for a,_ in bodies:
        for key,t,c in a.seats:seats.setdefault((key,t),[]).append([a.id,c])
    for e in ALL:
        for seat in e['seats']:
            for (q,_),(first,_) in zip(seat,e['panels']):
                if q is first:continue
                for x,y in {(int(x),int(y)) for x,y in np.unique(np.stack((q.tiles,first.tiles),1),axis=0)}:
                    n=next(c for k,t,c in e['asset'].seats if (k,t)==(first.sheet.key,y));s=seats.setdefault((q.sheet.key,x),[])
                    if [e['id'],n] not in s:s.append([e['id'],n])
            if e['slot']=='face' and seat[0][0].sheet is not e['panels'][0][0].sheet:seats.setdefault((seat[0][0].sheet.key,15),[]).append([e['id'],e['asset'].seats[-1][2]])
    spare={}
    def atlas(key):
        out=[]
        for t,c in enumerate(w.sheets[key].cloths):
            got=seats.get((key,t))
            if got:out.append(dict(name=c.name,of=sorted(got,key=lambda x:order(x[0]))))
            else:spare[f'{key}_{c.name}']=c;out.append(dict(name=c.name,spare=f'{key}_{c.name}.png',fabric=c.fabric,colors=[list(x) for x in c.colors]))
        return out
    A=OTHERS/'assembly';write_json(OTHERS/'wardrobe-order.json',APPROVED)
    for box in APPROVED[2:]+ASIDE+['figure','handbags']:
        plan=dict(box=box,head=w.heads[box],cloths=atlas(box),panels=[panel_entry(p,box) for p in w.found[box]])
        for x,p in zip(plan['panels'],w.found[box]):x['place']=p.slot if box!='figure' else 'body';x['name']=p.name
        plans[box]=plan
    plans['renewal']=dict(box='renewal',head=w.heads['renewal'],sheet='of the gown',panels=[dict(panel_entry(p,'renewal'),place=p.slot,name=p.name,gown=o) for o in CLASSIC for p in w.found[o] if p.box=='renewal'])
    for box in('vespers','crimson'):
        import foundation;where={}
        for o in APPROVED[:2]+['empress']:
            for p in (w.found[o] if o!='empress' else []):
                if p.box==box and not getattr(p,'derived',False):where[p.index]=p
        ps=[]
        for k,(v,f,tail) in w.old[box].items():
            if k in where:ps.append(dict(slot=k,of=panel_entry(where[k],box)['of']))
            else:
                p=Found(box,k,w.sheets['violet' if box=='vespers' else 'crimson'],'legacy',f'legacy_{k}',0,0,v=v,f=f,motion=FIXED,bone=k if k in BONE_NAMES else 1,extra=None);p.name_in=p.name;rest.setdefault(box,[]).append(p);ps.append(dict(slot=k,rest=p.name))
        plans[box]=dict(box=box,meshes=ps)
    for key in SHEETS:plans.setdefault('pictures',{})[key]=dict(file=SHEETS[key][0]+'.png',cloths=atlas(key))
    for box,p in plans.items():write_json(A/(box+'.json'),p)
    for box,ps in rest.items():
        a=asset(None,f'Panels of {box} that no asset wears',[(p,{}) for p in ps]) if False else None
        sheets=ps[0].sheet;used=sorted({int(t) for p in ps for t in np.unique(p.tiles)});B=Asset(None,f'Panels of {box} that nothing wears any more: skin the figure covers since 2.1, or hair that was replaced',[Panel(p.name_in,p.bone,p.local,p.f,np.searchsorted(used,p.tiles).astype('u1'),p.alpha,p.motion,p.effect,None,p.extra) for p in ps],[sheets.cloths[t] for t in used],tiles=used)
        (A/'rest'/box).mkdir(parents=True,exist_ok=True)
        for n,b in files(B,box).items():(A/'rest'/box/n).write_bytes(b)
    (A/'spares').mkdir(exist_ok=True)
    for n,c in spare.items():(A/'spares'/(n+'.png')).write_bytes(png(c.pixels))
    # -------------------------------------------------------------- presets and registry
    for o in APPROVED+ASIDE:
        c=CARDS[o];wears={}
        for (oo,slot,form),e in table.items():
            if oo==o:wears.setdefault(BY_SLOT[slot],{})[form]=e['id']
        wears['1-1']={'':'1-1-2' if o in ASIDE else '1-1-1'}
        write_json((PRESET_DATA if o in APPROVED else LIBRARY/'unintegrated/preset-data')/(o+'.json'),dict(id=o,title=c['title'],character=PEOPLE[c['person']],person=c['person'],mood=c['mood'],defaults=c['defaults'],hair=c['hair'],wears={k:wears[k] for k in sorted(wears,key=order)},adjustments=[]))
    write_json(REGISTRY,dict(note='Every identity that was ever given. An identity is never given twice. next: the number the next asset of a type gets.',next={k:counter.get(k,0)+1 for k in TYPES},assets={k:entries[k] for k in sorted(entries,key=order)}))
    with ProcessPoolExecutor(10) as pool:done=list(pool.map(write,jobs,chunksize=4))
    print(len(done),'assets written',{k:counter.get(k,0) for k in TYPES})
if __name__=='__main__':main()
