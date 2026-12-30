"""How assets get on with each other. Puts them together as the game does, moves the figure and measures where a layer comes through the one above.

python asset-library/engine/compatibility-engine/compat.py 5-2-7 [ID ...]      each asset on every preset
python asset-library/engine/compatibility-engine/compat.py --random 200        mixtures of everything
python asset-library/engine/compatibility-engine/compat.py --hidden            which pieces vanish beside others, for every asset, about four minutes
python asset-library/engine/compatibility-engine/compat.py --plain             the presets themselves, the measure for all others
python asset-library/engine/compatibility-engine/compat.py --cover 47          a plan of thousands of looks in which every piece of one slot meets every piece of
                                                                              every other. --part 3/12 makes a twelfth of it. --rows a.tsv b.tsv reads parts again
  --jar X.jar      instead of engine/build/candidate.jar. Use wardrobe.py build --pending --unchecked for assets in work
  --solve          also looks for the smallest rule that brings a hidden piece back, for asset.py fit
  -o report.md     writes a report

Every combination is also drawn idle, turning, walking, sprinting, crouching and riding, with other switches, dyes, stockings, a handbag and
armor. Sleeves, gloves and shoes are only drawn, because their layers cannot be compared round the axis of the body. A broken point or a look that cannot be made stops the run. The numbers compare layers round the axis of the body: the share of the
covered area where the inner layer lies outside, and how deep on average, in model pixels. Lace, open fronts, pleats and flounces make some of
that by design, so each number is set against the approved presets that wear the same pieces. What is marked is worth a look in the game. It is no proof of a fault,
and an unmarked one is no proof of beauty."""
import argparse,os,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'other-engine'))
import wardrobe
from assetlib import *
MEASURE=HERE/'approved-presets.json'
# What eight sides see of an inner layer in front of an outer one, in square pixels of the model, in the presets themselves.
SEEN=HERE/'approved-seen.json'
def run(jar,options,shares=6,raw=False):
    with tempfile.TemporaryDirectory() as t:
        work=Path(t);wardrobe.compile_sources(work);import forge_check
        cp=os.pathsep.join(map(str,[jar,work/'checks',*wardrobe.gson(),wardrobe.API]))
        jobs=[subprocess.Popen([os.getenv('WARDROBE_JAVA','java'),'-Xmx3g','-ea',f'-Dshare={i}',f'-Dof={shares}',*options,'-cp',cp,'dev.finestfashion.CombineCheck'],cwd=t,stdout=open(work/f'{i}.txt','w',encoding='utf8'),stderr=subprocess.STDOUT) for i in range(shares)]
        bad=[i for i,p in enumerate(jobs) if p.wait()];text=[(work/f'{i}.txt').read_text(encoding='utf8',errors='replace') for i in range(shares)]
        broken=[l for t in text for l in t.splitlines() if l.startswith('BROKEN')]
        if broken:print('\n'.join(broken))
        # Looks that broke are told, the others still count. Anything else ends the run.
        if [i for i in bad if 'looks broke' not in text[i]]:raise SystemExit('A combination failed:\n'+'\n'.join('\n'.join([l for l in text[i].splitlines() if not l.startswith('THROUGH')][:6]) for i in bad))
    if raw:return [l.split('\t') for t in text for l in t.splitlines() if l.startswith(('SEEN','SOLVE'))]
    rows=[l.split('\t')[1:] for t in text for l in t.splitlines() if l.startswith('THROUGH')];made=sum(int(l.rsplit(' ',1)[1]) for t in text for l in t.splitlines() if l.startswith('Combinations made'))
    seen=[(a,b,c,float(d),e,f) for a,b,c,d,e,f in (l.split('\t')[1:] for t in text for l in t.splitlines() if l.startswith('POKES'))]
    return made,[(a,b,c,float(d),float(e),f,g) for a,b,c,d,e,f,g in rows],seen
def visible(seen):
    """Where somebody who looks at it sees an inner layer through an outer one, beyond what the two pieces show in their own presets."""
    import collections
    own=json.loads(SEEN.read_text(encoding='utf8'));bad=[];pairs=collections.defaultdict(lambda:[set(),0,0])
    for what,pair,when,area,*src in seen:
        a,b=pair.split(' ')[0].split('>')
        # A layer in front of itself is a fold, and which folds a piece has is its own affair.
        if a==b:continue
        d=own.get(pair+'/'+when,{});base=max([d.get(s,0) for s in src]);q=pairs[pair];q[2]+=area
        if area>base*1.2+1.5:bad.append((area-base,what,pair,when,*src));q[0].add(what);q[1]=max(q[1],area-base)
    bad.sort(reverse=True);out=['','## Seen from eight sides','',f'In {len({b[1] for b in bad})} looks an inner layer is seen through an outer one, more than in the presets of either piece.']
    if bad:
        out+=['','| Layers | Looks | Worst, square pixels | All together |','|---|---|---|---|']+[f'| {p.replace(">"," through ")} | {len(l)} | {w:.1f} | {s:.0f} |' for p,(l,w,s) in sorted(pairs.items(),key=lambda x:-len(x[1][0])) if l]
        out+=['','| Look | Layers | When | Pieces | Square pixels |','|---|---|---|---|---|']+[f'| {w} | {p.replace(">"," through ")} | {m} | {i} under {o} | {a:.1f} |' for a,w,p,m,i,o in bad[:60]]
    return '\n'.join(out)+'\n'
PAIRS='headwear/hair veil/hair earrings/hair necklace/bodice necklace/collar ornament/bodice waist/bodice collar/bodice bow/skirt bow/overskirt bow/drapery drapery/skirt drapery/overskirt flourish/skirt flourish/overskirt ribbons/gloves ribbons/skirt'.split()
# Hair may cover an ear.
FREE={'earrings/hair'}
def hidden(jar,only,solve,seconds=None):
    """How much of a piece is still seen beside every other, against its own preset."""
    import collections
    kinds={TYPES[parse(i)[0]]['slot'] for i in only};pairs=[p for p in PAIRS if not only or p.split('/')[0] in kinds]
    # An asset that others lie on hides them: then it is the neighbour of everything on it.
    over=[p for p in PAIRS if only and p.split('/')[1] in kinds];found={};solved=[]
    for ps,names in((pairs,only),(over,[])):
        if ps:
            rows=run(jar,[f'-Dpairs={",".join(ps)}',f'-Donly={",".join(names)}',f'-Dbeside={",".join(only) if not names else ""}',f'-Dsolve={str(solve).lower()}'],raw=True)
            for r in rows:
                if r[0]=='SEEN':_,a,i,b,j,own,now=r;k=(a+'/'+b,i,j);s=float(now)/float(own);found[k]=min(found.get(k,9),s)
                elif r[0]=='SOLVE':solved.append(r[1:])
    A=registry()['assets'];bad=sorted((s,*k) for k,s in found.items() if s<.45 and k[0] not in FREE);print(f'{len(found)} pairs measured, {len(bad)} pieces vanish beside another')
    for s,p,i,j in bad:print(f'  {i} {A[i]["name"]}: {s:.0%} is seen beside {j} {A[j]["name"]}')
    for me,beside,before,after,*rule in solved:print(f'  asset.py fit {me} --beside {beside} --move {rule[0]} --size {rule[1]} --why ...   {float(before):.0%} becomes {float(after):.0%}' if rule and rule[0] else f'  no rule helps {me} beside {beside}')
    return bad
def planned(jar,name):
    """One look of the plan as it is saved. name: form, column and row, as 0,19,7."""
    return texts(jar,0,0,['-Dcover=47','-Dlook=cover '+' '.join(name.split(','))])[' '.join(name.split(','))]
def texts(jar,many,seed,plan=()):
    """The random looks as they are saved, by number, for look_at.py."""
    with tempfile.TemporaryDirectory() as t:
        work=Path(t);wardrobe.compile_sources(work);cp=os.pathsep.join(map(str,[jar,work/'checks',*wardrobe.gson(),wardrobe.API]))
        out=subprocess.run([os.getenv('WARDROBE_JAVA','java'),'-ea','-Dstdout.encoding=UTF-8','-Dtexts=true',*(plan or [f'-Drandom={many}',f'-Dseed={seed}']),'-cp',cp,'dev.finestfashion.CombineCheck'],cwd=t,capture_output=True,text=True,encoding='utf8',errors='replace',check=True).stdout
    return {l.split('\t')[1].strip() if plan else int(l.split('\t')[1]):l.split('\t')[2] for l in out.splitlines() if l.startswith('LOOK')}
def allowed(worst,pair,sources):
    """Each piece may do what it does in its own preset. One that has no such neighbour there is held against the middle of all."""
    d=worst.get(pair,{});known=[d[s] for s in sources if s in d];middle=[sorted(x[i] for x in d.values())[len(d)//2] for i in(0,1)] if d else [0,0]
    return [max([middle[i]]+[x[i] for x in known]) for i in(0,1)]
def odd(share,deep,a,b):return share>max(.03,a*1.15) and deep>.2 or share>.02 and deep>max(.5,b*1.3)
def summary(rows,worst):
    """Many mixtures by pair of layers, then by the outfit each piece comes from: a piece that stands out beside most others is at fault itself."""
    import collections
    pairs=collections.defaultdict(lambda:[0,0]);side=[collections.defaultdict(lambda:[0,0,0]) for _ in range(2)];looks=set();bad=set()
    for what,pair,when,share,deep,*src in rows:
        x=odd(share,deep,*allowed(worst,pair,src));looks.add(what);pairs[pair][0]+=1;pairs[pair][1]+=x
        if x:bad.add(what)
        for k in(0,1):q=side[k][pair,src[k]];q[0]+=1;q[1]+=x;q[2]=max(q[2],share*deep if x else 0)
    out=['# Everything with everything','',f'{len(looks)} looks, {len(rows)} measured layers, {sum(v[1] for v in pairs.values())} stand out in {len(bad)} looks.','','| Layers | Measured | Stand out |','|---|---|---|']
    out+=[f'| {k.replace(">"," through ")} | {n} | {b} ({b/n:.0%}) |' for k,(n,b) in sorted(pairs.items(),key=lambda x:-x[1][1]) if b]
    for k,name in((0,'inner'),(1,'outer')):
        out+=['',f'| Layers | {name.capitalize()} piece from | Measured | Stand out | Worst, share x depth |','|---|---|---|---|---|']
        out+=[f'| {p.replace(">"," through ")} | {s} | {n} | {b} ({b/n:.0%}) | {w:.2f} |' for (p,s),(n,b,w) in sorted(side[k].items(),key=lambda x:(-x[1][1]/x[1][0],-x[1][2])) if b>=3 and b/n>=.25]
    return '\n'.join(out)+'\n'
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('assets',nargs='*');p.add_argument('--random',type=int,default=0);p.add_argument('--seed',type=int,default=1);p.add_argument('--cover',type=int,default=0);p.add_argument('--part',default='1/1');p.add_argument('--rows',type=Path,nargs='*');p.add_argument('--plain',action='store_true');p.add_argument('--hidden',action='store_true');p.add_argument('--solve',action='store_true');p.add_argument('--jar',type=Path,default=LIBRARY/'engine/build/candidate.jar');p.add_argument('-o','--output',type=Path);o=p.parse_args()
    if not(o.assets or o.random or o.plain or o.hidden or o.cover or o.rows):p.error('Name assets, or --random, --cover, --hidden or --plain')
    if o.cover or o.rows:
        lines=[l.split('\t') for f in o.rows or () for l in f.read_text(encoding='utf8').splitlines()];seen=[(*a[1:4],float(a[4]),*a[5:]) for a in lines if a[0]=='POKES']
        rows=[(*a[:3],float(a[3]),float(a[4]),*a[5:]) for a in(a[1:] if a[0]=='THROUGH' else a for a in lines if a[0] not in('POKES','BROKEN'))]
        if o.cover:
            n,of=map(int,o.part.split('/'));made,rows,seen=run(o.jar.resolve(),[f'-Dcover={o.cover}',f'-Dpart={n-1}',f'-Dparts={of}'])
            if o.output:o.output.parent.mkdir(parents=True,exist_ok=True);o.output.with_suffix('.tsv').write_text(''.join('\t'.join(map(str,r))+'\n' for r in [('THROUGH',*r) for r in rows]+[('POKES',*r) for r in seen]),encoding='utf8',newline='\n')
        seen=visible(seen);text=summary(rows,json.loads(MEASURE.read_text(encoding='utf8')))+seen
        if o.output:o.output.write_text(text,encoding='utf8',newline='\n')
        print('\n'.join(text.splitlines()[:20])+'\n'+'\n'.join(seen.splitlines()[:50]));return
    if o.hidden or o.assets:
        bad=hidden(o.jar.resolve(),o.assets,o.solve)
        if not o.assets:raise SystemExit(1 if bad else 0)
    made,rows,seen=run(o.jar.resolve(),[f'-Dassets={",".join(o.assets)}',f'-Drandom={o.random}',f'-Dseed={o.seed}',f'-Dplain={str(o.plain).lower()}']);worst={}
    if o.plain:
        for _,pair,_,share,deep,_,source in rows:a=worst.setdefault(pair,{}).setdefault(source,[0,0]);a[0]=max(a[0],share);a[1]=max(a[1],deep)
        own={}
        for _,pair,when,area,*src in seen:
            for s in set(src):q=own.setdefault(pair+'/'+when,{});q[s]=max(q.get(s,0),round(area,2))
        write_json(SEEN,{k:dict(sorted(own[k].items())) for k in sorted(own)})
        write_json(MEASURE,worst);print(f'{made} looks of approved presets measured');[print(f'  {k:22} {len(v):2} presets, up to {max(a for a,_ in v.values()):6.1%}, {max(b for _,b in v.values()):.2f} pixels deep') for k,v in sorted(worst.items())];return
    worst=json.loads(MEASURE.read_text(encoding='utf8'));out=[f'# Combinations',f'',f'{made} looks were made, moved and drawn without a broken point.','','| Combination | Layers | When | Share outside | Mean depth | Approved presets |','|---|---|---|---|---|---|'];marked=0
    for what,pair,when,share,deep,*sources in sorted(rows,key=lambda r:-r[3]*r[4]):
        a,b=allowed(worst,pair,sources)
        if odd(share,deep,a,b):marked+=1;out.append(f'| {what} | {pair.replace(">"," through ")} | {when} | {share:.0%} | {deep:.2f} px | {a:.0%}, {b:.2f} px |')
    if not marked:out=out[:3]+['Nothing stands out against the approved presets.']
    else:out.insert(3,f'{marked} of {len(rows)} measured layers stand out against the approved presets. Look at them in the game.')
    seen=visible(seen);text='\n'.join(out)+'\n'+seen
    if o.output:o.output.parent.mkdir(parents=True,exist_ok=True);o.output.write_text(text,encoding='utf8',newline='\n');print('\n'.join(out[:4]));print(o.output)
    else:print('\n'.join(out[:24])+'\n'+seen)
if __name__=='__main__':main()
