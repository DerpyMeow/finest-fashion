exec(open('../ruby31/geometrycheck').read().split("for f in ['stole'")[0])
import struct
def readout(name):
 f=open(name+'.bin','rb');parts=[]
 while h:=f.read(12):
  n,m,mat=struct.unpack('>iii',h)
  v=np.fromfile(f,'>f4',count=n*8).reshape(-1,4,8)[:,:,:3].astype(float)
  f.read(m*16);parts.append(v)
 return parts
for f in ['redstill','redrun','reditem','redturn']:
 a,b,c=readout(f)
 bodice=5032;skirt=3888;overskirt=1824
 d=a[bodice:bodice+skirt];o=a[-overskirt:]
 r=c[-698:]
 print(f, 'legs/skirts',count(r,d),count(r,o),'overskirt/main', count(o,d),'sleeve/skirts',count(c[:-698],a[bodice:]))
