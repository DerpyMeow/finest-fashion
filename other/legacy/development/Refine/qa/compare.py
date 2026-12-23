import struct,zipfile,sys,io
from PIL import Image,ImageChops
def panels(b):
    p=12
    slices=[]
    for i in range(struct.unpack_from('>H',b,10)[0]):
        a=p
        n,m=struct.unpack_from('>II',b,p+32)
        p+=40+n*32+m*8
        slices.append(b[a:p])
    assert p==len(b)
    return slices
with zipfile.ZipFile('../Rudbeckia-VV3-Rose-Princess-Forge-1.20.1.jar') as old,zipfile.ZipFile(sys.argv[1]) as new:
    assert new.testzip()==None
    assert sorted(old.namelist())==sorted(new.namelist())
    diff=[f for f in old.namelist() if old.read(f)!=new.read(f)]
    print(diff)
    assert set(diff)=={'META-INF/mods.toml'}|{'assets/rudbeckia/wardrobe/'+name+'.'+ext for name in ('winter','rose') for ext in ('bin','png')}
    for name,ok,tiles in [('rose',[0,1,5,6,7,8,10],[3]),('winter',[3,4,5,6,8,9,11],[3])]:
        f='assets/rudbeckia/wardrobe/'+name
        b,c=[z.read(f+'.bin') for z in (old,new)]
        assert b[:12]==c[:12]
        changed=[]
        for i,(p,q) in enumerate(zip(panels(b),panels(c),strict=True)):
            assert p[:32]==q[:32]
            if p!=q:changed.append(i)
        print(name,'changed panels',changed)
        assert changed==ok
        x,y=[Image.open(io.BytesIO(z.read(f+'.png'))) for z in (old,new)]
        d=ImageChops.difference(x,y)
        ts=[]
        for i in range(16):
            a,b=i%4*512,i//4*512
            if any(ch.getbbox() for ch in d.crop((a,b,a+512,b+512)).split()):ts.append(i)
        print(name,'changed texture tiles',ts)
        assert ts==tiles
