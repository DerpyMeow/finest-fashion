import sys;sys.path.insert(0,'engine/other-engine')
from assemble import *
lib=Library();z=zipfile.ZipFile('../latest-jar/Finest-Fashion.jar')
for n in sys.argv[1:]:
    o=z.read(W+n+'.bin');o=pack.unmesh(o) if o[:4]==b'RW02' else o
    _,a=read_container(o);_,c=read_container(box(lib,n)[0]);pl=plan(n)['panels']
    for x,y,p in zip(a,c,pl):
        d=np.abs(x['v']-y['v'])
        if d.max()>0:print(n,p['place'],p['name'],p['of'],'per column',[float('%.2g'%q) for q in d.max(0)],'points',int((d.max(1)>0).sum()),'of',len(d))
