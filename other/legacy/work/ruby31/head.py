from pathlib import Path
p=Path('gown.py')
s=p.read_text().replace('y-.79*t*(1-abs(s)**2)','y-.79*t*(1-abs(s)**2)-.44*(abs(s)**7)*(2*t-1)**2')
s=s.replace('# lightly split fringe','''# rounded tip, setting and pearl on the visible end of the arch
for ss in [-1,1]:
 pts=[band(ss,t) for t in np.linspace(0,1,11)]
 cord(H,pts,gold,.061,11,axis=(1,0,0))
 for i in range(6):
  a=i*pi/3
  gem(H,(4.77*ss,-4.57+.24*sin(a),-1.73+.24*cos(a)),(.063,.128,.115),gold,6,3)
 gem(H,(4.8*ss,-4.57,-1.73),(.091,.18,.18),pearl,7,4)
 gem(H,(4.78*ss,-4.02,-1.73),(.083,.146,.09),pearl,6,3)
# lightly split fringe''')
s=s.replace('(.47,.01)', '(.47,.01)').replace('(.47,-.42),(.78,-.245)','(.47,-.42),(.78,-.245)')
p.write_text(s)
