"""How assets get on with each other. Puts them together as the game does, moves the figure and measures where a layer comes through the one above.

python asset-library/engine/compatibility-engine/compat.py 5-2-7 [ID ...]      each asset on every preset
python asset-library/engine/compatibility-engine/compat.py --random 200        mixtures of everything
python asset-library/engine/compatibility-engine/compat.py --hidden            which pieces vanish beside others, for every asset, about four minutes
python asset-library/engine/compatibility-engine/compat.py --plain             the presets themselves, the measure for all others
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
def run(jar,options,shares=6,raw=False):
    with tempfile.TemporaryDirectory() as t:
        work=Path(t);wardrobe.compile_sources(work);import forge_check
        cp=os.pathsep.join(map(str,[jar,work/'checks',*wardrobe.gson(),wardrobe.API]))
        jobs=[subprocess.Popen([os.getenv('WARDROBE_JAVA','java'),'-Xmx3g','-ea',f'-Dshare={i}',f'-Dof={shares}',*options,'-cp',cp,'dev.finestfashion.CombineCheck'],cwd=t,stdout=open(work/f'{i}.txt','w',encoding='utf8'),stderr=subprocess.STDOUT) for i in range(shares)]
        bad=[i for i,p in enumerate(jobs) if p.wait()];text=[(work/f'{i}.txt').read_text(encoding='utf8',errors='replace') for i in range(shares)]
        if bad:raise SystemExit('A combination failed:\n'+'\n'.join('\n'.join([l for l in text[i].splitlines() if not l.startswith('THROUGH')][:6]) for i in bad))
    if raw:return [l.split('\t') for t in text for l in t.splitlines() if l.startswith(('SEEN','SOLVE'))]
    rows=[l.split('\t')[1:] for t in text for l in t.splitlines() if l.startswith('THROUGH')];made=sum(int(l.rsplit(' ',1)[1]) for t in text for l in t.splitlines() if l.startswith('Combinations made'))
    return made,[(a,b,c,float(d),float(e),f,g) for a,b,c,d,e,f,g in rows]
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
def texts(jar,many,seed):
    """The random looks as they are saved, by number, for look_at.py."""
    with tempfile.TemporaryDirectory() as t:
        work=Path(t);wardrobe.compile_sources(work);cp=os.pathsep.join(map(str,[jar,work/'checks',*wardrobe.gson(),wardrobe.API]))
        out=subprocess.run([os.getenv('WARDROBE_JAVA','java'),'-ea','-Dstdout.encoding=UTF-8','-Dtexts=true',f'-Drandom={many}',f'-Dseed={seed}','-cp',cp,'dev.finestfashion.CombineCheck'],cwd=t,capture_output=True,text=True,encoding='utf8',errors='replace',check=True).stdout
    return {int(l.split('\t')[1]):l.split('\t')[2] for l in out.splitlines() if l.startswith('LOOK')}
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('assets',nargs='*');p.add_argument('--random',type=int,default=0);p.add_argument('--seed',type=int,default=1);p.add_argument('--plain',action='store_true');p.add_argument('--hidden',action='store_true');p.add_argument('--solve',action='store_true');p.add_argument('--jar',type=Path,default=LIBRARY/'engine/build/candidate.jar');p.add_argument('-o','--output',type=Path);o=p.parse_args()
    if not(o.assets or o.random or o.plain or o.hidden):p.error('Name assets, or --random, --hidden or --plain')
    if o.hidden or o.assets:
        bad=hidden(o.jar.resolve(),o.assets,o.solve)
        if not o.assets:raise SystemExit(1 if bad else 0)
    made,rows=run(o.jar.resolve(),[f'-Dassets={",".join(o.assets)}',f'-Drandom={o.random}',f'-Dseed={o.seed}',f'-Dplain={str(o.plain).lower()}']);worst={}
    if o.plain:
        for _,pair,_,share,deep,_,source in rows:a=worst.setdefault(pair,{}).setdefault(source,[0,0]);a[0]=max(a[0],share);a[1]=max(a[1],deep)
        write_json(MEASURE,worst);print(f'{made} looks of approved presets measured');[print(f'  {k:22} {len(v):2} presets, up to {max(a for a,_ in v.values()):6.1%}, {max(b for _,b in v.values()):.2f} pixels deep') for k,v in sorted(worst.items())];return
    worst=json.loads(MEASURE.read_text(encoding='utf8'));out=[f'# Combinations',f'',f'{made} looks were made, moved and drawn without a broken point.','','| Combination | Layers | When | Share outside | Mean depth | Approved presets |','|---|---|---|---|---|---|'];odd=0
    for what,pair,when,share,deep,*sources in sorted(rows,key=lambda r:-r[3]*r[4]):
        # Each piece may do what it does in its own preset. One that has no such neighbour there is held against the middle of all.
        d=worst.get(pair,{});known=[d[s] for s in sources if s in d];middle=[sorted(x[i] for x in d.values())[len(d)//2] for i in(0,1)] if d else [0,0];a,b=[max([middle[i]]+[x[i] for x in known]) for i in(0,1)]
        if share>max(.03,a*1.15) and deep>.2 or share>.02 and deep>max(.5,b*1.3):odd+=1;out.append(f'| {what} | {pair.replace(">"," through ")} | {when} | {share:.0%} | {deep:.2f} px | {a:.0%}, {b:.2f} px |')
    if not odd:out=out[:3]+['Nothing stands out against the approved presets.']
    else:out.insert(3,f'{odd} of {len(rows)} measured layers stand out against the approved presets. Look at them in the game.')
    text='\n'.join(out)+'\n'
    if o.output:o.output.parent.mkdir(parents=True,exist_ok=True);o.output.write_text(text,encoding='utf8',newline='\n');print('\n'.join(out[:4]));print(o.output)
    else:print('\n'.join(out[:44]))
if __name__=='__main__':main()
