from zipfile import ZipFile
import struct,tomllib,io
from PIL import Image
def panels(blob):
 n=struct.unpack('>H',blob[10:12])[0];p=12;ret=[]
 for i in range(n):
  b,on,off,alpha,*params,v,f=struct.unpack_from('>BBBB7fii',blob,p)
  end=p+40+v*32+f*8
  ret.append((b,blob[p:end]));p=end
 assert p==len(blob)
 return ret
with ZipFile('../Manhwa-Wardrobe-PV2-Forge-1.20.1.jar') as a,ZipFile('../Manhwa-Wardrobe-PV2.1-Forge-1.20.1.jar') as b:
 assert b.testzip() is None
 meta=tomllib.loads(b.read('META-INF/mods.toml').decode())['mods'][0]
 assert meta['version']=='6.1.1' and meta['modId']=='rudbeckia'
 assert set(a.namelist())==set(b.namelist())
 base='assets/rudbeckia/wardrobe/celestial.'
 diffs=[k for k in a.namelist() if a.read(k)!=b.read(k)]
 print(diffs)
 assert set(diffs)=={'META-INF/mods.toml',base+'png',base+'bin'}
 imgs=[Image.open(io.BytesIO(q.read(base+'png'))) for q in (a,b)]
 for j in range(16):
  x=j%4*512;y=j//4*512
  before,after=[im.crop((x,y,x+512,y+512)).tobytes() for im in imgs]
  assert (before!=after)==(j in [2,3,8]),j
 old,new=[panels(q.read(base+'bin')) for q in (a,b)]
 assert len(old)==len(new)==35
 keep=[i for i in range(35) if old[i]==new[i]]
 assert all(i in keep for i,j in enumerate(old) if j[0]&63 in (0,5,8,12,16,17) or j[0]&192)
 print('Unchanged panels',len(keep),keep)
 print('Unchanged skirt and overskirt panels',sum(old[i][0]&63 in (5,8) for i in keep))
