import sys,zipfile,json,subprocess
from pathlib import Path
import numpy as np
sys.path.insert(0,'../v6')
import model as m
root=Path('../..')
src=root/'upload/ronova-1.14.0-ap.jar'
dst=root/'ronova-1.14.0-ap-Celestial-Face.jar'
skin='assets/ronova/textures/entity/celestial/ronova_skin.png'
veil='assets/ronova/meshes/celestial/custom_veil.json'
with zipfile.ZipFile(src) as z:
    Path('base.png').write_bytes(z.read(skin))
    subprocess.run(['java','-Djava.awt.headless=true','Face.java'],check=True)
    data=json.loads(z.read(veil)); clip=data['clip']
    old=np.array(clip['v']).reshape(-1,8)
    assert len(old)>=11787 and np.allclose(old[11745:11787,3:5],.998)
    new=old.copy()
    for s,i in [(-1,0),(1,3104)]:
        m.parts.clear()
        m.blade('clip',[(.78,-3.104,-4.043,.007),(1.34,-2.978,-4.061,.05),(1.99,-2.988,-4.067,.085),(2.5,-3.11,-4.068,.095),(3.13,-3.405,-4.046,.004)],m.navy,s,n=7,thick=.17,tex=(.12,.26))
        m.blade('clip',[(.78,-4.018,-4.034,.013),(1.48,-4.156,-4.042,.069),(2.03,-4.272,-4.038,.063),(2.78,-4.176,-4.03,.005)],m.bronze,s,n=6,thick=.17)
        q=np.asarray(m.parts['clip']['v']).reshape(-1,8)
        q[:48,3]=.007+.032*(q[:48,3]-.00625)/.2375
        q[48:,3]=.519+.032*(q[48:,3]-.50625)/.2375
        new[i:i+90]=q
    m.parts.clear()
    m.blade('clip',[(-.596,-1.228,-4.023,.004),(-.19,-1.226,-4.026,.03),(0,-1.212,-4.027,.032),(.19,-1.226,-4.026,.03),(.596,-1.228,-4.023,.004)],m.enamel,n=6,thick=.2)
    new[11745:11787]=np.array(m.parts['clip']['v']).reshape(-1,8)
    rows=np.flatnonzero(np.any(old!=new,axis=1))
    assert set(rows)<=set(range(90))|set(range(3104,3194))|set(range(11745,11787))
    assert np.isfinite(new).all() and np.allclose(np.linalg.norm(new[:,5:],axis=1),1,atol=1e-5)
    assert (new[rows,2]*16<-4).all()
    clip['v']=new.round(6).ravel().tolist()
    new2=np.array(clip['v']).reshape(-1,8)
    assert np.array_equal(new2,new)
    changes={skin:Path('celestial.png').read_bytes(),veil:json.dumps(data,separators=(',',':')).encode()}
    with zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as d:
        for n in z.namelist():
            d.writestr(n,changes[n] if n in changes else z.read(n))
    with zipfile.ZipFile(dst) as d:
        assert d.testzip() is None and d.namelist()==z.namelist()
        assert {n for n in z.namelist() if z.read(n)!=d.read(n)}==set(changes)
        check=json.loads(d.read(veil));check['clip']['v']=old.ravel().tolist()
        assert check==json.loads(z.read(veil))
        print(dst,dst.stat().st_size,'verified only face changes',len(rows),'vertices')
