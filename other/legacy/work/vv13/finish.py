from pathlib import Path
s=Path('../vv11/crimson.py').read_text()
s=s.replace("exec(Path('couture.py').read_text())","exec(Path('couture.py').read_text())\nexec(Path('extras.py').read_text())").replace('9,10,13,14,15]:','9,10,13,14,15,16,17,18,19,20,21,22]:')
s+="""  if k==18:
   assert len(weights)==n
   f.write(np.asarray(weights,dtype='>f4').tobytes())
"""
s=s.replace("lathe(B,[(-.12,2.17,1.73),(.01,2.35,1.775),(.15,2.81,1.83)],dark,40,.57,reps=2)","")
s=s.replace('(.28,4.48,1.82),(.83,4.57,1.99),(1.71,4.36,2.12)', '(.29,4.42,1.83),(.68,4.8,1.96),(1.38,4.56,2.06),(1.71,4.23,2.12)')
s=s.replace('(-.5,.04,.04),(-.39,.67,.67),(-.12,1.17,1.13),(.29,1.30,1.23),(.72,1.18,1.10)','(-.11,.08,.08),(-.025,.68,.74),(.15,1.07,1.09),(.41,1.25,1.22),(.73,1.19,1.13)')
s=s.replace('y=.45+1.89*t+.36*outer+.11*cos(b)*t+.060*sin(3*b)*t','y=.53+1.78*t+.24*outer+.20*cos(b)*t+.081*sin(3*b)*t+.10*sin(pi*t)*cos(b*3.2+.3)').replace('r=1.36+.19*sin(pi*t)**.8-.11*t+.135*sin(4*pi*t+1.65*outer+.6*cos(b))*sin(pi*t)**.65','r=1.345+.17*sin(pi*t)**.8-.14*t+.081*sin(4*pi*t+2.1*outer+.56*cos(b))*sin(pi*t)**.65')
s=s.replace('.084*sin(pi*t)**.55*cos(5*b-.75*t)+.032*sin(4*pi*t+.75*b)*sin(pi*t)', '.051*sin(pi*t)**.55*cos(5*b-.89*t)+.036*sin(4*pi*t+.54*sin(b))*sin(pi*t)')
s=s.replace('(.966', '(.966').replace('y+.031','y+.021').replace('y+.047','y+.031').replace('9.39,-1.0,.244','9.39,-1.0,.19')
# a soft sloping connection between the dark neckline and the ruched sleeves
s=s.replace('# Curved princess seams','''for s in (-1,1):
 lock(B,[(3.07,1.72,-2.09,.32),(3.55,1.39,-1.95,.52),(4.11,1.09,-1.55,.52),(4.48,.80,-.98,.39),(4.66,.79,-.32,.12)],dark,s,10,.56,axis=(0,-.7,-1),wide=True)
# Curved princess seams''')
Path('crimson.py').write_text(s)
s=Path('../vv11/ornament.py').read_text()
s=s[:s.index('lathe(B,')] + '''lathe(B,[(.02,2.38,1.824),(.13,3.26,1.95),(.245,4.19,1.946)],dark,36,.56)
# Small overlapping lace arches with a fine quatrefoil around the jewel.
for j in range(-8,9):
 x=j*.349;z=-1.998+.09*(x/2.9)**4
 cord(B,[(x-.195,.188,z),(x-.13,.327,z-.02),(x,.433,z-.035),(x+.13,.327,z-.02),(x+.195,.188,z)],dark,.031,7)
 if j%2==0:
  for sign in [-1,1]:
   lock(B,[(x,.211,z-.024,.008),(x+.062*sign,.292,z-.033,.035),(x,.392,z-.03,.005)],dark,n=4,th=.65)
  gem(B,(x,.453,z-.028),(.032,.045,.033),gold,5,2)
for s in [-1,1]:
 cord(B,[(s*2.80,.21,-1.94),(s*2.22,.75,-2.06),(s*1.11,1.21,-2.17),(0,1.43,-2.21)],gold,.022,12)
jewel(B,0,.61,-2.13,.188,ruby)
gem(B,(0,1.43,-2.30),(.086,.106,.06),pearl,6,3)
''' + s[s.index('# Diagonal'):]
s=s.replace(' cameo(B,x,y,z-.064,.63 if j==0 else .409 if j%2==0 else .324,.3*j,j==0)',''' if j==0:
  for n in range(7):
   a=math.tau*n/7+.3
   lock(B,[(x+cos(a)*r,y+sin(a)*r,z-d,w) for r,d,w in [(.06,.25,.025),(.39,.16,.154),(.58,.22,.126),(.71,.20,.016)]],gold,n=6,th=.47,wide=True)
   gem(B,(x+.485*cos(a),y+.485*sin(a),z-.27),(.092,.09,.044),pearl,6,3)
  jewel(B,x,y,z-.32,.255,ruby)
 else:cam=.40 if j%2==0 else .316;cameo(B,x,y,z-.064,cam,.3*j)''')
Path('ornament.py').write_text(s)
s=Path('../vv11/couture.py').read_text()
s=s.replace('h=i*.63','h=i*.59+.085*s').replace('(-.04,-7.2-h*.53,-3.94+h*.6,.27),(.60,-7.45-h*.52,-4.11+h*.23,.72)','(-.11*s,-7.27-h*.53,-4.015+h*.61,.24),(.66-.12*s,-7.40-h*.52,-4.16+h*.27,.66)').replace('2.89,-6.66-h*.79','2.89,-6.61-h*.79+.105*s').replace('s,16,.38,axis=(0,-.55,-1)','s,21,.33,axis=(0,-.55,-1)')
s=s.replace('(.05,-7.1,-4,.05),(.33,-6.81,-4.28,.27),(1.24,-6.29,-4.34,.45)','(-.1*s,-7.12,-4.12,.085),(.38-.11*s,-6.81+.045*s,-4.31,.245),(1.24,-6.29+.13*s,-4.34,.41)').replace('s,16,.44,roll=(-12,28)','s,21,.41,roll=(-12,28)')
s=s.replace('4.25,-3.8,z+1.44,.59','4.09,-3.8,z+1.44,.58').replace('4.24,-5.71,z+1.08,.97','4.18,-5.71,z+1.08,.93').replace('s,13,.26,axis','s,17,.24,axis').replace('s,58,.89','s,72,.86').replace('.225*np.cos(2*ph)', '.175*np.cos(2*ph)').replace('(.31+.115*np.sin(pi*t))','(.255+.091*np.sin(pi*t))').replace('4.49,-6.04','4.53,-6.04')
s=s.replace(' # lift at the temples',''' # a broad curved sweep under the braid conceals individual temple roots
 lock(H,[(3.62,-6.29,-3.5,.17),(4.20,-5.69,-2.95,.70),(4.40,-5.32,-1.43,.82),(4.44,-4.82,.22,.79),(4.4,-4.24,1.91,.77),(3.85,-3.75,3.48,.5),(3.36,-3.58,4.08,.08)],flax,s,19,.29,axis=(1,0,0),wide=True)
 # lift at the temples''')
Path('couture.py').write_text(s)
