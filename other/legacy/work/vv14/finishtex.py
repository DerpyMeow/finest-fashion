from pathlib import Path
s=Path('../vv11/textile.py').read_text().replace('0x411222,.13','0x312325,.22').replace('0xb89c81,.12','0x68142e,.28')
s=s.replace(' gain=1+shine*light+0.065*np.sin(np.pi*Y)-.05*Y',''' gain=1+shine*light+0.065*np.sin(np.pi*Y)-.05*Y
 if i==0:
  # wide pools of reflected light and fine velvet nap
  gain=.94+.145*np.sin(math.tau*(2*Y+.15*np.cos(math.tau*X)))+.10*np.cos(4*math.tau*X+.72*np.sin(5*Y))+.055*np.sin(10*math.pi*Y+5*X)
 if i in (2,3,11,12,15):
  fold=(X-.58+.091*np.sin(6*Y))**2
  gain+=.129*np.exp(-fold/.007)-.085*np.exp(-((Y-.91)/.064)**2)+.041*np.sin(Y*16+X*2)
 if i==5:
  gain+=.086*np.cos(12*X+.8*np.sin(7*Y))+.043*np.sin(20*Y+2*X)
 if i==6:
  gain=.94-.29*np.cos(math.tau*X*16)-.15*np.cos(math.tau*Y)
''')
s=s.replace(' if i==7:', ''' if i==6:
  # silk fan panel, a branching flower spray sweeps across the pleats
  for j in range(8):
   x=j*64
   path=[(x+64*t,383-84*math.sin(t*math.pi)) for t in np.linspace(0,1,36)]
   line(d,path,(203,146,98),4)
   for k in [5,12,23,30]:
    xx,yy=path[k];sgn=1 if k>18 else -1
    d.polygon([(xx,yy),(xx+sgn*12,yy+18),(xx+sgn*13,yy+52),(xx+sgn*4,yy+33)],fill=(176,111,79))
   floral(d,x+31,316,22,j)
   floral(d,x,392,15,j)
   star(d,x+32,218,14,2.65)
   line(d,[(x+32,132),(x+32,196)],(179,116,79),3)
  for yy in [77,90,448,469]:
   line(d,[(0,yy),(511,yy)],(198,149,95),4)
  for n in range(16):
   xx=n*32+16
   cut(d,xx,111,5,2.3)
   cut(d,xx,451,5,2.1)
 if i==7:''')
s=s.replace('medley(d,267,137,56','medley(d,267,137,65').replace('crystals(d,16,335,496,208)','''crystals(d,22,335,496,208)
  star(d,198,399,21,.56)
  star(d,354,426,18,.62)''').replace('medley(d,246,441,54','medley(d,246,441,64').replace('medley(d,256,480,39','medley(d,256,480,47').replace('0x672137','0x632037').replace('stitch(d,494,503,(71,20,38))','stitch(d,491,503,(63,18,35))')
Path('textile.py').write_text(s)
