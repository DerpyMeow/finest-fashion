exec(open('collision.py').read().split("with open('out/assets")[0])
with open('out/assets/rudbeckia/crimson.bin','rb') as fh:
 counts={}
 for id in [2,3,4,5,8,12,1,6,7,9,10,13,14,15]:
  n,q=struct.unpack('>ii',fh.read(8));fh.seek(n*32+q*8,1);counts[id]=q
for f in ['redstill','redgrand','redrun','classicrun','reditem','redturn','redcrouch','barerun']:
 a,b,c=readout(f);d=a[counts[2]:counts[2]+counts[5]];o=a[counts[2]+counts[5]:-counts[15]]
 print(f,end=' ')
 if f!='redcrouch':
  print('leg',count(c[-698:],d)[0],count(c[-698:],o)[0],'arm',count(c[:-698],d)[0],count(c[:-698],o)[0],end=' ')
 print('fabric',count(o,d)[0], 'hair/gown',count(b[-counts[7]:],o)[0],flush=True)
