exec(open('../ruby31/geometrycheck').read().split("for f in ['stole'")[0])
import struct
def readout(name):
 f=open(name+'.bin','rb');parts=[]
 while h:=f.read(12):
  n,m,mat=struct.unpack('>iii',h)
  v=np.fromfile(f,'>f4',count=n*8).reshape(-1,4,8)[:,:,:3].astype(float)
  f.read(m*16);parts.append(v)
 return parts
with open('out/assets/rudbeckia/crimson.bin','rb') as fh:
 qcounts=[]
 for _ in range(6):
  n,q=struct.unpack('>ii',fh.read(8))
  fh.seek(n*32+q*8,1);qcounts.append(q)
print(qcounts)
for f in ['redstill','redrun','reditem','redturn']:
 a,b,c=readout(f)
 bodice,_,_,skirt,overskirt,_=qcounts
 d=a[bodice:bodice+skirt];o=a[-overskirt:]
 r=c[-698:]
 print(f, 'legs/skirts',count(r,d),count(r,o),'overskirt/main', count(o,d),'sleeve/skirts',count(c[:-698],a[bodice:]))
