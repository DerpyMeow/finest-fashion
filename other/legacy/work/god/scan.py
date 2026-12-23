import struct,glob
all=set()
for f in glob.glob('dev/**/*.class',recursive=True):
 data=open(f,'rb').read(); i=8
 def num():
  global i
  i+=2
  return int.from_bytes(data[i-2:i],'big')
 n=num();c=[None]; r=[]
 while len(c)<n:
  t=data[i];i+=1
  if t==1:
   l=num();b=data[i:i+l].decode('utf8',errors='ignore');i+=l
  elif t in [7,8,16,19,20]: b=num()
  elif t in [9,10,11,12,17,18]:
   b=(num(),num())
   if t in [9,10,11]:r.append(b)
  else:
   i+=3 if t==15 else 8 if t in [5,6] else 4;b=0
   if t in [5,6]:c.append(0)
  c.append(b)
 for a,b in r:
  ty=c[c[a]]
  if ty.startswith(('net/minecraft','com/mojang')):
   m,d=c[b];all.add(ty+' '+c[m]+' '+c[d])
open('refs','w').write('\n'.join(sorted(all)))
