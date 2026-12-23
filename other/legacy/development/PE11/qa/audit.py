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
with ZipFile('../Manhwa-Wardrobe-PE1-Forge-1.20.1.jar') as a,ZipFile('../Manhwa-Wardrobe-PE1.1-Forge-1.20.1.jar') as b:
 assert b.testzip() is None
 meta=tomllib.loads(b.read('META-INF/mods.toml').decode())['mods'][0]
 assert meta['version']=='6.0.1' and meta['modId']=='rudbeckia'
 for k in a.namelist():
  if k.startswith('assets/') and 'emerald.' not in k:assert b.read(k)==a.read(k),k
 base='assets/rudbeckia/wardrobe/emerald.'
 imgs=[Image.open(io.BytesIO(q.read(base+'png'))) for q in (a,b)]
 for j in [0,1,*range(5,16)]:
  x=j%4*512;y=j//4*512
  old,new=[im.crop((x,y,x+512,y+512)).tobytes() for im in imgs]
  assert old==new,j
 old,new=[panels(q.read(base+'bin')) for q in (a,b)]
 unmodified=[(i,j) for i,j in old if i not in [1,6,7] and (i!=8 or (i,j) in new)]
 assert len(unmodified)==15,len(unmodified)
 for pair in unmodified:assert pair in new
 print('Verified all earlier outfits, 13 unchanged PE1 texture tiles,',len(unmodified),'unchanged Penelope panels, catalog and version')
