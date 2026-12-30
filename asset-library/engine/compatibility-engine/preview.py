"""Whole presets without the game: every piece of a look on its figure, in the light of the mod's own fabric shader (sketch.py).

    python preview.py OUT.png front,quarter,side,back scarletregent
    python preview.py OUT.png bust vesper --height 900
    python preview.py OUT.png front scarletregent vesper            two presets beside each other
    python preview.py OUT.png close scarletregent --wear 1-2=1-2-28 --bare 2-1

A preset is an approved or pending one by its id, or a draft: a module of generators with a function draft (see vesper.py).
Arms hang straight and nothing moves. Movement, fitting and dyes are judged in the game (look_at.py)."""
import argparse,hashlib,json,pickle,sys,time
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent;sys.path[:0]=[str(here),str(here.parent/'other-engine'),str(here.parent/'creation-engine')]
import assetlib as L
from sketch import View,draw,save
KINDS='.svthmpgkfuolc';ARMS={3,4}
def wears(preset,grand=True,style='style1',gloved=True):
    """Type and ID of what a preset shows."""
    f=next((p for p in (L.PRESET_DATA/f'{preset}.json',L.LIBRARY/f'pending/pending-outfit-presets/{preset}.json') if p.is_file()),None)
    if f is None:raise SystemExit(f'There is no preset {preset}')
    on={'','grand' if grand else 'day',style,'gloved' if gloved else 'bare'};return {k:i for k,v in json.loads(f.read_text(encoding='utf8'))['wears'].items() for q,i in v.items() if q in on}
def baked(name,spec,source):
    """Drafts are baked once for every change of their recipe or generator."""
    import asset
    c=here.parent/'build/preview';c.mkdir(parents=True,exist_ok=True);f=c/(name+'-'+hashlib.sha256((json.dumps(spec,sort_keys=True)+source).encode()).hexdigest()[:16]+'.pickle')
    if f.is_file():return pickle.loads(f.read_bytes())
    for old in c.glob(name+'-*.pickle'):old.unlink()
    a=asset.baked(name,name,spec);f.write_bytes(pickle.dumps(a));return a
def draft(name):
    from importlib import import_module
    m=import_module('generators.'+name);return m
def assets(preset,o):
    from concurrent.futures import ProcessPoolExecutor
    if (here.parent/f'creation-engine/generators/{preset}.py').is_file() and hasattr(draft(preset),'draft'):
        m=draft(preset);got=wears(m.LIKE) if m.LIKE else {};got={k:v for k,v in got.items() if k not in m.BARE};specs=m.draft();jobs={k:(f'{preset}-{k}',s,m.sources(k)) for k,s in specs.items()};out={k:L.load(i) for k,i in got.items() if k not in specs}
        with ProcessPoolExecutor(3) as p:out.update({k:f.result() for k,f in {k:p.submit(baked,*j) for k,j in jobs.items()}.items()})
    else:out={k:L.load(i) for k,i in wears(preset,not o.day,'style0' if o.other else 'style1').items()}
    for w in o.wear:k,i=w.split('=');out[k]=L.load(i)
    for k in o.bare:out.pop(k,None)
    return out
HIDDEN=('hold','fist','briefs','shorts','drawers','foot','chemise')
def person(look,out_=0.):
    """Everything on the figure, as (picture, points, faces, fabric)."""
    from generators.figures import carried
    body=look['1-1'];m=body.facts.get('measures');parts=[];face=look.get('1-2');tone=None if face is None else np.quantile(face.cloths[-1].pixels[60:-60,60:-60,:3].reshape(-1,3),.72,axis=0);heels=[p for k,a in look.items() if k=='9-1' for p in a.panels]
    for k,a in look.items():
        if k in('8-2','8-3','8-4'):continue
        for p in a.panels:
            if k=='1-1' and (any(h in p.name for h in HIDDEN) or p.name=='plate' and '1-2' in look or p.name=='leg'):continue
            v=np.array(p.vertices,float)
            if m and k!='1-1':v=carried(m,p.bone,v)
            if p.bone in ARMS:
                s=1 if p.bone==3 else -1;x0=(m or {}).get('axis',5.95)*s;q=.13*s+out_*s;c,n=np.cos(q),np.sin(q);w=v.copy();w[:,0]=x0+(v[:,0]-x0)*c+(v[:,1]-1.05)*n;w[:,1]=1.05-(v[:,0]-x0)*n+(v[:,1]-1.05)*c;w[:,5]=v[:,5]*c+v[:,6]*n;w[:,6]=-v[:,5]*n+v[:,6]*c;v=w
            tile=p.cloth if len(p.cloth)==len(p.faces) else p.cloth[p.faces[:,0]]
            for t,c in enumerate(a.cloths):
                f=p.faces[tile==t].astype(int)
                if not len(f):continue
                letters=c.fabric or '.';pix=c.pixels
                if letters[0]=='k' and tone is not None:pix=c.pixels.copy();q=pix[...,:3].astype(float);pix[...,:3]=np.clip(q*tone/np.quantile(q.reshape(-1,3),.6,axis=0),0,255)
                if len(set(letters))==1:parts.append((pix,v,f,KINDS.index(letters[0])));continue
                u=v[f].mean(1);q=(u[:,4]>.5)*2+(u[:,3]>.5)
                for j in range(4):
                    if (q==j).any():parts.append((c.pixels,v,f[q==j],KINDS.index(letters[j])))
    t=(m or {}).get('tall',1.)
    out=[]
    for c,v,f,k in parts:
        i,g=np.unique(f,return_inverse=True);w=v[i].copy();w[:,:3]=(w[:,:3]-[0,24,0])*t+[0,24,0];out.append((c,w,g.reshape(-1,4),k))
    return out
def views(t):
    """Places to look from, for a figure t times as tall."""
    y=lambda h:24-(24-h)*t
    return dict(front=(View(0,4,(0,y(6.2),0),118*t,22.),760),quarter=(View(34,6,(1,y(6.8),3),124*t,22.),860),side=(View(90,4,(0,y(6.8),9),124*t,22.),1000),back=(View(180,7,(0,y(6.8),0),124*t,22.),860),rear=(View(145,14,(1,y(9),9),150*t,24.),1150),
        bust=(View(22,3,(0,y(-2.6),0),66*t,20.),900),face=(View(0,1,(0,y(-4.6),0),60*t,11.),900),turn=(View(40,2,(0,y(-4.8),0),60*t,12.5),900),profile=(View(90,2,(0,y(-4.8),0),60*t,13.),900),nape=(View(180,6,(0,y(-3.),0),66*t,20.),900),close=(View(0,2,(0,y(-2.2),0),66*t,20.),900),torso=(View(14,3,(0,y(6.5),0),80*t,20.),760),hem=(View(16,10,(0,y(17),0),86*t,24.),900),tail=(View(168,40,(0,y(23),78),120*t,34.),1100),train=(View(150,24,(0,y(20),34),190*t,30.),1500),above=(View(180,70,(0,y(20),34),190*t,30.),900))
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('out');p.add_argument('views');p.add_argument('look',nargs='+');p.add_argument('--height',type=int,default=900);p.add_argument('--light',default='fabric');p.add_argument('--day',action='store_true');p.add_argument('--other',action='store_true');p.add_argument('--wear',nargs='*',default=[]);p.add_argument('--bare',nargs='*',default=[]);o=p.parse_args();t=time.time();rows=[];n=0
    for l in o.look:
        a=assets(l,o);P=person(a);n+=sum(len(q[2]) for q in P);tall=(a['1-1'].facts.get('measures') or {}).get('tall',1.);V=views(tall);H=o.height;names=o.views.split(',');img={}
        for w in sorted({V[x][1] for x in names}):
            g=[x for x in names if V[x][1]==w];W=int(w*H/1000);q=draw(P,[V[x][0] for x in g],W,H,o.light,floor=24.,back=(.33,.315,.34));img.update({x:q[:,i*W:(i+1)*W] for i,x in enumerate(g)})
        rows.append(np.concatenate([img[x] for x in names],1))
    save(o.out,np.concatenate(rows,1));print(o.out,n,'quads',f'{time.time()-t:.1f} s')
if __name__=='__main__':main()
