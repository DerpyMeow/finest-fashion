from pathlib import Path
p=Path('couture.py')
s=p.read_text().replace('for i in range(4):\n  h=i*.46','for i in range(3):\n  h=i*.63')
s=s.replace('(.03,-7.2-h*.53,-3.94+h*.6,.15),(.60,-7.45-h*.52,-4.11+h*.23,.65)','(-.04,-7.2-h*.53,-3.94+h*.6,.27),(.60,-7.45-h*.52,-4.11+h*.23,.72)').replace('axis=(0,-.55,-1),roll=(0,22)','axis=(0,-.55,-1),roll=(-9,33)')
s=s.replace('z=-2.8+j*1.42','z=-2.87+j*1.44').replace('(.01,-8.49,z*.9,.26),(1.73,-8.56,z,.90),(3.13,-8.28,z+.02,.98),(4.12,-7.28,z+.22,.94),(4.24,-5.71,z+.66,.92),(4.25,-3.8,z+1.35,.58),(3.87,-2.6,z+1.43,.046)','(.01,-8.51+.065*z*z,z*.9,.40),(1.73,-8.65+.051*z*z,z+.11,1.13),(3.13,-8.26+.066*z*z,z+.38,1.25),(4.12,-7.22+.035*z*z,z+.67,1.15),(4.24,-5.71,z+1.08,.97),(4.25,-3.8,z+1.44,.59),(3.87,-2.6,z+1.49,.046)').replace('s,13,.35,axis=(0,1,0.22),roll=(0,23)','s,13,.26,axis=(0,1,0.22),roll=(0,19)')
s=s.replace(' # lift at the temples',''' # comb crown into rear knot to bridge the part
 for j in range(3):
  x=.49+1.23*j
  lock(H,[(x*.37,-8.51,1.14,.58),(x*.68,-8.48,2.64,1.01),(x,-8.10+.11*j,3.62,1.13),(x*1.05,-7.07,4.36,1.02),(x*.76,-5.74,4.86,.80),(.18*x,-4.33,5.08,.31)],flax if j!=2 else wheat,s,12,.35,axis=(0,-.72,1),wide=True)
 # lift at the temples''')
s=s.replace('4.37,1.53,z+3.70,.031','4.37,1.53,z+3.70,.031').replace('for j in range(3):\n  z=-3.13+1.43*j','for j in range(3):\n  z=-3.13+1.43*j')
s=s.replace(' # Swept braid', ''' # side pieces comb back over the shoulder rather than stopping above the arm
 lock(H,[(3.72,-5.87,-3.16,.38),(4.24,-4.84,-2.87,.87),(4.44,-3.64,-2.05,1.16),(4.47,-2.53,-.36,1.10),(4.41,-1.96,1.5,1.01),(4.16,-1.04,3.50,.32)],flax,s,16,.38,(1,0,0),wide=True)
 lock(H,[(4.1,-4.06,-2.92,.11),(4.65,-3.24,-2.05,.19),(4.77,-2.39,-.74,.24),(4.55,-1.98,1.45,.16),(4.38,-1.56,2.37,.02)],flax,s,11,.62,(1,0,0))
 # Swept braid''')
s=s.replace('(.27+.085*np.sin(pi*t))','(.31+.115*np.sin(pi*t))').replace('(.18*np.cos(2*ph))','(.225*np.cos(2*ph))').replace('.206+.04*sin(pi*b)', '.232+.04*sin(pi*b)').replace('n=66','n=58').replace('s,66,.89','s,58,.89')
s=s.replace('end=13.72-.71*j+.64*sin(2*j-s)','end=13.72-.81*j+.92*sin(2*j-s)').replace('1.62+.13*j','1.74+.14*j').replace('(.57+.35*t)*sin(ang)','(.62+.51*t)*sin(ang)').replace('s,31,.47','s,28,.47').replace('s,24,.55','s,20,.55')
p.write_text(s)
p=Path('ornament.py');s=p.read_text()
s=s.replace('33 if big else 21','25 if big else 17').replace('wreath([.70,.82,.95,1.02],[.04,.16,.15,.02],gold,True)','wreath([.72,.91,1.02],[.04,.16,.02],gold,True)').replace('wreath([.36,.46,.57],[.28,.33,.18],gold)','wreath([.36,.56],[.30,.19],gold)')
s=s.replace('  lock(k,pts,gold,n=3,th=.5)','''  row=np.array([p[:3] for p in pts])
  delta=np.array([-v,u,0])*r
  grid(k,[[pp-w*delta,pp+w*delta] for pp,w in zip(row,[.03,.115,.028])],gold,sgn=-1)''')
s=s.replace('if big or j%2==0:','if big:').replace('ruby,8,4','ruby,7,3').replace('pearl,5,2','pearl,4,2')
p.write_text(s)
p=Path('crimson.py');s=p.read_text().replace('np.linspace(-pi,pi,97)','np.linspace(-pi,pi,97)')
s=s.replace('(.29,1.26,1.23),(.72,1.14,1.10)','(.29,1.30,1.23),(.72,1.18,1.10)')
s=s.replace('y=.51+1.92*t+.38*outer+.14*cos(b)*t+.115*sin(3*b)*t','y=.45+1.89*t+.36*outer+.11*cos(b)*t+.060*sin(3*b)*t')
s=s.replace('r=1.35+.19','r=1.36+.19')
s=s.replace(' # Independent arm sets',''' # Silk turn-under along the cuff and upper rim
 for ix in [0,-1]:
  a=rows[ix].copy();b=a.copy();b[:,0]=center+.66*(a[:,0]-center);b[:,2]*=.66;b[:,1]+=.06 if ix==0 else -.06
  grid(k,[a,b],deep,sgn=-1 if ix==0 else 1,wrap=True)
 # Independent arm sets''')
# connect shoulder joint to body
s=s.replace('(.83,4.17,1.99),(1.71,4.08,2.12)','(.83,4.57,1.99),(1.71,4.36,2.12)').replace('(.28,3.2,1.82)','(.28,4.48,1.82)')
s=s.replace('   pt[2]+=(.22+(.68 if grand else 0))','   pt[2]+=(.22+(.35 if grand else 0))')
s=s.replace('2.45 if layer==0 else 3.35','1.74 if layer==0 else 2.75')
p.write_text(s)
