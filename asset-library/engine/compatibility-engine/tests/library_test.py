"""An asset of every type goes out to a 3D program and back, and must be the same."""
import tempfile
from pathlib import Path
import asset
from assetlib import *
def same(a,b):
    if [p.name for p in a.panels]!=[p.name for p in b.panels] or [c.name for c in a.cloths]!=[c.name for c in b.cloths]:return 'other names'
    for p,q in zip(a.panels,b.panels):
        if (p.bone,p.alpha,p.effect,p.when or {})!=(q.bone,q.alpha,q.effect,q.when or {}) or np.abs(np.subtract(p.motion,q.motion)).max()>1e-4 or p.faces.shape!=q.faces.shape:return p.name+' is worn or moves otherwise'
        # The order of the points may change, but not what every corner of every face says.
        x,y=p.vertices[p.faces.astype(int)],q.vertices[q.faces.astype(int)];d=np.abs(x-y)
        if d[...,:3].max()>1e-4 or d[...,3:5].max()>1e-5 or d[...,5:].max()>2e-3 or (p.cloth[p.faces.astype(int)]!=q.cloth[q.faces.astype(int)]).any():return f'{p.name} lies elsewhere: {d[...,:3].max():.2g} {d[...,3:5].max():.2g} {d[...,5:].max():.2g}'
    for c,d in zip(a.cloths,b.cloths):
        if c.fabric!=d.fabric or not np.array_equal(c.pixels,d.pixels):return c.name+' is another cloth'
def test():
    A=registry()['assets'];first={}
    for i,e in A.items():
        if e['status']=='approved' and e['source'] not in('hosiery','nails','body','violet','crimson'):first.setdefault(parse(i)[0],i)
    for i in first.values():
        a=load(i)
        with tempfile.TemporaryDirectory() as t:
            asset.export(a,Path(t));bad=same(a,asset.bring(i,a.name,Path(t)))
            if bad:raise ValueError(f'{i} does not survive an export: {bad}')
    print(len(first),'assets, each of another type, went out as OBJ and came back the same')
if __name__=='__main__':test()
