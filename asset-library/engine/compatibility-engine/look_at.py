"""Pictures of any combination in the salon of the real game, on one sheet. compat.py says where to look, this shows it.

python asset-library/engine/compatibility-engine/look_at.py "rose" "rose skirt=5-2-20 headwear=celestial +grand" "winter +fan -stole"
  Each text is one look: a preset, then place=preset or place=asset ID, then switches with + or - (grand hair gloves stole headwear jewelry fan extra).
  bag=elbow or bag=elbow,left and parasol=overhead or parasol=closed,right say how a handbag or an umbrella is carried.
  --random 7,42,137   looks of compat.py --random by their numbers, with the --seed it had
  --cover 0,19,7      a look of the plan of compat.py --cover 47, several as 0,19,7/1,38,40
  --views front,back,right,left,quarter,close,behind,under,feet,lap,seat,hip,flank,throat,brim,nape       front, back and close if you name none. Or yaw:pitch:distance:height:side
  --jar X.jar         instead of engine/build/candidate.jar
  --act 5             what she does meanwhile, by the numbers in Figure.java. 10 sits, 11 rides, 12 swims, 13 glides
  --gaze 0,-85        where her head looks: degrees to the side, degrees down. Below zero she looks up. Several as 0,-85/40,30 make a row each
  -o sheet.png        instead of reference/showcase/combinations.png, which Git ignores
  --saved wardrobe.json   starts the game with this saved wardrobe, wears what it says and prints what became of it
One row for each look, one column for each view. Needs Minecraft 1.20.1 with Forge 47 on this computer. Takes about a minute."""
import argparse,json,sys,tempfile
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path[:0]=[str(ROOT/'instruct/showcase'),str(HERE.parent/'other-engine')]
import showcase,assetlib
VIEWS=dict(front='0 4 4.8 1.0 0',back='180 5 4.85 1.0 0',right='-90 4 5.1 1.0 0',left='90 4 5.1 1.0 0',quarter='-35 6 4.9 1.0 0',close='-22 3 1.95 1.55 0',behind='158 6 2.1 1.55 0',under='-20 -6 3.6 .55 0',feet='-35 10 2.0 .32 0',lap='-28 24 2.4 .75 0',seat='172 6 2.4 .7 0',hip='-90 8 2.4 .7 0',throat='-14 14 1.25 1.36 0',flank='90 8 2.2 .5 0',brim='-20 -14 1.5 1.75 0',nape='150 -10 1.5 1.75 0')
BITS=dict(grand=1,hair=2,gloves=4,stole=8,headwear=16,jewelry=32,fan=64,extra=128)
def look(text):
    if text.startswith('{'):return text
    base,*rest=text.split();import assemble;own=next(p for p in assemble.presets(True) if p['id']==base);state=own['defaults'];parts={k:{'dye':v} for k,v in own.get('dyes',{}).items()};more={}
    for x in rest:
        if x[0] in '+-':state=state|BITS[x[1:]] if x[0]=='+' else state&~BITS[x[1:]]
        elif x.split('=')[0] in('bag','parasol'):k,v=x.split('=');v=v.split(',');more[k]=dict(zip(('carry','arm' if k=='bag' else 'hand'),v))
        else:k,v=x.split('=');parts[k]={'from':'asset','asset':v} if v[0].isdigit() else {'from':v}
    # A hairstyle that an outfit lends is one of its two.
    h=parts.get('hair',{}).get('asset');f=next((f for p in assemble.presets(True) for f,i in p['wears'].get('1-3',{}).items() if i==h and f.startswith('style')),None) if h else None
    if f:parts['hair']['style']=int(f[5])
    return json.dumps(dict(finest_fashion=1,base=base,switches=state,components=parts,**more))
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('looks',nargs='*');p.add_argument('--random',default='');p.add_argument('--seed',type=int,default=1);p.add_argument('--cover',default='');p.add_argument('--views',default='front,back,close');p.add_argument('--jar',type=Path,default=assetlib.LIBRARY/'engine/build/candidate.jar');p.add_argument('--saved',type=Path);p.add_argument('--act',type=int);p.add_argument('--gaze',default='');p.add_argument('-o','--output',type=Path,default=ROOT/'reference/showcase/combinations.png');p.add_argument('--scale',type=int,default=4);o=p.parse_args();views=o.views.split(',');VIEWS.update({v:v.replace(':',' ') for v in views if ':' in v});name={v:v.replace(':','_') for v in views};gazes=o.gaze.split('/')
    looks=[look(t) for t in o.looks]
    if o.random:
        import compat;wanted={int(x) for x in o.random.split(',')};text=compat.texts(o.jar.resolve(),max(wanted)+1,o.seed);looks+=[text[i] for i in sorted(wanted)]
    if o.cover:
        import compat;looks+=[compat.planned(o.jar.resolve(),n) for n in o.cover.split('/')]
    if not looks and not o.saved:p.error('Name a look')
    with tempfile.TemporaryDirectory(prefix='showcase',ignore_cleanup_errors=True) as t:
        work=Path(t);cam=showcase.camera(work);W,H=(x//o.scale*2 for x in showcase.PHOTO);lines=['set Taste ambience true',f'size {W*2} {H*2}']
        if o.saved:lines+=[x for v in views for x in(f'view {VIEWS[v]}',f'photo saved_{name[v]}')]
        for i,l in enumerate(looks):lines+=[f'look {l}']+([f'act {o.act}'] if o.act is not None else [])+[x for k,g in enumerate(gazes) for x in ([f"gaze {g.replace(',',' ')}"] if g else [])+[y for v in views for y in(f'view {VIEWS[v]}',f'photo {i}-{k}_{name[v]}')]]
        game,run=showcase.start(work,0,o.jar.resolve(),cam,lines+['exit'],None,o.saved)
        try:
            if run.wait(240+30*len(looks)*len(gazes)) or 'SHOWCASE DONE' not in (game/'log.txt').read_text(errors='replace'):sys.exit('The game stopped:\n'+'\n'.join((game/'log.txt').read_text(errors='replace').splitlines()[-25:]))
        finally:
            if run.poll() is None:run.kill();run.wait()
        rows=[[np.frombuffer((game/f'shots/{i}_{name[v]}.rgba').read_bytes(),'u1').reshape(H,W,4)[::-1,:,:3][:H//2*2,:W//2*2].reshape(H//2,2,W//2,2,3).mean((1,3)).astype('u1') for v in views] for i in [*(['saved'] if o.saved else []),*(f'{i}-{k}' for i in range(len(looks)) for k in range(len(gazes)))]]
        a=np.concatenate([np.concatenate(r,1) for r in rows]);o.output.parent.mkdir(parents=True,exist_ok=True);o.output.write_bytes(assetlib.png(np.dstack((a,np.full(a.shape[:2],255,'u1')))));print(o.output)
        if o.saved:
            for f in (game/'config').rglob('wardrobe*.json'):print(f.name,f.read_text(encoding='utf8')[:1500])
if __name__=='__main__':main()
