import zipfile, pathlib, json, glob, struct, tomllib, hashlib
import numpy as np
from PIL import Image
from io import BytesIO
out=pathlib.Path('../../Ronova-Celestial-V2-1.13.1-Forge-1.20.1.jar')
mods='META-INF/mods.toml'
assets={p.as_posix():p.read_bytes() for p in pathlib.Path('assets').rglob('*') if p.is_file()}
with zipfile.ZipFile(glob.glob('../../upload/*.zip')[0]) as z:
    root=z.namelist()[0]
    index={item.filename[len(root):]:item for item in z.infolist() if item.filename!=root}
    assert set(assets)<=set(index)
    meta=tomllib.loads(z.read(index[mods]).decode())
    if 'license' not in meta:
        assets[mods]=b'license="Unspecified in original archive"\n'+z.read(index[mods])
    renderer='dev/mian/ronova/client/look/'
    added=renderer+'CelestialMotion.class'
    edited={renderer+name+'.class' for name in ['CustomDress','CustomVeil','WingMesh','RonovaLookLayer']}
    for n in edited|{added}:
        assets[n]=pathlib.Path('build',n).read_bytes()
        assert assets[n][:8]==bytes.fromhex('cafebabe0000003d')
    manifest='META-INF/MANIFEST.MF'
    order=['META-INF/',manifest]+[n for n in index if n not in ('META-INF/',manifest)]
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as dest:
        for n in order+[added]:
            assert n and not n.startswith('/') and '..' not in n.split('/')
            dest.writestr(n,assets[n] if n in assets else z.read(index[n]))
    with zipfile.ZipFile(out) as jar:
        assert jar.testzip()==None
        assert set(jar.namelist())==set(index)|{added}
        assert len(jar.namelist())==len(index)+1
        changed={n for n in index if jar.read(n)!=z.read(index[n])}
        assert changed==set(assets)-{added}
        print('Replaced files:',len(changed),sorted(n.split('/')[-1] for n in changed))
        classes=[n for n in index if n.endswith('.class')]
        assert len(classes)==632 and changed.intersection(classes)==edited
        print(len(classes)-len(edited),'identical classes, including all gameplay and ability code')
        m=tomllib.loads(jar.read(mods).decode())
        assert m['mods'][0]['modId']=='ronova' and m['modLoader']=='javafml' and m['license'] and m['loaderVersion']=='[47,)'
        for rec in json.loads(jar.read('META-INF/jarjar/metadata.json'))['jars']:
            assert zipfile.ZipFile(BytesIO(jar.read(rec['path']))).testzip()==None
        for cfg in ('ronova.client.mixins.json','ronova.mixins.json'):
            t=json.loads(jar.read(cfg))
            for mode in ('mixins','client','server'):
                for c in t.get(mode,[]):
                    assert (t['package']+'.'+c).replace('.','/')+'.class' in index
        for path in changed:
            if path.endswith('.png'):
                tex=Image.open(BytesIO(jar.read(path)))
                assert tex.size==((256,256) if path.endswith('ronova_skin.png') else (1024,1024))
                tex.verify()
            if not path.endswith('.json'):continue
            data=json.loads(jar.read(path))
            if isinstance(data,list):continue
            for name,mesh in data.items():
                if name=='bones':continue
                v=np.asarray(mesh['v']).reshape(-1,8);q=np.asarray(mesh['q']).reshape(-1,4)
                assert q.min()>=0 and q.max()<len(v)
                assert np.all(np.isfinite(v)) and np.all((v[:,3:5]>=0)&(v[:,3:5]<=1))
                lengths=np.linalg.norm(v[:,5:],axis=1)
                assert np.allclose(lengths,1,atol=.00001)
                points=v[q,:3]
                cross=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
                area=np.linalg.norm(cross,axis=1)
                assert np.all(area>0),(name,sum(area==0))
                if name in ['dress','veil']:
                    bones=data['bones']
                    for i,b in enumerate(bones):
                        assert -1<=b['parent']<i and len(b['head'])==3
                    assert len(mesh['w'])==len(v)
                    for w in mesh['w']:
                        assert 0<len(w)<=8 and len(w)%2==0 and abs(sum(w[1::2])-1)<.00001
                        assert all(0<=i<len(bones) for i in w[0::2])
                        assert min(w[1::2])>0
        print('All archive, metadata, geometry, skeleton, and texture checks passed')
        print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
