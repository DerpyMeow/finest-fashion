s=open('../ruby31/geometrycheck').read().split("for f in ['stole'")[0].replace('return (0,0)','return []').replace('total=0','total=[]').replace('total+=np.sum((u>=0)&(w>=0)&(u+w<=1)&(z>0)&(z<1))','total.extend((t+d*z[:,None])[(u>=0)&(w>=0)&(u+w<=1)&(z>0)&(z<1)])').replace('return int(hits),len(a)','return np.array(hits)')
exec(s)
import numpy as np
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
  n,q=struct.unpack('>ii',fh.read(8));fh.seek(n*32+q*8,1);qcounts.append(q)
bodice,_,_,skirt,over,_=qcounts
for f in ['redstill','redrun','reditem','redturn']:
 a,b,c=readout(f);d=a[bodice:bodice+skirt];o=a[-over:]
 print(f)
 for l,r in [(c[:-698],d),(c[:-698],o),(o,d)]:
  hits=count(l,r)
  if len(hits):
   hits[:,0]=abs(hits[:,0]);print(len(hits),np.percentile(hits,[0,50,100],axis=0).round(2))
