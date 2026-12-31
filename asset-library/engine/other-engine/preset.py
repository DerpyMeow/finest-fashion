"""Outfit presets: lists of asset IDs. A preset has no meshes of its own and always wears the latest approved version of every asset.

python asset-library/engine/other-engine/preset.py <command> ...

  list                             all presets
  info PRESET                      what it wears
  new "Name" --like PRESET         a new preset in pending, dressed like an approved one
  wear PRESET ID[:FORM][@OUTFIT] ...   puts assets on. FORM is day, grand, bare, gloved, style1 or style0, joined with _ if two count. OUTFIT: whose file lends it
  bare PRESET TYPE ...             takes a type off
  dye PRESET PLACE:CLOTH=#RRGGBB ...   colors the preset comes with, by the names and numbers of a saved look. Without a color it is taken out
  set PRESET key=value ...         title, person, mood, defaults, hair (two names with a comma between) or traits
  adjust PRESET ID --why TEXT [--move X Y Z] [--size X Y Z] [--turn X Y Z]   only for this preset. Without numbers it is taken out
  approve PRESET --note TEXT       the preset comes into the wardrobe, last in its order
  pages                            writes the pages in full-outfit-presets, INVENTORY.md and the preset lists of the registry anew
  check                            the same without writing: says whether the pages are up to date

PRESET is the id of the mod, for example rose. TYPE is a number such as 5-2 or a name such as skirt."""
import argparse,datetime,re,sys,unicodedata
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assetlib import *
import assemble
PAGES=LIBRARY/'full-outfit-presets/outfit-presets';PICTURES=LIBRARY/'full-outfit-presets/outfit-preset-pictures';WORK=assemble.PENDING_PRESETS
FORMS=dict(day='day skirt',grand='grand skirt',bare='without gloves',gloved='with gloves',style1='first hairstyle',style0='second hairstyle')
SWITCHES=((1,'grand skirt'),(2,'first hairstyle'),(4,'gloves'),(8,'stole and handpiece'),(16,'headwear'),(32,'jewelry'),(64,'fan'),(128,'extra'))
PEOPLE=('Rudbeckia','Penelope','Seraphina','Anok','Isolde','Rosalie','Vivienne','Amara','Marcelle','Odette','Maeve','Katya','Beatrice','Freya','Hana','Lucia','Noor','Elena','Mei','Priya','Marisol','Leila','Tala','Inez','Adaeze','Josephine','Zuri','Celeste','Imani')
def stop(x):raise SystemExit(x)
def kind_of(t):
    k=next((k for k,v in TYPES.items() if t.lower() in(k,v['slot'],v['type'])),None);return k or stop(f'{t} is no type')
def file_of(name):
    for folder in(WORK,assemble.PRESET_DATA):
        if (folder/(name+'.json')).is_file():return folder/(name+'.json')
    stop(f'There is no preset {name}')
def held(name):
    """The assets whose panels lie in the model file of an outfit. Outfits without a plan hold none here."""
    f=assemble.ASSEMBLY/(name+'.json');return {h[0] for x in json.loads(f.read_text(encoding='utf8')).get('panels',()) for h in x.get('of',())} if f.is_file() else set()
def words(form):return ', '.join(FORMS[f] for f in form.split('_')) if form else ''
def page(p,assets):
    """What the owner reads. IDs without versions, because a preset always wears the latest one."""
    out=[f"# {p['title']}",'',f"Worn by {p['character']}. In the mod its id is `{p['id']}`.",'','## Assets','','| Asset | Name | Type | Form |','|---|---|---|---|']
    for k in sorted(p['wears'],key=order):
        for form,i in p['wears'][k].items():out.append(f"| {i} | {assets[i]['name']} | {TYPES[k]['type'].replace('-',' ')} | {words(form) or 'every'} |")
    on=[n for b,n in SWITCHES if p['defaults']&b];h=p['hair'];out+=['','## How it is shown at first','',(', '.join(on)).capitalize()+'.' if on else 'Day skirt, second hairstyle, no extras.','',f'The first hairstyle is called {h[0]}, the second {h[1]}.','','## Adjustments','']
    out+=[f"* {a['asset']} {assets[a['asset']]['name']}: "+', '.join(f"{k} {' '.join('%g'%x for x in a[k])}" for k in('move','size','turn') if k in a)+f". {a['why']}" for a in p['adjustments']] or ['None. Every asset sits here as it lies in storage.'];pics=PICTURES/p['title']
    if pics.is_dir():out+=['','## Pictures','',f"[{len(list(pics.glob('*.jpg')))} pictures from the game](<../outfit-preset-pictures/{p['title']}/>)"]
    if p.get('notes'):out+=['','## Notes','',p['notes']]
    return '\n'.join(out)+'\n'
def inventory(r):
    A=r['assets'];live={i:e for i,e in A.items() if e['status']=='approved'};n=lambda k,s:sum(parse(i)[0]==k and e['status']==s for i,e in A.items())
    out=['# Inventory of the asset library','','Written by `preset.py pages`. Do not edit it by hand.','',f"{len(live)} approved assets, {sum(e['status']=='unintegrated' for e in A.values())} that rest in `unintegrated`, {len(assemble.presets())} presets.",'','| Type | Name | Approved | Resting | In work |','|---|---|---|---|---|']
    out+=[f"| {k} | {v['group'].replace('-',' ')}, {v['type'].replace('-',' ')} | {n(k,'approved')} | {n(k,'unintegrated')} | {n(k,'pending')} |" for k,v in TYPES.items()]+[f"| | **All** | **{len(live)}** | **{sum(n(k,'unintegrated') for k in TYPES)}** | **{sum(n(k,'pending') for k in TYPES)}** |"]
    for k,v in TYPES.items():
        rows=[(i,e) for i,e in live.items() if parse(i)[0]==k];out+=['',f"## {k} {v['type'].replace('-',' ').capitalize()}",'']
        if not rows:out.append('No approved asset. The place is ready for the first one.');continue
        out+=['| ID | Name | Version | Worn by |','|---|---|---|---|']+[f"| {i} | {e['name']} | {e['version']} | {', '.join(e['presets']) or 'chosen by the player'} |" for i,e in rows]
    return '\n'.join(out)+'\n'
def pages(write=True):
    r=registry();every=assemble.presets();wear={}
    for p in every:
        for f in p['wears'].values():
            for i in f.values():wear.setdefault(i,[]).append(p['title'])
    stale=[]
    for i,e in r['assets'].items():
        if e['status']=='approved':
            now=list(dict.fromkeys(wear.get(i,[])))
            if e['presets']!=now:stale.append('registry '+i);e['presets']=now
    todo={PAGES/(p['title']+'.md'):page(p,r['assets']) for p in every};todo[LIBRARY/'INVENTORY.md']=inventory(r)
    for f,t in todo.items():
        if not f.is_file() or f.read_text(encoding='utf8')!=t:
            stale.append(f.name)
            if write:f.parent.mkdir(parents=True,exist_ok=True);f.write_text(t,encoding='utf8',newline='\n')
    more=[f for f in PAGES.glob('*.md') if f not in todo and f.name!='README.md']
    for f in more:stale.append('left over: '+f.name)
    if write and any(s.startswith('registry') for s in stale):write_json(REGISTRY,r)
    return stale
def main():
    q=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);q.add_argument('command');q.add_argument('what',nargs='*')
    for n in('like','why','note'):q.add_argument('--'+n)
    for n in('move','size','turn'):q.add_argument('--'+n,nargs=3,type=float)
    o=q.parse_args();w=o.what;A=registry()['assets'];c=o.command
    if c=='list':
        for p in assemble.presets(True):print(f"{p['id']:14} {p['title']:28} {p['character']:10} {sum(len(f) for f in p['wears'].values()):3} pieces{'' if (assemble.PRESET_DATA/(p['id']+'.json')).is_file() else '  in work'}")
        return
    if c in('pages','check'):
        s=pages(c=='pages');print(*(s or ['Everything is up to date']),sep='\n')
        if c=='check' and s:raise SystemExit(1)
        return
    if not w:stop(__doc__)
    if c=='new':
        name=re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',w[0]).encode('ascii','ignore').decode().lower())[:24];used={p['id'] for p in assemble.presets(True)}|{x['id'] for x in json.loads((OTHERS/'retired.json').read_text(encoding='utf8'))}
        if not name or name in used or any(p['title']==w[0] for p in assemble.presets(True)):stop('That name is taken or empty')
        p=json.loads(file_of(o.like or stop('Say with --like whom to begin with')).read_text(encoding='utf8'));p.update(id=name,title=w[0],adjustments=[],traits=p.get('traits',[]));write_json(WORK/(name+'.json'),p);print('Begun as',name,'in pending/pending-outfit-presets');return
    f=file_of(w[0]);p=json.loads(f.read_text(encoding='utf8'))
    if c=='info':print(page(p,A));return
    if c=='wear':
        for x in w[1:]:
            x,_,at=x.partition('@');i,_,form=x.partition(':');k=parse(i)[0]
            if A.get(i,{}).get('status') not in('approved','pending'):stop(f'{i} is not in the library, or it rests')
            if any(z not in FORMS for z in form.split('_') if form):stop(f'{form} is no form')
            mine=p['wears'].setdefault(k,{})
            if not form or '' in mine:mine.clear()
            mine[form]=i
            # A preset with a model file of its own finds what belongs to the file of another outfit there, in the same form. Only hair may be the other one of the two there (Composer.lent).
            if (assemble.ASSEMBLY/(p['id']+'.json')).is_file():
                p.get('lent',{}).pop(i,None);own=held(p['id'])
                if i not in own and i not in assemble.settled():
                    of=next((q['id'] for q in assemble.presets() if q['id'] in(at,'' if at else q['id']) and q['id']!=p['id'] and i in held(q['id']) and (i in q['wears'].get(k,{}).values() if k=='1-3' else q['wears'].get(k,{}).get(form)==i)),None) or stop(f'No outfit file holds {i} in the form {form or "every"}')
                    p.setdefault('lent',{})[i]=of
        if not p.get('lent',1):p.pop('lent')
    elif c=='bare':
        for x in w[1:]:p['wears'].pop(kind_of(x),None)
    elif c=='set':
        for x in w[1:]:
            k,_,v=x.partition('=')
            if k not in('title','person','mood','defaults','hair','traits','notes'):stop(f'{k} cannot be set')
            p[k]=int(v) if k in('person','defaults') else [y.strip() for y in v.split(',')] if k=='hair' else v.split() if k=='traits' else v
            if k=='person':p['character']=PEOPLE[int(v)]
    elif c=='dye':
        # hair:2=#b8955e face:2003=#c08562. Without a color the dye is taken away. Numbers as in a saved look.
        for x in w[1:]:
            m=re.fullmatch(r'([a-z]+):(\d{1,4})=(#[0-9a-fA-F]{6})?',x) or stop(f'{x} is no dye')
            d=p.setdefault('dyes',{}).setdefault(m[1],{});d.pop(m[2],None)
            if m[3]:d[m[2]]=m[3].lower()
        p['dyes']={k:d for k,d in p['dyes'].items() if d}
        if not p['dyes']:p.pop('dyes')
    elif c=='adjust':
        i=w[1] if len(w)>1 else stop('Name the asset');p['adjustments']=[a for a in p['adjustments'] if a['asset']!=i];new={k:getattr(o,k) for k in('move','size','turn') if getattr(o,k)}
        if i not in {x for y in p['wears'].values() for x in y.values()}:stop(f'{p["title"]} does not wear {i}')
        if new:p['adjustments'].append(dict(asset=i,**new,why=o.why or stop('Say with --why what it solves')))
    elif c=='approve':
        if f.parent!=WORK:stop('It is approved already')
        bad=[i for y in p['wears'].values() for i in y.values() if A[i]['status']!='approved']
        if bad:stop('Approve these first: '+', '.join(bad))
        missing=[k for k in('1-1','1-2','1-3','3-1','5-2','9-1') if k not in p['wears']]
        if missing:stop('Every preset needs '+', '.join(TYPES[k]['type'] for k in missing))
        p['notes']=f"{datetime.date.today().isoformat()}: {o.note or stop('Say with --note what it is')}";write_json(assemble.PRESET_DATA/(p['id']+'.json'),p);f.unlink();g=OTHERS/'wardrobe-order.json';write_json(g,json.loads(g.read_text(encoding='utf8'))+[p['id']]);pages();print(p['title'],'is in the wardrobe now. Take its pictures with instruct/showcase/showcase.py');return
    else:stop(__doc__)
    write_json(f,p);print(page(p,A))
    if f.parent!=WORK:pages()
if __name__=='__main__':main()
