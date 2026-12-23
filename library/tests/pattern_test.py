import json
import numpy as np
from generators.build import make,export,ROOT,read
from generators.patterns import patterns
from generators.materials import tile,KINDS

def test(work):
    p=[[0,0,0],[1,2,.1],[-1,4,.5],[0,6,1]]
    for name,f in patterns.items():
        kw={}
        if name in 'stole fur boa braid bangs strand curl cord ribbon hair lock necklace veil drape sash chain beads cluster'.split():kw['points']=p
        if name=='fan':kw['ribs']='metal'
        if name=='bonnet':kw.update(fur='pile',trim_width=.5)
        parts=list(f(name,'cloth',**kw))
        assert len(parts)>0
        for mat,m in parts:
            try:m.check()
            except Exception as e:raise ValueError(name) from e
    for name in KINDS:
        t=tile(name,'#805030',128)
        assert t.shape==(128,128,4) and (t==tile(name,'#805030',128)).all()
        assert (t[:,:,3]<255).any()==(name in ('lace','organza'))
    sample=ROOT/'examples/fit.json'
    a=make(sample);b=make(sample);assert a[1:3]==b[1:3]
    folder=export(sample,work)
    assert (folder/'parts.obj').stat().st_size>1024
    assert (folder/'panels.bin').read_bytes()==a[1]
    for bad in [dict(id='../x'),dict(budget=1),dict(replace=['handle']),dict(tile=48),
                dict(pieces=[dict(id='q',kind='gem',bone='body',material='missing')]),
                dict(pieces=[dict(id='q',kind='gem',bone='body',material='metal',require=['outer'],exclude=['outer'])]),
                dict(pieces=[dict(id='q',kind='gem',bone='body',material='metal',size=0)])]:
        (work/'bad.json').write_text(json.dumps(read(sample)|bad))
        try:make(work/'bad.json')
        except (KeyError,ValueError):continue
        raise AssertionError(bad)
    print(f'Checked {len(patterns)} pattern names, {len(KINDS)} finishes, repeatability, OBJ and invalid inputs.')
