from pathlib import Path
p=Path('gown.py')
s=p.read_text()
s=s.replace('z=[-4.04,-5.29,-6.43][j]','''points=np.array([skirt(0,i) for i in range(9)])
  z=np.interp(y,points[:,1],points[:,2])-.071
  slope=(np.interp(y+.27,points[:,1],points[:,2])-np.interp(y-.27,points[:,1],points[:,2]))*.5''').replace('z-.07*sin(a)','z+slope*sin(a)')
s=s.replace('off=.16+.35*(1-j)+.23*sin(pi*u)+.086*cos(5*pi*u)','off=.15+.21*(1-j)+.17*sin(pi*u)+.048*cos(5*pi*u)')
s=s.replace('  cord("mantle",surface[-1]', '''  lip=np.array(surface[-1])
  inset=lip.copy();inset[:,0]*=.93;inset[:,2]*=.93;inset[:,1]-=.14
  grid("mantle",[lip,inset],cocoa if j else wine,sgn=s)
  cord("mantle",surface[-1]''')
s=s.replace('(1.87,17.58,8.14,1.06),(3.1,19.51,8.62,.96),(3.24,20.71,8.6,.07)','(1.87,17.58,7.72,1.06),(3.1,19.51,8.21,.96),(3.24,20.71,8.39,.07)')
s=s.replace('strip(1.97,5.04,hem)','''strip(1.97,5.04,hem)
 # champagne leaf embroidery
 for sign in [-1,1]:
  grid(K,[[[t[2]+sign*o-width,-r,-.111],[t[2]+sign*o+width,-r,-.111]] for r,o,width in [(3.02,0,.002),(3.38,.023,.009),(3.66,.029,.002)]],gold,sgn=-1)
 grid(K,[[[t[2]-h,-r,-.11],[t[2]+h,-r,-.11]] for r,h in [(3.45,.001),(3.86,.012),(4.29,.001)]],diadem,sgn=-1)''')
s=s.replace('jewel("pin"', '''for edge in [-1,1]:
 for width,z,mat in [(.024,-.13,gold),(.014,-.149,jet)]:
  grid(K,[[[edge-width,-r,z],[edge+width,-r,z]] for r in [1.12,3.36,5.17]],mat,sgn=-1)
jewel("pin"''')
s=s.replace('[(.03,.015,.015),(.12,1.63,1.48)','[(.03,.015,.015),(.12,1.63,1.48)')
p.write_text(s)
