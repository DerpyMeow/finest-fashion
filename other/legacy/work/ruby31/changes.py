from pathlib import Path
s=Path('../ruby/gown.py').read_text()
s=s.replace('r*1.19,r*.43','r*1.26,r*.24').replace('z-.22*r','z-.15*r').replace('r*.76,r*.94,r*.46','r*.78,r*.99,r*.26').replace('z-.61*r','z-.36*r').replace('r*.16,r*.19,r*.09','r*.115,r*.14,r*.05')
s=s.replace('(.12,.137,.129) if t==0 else (.15,.17,.15)','(.092,.097,.092) if t==0 else (.11,.12,.11)').replace('(.204,.22,.14)','(.153,.161,.103)').replace('3.91,.31','3.91,.225')
s=s[:s.index(' lathe(H,[(-1.99')]+''' for d in [-1,1]:
  cord(H,[(x+s*.15,-2.13,-3.94),(x+s*.16+d*.205,-1.58,-3.955),(x+s*.16,-1.15,-3.94)],gold,.034,7)
 jewel(H,x+s*.16,-1.52,-3.96,.119)
 gem(H,(x+s*.16,-.98,-3.94),(.097,.175,.091),pearl,6,3)
'''+s[s.index(' lock(H,[(2.59'):]
s=s.replace('gold,.048,5','gold,.028,5').replace('(.13,.19,.12)','(.088,.132,.08)').replace('gold,.064,8','gold,.039,8').replace('gold,.069,12','gold,.046,12').replace('gold,.053,5','gold,.041,5')
s=s[:s.index('jewel(B,0,1.65')]+''' for h in range(2):
  cord(B,[(.03,1.28+h*.77,-2.44),(.47,1.46+h*.4,-2.46),(.72,1.65,-2.43),(.93,1.51,-2.39)],gold,.031,9,s)
 gem(B,(s*.53,1.64,-2.48),(.081,.09,.05),pearl,6,3)
jewel(B,0,1.65,-2.47,.366)
gem(B,(0,2.31,-2.57),(.094,.188,.075),pearl)
# shirred upper silk and long glove sleeves
for s,k in [(-1,'right'),(1,'left')]:
 x=s*5.95
 a=np.linspace(-pi,pi,49)
 for j,prof in enumerate([[(.12,1.39),(.41,1.81),(.82,2.03),(1.46,2.22),(2.11,2.16),(2.68,1.92),(3.07,1.58),(3.19,1.54)],[(3.11,1.55),(3.48,1.72),(4.03,1.82),(4.48,1.8),(5.17,1.62),(5.58,1.42),(5.73,1.4)]]):
  rows=[]
  for i,(y,r) in enumerate(prof):
   t=i/(len(prof)-1);u=sin(t*pi)
   theta=a+.125*u*s*(1-2*j)+.022*np.sin(6*a)
   d=r*(1+(.035+.03*u)*np.cos(a*12)+.032*u*np.cos(5*a+.22*y))
   rows.append(np.stack([x+d*np.sin(theta),y+.115*u*np.sin(4*a)+.07*np.cos(2*a),-d*np.cos(theta)*.966],axis=1))
  for i in range(6):grid(k,np.array(rows)[:,8*i:8*i+9],mauve if i%2 else satin)
  for l in range(6):
   t=8*l+4
   cord(k,[(p[t,0]+.02*sin(a[t]),p[t,1],p[t,2]-.02*cos(a[t])) for p in rows],satin if l%2 else gold,.032 if l%2 else .022,7)
  y,r=prof[-1]
  lathe(k,[(y-.163,r+.148,r+.106),(y-.068,r+.132,r+.101),(y+.01,r+.09,r+.09)],diadem,24,1,x,reps=3)
 lathe(k,[(.03,.015,.015),(.12,1.63,1.48),(.44,1.92,1.81),(.68,2.056,1.97)],lace,24,.9,x,reps=3)
 lathe(k,[(5.54,1.47,1.45),(6.4,1.49,1.45),(8.61,1.31,1.32),(10.26,1.22,1.26)],puff,24,.7,x,reps=3)
 lathe(k,[(9.38,1.35,1.38),(9.55,1.34,1.36)],diadem,24,.69,x,reps=3)
 rows=[]
 for u in [0,.45,.8,1]:
  r=1.33+.22*u+.07*u*np.cos(12*a)
  rows.append(np.stack([x+sp(np.sin(a),.71)*r,9.54+u*(.88+.156*np.cos(12*a)),-sp(np.cos(a),.71)*r],axis=1))
 for i in range(4):grid(k,np.array(rows)[:,12*i:12*i+13],satin)
 for i in range(12):
  sl=rows[-1][4*i:4*i+5]
  cord(k,sl,pearl,.046,4,axis=(0,1,0))
 lathe(k,[(9.91,1.18,1.16),(10.56,1.25,1.19),(11.68,1.24,1.11),(11.96,1.04,1.02),(11.97,.01,.01)],skin,16,.42,x)
 jewel(k,x,9.48,-1.4,.141,pearl)
'''+s[s.index('# deep pleats'):]
s=s.replace('jewel(D,0,10.04,-2.81,.48)','''jewel(D,0,10.04,-2.81,.26)
for s in [1,-1]:
 cord(D,[(.17,10,-2.83),(.57,9.84,-2.86),(.84,10,-2.88),(.51,10.24,-2.92),(.25,10.1,-2.86)],gold,.033,9,s)
 gem(D,(.53*s,10.03,-2.94),(.072,.066,.047),pearl,6,3)''')
s=s.replace('for j in range(3):\n  # small','for j in range(3):\n  # small').replace('grid(D,surface','grid("mantle",surface').replace('cord(D,surface','cord("mantle",surface').replace('lock(D,','lock("mantle",').replace('gold,.084,30','gold,.06,30')
s=s.replace('(.034+.037*t)','(.031+.05*t)').replace('y+.14*t*cos(8*a)+.14*t*cos(a)','y+.19*t*cos(8*a)-.21*t*cos(a)-.135*t*t*sin(5*a)')
s=s.replace('def save():','''# Hinged fan, angle across the folds in x, radial distance in -y
K='fan'
for i in range(16):
 t=np.linspace(-1+i/8,-1+(i+1)/8,5)
 ridge=np.array([-.075,.0,.079,.0,-.075])
 def strip(r0,r1,m,z=0,sc=0):
  grid(K,[np.stack([t,-r+sc*abs(np.linspace(-1,1,5))**2,ridge+z],axis=1) for r in [r0,r1]],m,sgn=-1)
 strip(1.97,5.04,hem)
 strip(4.95,5.25,puff,-.012,.155)
 strip(4.77,4.83,gold,-.033)
 strip(2.12,2.18,gold,-.032)
for i in range(17):
 t=-1+i/8; w=.008 if i not in [0,16] else .016
 grid(K,[[[t-w,-r,-.102],[t+w,-r,-.102]] for r in [.04,2,5.14]],gold,sgn=-1)
 # cutwork sticks
 grid(K,[[[t-h,-r,-.092],[t+h,-r,-.092]] for h,r in [(.052,.06),(.04,1.01),(.016,1.49),(.029,1.95)]],diadem,sgn=-1)
def save():''').replace(',D,F,T]:',',D,F,T,"mantle","fan"]:')
s=s.replace('check.write(struct.pack','if key!="fan":check.write(struct.pack')
Path('gown.py').write_text(s)
